"""
Phase 3: Model Training Pipeline for TholNalam (MobileNetV2 & EfficientNetB0)
------------------------------------------------------------------------------
Trains and compares transfer-learning models on the filtered TRAIN/VAL manifests
while keeping the untouched TEST dataset completely isolated.
"""

import argparse
import ctypes
import gc
import json
import os
import sys
import time
from pathlib import Path
from typing import Dict, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from training.preprocess import (
    DEFAULT_IMG_SIZE,
    DEFAULT_SEED,
    build_tf_dataset,
    load_manifest,
    set_global_seeds,
)


def detect_hardware() -> dict:
    """Detect CPU cores, physical/available RAM, and GPU devices; select safe batch size."""
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_uint32),
            ("dwMemoryLoad", ctypes.c_uint32),
            ("ullTotalPhys", ctypes.c_uint64),
            ("ullAvailPhys", ctypes.c_uint64),
            ("ullTotalPageFile", ctypes.c_uint64),
            ("ullAvailPageFile", ctypes.c_uint64),
            ("ullTotalVirtual", ctypes.c_uint64),
            ("ullAvailVirtual", ctypes.c_uint64),
            ("ullAvailExtendedVirtual", ctypes.c_uint64),
        ]

    total_ram_gb = 4.0
    avail_ram_gb = 1.0
    if os.name == "nt":
        mem = MEMORYSTATUSEX(dwLength=ctypes.sizeof(MEMORYSTATUSEX))
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
            total_ram_gb = round(mem.ullTotalPhys / (1024 ** 3), 2)
            avail_ram_gb = round(mem.ullAvailPhys / (1024 ** 3), 2)

    cpu_count = os.cpu_count() or 2
    gpus = [d.name for d in tf.config.list_physical_devices("GPU")]

    if gpus and total_ram_gb >= 12.0:
        recommended_batch_size = 32
    elif total_ram_gb >= 8.0:
        recommended_batch_size = 24
    else:
        recommended_batch_size = 16

    return {
        "cpu_count": cpu_count,
        "total_ram_gb": total_ram_gb,
        "avail_ram_gb": avail_ram_gb,
        "gpus": gpus,
        "recommended_batch_size": recommended_batch_size,
    }


def build_transfer_model(
    arch: str,
    num_classes: int,
    img_size: Tuple[int, int] = DEFAULT_IMG_SIZE,
    weights: Optional[str] = "imagenet",
) -> Tuple[tf.keras.Model, tf.keras.Model]:
    """
    Construct a transfer-learning classifier on top of MobileNetV2 or EfficientNetB0.
    Returns (full_model, backbone_model).
    """
    input_shape = (*img_size, 3)
    inputs = tf.keras.Input(shape=input_shape, name="input_image")

    if arch == "mobilenet_v2":
        backbone = tf.keras.applications.MobileNetV2(
            include_top=False,
            weights=weights,
            input_shape=input_shape,
        )
    elif arch == "efficientnet_b0":
        backbone = tf.keras.applications.EfficientNetB0(
            include_top=False,
            weights=weights,
            input_shape=input_shape,
        )
    else:
        raise ValueError(f"Unsupported model architecture: {arch}")

    backbone.trainable = False

    x = backbone(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.BatchNormalization(name="head_bn")(x)
    x = tf.keras.layers.Dropout(0.35, name="head_dropout_1")(x)
    x = tf.keras.layers.Dense(256, activation="relu", name="head_dense")(x)
    x = tf.keras.layers.Dropout(0.25, name="head_dropout_2")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name=f"tholnalam_{arch}")
    return model, backbone


def unfreeze_upper_layers(backbone: tf.keras.Model, num_unfrozen_layers: int) -> int:
    """
    Unfreeze the top `num_unfrozen_layers` non-BatchNormalization layers of `backbone`
    for stable fine-tuning on small batch sizes.
    """
    backbone.trainable = True
    total_layers = len(backbone.layers)
    freeze_until = max(0, total_layers - num_unfrozen_layers)

    trainable_count = 0
    for idx, layer in enumerate(backbone.layers):
        if idx < freeze_until or isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False
        else:
            layer.trainable = True
            trainable_count += 1
    return trainable_count


