/* TholNalam - Prediction results dashboard and optional educational explanation */

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

const CONDITIONS_INFO = {
  'Acne and Rosacea Photos': {
    category: 'Inflammatory Skin Condition',
    description: 'Acne involves blocked hair follicles and sebaceous glands causing pimples, blackheads and cysts. Rosacea causes redness and visible blood vessels, primarily on the face.',
  },
  'Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions': {
    category: 'Potentially Malignant / Malignant Lesion',
    description: 'Actinic keratosis is a rough, scaly skin patch caused by sun exposure. Basal cell carcinoma is a common form of skin cancer. These lesions require prompt professional dermatological evaluation.',
  },
  'Atopic Dermatitis Photos': {
    category: 'Inflammatory Skin Condition',
    description: 'Atopic dermatitis is a chronic inflammatory condition causing itchy, red, dry and cracked skin. It is often associated with allergies and asthma.',
  },
  'Bullous Disease Photos': {
    category: 'Blistering Skin Disorder',
    description: 'Bullous diseases are characterised by fluid-filled blisters (bullae) on the skin. They may be autoimmune or genetic in origin and require medical assessment.',
  },
  'Cellulitis Impetigo and other Bacterial Infections': {
    category: 'Bacterial Skin Infection',
    description: 'Cellulitis is a painful bacterial skin infection affecting deeper layers. Impetigo is a contagious superficial bacterial infection causing sores. Both require medical assessment.',
  },
  'Eczema Photos': {
    category: 'Inflammatory Skin Condition',
    description: 'Eczema encompasses a group of inflammatory skin conditions causing itchiness, red patches, dry skin and rashes. It can occur at any age and varies in severity.',
  },
  'Exanthems and Drug Eruptions': {
    category: 'Systemic / Drug-Related Skin Reaction',
    description: 'Exanthems are widespread rashes often caused by viral infections or medications. Drug eruptions are skin reactions triggered by medicines and require prompt evaluation.',
  },
  'Hair Loss Photos Alopecia and other Hair Diseases': {
    category: 'Hair and Scalp Disorder',
    description: 'Alopecia encompasses various conditions resulting in hair loss from the scalp or body. Causes range from genetic factors and autoimmune disease to nutritional deficiencies.',
  },
  'Herpes HPV and other STDs Photos': {
    category: 'Viral Skin Infection',
    description: 'Herpes simplex and HPV-related conditions cause characteristic skin lesions that are typically evaluated and managed by healthcare professionals.',
  },
  'Light Diseases and Disorders of Pigmentation': {
    category: 'Pigmentation Disorder',
    description: 'Pigmentation disorders affect the colour of skin due to changes in melanin production, including vitiligo, melasma and hyperpigmentation.',
  },
  'Lupus and other Connective Tissue diseases': {
    category: 'Autoimmune / Connective Tissue Disorder',
    description: 'Lupus and connective tissue diseases can manifest with distinctive skin findings including rashes, photosensitivity and ulceration. Systemic medical evaluation is essential.',
  },
  'Melanoma Skin Cancer Nevi and Moles': {
    category: 'Malignant / Pigmented Lesion',
    description: 'Melanoma is an aggressive form of skin cancer arising from melanocytes. Nevi (moles) are commonly benign but should be monitored for asymmetry, border, colour, diameter or evolving changes.',
  },
  'Nail Fungus and other Nail Disease': {
    category: 'Nail Disorder',
    description: 'Nail fungus (onychomycosis) causes thickened, discoloured, brittle nails. Other nail conditions include psoriatic nail changes and paronychia.',
  },
  'Poison Ivy Photos and other Contact Dermatitis': {
    category: 'Contact Dermatitis',
    description: 'Contact dermatitis is an inflammatory skin reaction caused by direct contact with irritants or allergens, presenting with redness, itching, blistering and swelling.',
  },
  'Psoriasis pictures Lichen Planus and related diseases': {
    category: 'Chronic Inflammatory Skin Disease',
    description: 'Psoriasis is a chronic autoimmune condition causing rapid skin cell build-up, resulting in scaly plaques and redness. Lichen planus presents with flat-topped, itchy skin lesions.',
  },
  'Scabies Lyme Disease and other Infestations and Bites': {
    category: 'Parasitic / Vector-Borne Skin Condition',
    description: 'Scabies is a contagious skin infestation caused by microscopic mites. Insect bites and vector-borne conditions such as Lyme disease require clinical assessment.',
  },
  'Seborrheic Keratoses and other Benign Tumors': {
    category: 'Benign Skin Growth',
    description: 'Seborrhoeic keratoses are benign, waxy or scaly growths that often appear with age. Because some growths can visually resemble malignant lesions, professional examination is recommended.',
  },
  'Systemic Disease': {
    category: 'Systemic Skin Manifestation',
    description: 'Many systemic diseases present with visible skin findings that may indicate underlying conditions affecting internal organ systems. Medical evaluation is important.',
  },
  'Tinea Ringworm Candidiasis and other Fungal Infections': {
    category: 'Fungal Skin Infection',
    description: 'Tinea (ringworm) and candidiasis are common fungal infections affecting the skin, hair and nails.',
  },
  'Urticaria Hives': {
    category: 'Allergic Skin Reaction',
    description: 'Urticaria (hives) is characterised by raised, itchy welts on the skin often triggered by allergens, medications, infections or physical stimuli.',
  },
  'Vascular Tumors': {
    category: 'Vascular Skin Lesion',
    description: 'Vascular tumours arise from blood or lymph vessels, ranging from benign haemangiomas to lesions requiring specialist dermatological assessment.',
  },
  'Vasculitis Photos': {
    category: 'Vascular Inflammation',
    description: 'Vasculitis involves inflammation of blood vessels causing skin findings such as purpura, ulcers and livedo reticularis, and requires medical evaluation.',
  },
  'Warts Molluscum and other Viral Infections': {
    category: 'Viral Skin Infection',
    description: 'Warts are caused by human papillomavirus (HPV). Molluscum contagiosum causes small, dome-shaped bumps.',
  },
};

