/* ============================================================
   TholNalam – conditions.js
   Skin conditions search, filter and grid rendering
   ============================================================ */

const SKIN_CONDITIONS = [
  { id: 'acne_and_rosacea', name: 'Acne and Rosacea', category: 'Inflammatory', emoji: '🔴',
    desc: 'Acne involves blocked follicles causing pimples and cysts. Rosacea causes redness mainly on the face.' },
  { id: 'actinic_keratosis_basal_cell_carcinoma_and_other_malignant_lesions', name: 'Actinic Keratosis & Basal Cell Carcinoma', category: 'Malignant', emoji: '⚠️',
    desc: 'Rough scaly patches from sun damage (actinic keratosis) and common skin cancers that require professional evaluation.' },
  { id: 'atopic_dermatitis', name: 'Atopic Dermatitis', category: 'Inflammatory', emoji: '🌿',
    desc: 'A chronic inflammatory skin disease causing itchy, red, dry and cracked skin, commonly known as eczema.' },
  { id: 'bullous_disease', name: 'Bullous Disease', category: 'Blistering', emoji: '💧',
    desc: 'A group of disorders characterised by large fluid-filled blisters on the skin, often autoimmune in origin.' },
  { id: 'cellulitis_impetigo_and_other_bacterial_infections', name: 'Cellulitis & Impetigo', category: 'Bacterial', emoji: '🦠',
    desc: 'Bacterial infections of the skin. Cellulitis affects deeper layers; impetigo is highly contagious and superficial.' },
  { id: 'eczema', name: 'Eczema', category: 'Inflammatory', emoji: '🌊',
    desc: 'A group of conditions causing itchy, inflamed and irritated skin patches that vary in severity.' },
  { id: 'exanthems_and_drug_eruptions', name: 'Exanthems & Drug Eruptions', category: 'Systemic', emoji: '💊',
    desc: 'Widespread skin rashes caused by viral infections or drug reactions, sometimes indicating serious conditions.' },
  { id: 'hair_loss_alopecia_and_other_hair_diseases', name: 'Hair Loss & Alopecia', category: 'Hair', emoji: '💇',
    desc: 'Various conditions leading to thinning or complete hair loss from the scalp or body.' },
  { id: 'herpes_hpv_and_other_std_related_skin_conditions', name: 'Herpes, HPV & STD-Related', category: 'Viral', emoji: '🔬',
    desc: 'Viral infections including herpes simplex, HPV-related warts and other sexually transmitted skin conditions.' },
  { id: 'light_diseases_and_disorders_of_pigmentation', name: 'Pigmentation Disorders', category: 'Pigmentation', emoji: '🎨',
    desc: 'Conditions affecting skin colour, including vitiligo, melasma and hyperpigmentation due to melanin changes.' },
  { id: 'lupus_and_other_connective_tissue_diseases', name: 'Lupus & Connective Tissue Diseases', category: 'Autoimmune', emoji: '🛡️',
    desc: 'Autoimmune diseases that can cause distinctive skin rashes, photosensitivity and systemic manifestations.' },
  { id: 'melanoma_skin_cancer_nevi_and_moles', name: 'Melanoma, Nevi & Moles', category: 'Malignant', emoji: '🔭',
    desc: 'Melanoma is an aggressive skin cancer. Nevi are moles that should be monitored for signs of change.' },
  { id: 'nail_fungus_and_other_nail_disease', name: 'Nail Fungus & Nail Disease', category: 'Nail', emoji: '💅',
    desc: 'Fungal nail infections causing thickening and discolouration, plus psoriatic nail disease and paronychia.' },
  { id: 'poison_ivy_and_other_contact_dermatitis', name: 'Contact Dermatitis', category: 'Inflammatory', emoji: '🌿',
    desc: 'Skin inflammation caused by contact with irritants or allergens, presenting as redness, itching and blistering.' },
  { id: 'psoriasis_and_related_diseases', name: 'Psoriasis', category: 'Inflammatory', emoji: '❄️',
    desc: 'A chronic autoimmune condition causing rapid skin cell build-up, resulting in scaly plaques and redness.' },
  { id: 'scabies_lyme_disease_and_other_infestations_and_bites', name: 'Scabies, Lyme Disease & Bites', category: 'Parasitic', emoji: '🐛',
    desc: 'Parasitic infestations and vector-borne diseases causing characteristic skin findings and systemic effects.' },
  { id: 'seborrheic_keratoses_and_other_benign_tumors', name: 'Seborrhoeic Keratoses & Benign Tumours', category: 'Benign', emoji: '🟤',
    desc: 'Common benign growths including seborrhoeic keratoses, dermatofibromas and lipomas.' },
  { id: 'systemic_disease', name: 'Systemic Disease', category: 'Systemic', emoji: '🩺',
    desc: 'Skin manifestations of internal diseases affecting multiple organ systems, requiring thorough medical evaluation.' },
  { id: 'tinea_ringworm_candidiasis_and_other_fungal_infections', name: 'Tinea, Ringworm & Candidiasis', category: 'Fungal', emoji: '🍄',
    desc: 'Common fungal infections of the skin, hair and nails, including ringworm, athlete\'s foot and oral thrush.' },
  { id: 'urticaria_hives', name: 'Urticaria (Hives)', category: 'Allergic', emoji: '🌡️',
    desc: 'Raised, itchy welts on the skin triggered by allergens, medications, infections or physical stimuli.' },
  { id: 'vascular_tumors', name: 'Vascular Tumours', category: 'Vascular', emoji: '🫀',
    desc: 'Benign and malignant tumours arising from blood and lymphatic vessels, including haemangiomas.' },
  { id: 'vasculitis_photos', name: 'Vasculitis', category: 'Vascular', emoji: '🩸',
    desc: 'Inflammation of blood vessels causing purpura, ulcers and livedo reticularis, often reflecting systemic disease.' },
  { id: 'warts_molluscum_and_other_viral_infections', name: 'Warts, Molluscum & Viral Infections', category: 'Viral', emoji: '🦠',
    desc: 'Common viral skin infections including HPV-related warts and molluscum contagiosum.' },
];

