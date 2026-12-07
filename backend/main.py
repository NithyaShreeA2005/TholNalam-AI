"""TholNalam FastAPI backend serving local DermNet inference and optional Gemini education."""

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.gemini_service import generate_educational_explanation, load_gemini_config
from backend.inference import InferenceValidationError, run_local_inference
from backend.model_loader import (
    ModelNotReadyError,
    get_cached_bundle,
    load_model_bundle,
)
from backend.schemas import (
    AnalyzeResponse,
    ExplainRequest,
    ExplainResponse,
    HealthResponse,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("tholnalam.api")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Load the trained Keras model and class mapping once at startup."""
    try:
        load_model_bundle()
    except ModelNotReadyError as exc:
        log.warning("Model not ready during startup: %s", exc)
    yield


app = FastAPI(
    title="TholNalam Skin Intelligence API",
    version="2.0.0",
    description="Local TensorFlow DermNet 23-class classification with optional Gemini educational guidance.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Return model readiness and optional Gemini configuration status."""
    bundle = get_cached_bundle()
    gemini_cfg = load_gemini_config()
    model_ready = bundle is not None

    return HealthResponse(
        status="ok" if model_ready else "model_not_loaded",
        model_loaded=model_ready,
        model_name=bundle.model_name if bundle else None,
        classes=len(bundle.class_names) if bundle else 0,
        gemini_enabled=gemini_cfg.enabled,
        gemini_model=gemini_cfg.model if gemini_cfg.enabled else None,
    )


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_skin_image(image: UploadFile = File(...)):
    """Validate an uploaded skin image and return top-3 local TensorFlow predictions."""
    try:
        bundle = get_cached_bundle() or load_model_bundle()
    except ModelNotReadyError:
        return JSONResponse(
            status_code=503,
            content={
                "success": False,
                "error": "The AI classification model is not loaded on the server.",
            },
        )

    raw_bytes = await image.read()
    try:
        result = run_local_inference(raw_bytes, image.content_type, bundle)
    except InferenceValidationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    except Exception as exc:
        log.exception("Unexpected inference failure")
        raise HTTPException(status_code=500, detail="Local model inference failed.") from exc

    return result


@app.post("/api/explain", response_model=ExplainResponse)
async def explain_prediction(payload: ExplainRequest):
    """
    Generate optional educational information for a predicted DermNet category.
    Does not accept images or personal medical data and never overrides the classifier.
    """
    bundle = get_cached_bundle()
    allowed_classes = bundle.class_names if bundle else None

    top_preds = (
        [item.model_dump() for item in payload.top_predictions]
        if payload.top_predictions
        else None
    )

    result = generate_educational_explanation(
        predicted_class=payload.predicted_class,
        confidence=payload.confidence,
        is_uncertain=payload.is_uncertain,
        top_predictions=top_preds,
        allowed_classes=allowed_classes,
    )
    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"] or "Invalid classification category.",
        )
    return result


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False)
