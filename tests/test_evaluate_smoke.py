"""Smoke test for Phases 4-6 model comparison, test evaluation, and export."""

import json
import sys
from pathlib import Path

from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from training.evaluate import run_comparison_evaluation_and_export
from training.preprocess import prepare_datasets
from training.train import train_single_model


def _save_jpg(path: Path, color: tuple) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (64, 64), color=color).save(path, format="JPEG", quality=90)


def test_evaluate_and_export_smoke(tmp_path: Path):
    train_dir = tmp_path / "train"
    test_dir = tmp_path / "test"
    eval_dir = tmp_path / "eval"
    ckpt_dir = tmp_path / "ckpts"
    models_dir = tmp_path / "models"

    for c_idx, cname in enumerate(["ClassA", "ClassB"]):
        for i in range(6):
            _save_jpg(train_dir / cname / f"tr_{i}.jpg", ((c_idx * 90 + i * 13) % 255, i * 20, 40))
        for i in range(2):
            _save_jpg(test_dir / cname / f"te_{i}.jpg", ((c_idx * 70 + i * 29 + 110) % 255, 80, 120))

    prepare_datasets(train_dir, test_dir, eval_dir, val_ratio=0.25, seed=42)

    for arch in ("mobilenet_v2", "efficientnet_b0"):
        train_single_model(
            arch=arch,
            eval_dir=eval_dir,
            checkpoint_dir=ckpt_dir,
            stage1_epochs=1,
            stage2_epochs=1,
            batch_size_override=4,
            seed=42,
            weights=None,
        )

    out = run_comparison_evaluation_and_export(
        eval_dir=eval_dir,
        checkpoint_dir=ckpt_dir,
        models_dir=models_dir,
        batch_size=4,
    )

    assert Path(out["exported_model"]).exists()
    meta_path = Path(out["exported_class_indices"])
    assert meta_path.exists()
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["class_names"] == ["ClassA", "ClassB"]
    assert meta["num_classes"] == 2
    assert meta["img_size"] == [224, 224]
    assert meta["model_name"] in {"mobilenet_v2", "efficientnet_b0"}
    assert "uncertainty_thresholds" in meta
    assert (eval_dir / "model_comparison_report.json").exists()
    assert (eval_dir / "test_evaluation_report.json").exists()
    assert (eval_dir / "test_confusion_matrix.png").exists()
    assert (eval_dir / "test_confusion_matrix_normalized.png").exists()
    assert (eval_dir / "selected_accuracy_curve.png").exists()
    assert (eval_dir / "selected_loss_curve.png").exists()
    assert (eval_dir / "sample_test_predictions.png").exists()
