"""
Phases 4, 5, and 6: Validation Model Comparison, Single-Pass Untouched TEST
Evaluation, Validation-Calibrated Uncertainty Thresholds, and Model Export.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
from PIL import Image
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from training.preprocess import (
    DEFAULT_IMG_SIZE,
    build_tf_dataset,
    load_manifest,
    preprocess_pil_image,
)


def _predict_dataset(
    model: tf.keras.Model,
    records: List[dict],
    preprocessing_mode: str,
    batch_size: int = 16,
) -> Tuple[np.ndarray, np.ndarray, float]:
    """Run batch inference and compute sparse cross-entropy loss on a manifest."""
    ds = build_tf_dataset(
        records,
        preprocessing_mode=preprocessing_mode,
        batch_size=batch_size,
        is_training=False,
        prefetch_size=1,
    )
    probs = model.predict(ds, verbose=0)
    y_true = np.array([int(r["class_idx"]) for r in records], dtype=np.int32)

    eps = 1e-7
    clipped = np.clip(probs[np.arange(len(y_true)), y_true], eps, 1.0)
    mean_loss = float(-np.mean(np.log(clipped)))
    return y_true, probs, mean_loss


def compute_metrics(
    y_true: np.ndarray,
    probs: np.ndarray,
    loss_value: float,
    class_names: List[str],
) -> dict:
    """Compute overall, macro, weighted, per-class metrics, and confusion matrix."""
    y_pred = np.argmax(probs, axis=1)
    labels = list(range(len(class_names)))

    report_dict = classification_report(
        y_true,
        y_pred,
        labels=labels,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )
    report_text = classification_report(
        y_true,
        y_pred,
        labels=labels,
        target_names=class_names,
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred, labels=labels)

    return {
        "loss": round(float(loss_value), 6),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 6),
        "macro_precision": round(float(precision_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "macro_recall": round(float(recall_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "weighted_f1": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 6),
        "per_class": {cname: report_dict[cname] for cname in class_names},
        "classification_report_text": report_text,
        "confusion_matrix": cm.tolist(),
        "y_pred": y_pred,
    }


def calibrate_uncertainty_thresholds(y_true: np.ndarray, probs: np.ndarray) -> dict:
    """
    Calibrate low-confidence and top-2 margin thresholds on validation predictions
    so the backend uncertainty mechanism is grounded in validation behavior.
    """
    y_pred = np.argmax(probs, axis=1)
    sorted_probs = np.sort(probs, axis=1)[:, ::-1]
    top1 = sorted_probs[:, 0]
    top2 = sorted_probs[:, 1] if probs.shape[1] > 1 else np.zeros_like(top1)
    margins = top1 - top2

    correct_mask = y_pred == y_true
    incorrect_mask = ~correct_mask

    mean_conf_correct = float(np.mean(top1[correct_mask])) if np.any(correct_mask) else 0.70
    mean_conf_incorrect = float(np.mean(top1[incorrect_mask])) if np.any(incorrect_mask) else 0.35

    # Midpoint clamped to a medically conservative range [0.35, 0.55]
    raw_threshold = 0.5 * (mean_conf_correct + mean_conf_incorrect)
    low_conf_threshold = round(float(np.clip(raw_threshold, 0.35, 0.55)), 4)

    incorrect_margins = margins[incorrect_mask]
    raw_margin = float(np.median(incorrect_margins)) if len(incorrect_margins) else 0.12
    ambiguous_margin = round(float(np.clip(raw_margin, 0.08, 0.20)), 4)

    return {
        "low_confidence_max_prob": low_conf_threshold,
        "ambiguous_margin_min": ambiguous_margin,
        "val_mean_conf_correct": round(mean_conf_correct, 4),
        "val_mean_conf_incorrect": round(mean_conf_incorrect, 4),
        "calibrated_on": "val_manifest.json",
    }


def save_confusion_matrix_plot(
    cm: np.ndarray,
    class_names: List[str],
    title: str,
    out_path: Path,
    normalized: bool = False,
) -> None:
    """Render and save a readable confusion matrix figure."""
    matrix = cm.astype(np.float64)
    if normalized:
        row_sums = matrix.sum(axis=1, keepdims=True)
        matrix = np.divide(matrix, np.where(row_sums == 0, 1.0, row_sums))

    fig, ax = plt.subplots(figsize=(14, 12))
    im = ax.imshow(matrix, interpolation="nearest", cmap="Blues")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    short_names = [name[:28] + ("…" if len(name) > 28 else "") for name in class_names]
    ticks = np.arange(len(class_names))
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.set_xticklabels(short_names, rotation=65, ha="right", fontsize=7.5)
    ax.set_yticklabels(short_names, fontsize=7.5)
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("True Label")
    ax.set_title(title)

    thresh = matrix.max() / 2.0 if matrix.size else 0.5
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            val = matrix[i, j]
            text = f"{val:.2f}" if normalized else f"{int(val)}"
            if normalized and val < 0.01:
                continue
            if not normalized and val == 0:
                continue
            ax.text(
                j,
                i,
                text,
                ha="center",
                va="center",
                fontsize=6,
                color="white" if val > thresh else "black",
            )

    fig.tight_layout()
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def save_selected_history_plots(history_path: Path, eval_dir: Path, arch: str) -> None:
    """Save standalone accuracy and loss graphs for the selected model."""
    payload = json.loads(history_path.read_text(encoding="utf-8"))
    hist = payload["history"]
    epochs = list(range(1, len(hist.get("accuracy", [])) + 1))
    s1 = hist.get("stage1_epochs", 0)

    for metric, title, ylabel, fname in [
        ("accuracy", f"{arch} Training & Validation Accuracy", "Accuracy", "selected_accuracy_curve.png"),
        ("loss", f"{arch} Training & Validation Loss", "Loss", "selected_loss_curve.png"),
    ]:
        fig, ax = plt.subplots(figsize=(7.5, 4.8))
        ax.plot(epochs, hist[metric], marker="o", label=f"Train {ylabel}")
        ax.plot(epochs, hist[f"val_{metric}"], marker="s", label=f"Validation {ylabel}")
        if 0 < s1 < len(epochs):
            ax.axvline(x=s1 + 0.5, color="gray", linestyle="--", label="Fine-tuning start")
        ax.set_title(title)
        ax.set_xlabel("Epoch")
        ax.set_ylabel(ylabel)
        ax.legend()
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(eval_dir / fname, dpi=150)
        plt.close(fig)


def save_sample_predictions(
    records: List[dict],
    y_true: np.ndarray,
    probs: np.ndarray,
    class_names: List[str],
    eval_dir: Path,
    num_samples: int = 12,
) -> List[dict]:
    """Export sample predictions with actual vs predicted labels and a thumbnail grid."""
    rng = np.random.default_rng(42)
    sample_indices = sorted(
        rng.choice(len(records), size=min(num_samples, len(records)), replace=False).tolist()
    )

    samples = []
    cols = 4
    rows = int(np.ceil(len(sample_indices) / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(15, 3.6 * rows))
    axes_flat = np.atleast_1d(axes).ravel()

    for ax_idx, rec_idx in enumerate(sample_indices):
        rec = records[rec_idx]
        true_name = class_names[int(y_true[rec_idx])]
        pred_idx = int(np.argmax(probs[rec_idx]))
        pred_name = class_names[pred_idx]
        conf = float(probs[rec_idx, pred_idx])
        is_correct = pred_idx == int(y_true[rec_idx])

        samples.append(
            {
                "rel_path": rec["rel_path"],
                "actual_class": true_name,
                "predicted_class": pred_name,
                "confidence": round(conf, 4),
                "correct": bool(is_correct),
            }
        )

        ax = axes_flat[ax_idx]
        with Image.open(rec["path"]) as img:
            ax.imshow(img.convert("RGB").resize((224, 224)))
        color = "green" if is_correct else "red"
        ax.set_title(
            f"True: {true_name[:22]}\nPred: {pred_name[:22]} ({conf:.1%})",
            fontsize=8,
            color=color,
        )
        ax.axis("off")

    for extra_ax in axes_flat[len(sample_indices) :]:
        extra_ax.axis("off")

    fig.tight_layout()
    fig.savefig(eval_dir / "sample_test_predictions.png", dpi=140)
    plt.close(fig)

    with open(eval_dir / "sample_test_predictions.json", "w", encoding="utf-8") as handle:
        json.dump(samples, handle, indent=2)
    return samples


def find_top_confusions(cm: np.ndarray, class_names: List[str], top_n: int = 15) -> List[dict]:
    """Return the most frequent off-diagonal (actual -> predicted) confusion pairs."""
    pairs = []
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            if i != j and cm[i, j] > 0:
                pairs.append(
                    {
                        "actual_class": class_names[i],
                        "predicted_class": class_names[j],
                        "count": int(cm[i, j]),
                    }
                )
    pairs.sort(key=lambda item: item["count"], reverse=True)
    return pairs[:top_n]


def run_comparison_evaluation_and_export(
    eval_dir: Path,
    checkpoint_dir: Path,
    models_dir: Path,
    batch_size: int = 16,
) -> dict:
    """
    Phase 4: Compare trained models on val_manifest.json only and select best.
    Phase 5: Evaluate selected model once on untouched test_manifest.json.
    Phase 6: Export dermnet_best.keras and class_indices.json and verify reload.
    """
    class_names, val_records = load_manifest(eval_dir / "val_manifest.json")
    test_class_names, test_records = load_manifest(eval_dir / "test_manifest.json")
    if class_names != test_class_names:
        raise ValueError("Validation and test class names do not match.")

    candidates = ["mobilenet_v2", "efficientnet_b0"]
    val_results: Dict[str, dict] = {}
    val_probs_by_arch: Dict[str, np.ndarray] = {}
    val_y_true = None

    # Phase 4: Compare strictly on validation data
    for arch in candidates:
        ckpt_path = checkpoint_dir / f"{arch}_best.keras"
        if not ckpt_path.exists():
            raise FileNotFoundError(f"Missing checkpoint for {arch}: {ckpt_path}")

        model = tf.keras.models.load_model(ckpt_path)
        y_true, probs, val_loss = _predict_dataset(model, val_records, arch, batch_size=batch_size)
        val_y_true = y_true
        val_probs_by_arch[arch] = probs
        metrics = compute_metrics(y_true, probs, val_loss, class_names)
        metrics.pop("y_pred")
        metrics["checkpoint_path"] = str(ckpt_path)

        hist_path = eval_dir / f"{arch}_history.json"
        if hist_path.exists():
            hist_data = json.loads(hist_path.read_text(encoding="utf-8"))["history"]
            last_train_acc = float(hist_data["accuracy"][-1]) if hist_data.get("accuracy") else 0.0
            metrics["final_train_accuracy"] = round(last_train_acc, 6)
            metrics["train_val_acc_gap"] = round(last_train_acc - metrics["accuracy"], 6)

        val_results[arch] = metrics
        tf.keras.backend.clear_session()

    # Select best model by macro F1 first (robust to 6.63:1 imbalance), then val accuracy, then lowest val loss
    selected_arch = max(
        candidates,
        key=lambda a: (
            val_results[a]["macro_f1"],
            val_results[a]["accuracy"],
            -val_results[a]["loss"],
        ),
    )
    other_arch = [a for a in candidates if a != selected_arch][0]

    sel_m = val_results[selected_arch]
    oth_m = val_results[other_arch]
    selection_reason = (
        f"Selected {selected_arch} based on validation Macro F1-score ({sel_m['macro_f1']:.4f} vs "
        f"{oth_m['macro_f1']:.4f}), validation accuracy ({sel_m['accuracy']:.4f} vs "
        f"{oth_m['accuracy']:.4f}), macro recall ({sel_m['macro_recall']:.4f} vs "
        f"{oth_m['macro_recall']:.4f}), and validation loss ({sel_m['loss']:.4f} vs {oth_m['loss']:.4f})."
    )

    comparison_report = {
        "evaluated_on": "val_manifest.json",
        "val_samples": len(val_records),
        "selected_model": selected_arch,
        "selection_reason": selection_reason,
        "models": val_results,
    }
    with open(eval_dir / "model_comparison_report.json", "w", encoding="utf-8") as handle:
        json.dump(comparison_report, handle, indent=2)

    comp_md = [
        "# TholNalam — Phase 4 Validation Model Comparison",
        "",
        f"- **Evaluated strictly on**: `val_manifest.json` (`{len(val_records)}` images)",
        f"- **Selected Model**: `{selected_arch}`",
        f"- **Selection Rationale**: {selection_reason}",
        "",
        "| Model | Val Loss | Val Accuracy | Macro Precision | Macro Recall | Macro F1 | Weighted F1 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for arch in candidates:
        m = val_results[arch]
        comp_md.append(
            f"| `{arch}` | {m['loss']:.4f} | {m['accuracy']:.4f} | {m['macro_precision']:.4f} | "
            f"{m['macro_recall']:.4f} | {m['macro_f1']:.4f} | {m['weighted_f1']:.4f} |"
        )
    with open(eval_dir / "model_comparison_report.md", "w", encoding="utf-8") as handle:
        handle.write("\n".join(comp_md) + "\n")

    # Calibrate uncertainty thresholds using validation predictions of selected model
    uncertainty_thresholds = calibrate_uncertainty_thresholds(
        val_y_true,
        val_probs_by_arch[selected_arch],
    )

    # Phase 5: Single-pass evaluation on untouched TEST dataset
    selected_ckpt = checkpoint_dir / f"{selected_arch}_best.keras"
    selected_model = tf.keras.models.load_model(selected_ckpt)
    y_test, test_probs, test_loss = _predict_dataset(
        selected_model, test_records, selected_arch, batch_size=batch_size
    )
    test_metrics = compute_metrics(y_test, test_probs, test_loss, class_names)
    test_y_pred = test_metrics.pop("y_pred")
    cm_arr = np.array(test_metrics["confusion_matrix"], dtype=np.int32)
    top_confusions = find_top_confusions(cm_arr, class_names, top_n=15)

    save_confusion_matrix_plot(
        cm_arr,
        class_names,
        f"TholNalam ({selected_arch}) — Test Confusion Matrix (Counts)",
        eval_dir / "test_confusion_matrix.png",
        normalized=False,
    )
    save_confusion_matrix_plot(
        cm_arr,
        class_names,
        f"TholNalam ({selected_arch}) — Normalized Test Confusion Matrix",
        eval_dir / "test_confusion_matrix_normalized.png",
        normalized=True,
    )

    sel_hist_path = eval_dir / f"{selected_arch}_history.json"
    if sel_hist_path.exists():
        save_selected_history_plots(sel_hist_path, eval_dir, selected_arch)

    samples = save_sample_predictions(
        test_records, y_test, test_probs, class_names, eval_dir, num_samples=12
    )

    test_report = {
        "evaluated_on": "test_manifest.json (untouched TEST upload, single evaluation pass)",
        "test_samples": len(test_records),
        "selected_model": selected_arch,
        "metrics": test_metrics,
        "top_confused_pairs": top_confusions,
        "sample_predictions": samples,
        "uncertainty_thresholds_from_val": uncertainty_thresholds,
        "disclaimer": (
            "Evaluation reflects performance on the DermNet benchmark test split only and "
            "does not constitute clinical validation or medical diagnostic certification."
        ),
    }
    with open(eval_dir / "test_evaluation_report.json", "w", encoding="utf-8") as handle:
        json.dump(test_report, handle, indent=2)

    test_md = [
        "# TholNalam — Phase 5 Final TEST Evaluation Report",
        "",
        f"- **Selected Model**: `{selected_arch}`",
        f"- **Untouched TEST Samples**: `{len(test_records)}`",
        f"- **Test Loss**: `{test_metrics['loss']:.4f}`",
        f"- **Test Accuracy**: `{test_metrics['accuracy']:.4f}` ({test_metrics['accuracy']*100:.2f}%)",
        f"- **Macro Precision**: `{test_metrics['macro_precision']:.4f}`",
        f"- **Macro Recall**: `{test_metrics['macro_recall']:.4f}`",
        f"- **Macro F1-score**: `{test_metrics['macro_f1']:.4f}`",
        f"- **Weighted F1-score**: `{test_metrics['weighted_f1']:.4f}`",
        "",
        "## Per-Class Classification Report",
        "```text",
        test_metrics["classification_report_text"],
        "```",
        "",
        "## Most Frequently Confused Class Pairs (Test Set)",
        "| Actual Class | Predicted Class | Count |",
        "|---|---|---:|",
    ]
    for pair in top_confusions:
        test_md.append(
            f"| `{pair['actual_class']}` | `{pair['predicted_class']}` | {pair['count']} |"
        )
    test_md.extend(
        [
            "",
            "> **Clinical Disclaimer:** These results measure benchmark image classification on DermNet and do not represent clinical accuracy or medical validation.",
        ]
    )
    with open(eval_dir / "test_evaluation_report.md", "w", encoding="utf-8") as handle:
        handle.write("\n".join(test_md) + "\n")

    # Phase 6: Export final model & class_indices.json and verify reloaded predictions
    models_dir.mkdir(parents=True, exist_ok=True)
    exported_model_path = models_dir / "dermnet_best.keras"
    exported_json_path = models_dir / "class_indices.json"

    selected_model.save(exported_model_path)

    class_to_idx = {cname: idx for idx, cname in enumerate(class_names)}
    class_indices_payload = {
        "class_names": class_names,
        "class_to_idx": class_to_idx,
        "img_size": list(DEFAULT_IMG_SIZE),
        "num_classes": len(class_names),
        "model_name": selected_arch,
        "preprocessing": selected_arch,
        "uncertainty_thresholds": uncertainty_thresholds,
    }
    with open(exported_json_path, "w", encoding="utf-8") as handle:
        json.dump(class_indices_payload, handle, indent=2)

    # Reload verification on first 3 validation images
    reloaded_model = tf.keras.models.load_model(exported_model_path)
    reloaded_meta = json.loads(exported_json_path.read_text(encoding="utf-8"))
    if reloaded_meta["class_names"] != class_names:
        raise RuntimeError("Reloaded class_indices.json ordering mismatch.")

    verify_records = val_records[:3]
    verify_batch = np.stack(
        [
            preprocess_pil_image(
                Image.open(r["path"]),
                reloaded_meta["preprocessing"],
                tuple(reloaded_meta["img_size"]),
            )
            for r in verify_records
        ],
        axis=0,
    )
    orig_preds = selected_model.predict(verify_batch, verbose=0)
    reloaded_preds = reloaded_model.predict(verify_batch, verbose=0)
    max_diff = float(np.max(np.abs(orig_preds - reloaded_preds)))
    if max_diff > 1e-5:
        raise RuntimeError(f"Reloaded model predictions diverged: max_diff={max_diff}")

    print(
        f"Phase 4-6 complete | selected={selected_arch} | test_acc={test_metrics['accuracy']:.4f} "
        f"| test_macro_f1={test_metrics['macro_f1']:.4f} | reload_max_diff={max_diff:.2e}",
        flush=True,
    )

    return {
        "comparison": comparison_report,
        "test": test_report,
        "exported_model": str(exported_model_path),
        "exported_class_indices": str(exported_json_path),
        "reload_max_diff": max_diff,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Phases 4-6 comparison, test evaluation, and export.")
    parser.add_argument("--eval-dir", default=str(PROJECT_ROOT / "models" / "evaluation"))
    parser.add_argument("--checkpoint-dir", default=str(PROJECT_ROOT / "models" / "checkpoints"))
    parser.add_argument("--models-dir", default=str(PROJECT_ROOT / "models"))
    parser.add_argument("--batch-size", type=int, default=16)
    args = parser.parse_args()

    run_comparison_evaluation_and_export(
        eval_dir=Path(args.eval_dir),
        checkpoint_dir=Path(args.checkpoint_dir),
        models_dir=Path(args.models_dir),
        batch_size=args.batch_size,
    )


if __name__ == "__main__":
    main()