function lookupConditionInfo(className) {
  if (CONDITIONS_INFO[className]) return CONDITIONS_INFO[className];
  const normalized = String(className || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const matchedKey = Object.keys(CONDITIONS_INFO).find(key => {
    const kNorm = key.toLowerCase().replace(/\b(photos|pictures)\b/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
    const firstWord = normalized.split(' ')[0];
    return kNorm === normalized || (firstWord && kNorm.startsWith(firstWord));
  });
  if (matchedKey) return CONDITIONS_INFO[matchedKey];
  return {
    category: 'DermNet Classification Category',
    description: 'General educational summary for this DermNet skin image category. Please consult a qualified dermatologist for professional evaluation.',
  };
}

document.addEventListener('DOMContentLoaded', () => {
  const results = Utils.retrieveResults();
  const dataURL = Utils.retrieveImageDataURL();
  const meta = Utils.retrieveImageMeta();

  if (!results || !dataURL || !results.predictedClass) {
    window.location.href = 'upload.html';
    return;
  }

  const imgEl = document.getElementById('resultImage');
  if (imgEl) {
    imgEl.src = dataURL;
    imgEl.alt = meta.name || 'Skin image';
  }

  const imgNameEl = document.getElementById('resultImgName');
  if (imgNameEl) imgNameEl.textContent = meta.name || 'Uploaded image';

  if (results.raw?._demo) {
    document.getElementById('demoBadge')?.classList.remove('hidden');
  }

  const level = results.confidenceLevel || Utils.confidenceLevel(results.confidence);
  const isUncertain = Boolean(results.isUncertain || level === 'low');

  document.getElementById('uncertainState')?.classList.add('hidden');
  document.getElementById('mainResults')?.classList.remove('hidden');

  const condLabel = Utils.formatLabel(results.predictedClass);
  const pctValue = Math.round(results.confidence * 100);

  const condEl = document.getElementById('predictedCondition');
  if (condEl) condEl.textContent = condLabel;

  const confScoreEl = document.getElementById('confidenceScore');
  if (confScoreEl) confScoreEl.textContent = `${pctValue}%`;

  const confLabelEl = document.getElementById('confidenceLabel');
  if (confLabelEl) {
    confLabelEl.textContent =
      level === 'high' ? 'High model confidence (non-diagnostic)' :
      level === 'medium' ? 'Moderate model confidence (non-diagnostic)' :
      'Low / uncertain model confidence — review carefully';
  }

  const confBar = document.getElementById('mainConfBar');
  if (confBar) {
    confBar.style.width = `${pctValue}%`;
    confBar.className = `confidence-bar__fill confidence-bar__fill--${level}`;
  }

  const uncertaintyBanner = document.getElementById('uncertaintyBanner');
  if (uncertaintyBanner && isUncertain) {
    const reasonText = results.uncertaintyReason ||
      'Model confidence is low or closely split among top categories. Consider uploading a clearer photo and consult a dermatologist.';
    uncertaintyBanner.innerHTML = `
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
      <div><strong>Uncertain Classification Notice:</strong> ${escapeHtml(reasonText)}</div>`;
    uncertaintyBanner.classList.remove('hidden');
  }

  const condInfo = lookupConditionInfo(results.predictedClass);
  const condDescEl = document.getElementById('conditionDescription');
  if (condDescEl) condDescEl.textContent = condInfo.description;
  const condCatEl = document.getElementById('conditionCategory');
  if (condCatEl) condCatEl.textContent = condInfo.category;

  const topContainer = document.getElementById('topPredictions');
  if (topContainer && Array.isArray(results.topPredictions) && results.topPredictions.length) {
    topContainer.innerHTML = results.topPredictions.map((p, i) => {
      const pct = Math.round(p.confidence * 100);
      const lbl = escapeHtml(Utils.formatLabel(p.className));
      const lvl = Utils.confidenceLevel(p.confidence);
      return `
        <div class="top-prediction-row">
          <span class="top-prediction-name" title="${lbl}">${i + 1}. ${lbl}</span>
          <div style="flex:1;min-width:80px;">
            <div class="confidence-bar">
              <div class="confidence-bar__fill confidence-bar__fill--${lvl}" style="width:${pct}%"></div>
            </div>
          </div>
          <span class="top-prediction-pct">${pct}%</span>
        </div>`;
    }).join('');
  }

  let fetchedExplanation = null;
  const understandBtn = document.getElementById('understandResultBtn');
  const explainBox = document.getElementById('geminiExplanationBox');
  const introText = document.getElementById('geminiIntroText');

  understandBtn?.addEventListener('click', async () => {
    if (!explainBox) return;
    understandBtn.disabled = true;
    understandBtn.textContent = 'Generating…';
    explainBox.classList.remove('hidden');
    explainBox.innerHTML = `<p style="font-size:0.875rem;color:var(--color-text-muted)">Requesting general educational insight for <strong>${escapeHtml(condLabel)}</strong>…</p>`;

    const resp = await API.explain(results);

    if (resp && resp.available && resp.explanation) {
      fetchedExplanation = resp.explanation;
      if (introText) introText.classList.add('hidden');
      understandBtn.textContent = 'Refresh Insight';
      understandBtn.disabled = false;

      const exp = resp.explanation;
      const tipsHtml = Array.isArray(exp.general_skin_care_tips) && exp.general_skin_care_tips.length
        ? `<ul style="margin:6px 0 0 18px;font-size:0.875rem;color:var(--color-text);line-height:1.6">${exp.general_skin_care_tips.map(t => `<li style="list-style:disc;margin-bottom:4px">${escapeHtml(t)}</li>`).join('')}</ul>`
        : '';

      explainBox.innerHTML = `
        <div style="display:flex;flex-direction:column;gap:var(--space-3);font-size:0.875rem;color:var(--color-text);line-height:1.65">
          <div><strong>Overview:</strong> ${escapeHtml(exp.overview)}</div>
          ${exp.common_visual_features ? `<div><strong>Common Visual Characteristics:</strong> ${escapeHtml(exp.common_visual_features)}</div>` : ''}
          ${exp.uncertainty_note ? `<div><strong>Understanding Model Output:</strong> ${escapeHtml(exp.uncertainty_note)}</div>` : ''}
          ${exp.when_to_see_doctor ? `<div><strong>When to Consult a Dermatologist:</strong> ${escapeHtml(exp.when_to_see_doctor)}</div>` : ''}
          ${tipsHtml ? `<div><strong>General Skin-Care Habits:</strong>${tipsHtml}</div>` : ''}
          <p style="font-size:0.75rem;color:var(--color-text-muted);margin-top:4px">
            Educational summary powered by ${escapeHtml(resp.model_used || 'Gemini')} · Not a medical diagnosis.
          </p>
        </div>`;
    } else {
      understandBtn.textContent = 'Try Again';
      understandBtn.disabled = false;
      const fallbackMsg = resp?.message || 'Educational explanation service is currently unavailable.';
      explainBox.innerHTML = `
        <div class="disclaimer disclaimer--warning" role="status">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
          <div><strong>Educational service unavailable:</strong> ${escapeHtml(fallbackMsg)}</div>
        </div>`;
    }
  });

  document.getElementById('analyzeAnotherBtn')?.addEventListener('click', () => {
    Utils.clearSession();
    window.location.href = 'upload.html';
  });

  document.getElementById('downloadReportBtn')?.addEventListener('click', () => {
    generateReport(results, meta, condLabel, pctValue, condInfo, fetchedExplanation);
  });
});

function generateReport(results, meta, condLabel, pctValue, condInfo, explanation) {
  const dateStr = new Date().toLocaleDateString('en-GB', {
    day: '2-digit', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit'
  });
  const topPredHtml = (results.topPredictions || []).map((p, i) =>
    `<tr><td>${i + 1}</td><td>${escapeHtml(Utils.formatLabel(p.className))}</td><td>${Math.round(p.confidence * 100)}%</td></tr>`
  ).join('');

  const expSection = explanation ? `
<h2>Educational Insight</h2>
<p>${escapeHtml(explanation.overview)}</p>
<p><strong>When to see a doctor:</strong> ${escapeHtml(explanation.when_to_see_doctor)}</p>` : '';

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
<p><strong>Report generated:</strong> ${escapeHtml(dateStr)}</p>
<p><strong>Image file:</strong> ${escapeHtml(meta.name || 'Uploaded image')} (${escapeHtml(Utils.formatFileSize(meta.size || 0))})</p>
${results.isUncertain ? `<p><em>Uncertainty Notice: ${escapeHtml(results.uncertaintyReason || 'Low model confidence')}</em></p>` : ''}
<div class="result-box">
  <div style="color:#536780;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:4px">Predicted Condition</div>
  <div class="condition">${escapeHtml(condLabel)}</div>
  <div class="confidence">${pctValue}%</div>
  <div style="color:#536780;font-size:0.875rem">Model Confidence Score (not disease probability)</div>
</div>
<h2>Category</h2>
<p>${escapeHtml(condInfo.category)}</p>
<h2>Educational Information</h2>
<p>${escapeHtml(condInfo.description)}</p>
${expSection}
<h2>Top Predictions</h2>
<table><thead><tr><th>Rank</th><th>Condition</th><th>Confidence</th></tr></thead>
<tbody>${topPredHtml}</tbody></table>
<div class="disclaimer">
  <strong>Medical Disclaimer:</strong> This report is generated by an AI image classification model and is for <strong>informational purposes only</strong>. It is not a medical diagnosis. Always consult a qualified healthcare professional for diagnosis, treatment and medical advice.
</div>
<div class="footer">
  TholNalam – Skin Intelligence &nbsp;|&nbsp; Powered by Local TensorFlow Inference &nbsp;|&nbsp; Not a medical device.
</div>
</body></html>`;

  const blob = new Blob([html], { type: 'text/html' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `TholNalam_Report_${Date.now()}.html`;
  a.click();
  URL.revokeObjectURL(url);
  Toast?.success('Report downloaded successfully.');
}
