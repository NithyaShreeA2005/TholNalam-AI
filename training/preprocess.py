"""
Dataset filtering, stratified splitting, and preprocessing utilities for TholNalam.

Reads directly from external TRAIN and TEST directories without modifying, moving,
renaming, or duplicating original dataset images.
"""

import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.utils.class_weight import compute_class_weight

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}
DEFAULT_IMG_SIZE: Tuple[int, int] = (224, 224)
DEFAULT_SEED = 42


def set_global_seeds(seed: int = DEFAULT_SEED) -> None:
    """Set reproducible random seeds for Python, NumPy, and TensorFlow if imported."""
    random.seed(seed)
    np.random.seed(seed)
    try:
        import tensorflow as tf

        tf.random.set_seed(seed)
    except ImportError:
        pass


def compute_md5(file_path: Path, chunk_size: int = 65536) -> str:
    """Return the MD5 hex digest for a file."""
    digest = hashlib.md5()
    with open(file_path, "rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def validate_and_inspect_image(file_path: Path) -> Tuple[bool, Optional[str], int]:
    """Verify an image file can be decoded as non-empty RGB and read its EXIF orientation."""
    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return False, f"Unsupported extension: {file_path.suffix}", 1

    try:
        if file_path.stat().st_size == 0:
            return False, "Zero-byte file", 1

        with Image.open(file_path) as img:
            img.verify()

        with Image.open(file_path) as img:
            exif = img.getexif()
            orientation = int(exif.get(274, 1)) if exif else 1
            transposed = ImageOps.exif_transpose(img)
            rgb = transposed.convert("RGB")
            rgb.load()
            width, height = rgb.size
            if width <= 0 or height <= 0:
                return False, f"Invalid dimensions: {width}x{height}", orientation

        return True, None, orientation
    except (UnidentifiedImageError, OSError, ValueError, Exception) as exc:
        return False, f"{type(exc).__name__}: {exc}", 1


def discover_classes(split_dir: Path) -> List[str]:
    """Discover sorted class folder names inside a dataset split directory."""
    if not split_dir.exists() or not split_dir.is_dir():
        raise FileNotFoundError(f"Dataset directory not found: {split_dir}")
    return sorted([entry.name for entry in split_dir.iterdir() if entry.is_dir()])


def scan_split_records(
    split_dir: Path,
    class_to_idx: Dict[str, int],
) -> Tuple[List[dict], List[dict], int]:
    """Scan a dataset directory into validated image records and invalid-file entries."""
    records: List[dict] = []
    invalid_files: List[dict] = []
    non_default_exif_count = 0

    for class_name, class_idx in class_to_idx.items():
        class_dir = split_dir / class_name
        files = sorted([p for p in class_dir.rglob("*") if p.is_file()])
        for file_path in files:
            is_valid, error_msg, orientation = validate_and_inspect_image(file_path)
            rel_path = f"{class_name}/{file_path.relative_to(class_dir).as_posix()}"
            if not is_valid:
                invalid_files.append(
                    {
                        "class_name": class_name,
                        "rel_path": rel_path,
                        "path": str(file_path),
                        "error": error_msg,
                    }
                )
                continue

            if orientation != 1:
                non_default_exif_count += 1

            records.append(
                {
                    "path": str(file_path),
                    "rel_path": rel_path,
                    "class_name": class_name,
                    "class_idx": class_idx,
                    "md5": compute_md5(file_path),
                    "exif_orientation": orientation,
                }
            )

    return records, invalid_files, non_default_exif_count


def prepare_datasets(
    train_dir: Path,
    test_dir: Path,
    out_dir: Path,
    val_ratio: float = 0.20,
    seed: int = DEFAULT_SEED,
) -> dict:
    """
    Filter TRAIN for TEST overlap and intra-split duplicates, create a stratified
    train/validation split, compute training-only class weights, and export manifests.
    """
    if not (0.05 <= val_ratio <= 0.40):
        raise ValueError(f"val_ratio must be between 0.05 and 0.40, got {val_ratio}")

    out_dir.mkdir(parents=True, exist_ok=True)
    set_global_seeds(seed)

    train_classes = discover_classes(train_dir)
    test_classes = discover_classes(test_dir)
    if train_classes != test_classes:
        raise ValueError(
            "Class names differ between TRAIN and TEST directories. "
            f"Missing in TEST: {sorted(set(train_classes) - set(test_classes))}; "
            f"Additional in TEST: {sorted(set(test_classes) - set(train_classes))}."
        )

    class_names = train_classes
    class_to_idx = {name: idx for idx, name in enumerate(class_names)}

    raw_train_records, train_invalid, train_exif_non1 = scan_split_records(train_dir, class_to_idx)
    raw_test_records, test_invalid, test_exif_non1 = scan_split_records(test_dir, class_to_idx)

    test_md5_map: Dict[str, List[dict]] = defaultdict(list)
    for rec in raw_test_records:
        test_md5_map[rec["md5"]].append(rec)
    test_md5_set = set(test_md5_map.keys())

    # 1. Exclude any TRAIN image whose MD5 matches any untouched TEST image.
    excluded_test_overlap: List[dict] = []
    non_overlapping_train: List[dict] = []
    for rec in raw_train_records:
        if rec["md5"] in test_md5_set:
            test_matches = test_md5_map[rec["md5"]]
            test_classes_matched = sorted({m["class_name"] for m in test_matches})
            excluded_test_overlap.append(
                {
                    "md5": rec["md5"],
                    "train_class": rec["class_name"],
                    "train_rel_path": rec["rel_path"],
                    "test_classes": test_classes_matched,
                    "test_rel_paths": [m["rel_path"] for m in test_matches],
                    "cross_class": rec["class_name"] not in test_classes_matched,
                }
            )
        else:
            non_overlapping_train.append(rec)

    # 2. Deduplicate exact MD5 duplicates within remaining TRAIN candidates.
    md5_groups: Dict[str, List[dict]] = defaultdict(list)
    for rec in non_overlapping_train:
        md5_groups[rec["md5"]].append(rec)

    filtered_train_candidates: List[dict] = []
    excluded_intra_duplicates: List[dict] = []
    cross_class_intra_duplicates: List[dict] = []

    for md5, group in sorted(md5_groups.items(), key=lambda kv: kv[1][0]["rel_path"]):
        sorted_group = sorted(group, key=lambda r: (r["class_name"], r["rel_path"]))
        kept = sorted_group[0]
        filtered_train_candidates.append(kept)

        if len(sorted_group) > 1:
            distinct_classes = sorted({r["class_name"] for r in sorted_group})
            is_cross_class = len(distinct_classes) > 1
            dup_entry = {
                "md5": md5,
                "kept_class": kept["class_name"],
                "kept_rel_path": kept["rel_path"],
                "dropped_count": len(sorted_group) - 1,
                "dropped_entries": [
                    {"class_name": r["class_name"], "rel_path": r["rel_path"]}
                    for r in sorted_group[1:]
                ],
                "distinct_classes": distinct_classes,
                "cross_class": is_cross_class,
            }
            excluded_intra_duplicates.append(dup_entry)
            if is_cross_class:
                cross_class_intra_duplicates.append(dup_entry)

    # Sort deterministically by (class_idx, rel_path) before stratified split
    filtered_train_candidates.sort(key=lambda r: (r["class_idx"], r["rel_path"]))
    y_candidates = np.array([r["class_idx"] for r in filtered_train_candidates], dtype=np.int32)

    splitter = StratifiedShuffleSplit(n_splits=1, test_size=val_ratio, random_state=seed)
    train_indices, val_indices = next(splitter.split(np.zeros(len(y_candidates)), y_candidates))

    train_split = [filtered_train_candidates[i] for i in sorted(train_indices)]
    val_split = [filtered_train_candidates[i] for i in sorted(val_indices)]

    # Verify strict zero-leakage invariants
    train_md5s = {r["md5"] for r in train_split}
    val_md5s = {r["md5"] for r in val_split}
    if train_md5s & val_md5s:
        raise RuntimeError("Data leakage detected between training and validation partitions.")
    if (train_md5s | val_md5s) & test_md5_set:
        raise RuntimeError("Data leakage detected between train/val and TEST partitions.")

    # 3. Compute balanced class weights strictly from the training partition
    y_train_only = np.array([r["class_idx"] for r in train_split], dtype=np.int32)
    unique_classes = np.arange(len(class_names), dtype=np.int32)
    weights_arr = compute_class_weight(
        class_weight="balanced",
        classes=unique_classes,
        y=y_train_only,
    )
    class_weights_by_idx = {int(i): round(float(w), 6) for i, w in enumerate(weights_arr)}
    class_weights_by_name = {
        class_names[i]: round(float(weights_arr[i]), 6) for i in range(len(class_names))
    }

    # Per-class counts summary
    per_class_summary = []
    for idx, cname in enumerate(class_names):
        raw_tr_c = sum(1 for r in raw_train_records if r["class_idx"] == idx)
        cand_c = sum(1 for r in filtered_train_candidates if r["class_idx"] == idx)
        tr_c = sum(1 for r in train_split if r["class_idx"] == idx)
        va_c = sum(1 for r in val_split if r["class_idx"] == idx)
        te_c = sum(1 for r in raw_test_records if r["class_idx"] == idx)
        per_class_summary.append(
            {
                "class_idx": idx,
                "class_name": cname,
                "raw_train": raw_tr_c,
                "filtered_candidates": cand_c,
                "train_split": tr_c,
                "val_split": va_c,
                "test_untouched": te_c,
                "class_weight": class_weights_by_idx[idx],
            }
        )

    # Persist manifests (never storing secrets; stores source paths cleanly)
    with open(out_dir / "train_manifest.json", "w", encoding="utf-8") as handle:
        json.dump({"class_names": class_names, "records": train_split}, handle, indent=2)

    with open(out_dir / "val_manifest.json", "w", encoding="utf-8") as handle:
        json.dump({"class_names": class_names, "records": val_split}, handle, indent=2)

    with open(out_dir / "test_manifest.json", "w", encoding="utf-8") as handle:
        json.dump({"class_names": class_names, "records": raw_test_records}, handle, indent=2)

    with open(out_dir / "class_weights.json", "w", encoding="utf-8") as handle:
        json.dump(
            {
                "computed_on": "train_split_only",
                "num_classes": len(class_names),
                "by_index": class_weights_by_idx,
                "by_name": class_weights_by_name,
            },
            handle,
            indent=2,
        )

    filtering_report = {
        "seed": seed,
        "val_ratio": val_ratio,
        "train_dir": str(train_dir),
        "test_dir": str(test_dir),
        "num_classes": len(class_names),
        "class_names": class_names,
        "counts": {
            "raw_train_valid": len(raw_train_records),
            "raw_train_invalid": len(train_invalid),
            "excluded_test_overlap_files": len(excluded_test_overlap),
            "excluded_test_overlap_cross_class": sum(
                1 for x in excluded_test_overlap if x["cross_class"]
            ),
            "excluded_intra_train_duplicate_files": sum(
                x["dropped_count"] for x in excluded_intra_duplicates
            ),
            "intra_train_duplicate_groups": len(excluded_intra_duplicates),
            "cross_class_intra_train_duplicate_groups": len(cross_class_intra_duplicates),
            "filtered_train_candidates": len(filtered_train_candidates),
            "train_split_count": len(train_split),
            "val_split_count": len(val_split),
            "test_untouched_valid": len(raw_test_records),
            "test_untouched_invalid": len(test_invalid),
            "train_non_default_exif_orientation": train_exif_non1,
            "test_non_default_exif_orientation": test_exif_non1,
        },
        "leakage_checks": {
            "train_val_md5_overlap": len(train_md5s & val_md5s),
            "train_val_vs_test_md5_overlap": len((train_md5s | val_md5s) & test_md5_set),
        },
        "cross_class_intra_train_duplicates_flagged": cross_class_intra_duplicates,
        "cross_class_test_overlap_flagged": [
            x for x in excluded_test_overlap if x["cross_class"]
        ],
        "per_class_summary": per_class_summary,
        "invalid_files": {"train": train_invalid, "test": test_invalid},
    }

    with open(out_dir / "dataset_filtering_report.json", "w", encoding="utf-8") as handle:
        json.dump(filtering_report, handle, indent=2)

    md_lines = [
        "# TholNalam — Phase 2 Dataset Filtering & Split Report",
        "",
        "## Filtering Decisions & Counts",
        f"- **Source TRAIN**: `{train_dir}` (untouched)",
        f"- **Source TEST**: `{test_dir}` (untouched)",
        f"- **Random Seed**: `{seed}` | **Stratified Validation Ratio**: `{val_ratio:.0%}`",
        f"- **Raw valid TRAIN images**: `{len(raw_train_records)}` (invalid removed: `{len(train_invalid)}`)",
        f"- **Excluded exact TEST-overlapping files from TRAIN**: `{len(excluded_test_overlap)}` (cross-class overlaps flagged: `{filtering_report['counts']['excluded_test_overlap_cross_class']}`)",
        f"- **Excluded intra-TRAIN duplicate copies**: `{filtering_report['counts']['excluded_intra_train_duplicate_files']}` across `{len(excluded_intra_duplicates)}` MD5 groups",
        f"- **Cross-class intra-TRAIN duplicate groups flagged for review**: `{len(cross_class_intra_duplicates)}`",
        f"- **Filtered unique TRAIN candidates**: `{len(filtered_train_candidates)}`",
        f"- **Final TRAIN partition**: `{len(train_split)}`",
        f"- **Final VALIDATION partition**: `{len(val_split)}`",
        f"- **Untouched TEST partition**: `{len(raw_test_records)}`",
        f"- **Leakage Verification**: train∩val MD5s = `{filtering_report['leakage_checks']['train_val_md5_overlap']}`, (train∪val)∩test MD5s = `{filtering_report['leakage_checks']['train_val_vs_test_md5_overlap']}`",
        f"- **Non-default EXIF orientation count**: TRAIN=`{train_exif_non1}`, TEST=`{test_exif_non1}`",
        "",
        "## Per-Class Split & Class Weight Summary",
        "| # | Class Name | Raw Train | Candidates | Train | Val | Test (Untouched) | Class Weight |",
        "|---|------------|-----------|------------|-------|-----|------------------|--------------|",
    ]
    for row in per_class_summary:
        md_lines.append(
            f"| {row['class_idx'] + 1} | `{row['class_name']}` | {row['raw_train']} | "
            f"{row['filtered_candidates']} | {row['train_split']} | {row['val_split']} | "
            f"{row['test_untouched']} | {row['class_weight']:.4f} |"
        )

    if cross_class_intra_duplicates:
        md_lines.extend(
            [
                "",
                "## Flagged Cross-Class Intra-TRAIN Duplicates (For Manual Review)",
            ]
        )
        for item in cross_class_intra_duplicates[:50]:
            md_lines.append(
                f"- MD5 `{item['md5']}` | Classes: `{item['distinct_classes']}` | Kept: `{item['kept_rel_path']}` | Dropped: `{[d['rel_path'] for d in item['dropped_entries']]}`"
            )

    with open(out_dir / "dataset_filtering_report.md", "w", encoding="utf-8") as handle:
        handle.write("\n".join(md_lines) + "\n")

    return filtering_report


def preprocess_pil_image(
    img: Image.Image,
    preprocessing_mode: str,
    img_size: Tuple[int, int] = DEFAULT_IMG_SIZE,
) -> np.ndarray:
    """
    Apply EXIF transpose, RGB conversion, 224x224 resize, and model-specific
    normalization identically to the training pipeline.
    Returns float32 numpy array of shape (H, W, 3).
    """
    transposed = ImageOps.exif_transpose(img)
    rgb = transposed.convert("RGB")
    resized = rgb.resize(img_size, Image.Resampling.BILINEAR)
    arr = np.asarray(resized, dtype=np.float32)

    if preprocessing_mode == "mobilenet_v2":
        return (arr / 127.5) - 1.0
    if preprocessing_mode == "efficientnet_b0":
        return arr
    raise ValueError(f"Unsupported preprocessing mode: {preprocessing_mode}")


def load_manifest(manifest_path: Path) -> Tuple[List[str], List[dict]]:
    """Load class names and image records from a JSON manifest."""
    with open(manifest_path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return payload["class_names"], payload["records"]


def build_tf_dataset(
    records: Sequence[dict],
    preprocessing_mode: str,
    batch_size: int,
    img_size: Tuple[int, int] = DEFAULT_IMG_SIZE,
    is_training: bool = False,
    seed: int = DEFAULT_SEED,
    prefetch_size: int = 1,
):
    """Build a memory-safe tf.data.Dataset from a manifest record list."""
    import tensorflow as tf

    paths = [r["path"] for r in records]
    labels = [int(r["class_idx"]) for r in records]

    ds = tf.data.Dataset.from_tensor_slices((paths, labels))
    if is_training:
        ds = ds.shuffle(buffer_size=len(paths), seed=seed, reshuffle_each_iteration=True)

    def _load_and_resize(path_tensor, label_tensor):
        raw_bytes = tf.io.read_file(path_tensor)
        img = tf.io.decode_image(raw_bytes, channels=3, expand_animations=False)
        img.set_shape([None, None, 3])
        img = tf.image.resize(img, list(img_size), method=tf.image.ResizeMethod.BILINEAR)
        img = tf.cast(img, tf.float32)
        return img, label_tensor

    ds = ds.map(_load_and_resize, num_parallel_calls=2)
    ds = ds.batch(batch_size)

    if is_training:
        aug_layer = tf.keras.Sequential(
            [
                tf.keras.layers.RandomFlip("horizontal", seed=seed),
                tf.keras.layers.RandomRotation(0.05, fill_mode="reflect", seed=seed),
                tf.keras.layers.RandomZoom(0.10, fill_mode="reflect", seed=seed),
                tf.keras.layers.RandomContrast(0.10, seed=seed),
                tf.keras.layers.RandomBrightness(0.10, value_range=(0.0, 255.0), seed=seed),
            ],
            name="train_augmentation",
        )
        ds = ds.map(lambda x, y: (aug_layer(x, training=True), y), num_parallel_calls=2)

    if preprocessing_mode == "mobilenet_v2":
        ds = ds.map(
            lambda x, y: (tf.keras.applications.mobilenet_v2.preprocess_input(x), y),
            num_parallel_calls=2,
        )
    elif preprocessing_mode == "efficientnet_b0":
        ds = ds.map(
            lambda x, y: (tf.keras.applications.efficientnet.preprocess_input(x), y),
            num_parallel_calls=2,
        )
    else:
        raise ValueError(f"Unsupported preprocessing mode: {preprocessing_mode}")

    return ds.prefetch(prefetch_size)


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 2 dataset filtering and manifest generation.")
    parser.add_argument("--train-dir", default=r"C:\Users\USER\Downloads\dermnet\train")
    parser.add_argument("--test-dir", default=r"C:\Users\USER\Downloads\dermnet\test")
    parser.add_argument(
        "--out-dir",
        default=str(Path(__file__).resolve().parent.parent / "models" / "evaluation"),
    )
    parser.add_argument("--val-ratio", type=float, default=0.20)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()

    report = prepare_datasets(
        train_dir=Path(args.train_dir),
        test_dir=Path(args.test_dir),
        out_dir=Path(args.out_dir),
        val_ratio=args.val_ratio,
        seed=args.seed,
    )
    print(json.dumps(report["counts"], indent=2))
    print("Leakage checks:", json.dumps(report["leakage_checks"]))


if __name__ == "__main__":
    main()
