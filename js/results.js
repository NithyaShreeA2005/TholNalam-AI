/* ============================================================
   TholNalam – results.js
   Render prediction results dashboard
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  const results  = Utils.retrieveResults();
  const dataURL  = Utils.retrieveImageDataURL();
  const meta     = Utils.retrieveImageMeta();

  /* ── Redirect if no data ── */
  if (!results || !dataURL) {
    window.location.href = 'upload.html';
    return;
  }

  /* ── Render image ── */
  const imgEl = document.getElementById('resultImage');
  if (imgEl) { imgEl.src = dataURL; imgEl.alt = meta.name || 'Skin image'; }

  const imgNameEl = document.getElementById('resultImgName');
  if (imgNameEl) imgNameEl.textContent = meta.name || 'Uploaded image';

  /* ── Demo badge ── */
  if (results.raw?._demo) {
    document.getElementById('demoBadge')?.classList.remove('hidden');
  }

  /* ── Confidence level ── */
  const level = Utils.confidenceLevel(results.confidence);

  /* ── Low confidence → uncertain state ── */
  if (level === 'low') {
    document.getElementById('uncertainState')?.classList.remove('hidden');
    document.getElementById('mainResults')?.classList.add('hidden');
  } else {
    document.getElementById('uncertainState')?.classList.add('hidden');
    document.getElementById('mainResults')?.classList.remove('hidden');
  }

  /* ── Predicted condition ── */
  const condLabel = Utils.formatLabel(results.predictedClass);
  const pctValue  = Math.round(results.confidence * 100);

  const condEl = document.getElementById('predictedCondition');
  if (condEl) condEl.textContent = condLabel;

  const confScoreEl = document.getElementById('confidenceScore');
  if (confScoreEl) confScoreEl.textContent = `${pctValue}%`;

  const confLabelEl = document.getElementById('confidenceLabel');
  if (confLabelEl) confLabelEl.textContent =
    level === 'high' ? 'High model confidence' :
    level === 'medium' ? 'Moderate model confidence' : 'Low model confidence';

  const confBar = document.getElementById('mainConfBar');
  if (confBar) {
    confBar.style.width = `${pctValue}%`;
    confBar.className = `confidence-bar__fill confidence-bar__fill--${level}`;
  }

  /* ── Condition info lookup ── */
  const condInfo = CONDITIONS_INFO[results.predictedClass] || {
    description: 'Educational information is not available for this classification category.',
    category: 'Skin Condition',
  };
  const condDescEl = document.getElementById('conditionDescription');
  if (condDescEl) condDescEl.textContent = condInfo.description;
  const condCatEl = document.getElementById('conditionCategory');
  if (condCatEl) condCatEl.textContent = condInfo.category;

  /* ── Top predictions ── */
  const topContainer = document.getElementById('topPredictions');
  if (topContainer && results.topPredictions.length) {
    topContainer.innerHTML = results.topPredictions.map((p, i) => {
      const pct   = Math.round(p.confidence * 100);
      const lbl   = Utils.formatLabel(p.className);
      const lvl   = Utils.confidenceLevel(p.confidence);
      return `
        <div class="top-prediction-row">
          <span class="top-prediction-name" title="${lbl}">${i+1}. ${lbl}</span>
          <div style="flex:1;min-width:80px;">
            <div class="confidence-bar">
              <div class="confidence-bar__fill confidence-bar__fill--${lvl}"
                   style="width:${pct}%"></div>
            </div>
          </div>
          <span class="top-prediction-pct">${pct}%</span>
        </div>`;
    }).join('');
  }

  /* ── Analyze Another Image ── */
  document.getElementById('analyzeAnotherBtn')?.addEventListener('click', () => {
    Utils.clearSession();
    window.location.href = 'upload.html';
  });

  /* ── Download Report ── */
  document.getElementById('downloadReportBtn')?.addEventListener('click', () => {
    generateReport(results, meta, condLabel, pctValue, condInfo);
  });
});

