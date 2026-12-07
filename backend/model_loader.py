"""Singleton loader for the exported Keras model and class_indices.json."""

import json
import logging
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import tensorflow as tf

log = logging.getLogger("tholnalam.loader")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "dermnet_best.keras"
DEFAULT_CLASS_JSON_PATH = PROJECT_ROOT / "models" / "class_indices.json"


class ModelNotReadyError(RuntimeError):
    """Raised when the trained model or class mapping cannot be loaded."""


@dataclass(frozen=True)
class ModelBundle:
    """Immutable container holding the loaded Keras model and its metadata."""

    model: tf.keras.Model
    class_names: List[str]
    class_to_idx: Dict[str, int]
    img_size: Tuple[int, int]
    model_name: str
    preprocessing: str
    uncertainty_thresholds: Dict[str, float]


_lock = threading.Lock()
_cached_bundle: Optional[ModelBundle] = None


def reset_model_cache() -> None:
    """Clear the cached model bundle (primarily for automated tests)."""
    global _cached_bundle
    with _lock:
        _cached_bundle = None


def load_model_bundle(
    model_path: Path = DEFAULT_MODEL_PATH,
    class_json_path: Path = DEFAULT_CLASS_JSON_PATH,
) -> ModelBundle:
    """Load and cache the trained DermNet model and exact class mapping once."""
    global _cached_bundle
    if _cached_bundle is not None:
        return _cached_bundle

    with _lock:
        if _cached_bundle is not None:
            return _cached_bundle

        if not model_path.exists():
            raise ModelNotReadyError(
                "Trained model weights are not installed on the server."
            )
        if not class_json_path.exists():
            raise ModelNotReadyError(
                "Class index mapping file is not installed on the server."
            )

        try:
            meta = json.loads(class_json_path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise ModelNotReadyError(f"Invalid class mapping file: {exc}") from exc

        class_names = meta.get("class_names")
        if not isinstance(class_names, list) or not class_names:
            raise ModelNotReadyError("class_indices.json contains no class_names.")

        img_size_raw = meta.get("img_size", [224, 224])
        if len(img_size_raw) != 2:
            raise ModelNotReadyError("class_indices.json img_size must have 2 integers.")
        img_size = (int(img_size_raw[0]), int(img_size_raw[1]))

        preprocessing = str(meta.get("preprocessing", "efficientnet_b0")).strip()
        model_name = str(meta.get("model_name", preprocessing)).strip()
        class_to_idx = meta.get(
            "class_to_idx",
            {name: idx for idx, name in enumerate(class_names)},
        )
        uncertainty_thresholds = meta.get(
            "uncertainty_thresholds",
            {
                "low_confidence_max_prob": 0.4856,
                "ambiguous_margin_min": 0.1101,
            },
        )

        log.info("Loading Keras model (%s) with %d classes...", model_name, len(class_names))
        try:
            model = tf.keras.models.load_model(model_path, compile=False)
        except Exception as exc:
            raise ModelNotReadyError(f"Failed to load Keras model: {exc}") from exc

        output_dim = int(model.output_shape[-1])
        if output_dim != len(class_names):
            raise ModelNotReadyError(
                f"Model output dimension ({output_dim}) does not match class count ({len(class_names)})."
            )

        _cached_bundle = ModelBundle(
            model=model,
            class_names=list(class_names),
            class_to_idx=dict(class_to_idx),
            img_size=img_size,
            model_name=model_name,
            preprocessing=preprocessing,
            uncertainty_thresholds={
                k: float(v)
                for k, v in uncertainty_thresholds.items()
                if isinstance(v, (int, float))
            },
        )
        log.info("Model loaded successfully (%s, input=%s).", model_name, img_size)
        return _cached_bundle


def get_cached_bundle() -> Optional[ModelBundle]:
    """Return the currently loaded ModelBundle without triggering disk I/O."""
    return _cached_bundle
