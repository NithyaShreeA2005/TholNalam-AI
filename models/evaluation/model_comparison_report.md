# TholNalam — Phase 4 Validation Model Comparison

- **Evaluated strictly on**: `val_manifest.json` (`2871` images)
- **Selected Model**: `efficientnet_b0`
- **Selection Rationale**: Selected efficientnet_b0 based on validation Macro F1-score (0.3708 vs 0.3331), validation accuracy (0.3999 vs 0.3602), macro recall (0.4026 vs 0.3637), and validation loss (2.0411 vs 2.1669).

| Model | Val Loss | Val Accuracy | Macro Precision | Macro Recall | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|---:|---:|
| `mobilenet_v2` | 2.1669 | 0.3602 | 0.3354 | 0.3637 | 0.3331 | 0.3562 |
| `efficientnet_b0` | 2.0411 | 0.3999 | 0.3663 | 0.4026 | 0.3708 | 0.3947 |
