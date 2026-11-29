"""
TholNalam – FastAPI Inference Backend
======================================
Serves POST /api/analyze  (multipart/form-data, field: "image")
Loads the trained DermNet model ONCE at startup.

Usage:
    cd "C:/Users/USER/TholNalam AI/tholnalam/backend"
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
"""

import io
import json
import logging
import os
from pathlib import Path
from typing import Optional

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image, ImageOps, UnidentifiedImageError

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
log = logging.getLogger("tholnalam")

# ── Paths (resolved relative to this file so the server can be started from any cwd) ─
BASE_DIR   = Path(__file__).parent.parent          # project root
MODEL_PATH = BASE_DIR / "models" / "dermnet_best.keras"
CLASS_JSON = BASE_DIR / "models" / "class_indices.json"

IMG_SIZE   = (224, 224)   # must match training
MAX_UPLOAD_MB = 15
MAX_UPLOAD_B  = MAX_UPLOAD_MB * 1024 * 1024
ALLOWED_MIME  = {"image/jpeg", "image/jpg", "image/png", "image/bmp", "image/gif"}

DISCLAIMER = (
    "TholNalam provides AI-assisted skin image classification for educational "
    "and informational purposes only. It is not a medical diagnostic tool and "
    "cannot replace professional dermatological evaluation. Consult a qualified "
    "dermatologist for diagnosis and treatment."
)

# ── BackbonePreprocess – must be registered before model is loaded ────────────
@tf.keras.utils.register_keras_serializable(package="dermnet")
class BackbonePreprocess(tf.keras.layers.Layer):
    """
    Backbone-specific input normalisation as a serialisable layer.
    Exact copy from the training notebook (§6).
    Input: float32 tensor in 0–255 RGB
    """
    def __init__(self, mode: str, **kwargs):
        super().__init__(**kwargs)
        assert mode in ("vgg", "mobilenet")
        self.mode = mode

    def call(self, x):
        x = tf.cast(x, tf.float32)
        if self.mode == "mobilenet":
            return x / 127.5 - 1.0                           # → [-1, 1]
        # VGG: RGB → BGR, subtract ImageNet channel means
        x = tf.reverse(x, axis=[-1])
        return x - tf.constant([103.939, 116.779, 123.68], dtype=tf.float32)

    def get_config(self):
        cfg = super().get_config()
        cfg["mode"] = self.mode
        return cfg


# ── Global model cache ────────────────────────────────────────────────────────
_model: Optional[tf.keras.Model] = None
_class_names: Optional[list] = None


def load_assets() -> tuple:
    """Load model + class list once; subsequent calls return cached objects."""
    global _model, _class_names
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Trained model not found at {MODEL_PATH}. "
                "Please export it from the notebook using: "
                "  final_model.save('models/dermnet_best.keras')"
            )
        if not CLASS_JSON.exists():
            raise FileNotFoundError(
                f"Class mapping not found at {CLASS_JSON}. "
                "It is created automatically when the notebook cell §2 runs."
            )
        log.info("Loading model from %s …", MODEL_PATH)
        _model = tf.keras.models.load_model(
            MODEL_PATH,
            custom_objects={"BackbonePreprocess": BackbonePreprocess},
        )
        meta = json.loads(CLASS_JSON.read_text())
        _class_names = meta["class_names"]
        assert _model.output_shape[-1] == len(_class_names), (
            "Model output size does not match class_indices.json. "
            "Re-export the model and the JSON from the same notebook run."
        )
        log.info(
            "Model loaded ✓  |  %d classes  |  output shape %s",
            len(_class_names),
            _model.output_shape,
        )
    return _model, _class_names


