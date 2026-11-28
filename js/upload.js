/* ============================================================
   TholNalam – upload.js
   Drag-and-drop / browse file upload with validation
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  const zone      = document.getElementById('uploadZone');
  const fileInput = document.getElementById('fileInput');
  const browseBtn = document.getElementById('browseBtn');
  const errorBox  = document.getElementById('uploadError');

  if (!zone) return;

  /* ── Accepted types & size ── */
  const ACCEPT_TYPES = ['image/jpeg', 'image/jpg', 'image/png'];
  const MAX_SIZE_MB  = 10;
  const MAX_SIZE_B   = MAX_SIZE_MB * 1024 * 1024;

  /* ── Browse click ── */
  browseBtn?.addEventListener('click', e => {
    e.stopPropagation();
    fileInput.click();
  });
  zone.addEventListener('click', () => fileInput.click());

  /* ── File input change ── */
  fileInput?.addEventListener('change', e => {
    const file = e.target.files[0];
    if (file) handleFile(file);
    fileInput.value = '';   // allow re-selecting same file
  });

  /* ── Drag & Drop ── */
  zone.addEventListener('dragover', e => {
    e.preventDefault();
    zone.classList.add('drag-over');
  });
  zone.addEventListener('dragleave', e => {
    if (!zone.contains(e.relatedTarget)) zone.classList.remove('drag-over');
  });
  zone.addEventListener('drop', e => {
    e.preventDefault();
    zone.classList.remove('drag-over');
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  });

  /* ── Keyboard accessibility ── */
  zone.setAttribute('tabindex', '0');
  zone.setAttribute('role', 'button');
  zone.setAttribute('aria-label', 'Upload skin image');
  zone.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fileInput.click(); }
  });

  /* ── Validate & handle file ── */
  async function handleFile(file) {
    clearError();

    // Type check
    if (!ACCEPT_TYPES.includes(file.type.toLowerCase())) {
      showError('unsupported',
        `"${file.name}" is not a supported format. Please upload a JPG, JPEG or PNG image.`);
      return;
    }
    // Size check
    if (file.size > MAX_SIZE_B) {
      showError('size',
        `The file is ${Utils.formatFileSize(file.size)}, which exceeds the ${MAX_SIZE_MB} MB limit.`);
      return;
    }
    // Minimum size sanity
    if (file.size < 2048) {
      showError('small', 'The image appears to be too small. Please upload a higher-quality photograph.');
      return;
    }

    try {
      await Utils.storeImage(file);
      window.location.href = 'preview.html';
    } catch {
      showError('storage', 'Could not store the image. Please try a smaller file or use a different browser.');
    }
  }

  function showError(type, message) {
    if (!errorBox) { Toast?.error(message); return; }
    errorBox.innerHTML = `
      <div class="disclaimer disclaimer--error" role="alert">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
        <span>${message}</span>
      </div>`;
    errorBox.classList.remove('hidden');
    errorBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  function clearError() {
    if (errorBox) { errorBox.innerHTML = ''; errorBox.classList.add('hidden'); }
  }
});
