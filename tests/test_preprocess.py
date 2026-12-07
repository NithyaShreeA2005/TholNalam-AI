"""Tests for Phase 2 dataset filtering, splitting, and preprocessing."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from training.preprocess import (
    DEFAULT_IMG_SIZE,
    preprocess_pil_image,
    prepare_datasets,
)


def _save_solid_jpg(path: Path, color: tuple, size=(64, 64)) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", size, color=color)
    img.save(path, format="JPEG", quality=95)


def test_prepare_datasets_leakage_duplicates_and_corrupted(tmp_path: Path):
    train_dir = tmp_path / "train"
    test_dir = tmp_path / "test"
    out_dir = tmp_path / "eval"

    classes = ["ClassA", "ClassB"]
    for idx, cname in enumerate(classes):
        for i in range(10):
            color = ((idx * 100 + i * 7) % 255, (i * 19 + idx * 30) % 255, (i * 31) % 255)
            _save_solid_jpg(train_dir / cname / f"img_{i}.jpg", color)
        for i in range(3):
            color = ((idx * 50 + i * 11 + 120) % 255, (i * 23) % 255, (i * 41) % 255)
            _save_solid_jpg(test_dir / cname / f"test_{i}.jpg", color)

    # Exact TEST-overlapping image placed in TRAIN
    _save_solid_jpg(train_dir / "ClassA" / "overlap_with_test.jpg", (120, 0, 0))

    # Intra-TRAIN same-class duplicate
    _save_solid_jpg(train_dir / "ClassA" / "dup_same.jpg", (0, 0, 0))

    # Intra-TRAIN cross-class duplicate (same bytes as ClassA/img_1.jpg)
    src_bytes = (train_dir / "ClassA" / "img_1.jpg").read_bytes()
    (train_dir / "ClassB" / "dup_cross_class.jpg").write_bytes(src_bytes)

    # Corrupted & unsupported files in TRAIN
    (train_dir / "ClassA" / "corrupt.jpg").write_bytes(b"not-a-valid-jpeg")
    (train_dir / "ClassB" / "notes.txt").write_text("unsupported", encoding="utf-8")

    report = prepare_datasets(train_dir, test_dir, out_dir, val_ratio=0.20, seed=42)

    assert report["counts"]["raw_train_invalid"] == 2
    assert report["counts"]["excluded_test_overlap_files"] == 1
    assert report["counts"]["excluded_intra_train_duplicate_files"] == 2
    assert report["counts"]["cross_class_intra_train_duplicate_groups"] == 1
    assert report["counts"]["filtered_train_candidates"] == 20
    assert report["counts"]["train_split_count"] == 16
    assert report["counts"]["val_split_count"] == 4
    assert report["counts"]["test_untouched_valid"] == 6
    assert report["leakage_checks"]["train_val_md5_overlap"] == 0
    assert report["leakage_checks"]["train_val_vs_test_md5_overlap"] == 0

    weights_data = json.loads((out_dir / "class_weights.json").read_text(encoding="utf-8"))
    assert weights_data["num_classes"] == 2
    assert weights_data["computed_on"] == "train_split_only"


def test_preprocess_pil_image_modes_and_exif():
    # Grayscale input should convert to 3-channel RGB resized to 224x224
    gray = Image.new("L", (120, 80), color=128)
    mob = preprocess_pil_image(gray, "mobilenet_v2", DEFAULT_IMG_SIZE)
    eff = preprocess_pil_image(gray, "efficientnet_b0", DEFAULT_IMG_SIZE)

    assert mob.shape == (224, 224, 3)
    assert mob.dtype == np.float32
    assert -1.0 <= float(mob.min()) <= float(mob.max()) <= 1.0

    assert eff.shape == (224, 224, 3)
    assert eff.dtype == np.float32
    assert 0.0 <= float(eff.min()) <= float(eff.max()) <= 255.0

    # EXIF orientation 6 (90 CW rotation needed): tall vs wide verification
    img = Image.new("RGB", (100, 40), color=(255, 0, 0))
    exif = img.getexif()
    exif[274] = 6
    img_with_exif = img.copy()
    img_with_exif.info["exif"] = exif.tobytes()
    out = preprocess_pil_image(img_with_exif, "efficientnet_b0", DEFAULT_IMG_SIZE)
    assert out.shape == (224, 224, 3)
