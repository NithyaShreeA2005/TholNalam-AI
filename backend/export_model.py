"""
export_model.py
===============
Run this INSIDE the same Jupyter kernel / Python environment where you trained
the model, or add these cells at the end of the notebook.

It exports:
  models/dermnet_best.keras   – the best trained model
  models/class_indices.json   – the class name ↔ index mapping

Usage (from the notebook or a terminal with the same environment):
    python export_model.py

Or paste the contents into a new notebook cell and run it.
"""

import json
from pathlib import Path

# ── These names must match the notebook variables ─────────────────────────────
# final_model  : the best tf.keras.Model selected in notebook §7
# CLASS_NAMES  : list of class folder names, sorted (notebook §2)

MODEL_DIR  = Path("models")
MODEL_DIR.mkdir(exist_ok=True)

FINAL_MODEL_PATH = MODEL_DIR / "dermnet_best.keras"
CLASS_JSON_PATH  = MODEL_DIR / "class_indices.json"

# ── Export the model ──────────────────────────────────────────────────────────
# If you are running this inside the notebook after §7, 'final_model' is already
# in scope.  If running standalone, load the best stage checkpoint first:
#
#   import tensorflow as tf
#   final_model = tf.keras.models.load_model(
#       "models/MobileNetV2_stage2.keras",   # or whichever was best
#       custom_objects={"BackbonePreprocess": BackbonePreprocess}
#   )

final_model.save(FINAL_MODEL_PATH)
print(f"Saved model → {FINAL_MODEL_PATH}")

# ── Export the class mapping ──────────────────────────────────────────────────
mapping = {
    "class_names":  CLASS_NAMES,
    "class_to_idx": {name: i for i, name in enumerate(CLASS_NAMES)},
    "img_size":     [224, 224],
    "num_classes":  len(CLASS_NAMES),
}
CLASS_JSON_PATH.write_text(json.dumps(mapping, indent=2))
print(f"Saved class mapping → {CLASS_JSON_PATH}")
print(f"Classes ({len(CLASS_NAMES)}):", CLASS_NAMES)