/* ── Condition info map ── */
const CONDITIONS_INFO = {
  acne_and_rosacea: {
    category: 'Inflammatory Skin Condition',
    description: 'Acne involves blocked hair follicles and sebaceous glands causing pimples, blackheads and cysts. Rosacea causes redness and visible blood vessels, primarily on the face.',
  },
  actinic_keratosis_basal_cell_carcinoma_and_other_malignant_lesions: {
    category: 'Potentially Malignant / Malignant Lesion',
    description: 'Actinic keratosis is a rough, scaly skin patch caused by sun exposure. Basal cell carcinoma is a common form of skin cancer. These lesions require urgent professional evaluation.',
  },
  atopic_dermatitis: {
    category: 'Inflammatory Skin Condition',
    description: 'Atopic dermatitis (eczema) is a chronic inflammatory condition causing itchy, red, dry and cracked skin. It is often associated with allergies and asthma.',
  },
  bullous_disease: {
    category: 'Blistering Skin Disorder',
    description: 'Bullous diseases are characterised by fluid-filled blisters (bullae) on the skin. They may be autoimmune or genetic in origin and require medical assessment.',
  },
  cellulitis_impetigo_and_other_bacterial_infections: {
    category: 'Bacterial Skin Infection',
    description: 'Cellulitis is a painful bacterial skin infection affecting deeper layers. Impetigo is a highly contagious bacterial infection causing sores. Both require antibiotic treatment.',
  },
  eczema: {
    category: 'Inflammatory Skin Condition',
    description: 'Eczema encompasses a group of inflammatory skin conditions causing itchiness, red patches, dry skin and rashes. It can occur at any age and varies in severity.',
  },
  exanthems_and_drug_eruptions: {
    category: 'Systemic / Drug-Related Skin Reaction',
    description: 'Exanthems are widespread rashes often caused by viral infections or medications. Drug eruptions are skin reactions triggered by medicines and require immediate evaluation.',
  },
  hair_loss_alopecia_and_other_hair_diseases: {
    category: 'Hair and Scalp Disorder',
    description: 'Alopecia encompasses various conditions resulting in hair loss from the scalp or body. Causes range from genetic factors and autoimmune disease to nutritional deficiencies.',
  },
  herpes_hpv_and_other_std_related_skin_conditions: {
    category: 'Viral Skin Infection',
    description: 'Herpes simplex and HPV-related conditions cause characteristic skin lesions. These conditions are managed with antiviral or other targeted treatments.',
  },
  light_diseases_and_disorders_of_pigmentation: {
    category: 'Pigmentation Disorder',
    description: 'Pigmentation disorders affect the colour of skin due to changes in melanin production. Conditions include vitiligo, melasma and hyperpigmentation.',
  },
  lupus_and_other_connective_tissue_diseases: {
    category: 'Autoimmune / Connective Tissue Disorder',
    description: 'Lupus and connective tissue diseases can manifest with distinctive skin findings including rashes, photosensitivity and ulceration. Systemic evaluation is essential.',
  },
  melanoma_skin_cancer_nevi_and_moles: {
    category: 'Malignant / Pigmented Lesion',
    description: 'Melanoma is an aggressive form of skin cancer arising from melanocytes. Nevi (moles) are benign but should be monitored for changes. ABCDE criteria guide evaluation.',
  },
  nail_fungus_and_other_nail_disease: {
    category: 'Nail Disorder',
    description: 'Nail fungus (onychomycosis) causes thickened, discoloured, brittle nails. Other nail diseases include psoriatic nail disease and paronychia.',
  },
  poison_ivy_and_other_contact_dermatitis: {
    category: 'Contact Dermatitis',
    description: 'Contact dermatitis is an inflammatory skin reaction caused by direct contact with irritants or allergens. It presents with redness, itching, blistering and swelling.',
  },
  psoriasis_and_related_diseases: {
    category: 'Chronic Inflammatory Skin Disease',
    description: 'Psoriasis is a chronic autoimmune condition causing rapid skin cell build-up, resulting in scales and red patches. It can also affect joints (psoriatic arthritis).',
  },
  scabies_lyme_disease_and_other_infestations_and_bites: {
    category: 'Parasitic / Vector-Borne Skin Condition',
    description: 'Scabies is a contagious skin infestation caused by microscopic mites. Lyme disease causes a characteristic expanding rash following a tick bite.',
  },
  seborrheic_keratoses_and_other_benign_tumors: {
    category: 'Benign Skin Growth',
    description: 'Seborrhoeic keratoses are benign, waxy, brown growths that appear with age. While harmless, they should be distinguished from malignant lesions by a professional.',
  },
  systemic_disease: {
    category: 'Systemic Skin Manifestation',
    description: 'Many systemic diseases manifest in the skin. Findings may indicate underlying conditions affecting multiple organ systems. Medical evaluation is important.',
  },
  tinea_ringworm_candidiasis_and_other_fungal_infections: {
    category: 'Fungal Skin Infection',
    description: 'Tinea (ringworm) and candidiasis are common fungal infections affecting the skin, hair and nails. They are typically treated with antifungal medications.',
  },
  urticaria_hives: {
    category: 'Allergic Skin Reaction',
    description: 'Urticaria (hives) is characterised by raised, itchy welts on the skin. It is often triggered by allergens, medications, infections or stress.',
  },
  vascular_tumors: {
    category: 'Vascular Skin Lesion',
    description: 'Vascular tumours arise from blood or lymph vessels. These range from benign haemangiomas to rare malignant vascular tumours requiring specialist assessment.',
  },
  vasculitis_photos: {
    category: 'Vascular Inflammation',
    description: 'Vasculitis involves inflammation of blood vessels, which can cause skin findings such as purpura, ulcers and livedo reticularis. It may reflect systemic disease.',
  },
  warts_molluscum_and_other_viral_infections: {
    category: 'Viral Skin Infection',
    description: 'Warts are caused by human papillomavirus (HPV). Molluscum contagiosum causes small, dome-shaped bumps. Most resolve spontaneously or with standard treatment.',
  },
};

