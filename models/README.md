# TholNalam – Model Files

This directory must contain two files before the FastAPI backend can run inference:

| File | Description |
|------|-------------|
| `dermnet_best.keras` | Trained DermNet 23-class Keras model (VGG19 or MobileNetV2 backbone) |
| `class_indices.json` | JSON mapping of class indices → class names, produced during training |

## How to generate these files

### Option A – Run the training notebook end-to-end

1. Open `skin-detection-dermnet-23class(1).ipynb` in Jupyter or Kaggle.
2. Make sure the DermNet dataset is accessible at the expected path.
3. Run all cells. The notebook will:
   - Save `class_indices.json` in cell §2 (dataset discovery).
   - Train both VGG19 and MobileNetV2 models with early stopping.
   - Save the best model as `models/dermnet_best.keras` in the final cell.
4. Copy both output files into this `models/` directory.

### Option B – Export from an already-trained notebook

If training has already completed and the kernel is still alive, run the following
in a new cell at the bottom of the notebook:

```python
import json, shutil
# Save the model
final_model.save("models/dermnet_best.keras")
print("Model saved.")

# Save class indices (if not already written)
class_info = {
    "class_names": class_names,          # sorted list of 23 folder names
    "class_to_idx": {c: i for i, c in enumerate(class_names)},
    "img_size": [224, 224],
}
with open("models/class_indices.json", "w") as f:
    json.dump(class_info, f, indent=2)
print("Class indices saved.")
```

Alternatively, run `python backend/export_model.py` for step-by-step instructions.

## Expected class names (23 DermNet categories)

The class names are the **sorted folder names** from the DermNet `train/` directory.
They should match the keys used in `js/results.js` (`CONDITIONS_INFO`). Example entries:

```
acne_and_rosacea
actinic_keratosis_basal_cell_carcinoma_and_other_malignant_lesions
atopic_dermatitis
bullous_disease
cellulitis_impetigo_and_other_bacterial_infections
eczema
exanthems_and_drug_eruptions
hair_loss_alopecia_and_other_hair_diseases
herpes_hpv_and_other_stds
light_diseases_and_disorders_of_pigmentation
lupus_and_other_connective_tissue_diseases
melanoma_skin_cancer_nevi_and_moles
nail_fungus_and_other_nail_disease
poison_ivy_photos_and_other_contact_dermatitis
psoriasis_pictures_lichen_planus_and_related_diseases
scabies_lyme_disease_and_other_infestations_and_bites
seborrheic_keratoses_and_other_benign_tumors
systemic_disease
tinea_ringworm_candidiasis_and_other_fungal_infections
urticaria_hives
vascular_tumors
vasculitis_photos
warts_molluscum_and_other_viral_infections
```

> **Note:** The exact names depend on the DermNet dataset version used during training.
> Always use the `class_names` list from `class_indices.json` — never hardcode them.