def save_training_curves(history: dict, arch: str, out_path: Path) -> None:
    """Plot and save training/validation accuracy and loss curves across stages."""
    acc = history.get("accuracy", [])
    val_acc = history.get("val_accuracy", [])
    loss = history.get("loss", [])
    val_loss = history.get("val_loss", [])
    epochs = list(range(1, len(acc) + 1))
    stage1_len = history.get("stage1_epochs", 0)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))

    axes[0].plot(epochs, acc, marker="o", label="Train Accuracy")
    axes[0].plot(epochs, val_acc, marker="s", label="Val Accuracy")
    if 0 < stage1_len < len(epochs):
        axes[0].axvline(x=stage1_len + 0.5, color="gray", linestyle="--", label="Fine-tuning start")
    axes[0].set_title(f"{arch} — Accuracy")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Accuracy")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(epochs, loss, marker="o", label="Train Loss")
    axes[1].plot(epochs, val_loss, marker="s", label="Val Loss")
    if 0 < stage1_len < len(epochs):
        axes[1].axvline(x=stage1_len + 0.5, color="gray", linestyle="--", label="Fine-tuning start")
    axes[1].set_title(f"{arch} — Loss")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Loss")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def merge_histories(h1: Optional[tf.keras.callbacks.History], h2: Optional[tf.keras.callbacks.History]) -> dict:
    """Combine Stage 1 and Stage 2 Keras History objects into one JSON-serializable dict."""
    merged: Dict[str, list] = {"accuracy": [], "val_accuracy": [], "loss": [], "val_loss": []}
    stage1_epochs = 0

    if h1 is not None and h1.history:
        stage1_epochs = len(h1.history.get("loss", []))
        for key in merged:
            merged[key].extend([float(v) for v in h1.history.get(key, [])])

    stage2_epochs = 0
    if h2 is not None and h2.history:
        stage2_epochs = len(h2.history.get("loss", []))
        for key in merged:
            merged[key].extend([float(v) for v in h2.history.get(key, [])])

    return {
        "stage1_epochs": stage1_epochs,
        "stage2_epochs": stage2_epochs,
        "total_epochs": stage1_epochs + stage2_epochs,
        **merged,
    }