/* ── Report Generator ── */
function generateReport(results, meta, condLabel, pctValue, condInfo) {
  const dateStr = new Date().toLocaleDateString('en-GB', {
    day:'2-digit', month:'long', year:'numeric', hour:'2-digit', minute:'2-digit'
  });
  const topPredHtml = results.topPredictions.map((p,i) =>
    `<tr><td>${i+1}</td><td>${Utils.formatLabel(p.className)}</td><td>${Math.round(p.confidence*100)}%</td></tr>`
  ).join('');

  const html = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>TholNalam – Analysis Report</title>
<style>
  body{font-family:Arial,sans-serif;max-width:700px;margin:40px auto;color:#1a1a2e;line-height:1.6;padding:0 20px}
  .header{border-bottom:3px solid #0874CC;padding-bottom:16px;margin-bottom:24px}
  .brand{font-size:1.5rem;font-weight:700;color:#0874CC}
  .tagline{font-size:0.75rem;letter-spacing:0.1em;color:#8AA0B4;text-transform:uppercase}
  h2{color:#102B50;font-size:1.1rem;margin:24px 0 8px}
  .result-box{background:#EAF4FF;border-left:4px solid #0874CC;padding:16px;border-radius:6px;margin:16px 0}
  .condition{font-size:1.5rem;font-weight:700;color:#102B50}
  .confidence{font-size:2rem;font-weight:900;color:#0874CC}
  table{width:100%;border-collapse:collapse;margin-top:8px}
  th,td{padding:10px 12px;text-align:left;border-bottom:1px solid #D6E8F8;font-size:0.9rem}
  th{background:#EAF4FF;font-weight:600;color:#102B50}
  .disclaimer{background:#FFF8E1;border-left:4px solid #F59E0B;padding:14px;border-radius:6px;font-size:0.85rem;margin-top:24px}
  .footer{margin-top:32px;padding-top:16px;border-top:1px solid #D6E8F8;font-size:0.75rem;color:#8AA0B4}
</style>
</head>
<body>
<div class="header">
  <div class="brand">TholNalam</div>
  <div class="tagline">Skin Intelligence – AI Analysis Report</div>
</div>
<p><strong>Report generated:</strong> ${dateStr}</p>
<p><strong>Image file:</strong> ${meta.name || 'Uploaded image'} (${Utils.formatFileSize(meta.size)})</p>
${results.raw?._demo ? '<p><em>⚠️ This report was generated in demo mode without a live backend.</em></p>' : ''}
<div class="result-box">
  <div style="color:#536780;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:4px">Predicted Condition</div>
  <div class="condition">${condLabel}</div>
  <div class="confidence">${pctValue}%</div>
  <div style="color:#536780;font-size:0.875rem">Model Confidence Score</div>
</div>
<h2>Category</h2>
<p>${condInfo.category}</p>
<h2>Educational Information</h2>
<p>${condInfo.description}</p>
<h2>Top Predictions</h2>
<table><thead><tr><th>Rank</th><th>Condition</th><th>Confidence</th></tr></thead>
<tbody>${topPredHtml}</tbody></table>
<h2>Recommended Next Steps</h2>
<ul style="padding-left:20px">
  <li>Consult a qualified dermatologist for professional evaluation and diagnosis.</li>
  <li>Do not self-diagnose or self-medicate based on this AI prediction.</li>
  <li>If your skin condition is worsening, painful or rapidly changing, seek prompt medical attention.</li>
  <li>Bring this report to your healthcare provider for reference if helpful.</li>
</ul>
<div class="disclaimer">
  <strong>Medical Disclaimer:</strong> This report is generated by an AI image classification model and is for <strong>informational purposes only</strong>. It is not a medical diagnosis. The model confidence score does not indicate the probability of disease. Always consult a qualified healthcare professional for diagnosis, treatment and medical advice.
</div>
<div class="footer">
  TholNalam – Skin Intelligence &nbsp;|&nbsp; Powered by AI and the DermNet Dataset &nbsp;|&nbsp; This is not a medical device.
</div>
</body></html>`;

  const blob = new Blob([html], { type: 'text/html' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href     = url;
  a.download = `TholNalam_Report_${Date.now()}.html`;
  a.click();
  URL.revokeObjectURL(url);
  Toast?.success('Report downloaded successfully.');
}
