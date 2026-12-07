# TholNalam – Skin Intelligence

**TholNalam** is an AI-assisted skin condition image classification web application built across **23 DermNet categories**. It pairs a responsive HTML5/CSS3/Vanilla JavaScript frontend with a local **TensorFlow/Keras** FastAPI inference backend and an optional **Google Gemini** educational explanation service.

> **Medical Disclaimer:** TholNalam is an **educational and informational tool only**. It is **not** a medical diagnostic device, does not provide medical advice or prescriptions, and cannot replace evaluation by a qualified dermatologist.

---

## Features

- **23-Class Local Skin Image Classification:** Runs locally on exported TensorFlow weights (`EfficientNetB0` selected over `MobileNetV2`) without sending skin photographs to external APIs.
- **Validation-Calibrated Uncertainty Detection:** Flags predictions when top-1 confidence falls below `48.56%` or top-2 margin falls below `11.01%` (calibrated on validation data).
- **Top-3 Differential Display:** Shows the top three predicted DermNet categories with confidence bars and educational summaries.
- **Optional Gemini Free-Tier Educational Insight:** On-demand **"Understand this result"** summary via `POST /api/explain`, sending only the predicted category label and non-sensitive score context (never skin photographs or personal medical information).
- **Graceful Offline & Fallback Behavior:** Core classification, top-3 results, uncertainty warnings, and downloadable HTML reports work completely offline; Gemini failures (disabled, missing key, quota exhaustion, auth failure) degrade cleanly without breaking the app.
- **Light & Dark Theme UI:** Preserves the original TholNalam visual identity, illustrations, infographic lightbox, drag-and-drop upload, preview confirmation, and responsive breakpoints.

---

## Technologies Used

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JavaScript (ES6+), Roboto & Open Sans |
| Backend API | Python 3.13.5, FastAPI, Uvicorn, Pydantic |
| Machine Learning | TensorFlow 2.22.0 / Keras 3, scikit-learn, Pillow, NumPy, Matplotlib |
| Optional AI Summary | Google Gen AI SDK (`google-genai`), `python-dotenv` |
| Testing | `pytest`, FastAPI `TestClient`, `httpx` |

---

## System Architecture

```
[Browser Frontend (upload -> preview -> analysis -> results)]
        │                                       │
        │ POST /api/analyze (multipart image)   │ POST /api/explain (JSON label only)
        ▼                                       ▼
[FastAPI Backend (backend/main.py)] ──▶ [backend/gemini_service.py] ──▶ Google Gen AI API
        │                                 (optional, text-only, no images)
        ▼
[backend/model_loader.py + backend/inference.py]
        │  EXIF transpose -> RGB -> 224x224 Bilinear -> EfficientNetB0
        ▼
[models/dermnet_best.keras + models/class_indices.json]
```

---

## Dataset Description & Filtering

- **Dataset:** DermNet (23 skin condition classes) read directly from external `TRAIN` (`15,557` valid `.jpg` images) and `TEST` (`4,002` valid `.jpg` images) directories without duplicating or modifying source images.
- **Leakage Prevention (`training/preprocess.py`):**
  - Excluded **577** TRAIN images whose MD5 hash matched untouched TEST images (`541` unique overlapping MD5 hashes).
  - Deduplicated **628** intra-TRAIN exact MD5 copies across `599` groups (flagging `305` cross-class intra-TRAIN duplicate groups in `models/evaluation/dataset_filtering_report.md`).
  - Stratified 80/20 split (`seed=42`): **11,481** training / **2,871** validation / **4,002** untouched test (`0` MD5 overlap across splits).
  - Balanced class weights (`0.4652` to `3.0071`) computed strictly from the training partition.

---

## Model Training & Evaluation

Two ImageNet-pretrained architectures were trained identically (`batch_size=16`, Stage 1 frozen backbone + Stage 2 gentle fine-tuning at `lr=2e-5` with `BatchNormalization` frozen, `EarlyStopping`, `ModelCheckpoint`, `ReduceLROnPlateau`):

### Validation Comparison (`val_manifest.json`, 2,871 images)

| Model | Val Loss | Val Accuracy | Macro Precision | Macro Recall | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|---:|---:|
| `mobilenet_v2` | 2.1669 | 0.3602 | 0.3354 | 0.3637 | 0.3331 | 0.3562 |
| **`efficientnet_b0`** | **2.0411** | **0.3999** | **0.3663** | **0.4026** | **0.3708** | **0.3947** |

**Selected Model:** `efficientnet_b0` (higher validation Macro F1, Macro Recall, Accuracy, and lower Validation Loss).

### Untouched TEST Evaluation (`test_manifest.json`, 4,002 images — single pass)

- **Test Loss:** `2.1313`
- **Test Accuracy:** `0.3883` (`38.83%`)
- **Macro Precision:** `0.3541` | **Macro Recall:** `0.3875` | **Macro F1:** `0.3562` | **Weighted F1:** `0.3874`
- Full reports, confusion matrices, learning curves, and sample predictions are stored in [`models/evaluation/`](models/evaluation/).

