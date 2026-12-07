# TholNalam — Phase 2 Dataset Filtering & Split Report

## Filtering Decisions & Counts
- **Source TRAIN**: `C:\Users\USER\Downloads\dermnet\train` (untouched)
- **Source TEST**: `C:\Users\USER\Downloads\dermnet\test` (untouched)
- **Random Seed**: `42` | **Stratified Validation Ratio**: `20%`
- **Raw valid TRAIN images**: `15557` (invalid removed: `0`)
- **Excluded exact TEST-overlapping files from TRAIN**: `577` (cross-class overlaps flagged: `144`)
- **Excluded intra-TRAIN duplicate copies**: `628` across `599` MD5 groups
- **Cross-class intra-TRAIN duplicate groups flagged for review**: `305`
- **Filtered unique TRAIN candidates**: `14352`
- **Final TRAIN partition**: `11481`
- **Final VALIDATION partition**: `2871`
- **Untouched TEST partition**: `4002`
- **Leakage Verification**: train∩val MD5s = `0`, (train∪val)∩test MD5s = `0`
- **Non-default EXIF orientation count**: TRAIN=`0`, TEST=`0`

## Per-Class Split & Class Weight Summary
| # | Class Name | Raw Train | Candidates | Train | Val | Test (Untouched) | Class Weight |
|---|------------|-----------|------------|-------|-----|------------------|--------------|
| 1 | `Acne and Rosacea Photos` | 840 | 548 | 438 | 110 | 312 | 1.1397 |
| 2 | `Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions` | 1149 | 1107 | 886 | 221 | 288 | 0.5634 |
| 3 | `Atopic Dermatitis Photos` | 489 | 482 | 386 | 96 | 123 | 1.2932 |
| 4 | `Bullous Disease Photos` | 448 | 431 | 345 | 86 | 113 | 1.4469 |
| 5 | `Cellulitis Impetigo and other Bacterial Infections` | 288 | 277 | 222 | 55 | 73 | 2.2485 |
| 6 | `Eczema Photos` | 1235 | 1115 | 892 | 223 | 309 | 0.5596 |
| 7 | `Exanthems and Drug Eruptions` | 404 | 369 | 295 | 74 | 101 | 1.6921 |
| 8 | `Hair Loss Photos Alopecia and other Hair Diseases` | 239 | 213 | 170 | 43 | 60 | 2.9363 |
| 9 | `Herpes HPV and other STDs Photos` | 405 | 383 | 306 | 77 | 102 | 1.6313 |
| 10 | `Light Diseases and Disorders of Pigmentation` | 568 | 548 | 438 | 110 | 143 | 1.1397 |
| 11 | `Lupus and other Connective Tissue diseases` | 420 | 415 | 332 | 83 | 105 | 1.5035 |
| 12 | `Melanoma Skin Cancer Nevi and Moles` | 463 | 442 | 354 | 88 | 116 | 1.4101 |
| 13 | `Nail Fungus and other Nail Disease` | 1040 | 910 | 728 | 182 | 261 | 0.6857 |
| 14 | `Poison Ivy Photos and other Contact Dermatitis` | 260 | 252 | 202 | 50 | 65 | 2.4712 |
| 15 | `Psoriasis pictures Lichen Planus and related diseases` | 1405 | 1257 | 1006 | 251 | 352 | 0.4962 |
| 16 | `Scabies Lyme Disease and other Infestations and Bites` | 431 | 414 | 331 | 83 | 108 | 1.5081 |
| 17 | `Seborrheic Keratoses and other Benign Tumors` | 1371 | 1342 | 1073 | 269 | 343 | 0.4652 |
| 18 | `Systemic Disease` | 606 | 589 | 471 | 118 | 152 | 1.0598 |
| 19 | `Tinea Ringworm Candidiasis and other Fungal Infections` | 1300 | 1233 | 986 | 247 | 325 | 0.5063 |
| 20 | `Urticaria Hives` | 212 | 208 | 166 | 42 | 53 | 3.0071 |
| 21 | `Vascular Tumors` | 482 | 471 | 377 | 94 | 121 | 1.3241 |
| 22 | `Vasculitis Photos` | 416 | 406 | 325 | 81 | 105 | 1.5359 |
| 23 | `Warts Molluscum and other Viral Infections` | 1086 | 940 | 752 | 188 | 272 | 0.6638 |

