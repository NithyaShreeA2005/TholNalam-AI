/* TholNalam - Skin conditions reference gallery, search, filter, and class-to-image mapping */

const SKIN_CONDITIONS = [
  {
    id: 'Acne and Rosacea Photos',
    name: 'Acne and Rosacea',
    category: 'Inflammatory',
    image: 'assets/conditions/acne-and-rosacea.jpg',
    desc: 'Acne involves blocked follicles causing pimples and cysts. Rosacea causes redness mainly on the face.',
  },
  {
    id: 'Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions',
    name: 'Actinic Keratosis & Basal Cell Carcinoma',
    category: 'Malignant',
    image: 'assets/conditions/actinic-keratosis-and-basal-cell-carcinoma.jpg',
    desc: 'Rough scaly patches from sun damage (actinic keratosis) and common skin cancers that require professional evaluation.',
  },
  {
    id: 'Atopic Dermatitis Photos',
    name: 'Atopic Dermatitis',
    category: 'Inflammatory',
    image: 'assets/conditions/atopic-dermatitis.jpg',
    desc: 'A chronic inflammatory skin disease causing itchy, red, dry and cracked skin, commonly known as eczema.',
  },
  {
    id: 'Bullous Disease Photos',
    name: 'Bullous Disease',
    category: 'Blistering',
    image: 'assets/conditions/bullous-disease.jpg',
    desc: 'A group of disorders characterised by large fluid-filled blisters on the skin, often autoimmune in origin.',
  },
  {
    id: 'Cellulitis Impetigo and other Bacterial Infections',
    name: 'Cellulitis & Impetigo',
    category: 'Bacterial',
    image: 'assets/conditions/cellulitis-and-impetigo.jpg',
    desc: 'Bacterial infections of the skin. Cellulitis affects deeper layers; impetigo is highly contagious and superficial.',
  },
  {
    id: 'Eczema Photos',
    name: 'Eczema',
    category: 'Inflammatory',
    image: 'assets/conditions/eczema.jpg',
    desc: 'A group of conditions causing itchy, inflamed and irritated skin patches that vary in severity.',
  },
  {
    id: 'Exanthems and Drug Eruptions',
    name: 'Exanthems & Drug Eruptions',
    category: 'Systemic',
    image: 'assets/conditions/exanthems-and-drug-eruptions.jpg',
    desc: 'Widespread skin rashes caused by viral infections or drug reactions, sometimes indicating serious conditions.',
  },
  {
    id: 'Hair Loss Photos Alopecia and other Hair Diseases',
    name: 'Hair Loss & Alopecia',
    category: 'Hair',
    image: 'assets/conditions/hair-loss-and-alopecia.jpg',
    desc: 'Various conditions leading to thinning or complete hair loss from the scalp or body.',
  },
  {
    id: 'Herpes HPV and other STDs Photos',
    name: 'Herpes, HPV & STD-Related',
    category: 'Viral',
    image: 'assets/conditions/herpes-hpv-and-std-related.jpg',
    desc: 'Viral infections including herpes simplex, HPV-related warts and other sexually transmitted skin conditions.',
  },
  {
    id: 'Light Diseases and Disorders of Pigmentation',
    name: 'Pigmentation Disorders',
    category: 'Pigmentation',
    image: 'assets/conditions/pigmentation-disorders.jpg',
    desc: 'Conditions affecting skin colour, including vitiligo, melasma and hyperpigmentation due to melanin changes.',
  },
  {
    id: 'Lupus and other Connective Tissue diseases',
    name: 'Lupus & Connective Tissue Diseases',
    category: 'Autoimmune',
    image: 'assets/conditions/lupus-and-connective-tissue.jpg',
    desc: 'Autoimmune diseases that can cause distinctive skin rashes, photosensitivity and systemic manifestations.',
  },
  {
    id: 'Melanoma Skin Cancer Nevi and Moles',
    name: 'Melanoma, Nevi & Moles',
    category: 'Malignant',
    image: 'assets/conditions/melanoma-nevi-and-moles.jpg',
    desc: 'Melanoma is an aggressive skin cancer. Nevi are moles that should be monitored for signs of change.',
  },
  {
    id: 'Nail Fungus and other Nail Disease',
    name: 'Nail Fungus & Nail Disease',
    category: 'Nail',
    image: 'assets/conditions/nail-fungus-and-nail-disease.jpg',
    desc: 'Fungal nail infections causing thickening and discolouration, plus psoriatic nail disease and paronychia.',
  },
  {
    id: 'Poison Ivy Photos and other Contact Dermatitis',
    name: 'Contact Dermatitis',
    category: 'Inflammatory',
    image: 'assets/conditions/contact-dermatitis.jpg',
    desc: 'Skin inflammation caused by contact with irritants or allergens, presenting as redness, itching and blistering.',
  },
  {
    id: 'Psoriasis pictures Lichen Planus and related diseases',
    name: 'Psoriasis & Lichen Planus',
    category: 'Inflammatory',
    image: 'assets/conditions/psoriasis-and-lichen-planus.jpg',
    desc: 'Chronic inflammatory conditions causing scaly plaques, redness and flat-topped itchy skin lesions.',
  },
  {
    id: 'Scabies Lyme Disease and other Infestations and Bites',
    name: 'Scabies, Lyme Disease & Bites',
    category: 'Parasitic',
    image: 'assets/conditions/scabies-lyme-and-bites.jpg',
    desc: 'Parasitic infestations and vector-borne diseases causing characteristic skin findings and systemic effects.',
  },
  {
    id: 'Seborrheic Keratoses and other Benign Tumors',
    name: 'Seborrhoeic Keratoses & Benign Tumours',
    category: 'Benign',
    image: 'assets/conditions/seborrheic-keratoses-and-benign-tumors.jpg',
    desc: 'Common benign growths including seborrhoeic keratoses, dermatofibromas and lipomas.',
  },
  {
    id: 'Systemic Disease',
    name: 'Systemic Disease',
    category: 'Systemic',
    image: 'assets/conditions/systemic-disease.jpg',
    desc: 'Skin manifestations of internal diseases affecting multiple organ systems, requiring thorough medical evaluation.',
  },
  {
    id: 'Tinea Ringworm Candidiasis and other Fungal Infections',
    name: 'Tinea, Ringworm & Candidiasis',
    category: 'Fungal',
    image: 'assets/conditions/tinea-ringworm-and-candidiasis.jpg',
    desc: "Common fungal infections of the skin, hair and nails, including ringworm, athlete's foot and oral thrush.",
  },
  {
    id: 'Urticaria Hives',
    name: 'Urticaria (Hives)',
    category: 'Allergic',
    image: 'assets/conditions/urticaria-hives.jpg',
    desc: 'Raised, itchy welts on the skin triggered by allergens, medications, infections or physical stimuli.',
  },
  {
    id: 'Vascular Tumors',
    name: 'Vascular Tumours',
    category: 'Vascular',
    image: 'assets/conditions/vascular-tumors.jpg',
    desc: 'Benign and malignant tumours arising from blood and lymphatic vessels, including haemangiomas.',
  },
  {
    id: 'Vasculitis Photos',
    name: 'Vasculitis',
    category: 'Vascular',
    image: 'assets/conditions/vasculitis.jpg',
    desc: 'Inflammation of blood vessels causing purpura, ulcers and livedo reticularis, often reflecting systemic disease.',
  },
  {
    id: 'Warts Molluscum and other Viral Infections',
    name: 'Warts, Molluscum & Viral Infections',
    category: 'Viral',
    image: 'assets/conditions/warts-molluscum-and-viral.jpg',
    desc: 'Common viral skin infections including HPV-related warts and molluscum contagiosum.',
  },
];

