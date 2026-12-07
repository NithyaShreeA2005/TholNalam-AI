# TholNalam — Phase 5 Final TEST Evaluation Report

- **Selected Model**: `efficientnet_b0`
- **Untouched TEST Samples**: `4002`
- **Test Loss**: `2.1313`
- **Test Accuracy**: `0.3883` (38.83%)
- **Macro Precision**: `0.3541`
- **Macro Recall**: `0.3875`
- **Macro F1-score**: `0.3562`
- **Weighted F1-score**: `0.3874`

## Per-Class Classification Report
```text
                                                                    precision    recall  f1-score   support

                                           Acne and Rosacea Photos       0.53      0.58      0.55       312
Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions       0.55      0.43      0.48       288
                                          Atopic Dermatitis Photos       0.29      0.48      0.36       123
                                            Bullous Disease Photos       0.22      0.30      0.26       113
                Cellulitis Impetigo and other Bacterial Infections       0.15      0.27      0.20        73
                                                     Eczema Photos       0.44      0.33      0.38       309
                                      Exanthems and Drug Eruptions       0.31      0.27      0.29       101
                 Hair Loss Photos Alopecia and other Hair Diseases       0.41      0.73      0.53        60
                                  Herpes HPV and other STDs Photos       0.32      0.51      0.39       102
                      Light Diseases and Disorders of Pigmentation       0.33      0.24      0.28       143
                        Lupus and other Connective Tissue diseases       0.26      0.27      0.26       105
                               Melanoma Skin Cancer Nevi and Moles       0.30      0.61      0.40       116
                                Nail Fungus and other Nail Disease       0.81      0.76      0.79       261
                    Poison Ivy Photos and other Contact Dermatitis       0.10      0.15      0.12        65
             Psoriasis pictures Lichen Planus and related diseases       0.45      0.15      0.23       352
             Scabies Lyme Disease and other Infestations and Bites       0.23      0.31      0.26       108
                      Seborrheic Keratoses and other Benign Tumors       0.46      0.32      0.38       343
                                                  Systemic Disease       0.29      0.26      0.28       152
            Tinea Ringworm Candidiasis and other Fungal Infections       0.39      0.38      0.39       325
                                                   Urticaria Hives       0.21      0.42      0.28        53
                                                   Vascular Tumors       0.32      0.30      0.31       121
                                                 Vasculitis Photos       0.38      0.46      0.41       105
                        Warts Molluscum and other Viral Infections       0.42      0.38      0.39       272

                                                          accuracy                           0.39      4002
                                                         macro avg       0.35      0.39      0.36      4002
                                                      weighted avg       0.41      0.39      0.39      4002

```

## Most Frequently Confused Class Pairs (Test Set)
| Actual Class | Predicted Class | Count |
|---|---|---:|
| `Seborrheic Keratoses and other Benign Tumors` | `Melanoma Skin Cancer Nevi and Moles` | 65 |
| `Psoriasis pictures Lichen Planus and related diseases` | `Eczema Photos` | 40 |
| `Psoriasis pictures Lichen Planus and related diseases` | `Tinea Ringworm Candidiasis and other Fungal Infections` | 40 |
| `Eczema Photos` | `Tinea Ringworm Candidiasis and other Fungal Infections` | 32 |
| `Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions` | `Seborrheic Keratoses and other Benign Tumors` | 29 |
| `Eczema Photos` | `Atopic Dermatitis Photos` | 26 |
| `Seborrheic Keratoses and other Benign Tumors` | `Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions` | 24 |
| `Eczema Photos` | `Warts Molluscum and other Viral Infections` | 21 |
| `Psoriasis pictures Lichen Planus and related diseases` | `Herpes HPV and other STDs Photos` | 21 |
| `Psoriasis pictures Lichen Planus and related diseases` | `Acne and Rosacea Photos` | 19 |
| `Psoriasis pictures Lichen Planus and related diseases` | `Bullous Disease Photos` | 19 |
| `Warts Molluscum and other Viral Infections` | `Herpes HPV and other STDs Photos` | 19 |
| `Acne and Rosacea Photos` | `Tinea Ringworm Candidiasis and other Fungal Infections` | 18 |
| `Seborrheic Keratoses and other Benign Tumors` | `Warts Molluscum and other Viral Infections` | 18 |
| `Tinea Ringworm Candidiasis and other Fungal Infections` | `Acne and Rosacea Photos` | 18 |

> **Clinical Disclaimer:** These results measure benchmark image classification on DermNet and do not represent clinical accuracy or medical validation.