---

## Project Structure

```
tholnalam/
├── backend/
│   ├── __init__.py
│   ├── main.py                ← FastAPI app & lifespan model startup
│   ├── model_loader.py        ← Singleton Keras + class_indices loader
│   ├── inference.py           ← Image validation, preprocessing & uncertainty
│   ├── gemini_service.py      ← Optional free-tier Gemini educational service
│   ├── schemas.py             ← Pydantic request/response schemas
│   ├── requirements.txt       ← Compatible Python package requirements
│   └── .env.example           ← Placeholder environment template
├── training/
│   ├── inspect_dataset.py     ← Phase 1 read-only dataset audit
│   ├── preprocess.py          ← Phase 2 filtering, splitting & preprocessing
│   ├── train.py               ← Phase 3 MobileNetV2 & EfficientNetB0 trainer
│   └── evaluate.py            ← Phases 4–6 comparison, TEST eval & export
├── models/
│   ├── dermnet_best.keras     ← Exported EfficientNetB0 classifier
│   ├── class_indices.json     ← Exact 23-class mapping & uncertainty thresholds
│   ├── checkpoints/           ← Stage 1/2 training checkpoints
│   └── evaluation/            ← Inspection, filtering, comparison & TEST reports
├── tests/
│   ├── test_preprocess.py
│   ├── test_train_smoke.py
│   ├── test_evaluate_smoke.py
│   └── test_backend_and_integration.py
├── css/                       ← style.css, themes.css, responsive.css
├── js/                        ← api.js, upload.js, preview.js, analysis.js, results.js, ...
├── assets/                    ← Original logos, hero illustrations & infographic
└── *.html                     ← 13 static pages
```

---

## Installation (Windows)

### 1. Create and activate the project virtual environment (Python 3.13)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
```

### 2. Configure optional Gemini environment variables

Copy `backend\.env.example` to `backend\.env` and add your Google AI Studio API key:

```env
GEMINI_API_KEY=your_google_ai_studio_key
GEMINI_MODEL=gemini-2.5-flash-lite
GEMINI_ENABLED=true
```

| Variable | Purpose | Default |
|---|---|---|
| `GEMINI_API_KEY` | Google AI Studio free-tier API key | *(empty — disabled safely)* |
| `GEMINI_MODEL` | Verified free-tier Gemini model ID | `gemini-2.5-flash-lite` |
| `GEMINI_ENABLED` | Enable (`true`) or disable (`false`) `/api/explain` | `false` |

> Never commit `backend/.env` or expose `GEMINI_API_KEY` in frontend code.

---

## Running the Application (Windows)

### Start the FastAPI Backend

From the project root (`tholnalam/`):

```powershell
.\.venv\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8000
```

Verify readiness:

```powershell
curl http://127.0.0.1:8000/api/health
```

### Start the Frontend

In a second terminal from `tholnalam/`:

```powershell
python -m http.server 3000
```

Open `http://localhost:3000/index.html` in your browser (configured in `js/api.js` to call `http://localhost:8000`).

---

## API Endpoints

- **`GET /api/health`** — Returns model readiness (`model_loaded`, `model_name`, `classes`) and Gemini availability (`gemini_enabled`, `gemini_model`).
- **`POST /api/analyze`** — Accepts `multipart/form-data` field `image` (JPEG/PNG/BMP, up to 15 MB). Validates file integrity, corrects EXIF orientation, converts to RGB, resizes to `224x224`, runs local TensorFlow inference, and returns `predicted_class`, `confidence` (0–100), `confidence_level`, `is_uncertain`, `uncertainty_reason`, `top_predictions` (top 3), and `disclaimer`.
- **`POST /api/explain`** — Accepts JSON `{ predicted_class, confidence, is_uncertain, top_predictions }` (never images or PII) and returns general educational information plus a medical disclaimer, or a graceful `available: false` message when Gemini is disabled or rate-limited.

---

## Automated Testing

Run the pytest suite inside `.venv`:

```powershell
.\.venv\Scripts\pytest.exe -v tests\test_preprocess.py tests\test_backend_and_integration.py
```

To run the full suite including training and evaluation smoke tests:

```powershell
.\.venv\Scripts\pytest.exe -v
```

---

## Known Limitations

- **Moderate 23-Class Benchmark Accuracy (`38.83%` on untouched TEST):** DermNet contains 23 visually overlapping skin conditions with real-world clinical lighting variance and `6.63:1` class imbalance. Visual pairs such as *Seborrheic Keratoses* vs *Melanoma* and *Psoriasis* vs *Eczema* show substantial confusion.
- **No Clinical Validation:** Benchmark scores do not indicate clinical sensitivity/specificity or diagnostic safety. Always seek qualified medical advice.
- **Image Quality Sensitivity:** Blurry, dark, cropped, or heavily compressed photos increase prediction uncertainty.