const CATEGORIES = ['All', ...new Set(SKIN_CONDITIONS.map(c => c.category))].sort((a,b) => a==='All'?-1:a.localeCompare(b));

document.addEventListener('DOMContentLoaded', () => {
  const grid      = document.getElementById('conditionsGrid');
  const searchBar = document.getElementById('conditionSearch');
  const filterBar = document.getElementById('filterPills');
  const countEl   = document.getElementById('conditionCount');

  if (!grid) return;

  let activeCategory = 'All';
  let searchQuery    = '';

  /* ── Build filter pills ── */
  if (filterBar) {
    CATEGORIES.forEach(cat => {
      const btn = document.createElement('button');
      btn.className = `filter-pill${cat === 'All' ? ' active' : ''}`;
      btn.textContent = cat;
      btn.setAttribute('type', 'button');
      btn.addEventListener('click', () => {
        activeCategory = cat;
        document.querySelectorAll('.filter-pill').forEach(p => p.classList.remove('active'));
        btn.classList.add('active');
        renderGrid();
      });
      filterBar.appendChild(btn);
    });
  }

  /* ── Search ── */
  searchBar?.addEventListener('input', e => {
    searchQuery = e.target.value.toLowerCase().trim();
    renderGrid();
  });

  /* ── Render ── */
  function renderGrid() {
    const filtered = SKIN_CONDITIONS.filter(c => {
      const matchCat  = activeCategory === 'All' || c.category === activeCategory;
      const matchText = !searchQuery ||
        c.name.toLowerCase().includes(searchQuery) ||
        c.desc.toLowerCase().includes(searchQuery) ||
        c.category.toLowerCase().includes(searchQuery);
      return matchCat && matchText;
    });

    if (countEl) countEl.textContent = `Showing ${filtered.length} of ${SKIN_CONDITIONS.length} conditions`;

    if (!filtered.length) {
      grid.innerHTML = `
        <div style="grid-column:1/-1;text-align:center;padding:var(--space-16) 0;color:var(--color-text-muted)">
          <div style="font-size:2.5rem;margin-bottom:12px">🔍</div>
          <p style="font-size:1rem">No conditions match your search. Try different keywords.</p>
        </div>`;
      return;
    }

    grid.innerHTML = filtered.map(c => `
      <div class="condition-card">
        <div class="condition-card__img" role="img" aria-label="${c.name} illustration" style="font-size:3.5rem;height:140px;display:flex;align-items:center;justify-content:center;">
          ${c.emoji}
        </div>
        <div class="condition-card__body">
          <div class="condition-card__cat">${c.category}</div>
          <h3 class="condition-card__title">${c.name}</h3>
          <p class="condition-card__desc">${c.desc}</p>
          <div class="condition-card__footer">
            <a href="upload.html" class="btn btn--primary btn--sm btn--full">Analyze Your Skin</a>
          </div>
        </div>
      </div>`).join('');
  }

  renderGrid();
});
