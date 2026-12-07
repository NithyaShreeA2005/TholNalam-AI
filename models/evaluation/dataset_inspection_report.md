# TholNalam — Phase 1 Dataset Inspection Report

## Summary
- **TRAIN path**: `C:\Users\USER\Downloads\dermnet\train`
- **TEST path**: `C:\Users\USER\Downloads\dermnet\test`
- **Class match (TRAIN vs TEST)**: PASS (Exact Match)
- **TRAIN classes**: 23 | **Total files**: 15557 | **Valid images**: 15557
- **TEST classes**: 23 | **Total files**: 4002 | **Valid images**: 4002
- **Missing in TEST**: None
- **Additional in TEST**: None
- **TRAIN corrupted**: 0 | **Unsupported**: 0
- **TEST corrupted**: 0 | **Unsupported**: 0
- **TRAIN intra-split duplicate extra files**: 664 (across 632 hash groups)
- **TEST intra-split duplicate extra files**: 52 (across 52 hash groups)
- **TRAIN-TEST exact MD5 overlap**: 541 unique hashes (same-class: 408, cross-class: 133)

## Class Imbalance
- **TRAIN** min=212 (['Urticaria Hives']), max=1405 (['Psoriasis pictures Lichen Planus and related diseases']), mean=676.39, ratio=6.63:1
- **TEST** min=53 (['Urticaria Hives']), max=352 (['Psoriasis pictures Lichen Planus and related diseases']), mean=174.0, ratio=6.64:1

## Per-Class Image Counts
| # | Class Folder Name | TRAIN Valid | TRAIN Total | TEST Valid | TEST Total |
|---|-------------------|-------------|-------------|------------|------------|
| 1 | `Acne and Rosacea Photos` | 840 | 840 | 312 | 312 |
| 2 | `Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions` | 1149 | 1149 | 288 | 288 |
| 3 | `Atopic Dermatitis Photos` | 489 | 489 | 123 | 123 |
| 4 | `Bullous Disease Photos` | 448 | 448 | 113 | 113 |
| 5 | `Cellulitis Impetigo and other Bacterial Infections` | 288 | 288 | 73 | 73 |
| 6 | `Eczema Photos` | 1235 | 1235 | 309 | 309 |
| 7 | `Exanthems and Drug Eruptions` | 404 | 404 | 101 | 101 |
| 8 | `Hair Loss Photos Alopecia and other Hair Diseases` | 239 | 239 | 60 | 60 |
| 9 | `Herpes HPV and other STDs Photos` | 405 | 405 | 102 | 102 |
| 10 | `Light Diseases and Disorders of Pigmentation` | 568 | 568 | 143 | 143 |
| 11 | `Lupus and other Connective Tissue diseases` | 420 | 420 | 105 | 105 |
| 12 | `Melanoma Skin Cancer Nevi and Moles` | 463 | 463 | 116 | 116 |
| 13 | `Nail Fungus and other Nail Disease` | 1040 | 1040 | 261 | 261 |
| 14 | `Poison Ivy Photos and other Contact Dermatitis` | 260 | 260 | 65 | 65 |
| 15 | `Psoriasis pictures Lichen Planus and related diseases` | 1405 | 1405 | 352 | 352 |
| 16 | `Scabies Lyme Disease and other Infestations and Bites` | 431 | 431 | 108 | 108 |
| 17 | `Seborrheic Keratoses and other Benign Tumors` | 1371 | 1371 | 343 | 343 |
| 18 | `Systemic Disease` | 606 | 606 | 152 | 152 |
| 19 | `Tinea Ringworm Candidiasis and other Fungal Infections` | 1300 | 1300 | 325 | 325 |
| 20 | `Urticaria Hives` | 212 | 212 | 53 | 53 |
| 21 | `Vascular Tumors` | 482 | 482 | 121 | 121 |
| 22 | `Vasculitis Photos` | 416 | 416 | 105 | 105 |
| 23 | `Warts Molluscum and other Viral Infections` | 1086 | 1086 | 272 | 272 |