const CONDITION_IMAGE_MAP = Object.fromEntries(
  SKIN_CONDITIONS.map(condition => [condition.id, condition.image])
);
window.CONDITION_IMAGE_MAP = CONDITION_IMAGE_MAP;

const CATEGORIES = ['All', ...new Set(SKIN_CONDITIONS.map(c => c.category))].sort((a, b) =>
  a === 'All' ? -1 : a.localeCompare(b)
);

document.addEventListener('DOMContentLoaded', () => {
  const grid = document.getElementById('conditionsGrid');
  const searchBar = document.getElementById('conditionSearch');
  const filterBar = document.getElementById('filterPills');
  const countEl = document.getElementById('conditionCount');

  if (!grid) return;

  let activeCategory = 'All';
  let searchQuery = '';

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

  searchBar?.addEventListener('input', e => {
    searchQuery = e.target.value.toLowerCase().trim();
    renderGrid();
  });

  function renderGrid() {
    const filtered = SKIN_CONDITIONS.filter(c => {
      const matchCat = activeCategory === 'All' || c.category === activeCategory;
      const matchText =
        !searchQuery ||
        c.name.toLowerCase().includes(searchQuery) ||
        c.desc.toLowerCase().includes(searchQuery) ||
        c.category.toLowerCase().includes(searchQuery);
      return matchCat && matchText;
    });

    if (countEl) {
      countEl.textContent = `Showing ${filtered.length} of ${SKIN_CONDITIONS.length} conditions`;
    }

    if (!filtered.length) {
      grid.innerHTML = `
        <div style="grid-column:1/-1;text-align:center;padding:var(--space-16) 0;color:var(--color-text-muted)">
          <p style="font-size:1rem">No conditions match your search. Try different keywords.</p>
        </div>`;
      return;
    }

    grid.innerHTML = filtered
      .map(
        c => `
      <article class="condition-card" role="listitem" data-condition-id="${c.id}">
        <div class="condition-card__img">
          <img
            class="condition-card__photo"
            src="${c.image}"
            alt="${c.name} clinical reference photograph"
          />
        </div>
        <div class="condition-card__body">
          <div class="condition-card__cat">${c.category}</div>
          <h3 class="condition-card__title">${c.name}</h3>
          <p class="condition-card__desc">${c.desc}</p>
          <div class="condition-card__footer">
            <a href="upload.html" class="btn btn--primary btn--sm btn--full">Analyze Your Skin</a>
          </div>
        </div>
      </article>`
      )
      .join('');

    grid.querySelectorAll('.condition-card__photo').forEach(img => {
      img.addEventListener('error', () => {
        const wrapper = img.closest('.condition-card__img');
        if (!wrapper) return;
        wrapper.innerHTML =
          '<div class="condition-card__fallback" role="img" aria-label="Clinical reference photograph unavailable">Image unavailable</div>';
      });
    });
  }

  renderGrid();
});
