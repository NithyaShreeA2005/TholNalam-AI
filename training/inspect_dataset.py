"""
Phase 1: Read-only Dataset Inspection for TholNalam (DermNet)
-------------------------------------------------------------
Inspects separate TRAIN and TEST directories without modifying or copying any files.
Generates JSON + Markdown reports in models/evaluation/.
"""

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Set

from PIL import Image, ImageOps, UnidentifiedImageError

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}
ALLOWED_PIL_FORMATS = {"JPEG", "PNG", "BMP"}


def compute_md5(file_path: Path, chunk_size: int = 65536) -> str:
    h = hashlib.md5()
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def inspect_split(split_dir: Path, split_name: str) -> dict:
    if not split_dir.exists() or not split_dir.is_dir():
        raise FileNotFoundError(f"{split_name} directory does not exist or is not accessible: {split_dir}")

    class_dirs = sorted([d for d in split_dir.iterdir() if d.is_dir()], key=lambda p: p.name)
    non_dir_entries = [p.name for p in split_dir.iterdir() if not p.is_dir()]

    class_names = [d.name for d in class_dirs]
    class_counts: Dict[str, int] = {}
    valid_counts: Dict[str, int] = {}
    corrupted_files: List[dict] = []
    unsupported_files: List[dict] = []
    format_mismatches: List[dict] = []
    color_modes: Dict[str, int] = defaultdict(int)
    extensions_seen: Dict[str, int] = defaultdict(int)
    hash_to_paths: Dict[str, List[str]] = defaultdict(list)

    total_files = 0
    total_valid = 0

    for cdir in class_dirs:
        cname = cdir.name
        files = sorted([f for f in cdir.rglob("*") if f.is_file()])
        class_counts[cname] = len(files)
        valid_in_class = 0
        total_files += len(files)

        for fp in files:
            ext = fp.suffix.lower()
            extensions_seen[ext or "<no_ext>"] += 1
            rel = f"{cname}/{fp.relative_to(cdir).as_posix()}"

            if ext not in SUPPORTED_EXTENSIONS:
                unsupported_files.append({
                    "class": cname,
                    "path": rel,
                    "extension": ext or "<none>",
                    "size_bytes": fp.stat().st_size,
                })
                # Still check if PIL can read it for diagnostic completeness
                try:
                    with Image.open(fp) as img:
                        img.verify()
                except Exception:
                    pass
                continue

            try:
                file_size = fp.stat().st_size
                if file_size == 0:
                    raise ValueError("Zero-byte file")

                with Image.open(fp) as img:
                    pil_fmt = img.format
                    img.verify()

                # Re-open to verify full pixel decoding and RGB conversion
                with Image.open(fp) as img:
                    img_t = ImageOps.exif_transpose(img)
                    color_modes[img_t.mode] += 1
                    rgb = img_t.convert("RGB")
                    rgb.load()
                    w, h = rgb.size
                    if w <= 0 or h <= 0:
                        raise ValueError(f"Invalid dimensions: {w}x{h}")

                if pil_fmt not in ALLOWED_PIL_FORMATS:
                    format_mismatches.append({
                        "class": cname,
                        "path": rel,
                        "extension": ext,
                        "pil_format": pil_fmt,
                    })

                md5 = compute_md5(fp)
                hash_to_paths[md5].append(rel)
                valid_in_class += 1
                total_valid += 1

            except (UnidentifiedImageError, OSError, ValueError, Exception) as exc:
                corrupted_files.append({
                    "class": cname,
                    "path": rel,
                    "error": f"{type(exc).__name__}: {exc}",
                })

        valid_counts[cname] = valid_in_class

    intra_duplicates = {
        h: paths for h, paths in hash_to_paths.items() if len(paths) > 1
    }
    duplicate_extra_count = sum(len(paths) - 1 for paths in intra_duplicates.values())

    counts_list = list(valid_counts.values())
    min_count = min(counts_list) if counts_list else 0
    max_count = max(counts_list) if counts_list else 0
    mean_count = round(sum(counts_list) / len(counts_list), 2) if counts_list else 0.0
    imbalance_ratio = round(max_count / min_count, 2) if min_count > 0 else float("inf")

    min_classes = [c for c, n in valid_counts.items() if n == min_count]
    max_classes = [c for c, n in valid_counts.items() if n == max_count]

    return {
        "split": split_name,
        "path": str(split_dir),
        "num_classes": len(class_names),
        "class_names": class_names,
        "non_dir_entries_at_root": non_dir_entries,
        "total_files": total_files,
        "total_valid_images": total_valid,
        "class_file_counts": class_counts,
        "class_valid_counts": valid_counts,
        "corrupted_count": len(corrupted_files),
        "corrupted_files": corrupted_files,
        "unsupported_count": len(unsupported_files),
        "unsupported_files": unsupported_files,
        "format_mismatch_count": len(format_mismatches),
        "format_mismatches": format_mismatches[:50],
        "extensions_seen": dict(extensions_seen),
        "color_modes_seen": dict(color_modes),
        "intra_duplicate_groups": len(intra_duplicates),
        "intra_duplicate_extra_files": duplicate_extra_count,
        "sample_intra_duplicates": list(intra_duplicates.values())[:20],
        "imbalance": {
            "min_valid_count": min_count,
            "min_classes": min_classes,
            "max_valid_count": max_count,
            "max_classes": max_classes,
            "mean_valid_count": mean_count,
            "imbalance_ratio_max_to_min": imbalance_ratio,
        },
        "_hashes": hash_to_paths,
    }


