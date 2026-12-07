
"""
export_model.py

Exports:
    models/dermnet_best.keras
    models/class_indices.json

Run after training or from the same Python environment.
"""

import json
import tensorflow as tf
from pathlib import Path

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MODEL_DIR = Path("models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

CHECKPOINT_PATH = MODEL_DIR / "MobileNetV2_stage2.keras"
FINAL_MODEL_PATH = MODEL_DIR / "dermnet_best.keras"
CLASS_JSON_PATH = MODEL_DIR / "class_indices.json"

IMG_SIZE = [224, 224]

# --------------------------------------------------
# LOAD OR USE EXISTING MODEL
# --------------------------------------------------

# If final_model already exists in the notebook,
# use it directly.

if "final_model" in globals():

    print("Using existing trained model from notebook.")

else:

    print("Loading trained checkpoint...")

    # BackbonePreprocess must be defined or imported
    # from the original training code before loading.

    if "BackbonePreprocess" not in globals():
        raise ImportError(
            "BackbonePreprocess is not defined. "
            "Import its original class definition "
            "from your training code before running."
        )

    if not CHECKPOINT_PATH.exists():
        raise FileNotFoundError(
            f"Model checkpoint not found: {CHECKPOINT_PATH}"
        )

    final_model = tf.keras.models.load_model(
        CHECKPOINT_PATH,
        custom_objects={
            "BackbonePreprocess": BackbonePreprocess
        }
    )

# --------------------------------------------------
# EXPORT MODEL
# --------------------------------------------------

final_model.save(FINAL_MODEL_PATH)

print(f"\nModel successfully exported: {FINAL_MODEL_PATH}")

# --------------------------------------------------
# GET CLASS NAMES
# --------------------------------------------------

# CLASS_NAMES must be the exact class order
# used during training.

if "CLASS_NAMES" not in globals():

    raise NameError(
        "CLASS_NAMES is missing. "
        "Load the original class names from your "
        "training dataset before exporting."
    )

CLASS_NAMES = list(CLASS_NAMES)

if len(CLASS_NAMES) != final_model.output_shape[-1]:
    raise ValueError(
        f"Class count mismatch! "
        f"Model outputs: {final_model.output_shape[-1]}, "
        f"Class names: {len(CLASS_NAMES)}"
    )

# --------------------------------------------------
# CREATE CLASS MAPPING
# --------------------------------------------------

mapping = {
    "class_names": CLASS_NAMES,
    "class_to_idx": {
        name: index
        for index, name in enumerate(CLASS_NAMES)
    },
    "img_size": IMG_SIZE,
    "num_classes": len(CLASS_NAMES)
}

with open(CLASS_JSON_PATH, "w", encoding="utf-8") as file:
    json.dump(mapping, file, indent=4)

print(f"Class mapping exported: {CLASS_JSON_PATH}")

# --------------------------------------------------
# EXPORT SUMMARY
# --------------------------------------------------

print("\n========== EXPORT SUCCESS ==========")
print(f"Model: {FINAL_MODEL_PATH}")
print(f"Classes: {len(CLASS_NAMES)}")
print(f"Input shape: {final_model.input_shape}")
print(f"Output shape: {final_model.output_shape}")

for index, name in enumerate(CLASS_NAMES):
    print(f"{index}: {name}")

print("\nExport completed successfully!")