def train_single_model(
    arch: str,
    eval_dir: Path,
    checkpoint_dir: Path,
    stage1_epochs: int = 6,
    stage2_epochs: int = 5,
    batch_size_override: Optional[int] = None,
    seed: int = DEFAULT_SEED,
    limit_samples: Optional[int] = None,
    weights: Optional[str] = "imagenet",
    resume_stage2: bool = False,
    stage1_history_override: Optional[dict] = None,
) -> dict:
    """Run two-stage transfer learning for a single architecture and persist artifacts."""
    tf.keras.backend.clear_session()
    gc.collect()
    set_global_seeds(seed)

    hardware = detect_hardware()
    batch_size = batch_size_override or hardware["recommended_batch_size"]

    try:
        tf.config.threading.set_intra_op_parallelism_threads(min(4, hardware["cpu_count"]))
        tf.config.threading.set_inter_op_parallelism_threads(2)
    except RuntimeError:
        pass

    class_names, train_records = load_manifest(eval_dir / "train_manifest.json")
    _, val_records = load_manifest(eval_dir / "val_manifest.json")
    weights_payload = json.loads((eval_dir / "class_weights.json").read_text(encoding="utf-8"))
    class_weights = {int(k): float(v) for k, v in weights_payload["by_index"].items()}

    if limit_samples is not None:
        train_records = train_records[:limit_samples]
        val_records = val_records[: max(2, limit_samples // 4)]

    num_classes = len(class_names)
    train_ds = build_tf_dataset(
        train_records,
        preprocessing_mode=arch,
        batch_size=batch_size,
        is_training=True,
        seed=seed,
        prefetch_size=1,
    )
    val_ds = build_tf_dataset(
        val_records,
        preprocessing_mode=arch,
        batch_size=batch_size,
        is_training=False,
        seed=seed,
        prefetch_size=1,
    )

    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    eval_dir.mkdir(parents=True, exist_ok=True)

    stage1_ckpt = checkpoint_dir / f"{arch}_stage1_best.keras"
    best_ckpt = checkpoint_dir / f"{arch}_best.keras"

    print(
        f"\n=== Training {arch} | train={len(train_records)} val={len(val_records)} "
        f"batch_size={batch_size} hardware={hardware} ===",
        flush=True,
    )

    t_start = time.time()
    h1 = None

    if resume_stage2 and stage1_ckpt.exists():
        print(f"Resuming Stage 2 from Stage 1 checkpoint: {stage1_ckpt}", flush=True)
        model = tf.keras.models.load_model(stage1_ckpt)
        backbone = model.layers[1]
        val_loss_eval, val_acc_eval = model.evaluate(val_ds, verbose=0)
        stage1_best_val_loss = float(val_loss_eval)
        stage1_best_val_acc = float(val_acc_eval)
        print(
            f"Loaded Stage 1 checkpoint | val_loss={stage1_best_val_loss:.4f} val_acc={stage1_best_val_acc:.4f}",
            flush=True,
        )
    else:
        model, backbone = build_transfer_model(arch, num_classes=num_classes, weights=weights)

        # Stage 1: Frozen backbone, train classification head
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )

        cb_stage1 = [
            tf.keras.callbacks.ModelCheckpoint(
                filepath=str(stage1_ckpt),
                monitor="val_loss",
                save_best_only=True,
                verbose=1,
            ),
            tf.keras.callbacks.EarlyStopping(
                monitor="val_loss",
                patience=2,
                restore_best_weights=True,
                verbose=1,
            ),
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor="val_loss",
                factor=0.5,
                patience=1,
                min_lr=1e-6,
                verbose=1,
            ),
        ]

        h1 = model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=stage1_epochs,
            class_weight=class_weights,
            callbacks=cb_stage1,
            verbose=2,
        )

        stage1_best_val_loss = float(min(h1.history.get("val_loss", [float("inf")])))
        stage1_best_val_acc = float(max(h1.history.get("val_accuracy", [0.0])))

    # Stage 2: Unfreeze selected upper layers and fine-tune gently
    h2 = None
    unfrozen_layers = 0
    if stage2_epochs > 0:
        unfreeze_count = 25 if arch == "mobilenet_v2" else 30
        unfrozen_layers = unfreeze_upper_layers(backbone, num_unfrozen_layers=unfreeze_count)
        for layer in model.layers:
            if isinstance(layer, tf.keras.layers.BatchNormalization):
                layer.trainable = False

        print(
            f"--- Fine-tuning {arch}: unfroze {unfrozen_layers} upper layers (BN frozen, lr=2e-5) ---",
            flush=True,
        )

        # Save Stage 1 best checkpoint as baseline for best_ckpt across both stages.
        model.save(best_ckpt)

        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=2e-5, clipnorm=1.0),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )

        cb_stage2 = [
            tf.keras.callbacks.ModelCheckpoint(
                filepath=str(best_ckpt),
                monitor="val_loss",
                save_best_only=True,
                initial_value_threshold=stage1_best_val_loss,
                verbose=1,
            ),
            tf.keras.callbacks.EarlyStopping(
                monitor="val_loss",
                patience=2,
                restore_best_weights=True,
                verbose=1,
            ),
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor="val_loss",
                factor=0.5,
                patience=1,
                min_lr=1e-6,
                verbose=1,
            ),
        ]

        h2 = model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=stage2_epochs,
            class_weight=class_weights,
            callbacks=cb_stage2,
            verbose=2,
        )

        stage2_best_val_loss = float(min(h2.history.get("val_loss", [float("inf")])))
        if stage1_best_val_loss <= stage2_best_val_loss and stage1_ckpt.exists():
            best_stage1 = tf.keras.models.load_model(stage1_ckpt)
            best_stage1.save(best_ckpt)
    else:
        model.save(best_ckpt)

    elapsed_min = round((time.time() - t_start) / 60.0, 2)
    merged = merge_histories(h1, h2)
    if h1 is None and stage1_history_override:
        s1_len = len(stage1_history_override.get("loss", []))
        merged = {
            "stage1_epochs": s1_len,
            "stage2_epochs": merged["stage2_epochs"],
            "total_epochs": s1_len + merged["stage2_epochs"],
            "accuracy": list(stage1_history_override.get("accuracy", [])) + merged["accuracy"],
            "val_accuracy": list(stage1_history_override.get("val_accuracy", [])) + merged["val_accuracy"],
            "loss": list(stage1_history_override.get("loss", [])) + merged["loss"],
            "val_loss": list(stage1_history_override.get("val_loss", [])) + merged["val_loss"],
        }

    history_payload = {
        "arch": arch,
        "preprocessing": arch,
        "num_classes": num_classes,
        "train_samples": len(train_records),
        "val_samples": len(val_records),
        "batch_size": batch_size,
        "seed": seed,
        "unfrozen_upper_layers": unfrozen_layers,
        "elapsed_minutes": elapsed_min,
        "hardware": hardware,
        "stage1_best_val_loss": stage1_best_val_loss,
        "stage1_best_val_accuracy": stage1_best_val_acc,
        "best_val_loss": float(min(merged["val_loss"])) if merged["val_loss"] else None,
        "best_val_accuracy": float(max(merged["val_accuracy"])) if merged["val_accuracy"] else None,
        "checkpoint_path": str(best_ckpt),
        "history": merged,
    }

    history_path = eval_dir / f"{arch}_history.json"
    with open(history_path, "w", encoding="utf-8") as handle:
        json.dump(history_payload, handle, indent=2)

    curves_path = eval_dir / f"{arch}_training_curves.png"
    save_training_curves(merged, arch, curves_path)

    print(
        f"Finished {arch} in {elapsed_min} min | best_val_loss={history_payload['best_val_loss']:.4f} "
        f"| best_val_acc={history_payload['best_val_accuracy']:.4f} | ckpt={best_ckpt}",
        flush=True,
    )

    del model, backbone
    tf.keras.backend.clear_session()
    gc.collect()
    return history_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 3 DermNet transfer learning trainer.")
    parser.add_argument(
        "--model",
        choices=["mobilenet_v2", "efficientnet_b0", "both"],
        default="both",
        help="Architecture to train.",
    )
    parser.add_argument(
        "--eval-dir",
        default=str(PROJECT_ROOT / "models" / "evaluation"),
    )
    parser.add_argument(
        "--checkpoint-dir",
        default=str(PROJECT_ROOT / "models" / "checkpoints"),
    )
    parser.add_argument("--stage1-epochs", type=int, default=6)
    parser.add_argument("--stage2-epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--limit-samples", type=int, default=None)
    parser.add_argument("--resume-stage2", action="store_true")
    parser.add_argument("--stage1-history-json", default=None)
    args = parser.parse_args()

    s1_override = None
    if args.stage1_history_json:
        s1_override = json.loads(Path(args.stage1_history_json).read_text(encoding="utf-8"))

    archs = ["mobilenet_v2", "efficientnet_b0"] if args.model == "both" else [args.model]
    for arch in archs:
        train_single_model(
            arch=arch,
            eval_dir=Path(args.eval_dir),
            checkpoint_dir=Path(args.checkpoint_dir),
            stage1_epochs=args.stage1_epochs,
            stage2_epochs=args.stage2_epochs,
            batch_size_override=args.batch_size,
            seed=args.seed,
            limit_samples=args.limit_samples,
            resume_stage2=args.resume_stage2,
            stage1_history_override=s1_override,
        )


if __name__ == "__main__":
    main()
