# TholNalam – Skin Intelligence

> **AI-powered skin disease image classification website**  
> Final-year engineering project · Python Flask + TensorFlow backend ready

---

## Overview

TholNalam is a professional, responsive medical technology website that provides AI-assisted skin image classification across **23 DermNet categories**. The frontend is built with HTML5, CSS3 and Vanilla JavaScript, and is fully integrated with a Python Flask + TensorFlow backend via a clean REST API.

---

## Project Structure

```
tholnalam/
│
├── index.html              ← Landing page (hero, features, CTA)
├── how-it-works.html       ← Three-step process walkthrough
├── skin-conditions.html    ← 23 conditions with search & filter
├── upload.html             ← Drag-and-drop image upload
├── preview.html            ← Image preview & confirmation
├── analysis.html           ← AI processing screen
├── results.html            ← Prediction results dashboard
├── about.html              ← Mission, vision, technology
├── faq.html                ← Interactive FAQ accordion (10 Qs)
├── contact.html            ← Contact form
├── privacy.html            ← Privacy Policy
├── terms.html              ← Terms & Conditions
├── 404.html                ← 404 error page
│
├── css/
│   ├── style.css           ← Core design system & all components
│   ├── responsive.css      ← Breakpoints: 1440 / 1024 / 768 / 480px
│   └── themes.css          ← Light & dark theme overrides
│
├── js/
│   ├── main.js             ← Bootstrap + Toast system + Utils
│   ├── navigation.js       ← Active links, hamburger, scroll, smooth scroll
│   ├── theme.js            ← Light/dark toggle with localStorage persistence
│   ├── api.js              ← Flask API integration layer
│   ├── upload.js           ← Drag-drop, file validation, sessionStorage
│   ├── preview.js          ← Image preview, replace, remove, confirm
│   ├── analysis.js         ← 4-stage loading + API call + mock fallback
│   ├── results.js          ← Dynamic results rendering + report download
│   ├── conditions.js       ← 23 conditions data, search, filter, grid
│   └── faq.js              ← Accordion behaviour + keyboard navigation
│
└── assets/
    ├── logo/
    │   ├── logo-light.png  ← White/light background logo
    │   └── logo-dark.png   ← Dark background logo
    ├── images/             ← (place any additional images here)
    ├── illustrations/      ← (SVG illustrations)
    └── icons/              ← (additional icons if needed)
```

---

## Features

| Feature | Details |
|---|---|
| Pages | 13 fully implemented HTML pages |
| Conditions | All 23 DermNet class labels with descriptions |
| Upload | Drag-and-drop + browse, JPG/JPEG/PNG, 10 MB limit |
| Validation | File type, file size, minimum size checks |
| Preview | Replace image, remove image, confirm |
| Analysis | 4-stage animated processing screen |
| Results | Confidence score, top-3 predictions, condition info, report download |
| Theme | Light/dark toggle, OS preference detection, localStorage persistence |
| Responsive | Desktop (1440px), Tablet (768px), Mobile (390px) |
| Accessibility | Semantic HTML, ARIA roles, keyboard navigation, focus states |
| API | Flask REST API integration with error handling and fallback demo mode |

---

## Running Locally (Frontend Only)

No build tools required. Open any HTML file directly in your browser:

```bash
# Option 1: Double-click index.html in File Explorer

# Option 2: Use VS Code Live Server extension (recommended)
# Right-click index.html → Open with Live Server

# Option 3: Python simple HTTP server
cd tholnalam
python -m http.server 8080
# Open: http://localhost:8080
```

> **Note:** Without the Flask backend, the analysis screen will run in **demo mode** and return a randomly selected mock result. This is intentional for frontend-only testing.

---

## Flask Backend Integration

### Expected API Endpoint

```
POST /api/predict
Content-Type: multipart/form-data
Field: image (file)
```

### Expected Response Format

```json
{
  "success": true,
  "predicted_class": "acne_and_rosacea",
  "confidence": 0.87,
  "top_predictions": [
    { "class": "acne_and_rosacea",         "confidence": 0.87 },
    { "class": "eczema",                   "confidence": 0.08 },
    { "class": "psoriasis_and_related_diseases", "confidence": 0.05 }
  ]
}
```

### Connecting the Frontend

1. Open `js/api.js`
2. Update `BASE_URL` on line 7:

```javascript
// For local Flask development:
const BASE_URL = 'http://localhost:5000';

// For same-origin deployment (Flask serves both frontend and backend):
const BASE_URL = '';
```

3. Ensure your Flask app enables CORS for local development:

```python
from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app)   # development only

@app.route('/api/predict', methods=['POST'])
def predict():
    image = request.files.get('image')
    # ... run your TensorFlow model ...
    return jsonify({
        "success": True,
        "predicted_class": predicted_label,
        "confidence": float(confidence),
        "top_predictions": [
            {"class": c, "confidence": float(s)}
            for c, s in top3
        ]
    })
```

### Minimal Flask Setup

```bash
pip install flask flask-cors tensorflow pillow numpy
python app.py
```

---

## Class Label Mapping

The frontend expects these exact class labels from your model:

```
acne_and_rosacea
actinic_keratosis_basal_cell_carcinoma_and_other_malignant_lesions
atopic_dermatitis
bullous_disease
cellulitis_impetigo_and_other_bacterial_infections
eczema
exanthems_and_drug_eruptions
hair_loss_alopecia_and_other_hair_diseases
herpes_hpv_and_other_std_related_skin_conditions
light_diseases_and_disorders_of_pigmentation
lupus_and_other_connective_tissue_diseases
melanoma_skin_cancer_nevi_and_moles
nail_fungus_and_other_nail_disease
poison_ivy_and_other_contact_dermatitis
psoriasis_and_related_diseases
scabies_lyme_disease_and_other_infestations_and_bites
seborrheic_keratoses_and_other_benign_tumors
systemic_disease
tinea_ringworm_candidiasis_and_other_fungal_infections
urticaria_hives
vascular_tumors
vasculitis_photos
warts_molluscum_and_other_viral_infections
```

---

## Deployment Notes

### Serving with Flask (Recommended)

Place the `tholnalam/` directory inside your Flask project's `static/` folder (or configure Flask to serve it as a static site) and deploy normally.

### Serving Standalone

Upload the `tholnalam/` directory to any static web host (GitHub Pages, Netlify, Vercel). Point the `BASE_URL` in `api.js` to your deployed Flask backend URL.

---

## Medical Disclaimer

> TholNalam is an AI-assisted educational tool and is **not** a medical diagnostic system. Predictions are generated by a machine-learning model and may contain errors. A high confidence score does not guarantee the presence of any condition. Always consult a qualified dermatologist or healthcare professional for diagnosis, treatment and medical advice.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JavaScript (ES6+) |
| Fonts | Google Fonts – Roboto + Open Sans |
| Icons | Inline SVG |
| Backend (yours) | Python Flask |
| AI Model (yours) | TensorFlow / Keras CNN |
| Dataset | DermNet (23 classes) |

---

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+
- Mobile Safari (iOS 14+)
- Chrome for Android

---

© 2025 TholNalam – Skin Intelligence. For educational purposes only.
