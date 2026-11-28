/* ============================================================
   TholNalam – preview.js
   Image preview, replace, remove and confirm
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  const previewImg    = document.getElementById('previewImg');
  const imgName       = document.getElementById('imgName');
  const imgSize       = document.getElementById('imgSize');
  const imgType       = document.getElementById('imgType');
  const replaceBtn    = document.getElementById('replaceBtn');
  const removeBtn     = document.getElementById('removeBtn');
  const confirmBtn    = document.getElementById('confirmBtn');
  const replaceInput  = document.getElementById('replaceInput');
  const noImageState  = document.getElementById('noImageState');
  const previewState  = document.getElementById('previewState');

  /* ── Load stored image ── */
  const dataURL = Utils.retrieveImageDataURL();
  const meta    = Utils.retrieveImageMeta();

  if (!dataURL) {
    // No image – show fallback
    if (previewState) previewState.classList.add('hidden');
    if (noImageState) noImageState.classList.remove('hidden');
    return;
  }

  if (noImageState)  noImageState.classList.add('hidden');
  if (previewState)  previewState.classList.remove('hidden');
  if (previewImg)    previewImg.src = dataURL;
  if (imgName)       imgName.textContent = meta.name || 'skin_image';
  if (imgSize)       imgSize.textContent = Utils.formatFileSize(meta.size);
  if (imgType)       imgType.textContent = (meta.type || '').toUpperCase().replace('IMAGE/', '');

  /* ── Replace image ── */
  replaceBtn?.addEventListener('click', () => replaceInput?.click());
  replaceInput?.addEventListener('change', async e => {
    const file = e.target.files[0];
    if (!file) return;
    const ACCEPT = ['image/jpeg','image/jpg','image/png'];
    if (!ACCEPT.includes(file.type.toLowerCase())) {
      Toast.error('Unsupported file type. Please use JPG or PNG.');
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      Toast.error('File exceeds 10 MB limit.');
      return;
    }
    try {
      await Utils.storeImage(file);
      window.location.reload();
    } catch { Toast.error('Could not load the replacement image.'); }
    replaceInput.value = '';
  });

  /* ── Remove image ── */
  removeBtn?.addEventListener('click', () => {
    Utils.clearSession();
    window.location.href = 'upload.html';
  });

  /* ── Confirm & Analyze ── */
  confirmBtn?.addEventListener('click', () => {
    if (!dataURL) { Toast.error('No image found. Please upload again.'); return; }
    window.location.href = 'analysis.html';
  });
});
