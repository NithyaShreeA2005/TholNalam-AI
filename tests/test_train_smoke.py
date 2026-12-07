"""Smoke tests for Phase 3 training pipeline using tiny synthetic images."""

import json
import sys
from pathlib import Path

from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from training.preprocess import prepare_datasets
from training.train import train_single_model


def _save_jpg(path: Path, color: tuple) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (64, 64), color=color).save(path, format="JPEG", quality=90)


def test_train_smoke_mobilenet_and_efficientnet(tmp_path: Path):
    train_dir = tmp_path / "train"
    test_dir = tmp_path / "test"
    eval_dir = tmp_path / "eval"
    ckpt_dir = tmp_path / "ckpts"

    for c_idx, cname in enumerate(["ClassA", "ClassB"]):
        for i in range(6):
            _save_jpg(train_dir / cname / f"tr_{i}.jpg", ((c_idx * 90 + i * 13) % 255, i * 20, 40))
        for i in range(2):
            _save_jpg(test_dir / cname / f"te_{i}.jpg", ((c_idx * 70 + i * 29 + 110) % 255, 80, 120))

    prepare_datasets(train_dir, test_dir, eval_dir, val_ratio=0.25, seed=42)

    for arch in ("mobilenet_v2", "efficientnet_b0"):
        res = train_single_model(
            arch=arch,
            eval_dir=eval_dir,
            checkpoint_dir=ckpt_dir,
            stage1_epochs=1,
            stage2_epochs=1,
            batch_size_override=4,
            seed=42,
            weights=None,
        )
        assert Path(res["checkpoint_path"]).exists()
        assert (eval_dir / f"{arch}_history.json").exists()
        assert (eval_dir / f"{arch}_training_curves.png").exists()
        hist = json.loads((eval_dir / f"{arch}_history.json").read_text(encoding="utf-8"))
        assert hist["history"]["total_epochs"] == 2