# ── Preprocessing (mirrors notebook §5 resize_rgb exactly) ───────────────────
def preprocess_image(raw_bytes: bytes) -> np.ndarray:
    """
    bytes → float32 numpy array shape (1, 224, 224, 3), pixel values 0–255.
    EXIF orientation is corrected. The model's own BackbonePreprocess layer
    handles channel normalisation, so we only resize here.
    """
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img = ImageOps.exif_transpose(img).convert("RGB")   # EXIF-correct + force RGB
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise ValueError(f"Cannot decode image: {exc}") from exc

    # Resize to 224×224 (Lanczos keeps quality close to TF bilinear at this scale)
    img = img.resize(IMG_SIZE[::-1], Image.LANCZOS)   # PIL uses (W, H)
    arr = np.asarray(img, dtype=np.float32)            # shape (224, 224, 3)
    return arr[np.newaxis, ...]                        # shape (1, 224, 224, 3)


# ── FastAPI app ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="TholNalam Inference API",
    version="1.0.0",
    description="DermNet 23-class skin disease classification",
)

# CORS – allow the HTML frontend served from any origin during local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # tighten to your domain in production
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Pre-load the model so the first request is not slow."""
    try:
        load_assets()
        log.info("TholNalam backend ready.")
    except FileNotFoundError as exc:
        log.warning("⚠  Model files not found at startup: %s", exc)
        log.warning("   Place dermnet_best.keras and class_indices.json in the models/ folder.")


@app.get("/api/health")
async def health():
    """Simple liveness check used by the frontend's healthCheck() call."""
    model_ready = _model is not None
    return {
        "status": "ok" if model_ready else "model_not_loaded",
        "model_loaded": model_ready,
        "classes": len(_class_names) if _class_names else 0,
    }


@app.post("/api/analyze")
async def analyze(image: UploadFile = File(...)):
    """
    Accepts a skin image, runs inference, returns top-3 predictions.

    Request:  multipart/form-data, field name = "image"
    Response: JSON as documented in TASK §4
    """
    # ── 1. Validate content type ──────────────────────────────────────────────
    ct = (image.content_type or "").lower()
    # Some browsers send "image/jpg" for JPEG files
    if ct not in ALLOWED_MIME and not ct.startswith("image/"):
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported media type '{ct}'. Accepted: JPEG, PNG, BMP.",
        )

    # ── 2. Read & size-check ──────────────────────────────────────────────────
    raw = await image.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(raw) > MAX_UPLOAD_B:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({len(raw)//1048576} MB). Max {MAX_UPLOAD_MB} MB.",
        )
    if len(raw) < 512:
        raise HTTPException(status_code=400, detail="File is too small to be a valid image.")

    # ── 3. Load model ─────────────────────────────────────────────────────────
    try:
        model, class_names = load_assets()
    except FileNotFoundError as exc:
        log.error("Model files missing: %s", exc)
        return JSONResponse(
            status_code=503,
            content={
                "success": False,
                "error": (
                    "The AI model files are not installed on the server. "
                    "Please follow the model setup instructions in README.md."
                ),
                "detail": str(exc),
            },
        )

    # ── 4. Preprocess ─────────────────────────────────────────────────────────
    try:
        x = preprocess_image(raw)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    # ── 5. Inference ──────────────────────────────────────────────────────────
    try:
        probs = model.predict(x, verbose=0)[0]           # shape (num_classes,)
    except Exception as exc:
        log.exception("Inference error")
        raise HTTPException(status_code=500, detail=f"Inference failed: {exc}")

    # ── 6. Build response ─────────────────────────────────────────────────────
    top_k    = 3
    order    = np.argsort(probs)[::-1][:top_k]
    top_list = [
        {"class": class_names[i], "confidence": round(float(probs[i]) * 100, 2)}
        for i in order
    ]
    predicted = top_list[0]

    log.info(
        "Prediction: %s (%.1f%%)  |  file=%s size=%d",
        predicted["class"], predicted["confidence"],
        image.filename or "unnamed", len(raw),
    )

    return {
        "success": True,
        "predicted_class": predicted["class"],
        "confidence": predicted["confidence"],        # percentage, e.g. 76.5
        "top_predictions": top_list,
        "disclaimer": DISCLAIMER,
    }


# ── Allow running directly with  python main.py  ─────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