def main():
    parser = argparse.ArgumentParser(description="Inspect DermNet TRAIN and TEST datasets.")
    parser.add_argument("--train-dir", required=True, help="Path to TRAIN directory")
    parser.add_argument("--test-dir", required=True, help="Path to TEST directory")
    parser.add_argument(
        "--out-dir",
        default=str(Path(__file__).resolve().parent.parent / "models" / "evaluation"),
        help="Output directory for inspection reports",
    )
    args = parser.parse_args()

    train_dir = Path(args.train_dir)
    test_dir = Path(args.test_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Inspecting TRAIN: {train_dir}")
    train_res = inspect_split(train_dir, "TRAIN")
    print(f"Inspecting TEST:  {test_dir}")
    test_res = inspect_split(test_dir, "TEST")

    train_set: Set[str] = set(train_res["class_names"])
    test_set: Set[str] = set(test_res["class_names"])

    missing_in_test = sorted(train_set - test_set)
    additional_in_test = sorted(test_set - train_set)
    exact_class_match = (train_res["class_names"] == test_res["class_names"])

    # Train-test MD5 overlap
    train_hashes = train_res.pop("_hashes")
    test_hashes = test_res.pop("_hashes")
    overlap_hashes = set(train_hashes.keys()) & set(test_hashes.keys())
    overlap_details = [
        {
            "md5": h,
            "train_paths": train_hashes[h],
            "test_paths": test_hashes[h],
        }
        for h in sorted(overlap_hashes)
    ]

    same_class_overlap = 0
    cross_class_overlap = 0
    for item in overlap_details:
        tr_classes = {p.split("/")[0] for p in item["train_paths"]}
        te_classes = {p.split("/")[0] for p in item["test_paths"]}
        if tr_classes & te_classes:
            same_class_overlap += 1
        else:
            cross_class_overlap += 1

    comparison = {
        "exact_class_match": exact_class_match,
        "train_num_classes": train_res["num_classes"],
        "test_num_classes": test_res["num_classes"],
        "missing_in_test": missing_in_test,
        "additional_in_test": additional_in_test,
        "train_test_exact_md5_overlap_count": len(overlap_details),
        "same_class_overlap_count": same_class_overlap,
        "cross_class_overlap_count": cross_class_overlap,
        "sample_overlap": overlap_details[:30],
    }

    passed_class_check = exact_class_match and train_res["num_classes"] > 0

    report = {
        "passed_class_check": passed_class_check,
        "train": train_res,
        "test": test_res,
        "comparison": comparison,
    }

    json_path = out_dir / "dataset_inspection_report.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Human-readable Markdown summary
    lines = [
        "# TholNalam — Phase 1 Dataset Inspection Report",
        "",
        "## Summary",
        f"- **TRAIN path**: `{train_res['path']}`",
        f"- **TEST path**: `{test_res['path']}`",
        f"- **Class match (TRAIN vs TEST)**: {'PASS (Exact Match)' if exact_class_match else 'FAIL (Mismatch)'}",
        f"- **TRAIN classes**: {train_res['num_classes']} | **Total files**: {train_res['total_files']} | **Valid images**: {train_res['total_valid_images']}",
        f"- **TEST classes**: {test_res['num_classes']} | **Total files**: {test_res['total_files']} | **Valid images**: {test_res['total_valid_images']}",
        f"- **Missing in TEST**: {missing_in_test or 'None'}",
        f"- **Additional in TEST**: {additional_in_test or 'None'}",
        f"- **TRAIN corrupted**: {train_res['corrupted_count']} | **Unsupported**: {train_res['unsupported_count']}",
        f"- **TEST corrupted**: {test_res['corrupted_count']} | **Unsupported**: {test_res['unsupported_count']}",
        f"- **TRAIN intra-split duplicate extra files**: {train_res['intra_duplicate_extra_files']} (across {train_res['intra_duplicate_groups']} hash groups)",
        f"- **TEST intra-split duplicate extra files**: {test_res['intra_duplicate_extra_files']} (across {test_res['intra_duplicate_groups']} hash groups)",
        f"- **TRAIN-TEST exact MD5 overlap**: {comparison['train_test_exact_md5_overlap_count']} unique hashes (same-class: {same_class_overlap}, cross-class: {cross_class_overlap})",
        "",
        "## Class Imbalance",
        f"- **TRAIN** min={train_res['imbalance']['min_valid_count']} ({train_res['imbalance']['min_classes']}), max={train_res['imbalance']['max_valid_count']} ({train_res['imbalance']['max_classes']}), mean={train_res['imbalance']['mean_valid_count']}, ratio={train_res['imbalance']['imbalance_ratio_max_to_min']}:1",
        f"- **TEST** min={test_res['imbalance']['min_valid_count']} ({test_res['imbalance']['min_classes']}), max={test_res['imbalance']['max_valid_count']} ({test_res['imbalance']['max_classes']}), mean={test_res['imbalance']['mean_valid_count']}, ratio={test_res['imbalance']['imbalance_ratio_max_to_min']}:1",
        "",
        "## Per-Class Image Counts",
        "| # | Class Folder Name | TRAIN Valid | TRAIN Total | TEST Valid | TEST Total |",
        "|---|-------------------|-------------|-------------|------------|------------|",
    ]
    all_classes = sorted(train_set | test_set)
    for idx, cname in enumerate(all_classes, 1):
        tr_v = train_res["class_valid_counts"].get(cname, 0)
        tr_t = train_res["class_file_counts"].get(cname, 0)
        te_v = test_res["class_valid_counts"].get(cname, 0)
        te_t = test_res["class_file_counts"].get(cname, 0)
        lines.append(f"| {idx} | `{cname}` | {tr_v} | {tr_t} | {te_v} | {te_t} |")

    md_path = out_dir / "dataset_inspection_report.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n" + "\n".join(lines))
    print(f"\nSaved JSON report: {json_path}")
    print(f"Saved MD report:   {md_path}")

    if not passed_class_check:
        print("\nERROR: Class names differ between TRAIN and TEST or no classes found.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