## Flagged Cross-Class Intra-TRAIN Duplicates (For Manual Review)
- MD5 `c5819108cfa2c9412b04367e994ade6b` | Classes: `['Acne and Rosacea Photos', 'Vascular Tumors']` | Kept: `Acne and Rosacea Photos/23VesselsNose.jpg` | Dropped: `['Vascular Tumors/telangiectasias-15.jpg']`
- MD5 `ce4a3a3d5f03dbc876969a1878326d37` | Classes: `['Acne and Rosacea Photos', 'Seborrheic Keratoses and other Benign Tumors']` | Kept: `Acne and Rosacea Photos/Sebaceous-glands-labia-1.jpg` | Dropped: `['Seborrheic Keratoses and other Benign Tumors/sebaceous-hyperplasia-72.jpg']`
- MD5 `334c3487e1a4fec2248011b73057b5de` | Classes: `['Acne and Rosacea Photos', 'Eczema Photos']` | Kept: `Acne and Rosacea Photos/acne-cystic-2.jpg` | Dropped: `['Eczema Photos/eczema-hand-16.jpg']`
- MD5 `aac70870836968ad5e30439f0f430b63` | Classes: `['Acne and Rosacea Photos', 'Cellulitis Impetigo and other Bacterial Infections']` | Kept: `Acne and Rosacea Photos/gram-negative-folliculitis-1.jpg` | Dropped: `['Cellulitis Impetigo and other Bacterial Infections/Folliculitis-Gram-Negative-1.jpg']`
- MD5 `8ed159f302c7532cdd88b8892ee4d260` | Classes: `['Acne and Rosacea Photos', 'Light Diseases and Disorders of Pigmentation']` | Kept: `Acne and Rosacea Photos/milia-10.jpg` | Dropped: `['Acne and Rosacea Photos/milia-9.jpg', 'Light Diseases and Disorders of Pigmentation/milia-10.jpg', 'Light Diseases and Disorders of Pigmentation/milia-9.jpg']`
- MD5 `39a571337bfc13eb0e799edaa2b3f648` | Classes: `['Acne and Rosacea Photos', 'Light Diseases and Disorders of Pigmentation']` | Kept: `Acne and Rosacea Photos/milia-12.jpg` | Dropped: `['Light Diseases and Disorders of Pigmentation/milia-12.jpg']`
- MD5 `896d1a3ff9c7a6c4deffa17f5156d457` | Classes: `['Acne and Rosacea Photos', 'Light Diseases and Disorders of Pigmentation']` | Kept: `Acne and Rosacea Photos/milia-13.jpg` | Dropped: `['Light Diseases and Disorders of Pigmentation/milia-13.jpg']`
- MD5 `b05b339799e4c164520a654a38f9005e` | Classes: `['Acne and Rosacea Photos', 'Light Diseases and Disorders of Pigmentation']` | Kept: `Acne and Rosacea Photos/milia-15.jpg` | Dropped: `['Light Diseases and Disorders of Pigmentation/milia-15.jpg']`
- MD5 `067ff2e6c983e42a5d342e6fc628d0e3` | Classes: `['Acne and Rosacea Photos', 'Light Diseases and Disorders of Pigmentation']` | Kept: `Acne and Rosacea Photos/milia-16.jpg` | Dropped: `['Light Diseases and Disorders of Pigmentation/milia-16.jpg']`
- MD5 `cc0bf3e3d148ce819c611f7d0f773610` | Classes: `['Acne and Rosacea Photos', 'Light Diseases and Disorders of Pigmentation']` | Kept: `Acne and Rosacea Photos/milia-17.jpg` | Dropped: `['Light Diseases and Disorders of Pigmentation/milia-17.jpg']`
- MD5 `2fdec9095488b2655fe0e64791db8438` | Classes: `['Acne and Rosacea Photos', 'Light Diseases and Disorders of Pigmentation']` | Kept: `Acne and Rosacea Photos/milia-5.jpg` | Dropped: `['Light Diseases and Disorders of Pigmentation/milia-5.jpg']`
- MD5 `cb2a4e832868af1bd4077561f2e23d76` | Classes: `['Acne and Rosacea Photos', 'Light Diseases and Disorders of Pigmentation']` | Kept: `Acne and Rosacea Photos/milia-6.jpg` | Dropped: `['Light Diseases and Disorders of Pigmentation/milia-6.jpg']`
- MD5 `18ea28a9fd8b905cb27b6c73aa5ef7f3` | Classes: `['Acne and Rosacea Photos', 'Light Diseases and Disorders of Pigmentation']` | Kept: `Acne and Rosacea Photos/milia-8.jpg` | Dropped: `['Light Diseases and Disorders of Pigmentation/milia-8.jpg']`
- MD5 `c7f61771f23cbf8b8b4ed400bde9fb24` | Classes: `['Acne and Rosacea Photos', 'Exanthems and Drug Eruptions']` | Kept: `Acne and Rosacea Photos/minocycline-pigmentation-12.jpg` | Dropped: `['Exanthems and Drug Eruptions/minocycline-pigmentation-12.jpg']`
- MD5 `f7d29310e3e665c0e0d2e52d9d5f91cc` | Classes: `['Acne and Rosacea Photos', 'Exanthems and Drug Eruptions']` | Kept: `Acne and Rosacea Photos/minocycline-pigmentation-2.jpg` | Dropped: `['Exanthems and Drug Eruptions/minocycline-pigmentation-2.jpg']`
- MD5 `7f39287c2242428739c7b3e9a2913902` | Classes: `['Acne and Rosacea Photos', 'Exanthems and Drug Eruptions']` | Kept: `Acne and Rosacea Photos/minocycline-pigmentation-4.jpg` | Dropped: `['Exanthems and Drug Eruptions/minocycline-pigmentation-4.jpg']`
- MD5 `7692c4f4c5ad7884fc47e2d0fd55dce9` | Classes: `['Acne and Rosacea Photos', 'Exanthems and Drug Eruptions']` | Kept: `Acne and Rosacea Photos/minocycline-pigmentation-8.jpg` | Dropped: `['Exanthems and Drug Eruptions/minocycline-pigmentation-8.jpg']`
- MD5 `3f2a0165b502bedee85a73f0391b0b55` | Classes: `['Acne and Rosacea Photos', 'Exanthems and Drug Eruptions']` | Kept: `Acne and Rosacea Photos/minocycline-pigmentation-9.jpg` | Dropped: `['Exanthems and Drug Eruptions/minocycline-pigmentation-9.jpg']`
- MD5 `404bd70d5423ef71acb97bafb68c32fe` | Classes: `['Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions', 'Seborrheic Keratoses and other Benign Tumors']` | Kept: `Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions/follicular-mucinosis-1.jpg` | Dropped: `['Seborrheic Keratoses and other Benign Tumors/follicular-mucinosis-1.jpg']`
- MD5 `77550114da0a0a6bf7c660141141cf8c` | Classes: `['Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions', 'Seborrheic Keratoses and other Benign Tumors']` | Kept: `Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions/follicular-mucinosis-2.jpg` | Dropped: `['Seborrheic Keratoses and other Benign Tumors/follicular-mucinosis-2.jpg']`
- MD5 `c36e51a5b90dc591e82de8bfc19f4a46` | Classes: `['Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions', 'Seborrheic Keratoses and other Benign Tumors']` | Kept: `Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions/follicular-mucinosis-3.jpg` | Dropped: `['Seborrheic Keratoses and other Benign Tumors/follicular-mucinosis-3.jpg']`
- MD5 `91c515452e1b7169867c7c5618fd7ac4` | Classes: `['Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions', 'Seborrheic Keratoses and other Benign Tumors']` | Kept: `Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions/follicular-mucinosis-4.jpg` | Dropped: `['Seborrheic Keratoses and other Benign Tumors/follicular-mucinosis-4.jpg']`
- MD5 `4b4e3348aa1514417288c059c93377ac` | Classes: `['Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions', 'Seborrheic Keratoses and other Benign Tumors']` | Kept: `Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions/follicular-mucinosis-5.jpg` | Dropped: `['Seborrheic Keratoses and other Benign Tumors/follicular-mucinosis-5.jpg']`
- MD5 `4c0990a4783229b27e16d2fdb562b127` | Classes: `['Atopic Dermatitis Photos', 'Eczema Photos']` | Kept: `Atopic Dermatitis Photos/03DermatitisLids.jpg` | Dropped: `['Eczema Photos/03DermatitisLids.jpg']`
- MD5 `a5ecb627f52defbc21f3c7a12b52d49b` | Classes: `['Atopic Dermatitis Photos', 'Eczema Photos']` | Kept: `Atopic Dermatitis Photos/03Eczema0310.jpg` | Dropped: `['Eczema Photos/eczema-areola-3.jpg']`
- MD5 `8d5ced7429e51989c930c2b6997d09b6` | Classes: `['Atopic Dermatitis Photos', 'Eczema Photos']` | Kept: `Atopic Dermatitis Photos/03EczemaAreolae021223.jpg` | Dropped: `['Eczema Photos/eczema-areola-10.jpg']`
- MD5 `3a48fa7a991793df134afff5b508af12` | Classes: `['Atopic Dermatitis Photos', 'Eczema Photos']` | Kept: `Atopic Dermatitis Photos/05ATopicAreola.jpg` | Dropped: `['Eczema Photos/eczema-areola-14.jpg']`
- MD5 `7f35222fe46863a152890cfecb23b37f` | Classes: `['Atopic Dermatitis Photos', 'Eczema Photos']` | Kept: `Atopic Dermatitis Photos/05AtopicAreola23.jpg` | Dropped: `['Eczema Photos/eczema-areola-16.jpg']`
- MD5 `a7ba9e45e1f37bd98f3f8e66e069479b` | Classes: `['Atopic Dermatitis Photos', 'Eczema Photos']` | Kept: `Atopic Dermatitis Photos/05AtopicAreola3.jpg` | Dropped: `['Eczema Photos/eczema-areola-17.jpg']`
- MD5 `ed30407572bc56caf1c45b7d7db8c48d` | Classes: `['Atopic Dermatitis Photos', 'Eczema Photos']` | Kept: `Atopic Dermatitis Photos/05hyperkeratosis02010.jpg` | Dropped: `['Eczema Photos/05hyperkeratosis02010.jpg']`
- MD5 `2af010c5a8b9343e980eb3f14236a493` | Classes: `['Atopic Dermatitis Photos', 'Eczema Photos']` | Kept: `Atopic Dermatitis Photos/20Hyperkeratosis0331.jpg` | Dropped: `['Eczema Photos/eczema-hyperkeratotic-1.jpg']`
- MD5 `4dea14428f114a1dee2eeb5c8197b1c7` | Classes: `['Cellulitis Impetigo and other Bacterial Infections', 'Tinea Ringworm Candidiasis and other Fungal Infections']` | Kept: `Cellulitis Impetigo and other Bacterial Infections/pitted-keratolysis-1.jpg` | Dropped: `['Tinea Ringworm Candidiasis and other Fungal Infections/pitted-keratolysis-1.jpg']`
- MD5 `e58455eebfb8db345312b3516cce10bc` | Classes: `['Cellulitis Impetigo and other Bacterial Infections', 'Tinea Ringworm Candidiasis and other Fungal Infections']` | Kept: `Cellulitis Impetigo and other Bacterial Infections/pitted-keratolysis-7.jpg` | Dropped: `['Tinea Ringworm Candidiasis and other Fungal Infections/pitted-keratolysis-7.jpg']`
- MD5 `7d08714f345e04144ff664af12fe989a` | Classes: `['Eczema Photos', 'Tinea Ringworm Candidiasis and other Fungal Infections']` | Kept: `Eczema Photos/diaper-rash-1.jpg` | Dropped: `['Tinea Ringworm Candidiasis and other Fungal Infections/candidiasis-diaper-8.jpg']`
- MD5 `ffd7f21ff1a6ca0dbf9b6e87ef16d237` | Classes: `['Eczema Photos', 'Tinea Ringworm Candidiasis and other Fungal Infections']` | Kept: `Eczema Photos/diaper-rash-2.jpg` | Dropped: `['Tinea Ringworm Candidiasis and other Fungal Infections/candidiasis-diaper-9.jpg']`
- MD5 `f7dd459abdf73c51b04c00bc1a8006a7` | Classes: `['Eczema Photos', 'Nail Fungus and other Nail Disease']` | Kept: `Eczema Photos/eczema-fingertips-62.jpg` | Dropped: `['Eczema Photos/fissure-10.jpg', 'Nail Fungus and other Nail Disease/fissure-10.jpg']`
- MD5 `94fa49265e1f334ba2f4ab4ef00baf42` | Classes: `['Eczema Photos', 'Nail Fungus and other Nail Disease']` | Kept: `Eczema Photos/fissure-11.jpg` | Dropped: `['Nail Fungus and other Nail Disease/fissure-11.jpg']`
- MD5 `716dd5a971c8e4c1647316dac549c55d` | Classes: `['Eczema Photos', 'Nail Fungus and other Nail Disease']` | Kept: `Eczema Photos/fissure-3.jpg` | Dropped: `['Nail Fungus and other Nail Disease/fissure-3.jpg']`
- MD5 `9b428430585e045b50cff70e342b6d07` | Classes: `['Eczema Photos', 'Tinea Ringworm Candidiasis and other Fungal Infections']` | Kept: `Eczema Photos/id-reaction-2.jpg` | Dropped: `['Tinea Ringworm Candidiasis and other Fungal Infections/id-reaction-2.jpg']`
- MD5 `dbd65610fab33409ac349be7859fedf5` | Classes: `['Eczema Photos', 'Tinea Ringworm Candidiasis and other Fungal Infections']` | Kept: `Eczema Photos/id-reaction-3.jpg` | Dropped: `['Tinea Ringworm Candidiasis and other Fungal Infections/id-reaction-3.jpg']`
- MD5 `4b4e85bc97a9e416e3b679c3ccef4ade` | Classes: `['Eczema Photos', 'Tinea Ringworm Candidiasis and other Fungal Infections']` | Kept: `Eczema Photos/id-reaction-4.jpg` | Dropped: `['Tinea Ringworm Candidiasis and other Fungal Infections/id-reaction-4.jpg']`
- MD5 `43a335329d3a2e0edc26d3eeed9451ad` | Classes: `['Eczema Photos', 'Seborrheic Keratoses and other Benign Tumors']` | Kept: `Eczema Photos/knuckle-pads-1.jpg` | Dropped: `['Seborrheic Keratoses and other Benign Tumors/knuckle-pads-1.jpg']`
- MD5 `2187468b7cbae2e38f2012f51df5fa27` | Classes: `['Exanthems and Drug Eruptions', 'Psoriasis pictures Lichen Planus and related diseases']` | Kept: `Exanthems and Drug Eruptions/drug-lichenoid-eruption-10.jpg` | Dropped: `['Psoriasis pictures Lichen Planus and related diseases/Lichen-Planus-Drug-10.jpg']`
- MD5 `2fd0ddc1954716f161b0dee062dc5698` | Classes: `['Exanthems and Drug Eruptions', 'Psoriasis pictures Lichen Planus and related diseases']` | Kept: `Exanthems and Drug Eruptions/drug-lichenoid-eruption-11.jpg` | Dropped: `['Psoriasis pictures Lichen Planus and related diseases/Lichen-Planus-Drug-11.jpg']`
- MD5 `49d7debb72e33c4178ea2c0a4afa0075` | Classes: `['Exanthems and Drug Eruptions', 'Psoriasis pictures Lichen Planus and related diseases']` | Kept: `Exanthems and Drug Eruptions/drug-lichenoid-eruption-12.jpg` | Dropped: `['Psoriasis pictures Lichen Planus and related diseases/Lichen-Planus-Drug-12.jpg']`
- MD5 `e2d45af2f80561362a354703ed7643b0` | Classes: `['Exanthems and Drug Eruptions', 'Psoriasis pictures Lichen Planus and related diseases']` | Kept: `Exanthems and Drug Eruptions/drug-lichenoid-eruption-13.jpg` | Dropped: `['Psoriasis pictures Lichen Planus and related diseases/Lichen-Planus-Drug-16.jpg']`
- MD5 `61fdbc8af9c804669366650393390564` | Classes: `['Exanthems and Drug Eruptions', 'Psoriasis pictures Lichen Planus and related diseases']` | Kept: `Exanthems and Drug Eruptions/drug-lichenoid-eruption-14.jpg` | Dropped: `['Psoriasis pictures Lichen Planus and related diseases/Lichen-Planus-Drug-17.jpg']`
- MD5 `b867d610ec3a8111ee8fa10411626297` | Classes: `['Exanthems and Drug Eruptions', 'Psoriasis pictures Lichen Planus and related diseases']` | Kept: `Exanthems and Drug Eruptions/drug-lichenoid-eruption-2.jpg` | Dropped: `['Psoriasis pictures Lichen Planus and related diseases/Lichen-Planus-Drug-2.jpg']`
- MD5 `ccb2fa564ee3d3e687ad38e3301fca46` | Classes: `['Exanthems and Drug Eruptions', 'Psoriasis pictures Lichen Planus and related diseases']` | Kept: `Exanthems and Drug Eruptions/drug-lichenoid-eruption-3.jpg` | Dropped: `['Psoriasis pictures Lichen Planus and related diseases/Lichen-Planus-Drug-3.jpg']`
- MD5 `704845a4e540f2274c8631ab5b2bf7cf` | Classes: `['Exanthems and Drug Eruptions', 'Psoriasis pictures Lichen Planus and related diseases']` | Kept: `Exanthems and Drug Eruptions/drug-lichenoid-eruption-4.jpg` | Dropped: `['Psoriasis pictures Lichen Planus and related diseases/Lichen-Planus-Drug-4.jpg']`
