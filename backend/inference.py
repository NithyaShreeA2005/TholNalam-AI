"""Image validation, EXIF-safe preprocessing, and local TensorFlow inference."""

import io
import logging
from typing import Optional

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from backend.model_loader import ModelBundle

log = logging.getLogger("tholnalam.inference")

MAX_UPLOAD_MB = 15
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
MIN_UPLOAD_BYTES = 512

ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/bmp",
    "application/octet-stream",
}
ALLOWED_PIL_FORMATS = {"JPEG", "PNG", "BMP"}

MEDICAL_DISCLAIMER = (
    "TholNalam provides AI-assisted skin image classification for educational "
    "and informational purposes only. It is not a medical diagnostic tool and "
    "cannot replace professional dermatological evaluation. Consult a qualified "
    "dermatologist for diagnosis and treatment."
)


class InferenceValidationError(Exception):
    """HTTP-mapped validation error raised for bad image uploads."""

    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


def validate_and_preprocess_image(
    raw_bytes: bytes,
    content_type: Optional[str],
    bundle: ModelBundle,
) -> np.ndarray:
    """
    Validate file size/type, decode via PIL, correct EXIF orientation, convert to RGB,
    resize with bilinear interpolation, and apply model-specific normalization.
    """
    ct = (content_type or "").strip().lower()
    if ct and ct not in ALLOWED_MIME_TYPES:
        raise InferenceValidationError(
            415,
            f"Unsupported media type '{ct}'. Accepted formats: JPEG, PNG, BMP.",
        )

    if not raw_bytes:
        raise InferenceValidationError(400, "Uploaded file is empty.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise InferenceValidationError(
            413,
            f"File exceeds the {MAX_UPLOAD_MB} MB maximum size limit.",
        )
    if len(raw_bytes) < MIN_UPLOAD_BYTES:
        raise InferenceValidationError(
            400,
            "Uploaded file is too small to be a valid skin photograph.",
        )

    try:
        with Image.open(io.BytesIO(raw_bytes)) as probe:
            pil_format = (probe.format or "").upper()
            probe.verify()

        if pil_format not in ALLOWED_PIL_FORMATS:
            raise InferenceValidationError(
                415,
                f"Unsupported image format '{pil_format or 'unknown'}'. Accepted: JPEG, PNG, BMP.",
            )

        with Image.open(io.BytesIO(raw_bytes)) as img:
            transposed = ImageOps.exif_transpose(img)
            rgb = transposed.convert("RGB")
            rgb.load()
            width, height = rgb.size
            if width <= 0 or height <= 0:
                raise InferenceValidationError(422, "Image has invalid dimensions.")
            resized = rgb.resize(
                (bundle.img_size[1], bundle.img_size[0]),
                Image.Resampling.BILINEAR,
            )
            arr = np.asarray(resized, dtype=np.float32)
    except InferenceValidationError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise InferenceValidationError(422, f"Corrupted or unreadable image: {exc}") from exc

    if bundle.preprocessing == "mobilenet_v2":
        arr = (arr / 127.5) - 1.0
    elif bundle.preprocessing == "efficientnet_b0":
        pass
    else:
        raise ValueError(f"Unsupported model preprocessing mode: {bundle.preprocessing}")

    return arr[np.newaxis, ...]


def assess_uncertainty(
    top1_prob: float,
    top2_prob: float,
    bundle: ModelBundle,
) -> tuple[str, bool, Optional[str]]:
    """
    Evaluate prediction certainty using thresholds calibrated on the validation split.
    Returns (confidence_level, is_uncertain, uncertainty_reason).
    """
    low_thresh = float(bundle.uncertainty_thresholds.get("low_confidence_max_prob", 0.4856))
    margin_thresh = float(bundle.uncertainty_thresholds.get("ambiguous_margin_min", 0.1101))
    margin = top1_prob - top2_prob

    reasons = []
    if top1_prob < low_thresh:
        reasons.append(
            f"Top confidence ({top1_prob * 100:.1f}%) is below the validation-calibrated threshold ({low_thresh * 100:.1f}%)."
        )
    if margin < margin_thresh:
        reasons.append(
            f"Top two classes are closely scored (margin {margin * 100:.1f}% < {margin_thresh * 100:.1f}%)."
        )

    is_uncertain = bool(reasons)
    if top1_prob >= 0.70 and not is_uncertain:
        level = "high"
    elif not is_uncertain:
        level = "medium"
    else:
        level = "low"

    return level, is_uncertain, " ".join(reasons) if reasons else None


def run_local_inference(
    raw_bytes: bytes,
    content_type: Optional[str],
    bundle: ModelBundle,
) -> dict:
    """Preprocess an uploaded image and run local TensorFlow classification."""
    batch = validate_and_preprocess_image(raw_bytes, content_type, bundle)
    probs = bundle.model.predict(batch, verbose=0)[0]

    top_k = min(3, len(bundle.class_names))
    order = np.argsort(probs)[::-1][:top_k]

    top_predictions = [
        {
            "class": bundle.class_names[int(idx)],
            "confidence": round(float(probs[int(idx)]) * 100.0, 2),
        }
        for idx in order
    ]

    top1_prob = float(probs[int(order[0])])
    top2_prob = float(probs[int(order[1])]) if len(order) > 1 else 0.0
    confidence_level, is_uncertain, uncertainty_reason = assess_uncertainty(
        top1_prob, top2_prob, bundle
    )

    predicted = top_predictions[0]
    log.info(
        "Inference complete | top=%s (%.2f%%, level=%s, uncertain=%s) | size=%dB",
        predicted["class"],
        predicted["confidence"],
        confidence_level,
        is_uncertain,
        len(raw_bytes),
    )

    return {
        "success": True,
        "predicted_class": predicted["class"],
        "confidence": predicted["confidence"],
        "confidence_level": confidence_level,
        "is_uncertain": is_uncertain,
        "uncertainty_reason": uncertainty_reason,
        "top_predictions": top_predictions,
        "model_name": bundle.model_name,
        "disclaimer": MEDICAL_DISCLAIMER,
    }
