/* ============================================================
   TholNalam – main.js
   Entry point – bootstraps all shared modules
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  ThemeManager.init();
  Navigation.init();
  Toast.init();
});

/* ============================================================
   Toast Notification System (global)
   ============================================================ */
const Toast = (() => {
  let container = null;

  function init() {
    container = document.createElement('div');
    container.className = 'toast-container';
    container.setAttribute('role', 'alert');
    container.setAttribute('aria-live', 'polite');
    document.body.appendChild(container);
  }

  function show(message, type = 'info', duration = 4000) {
    if (!container) init();
    const toast = document.createElement('div');
    toast.className = `toast toast--${type}`;

    const icon = type === 'success' ? '✓' : type === 'error' ? '✕' : 'ℹ';
    toast.innerHTML = `
      <span style="font-size:1.1rem;font-weight:700;flex-shrink:0">${icon}</span>
      <span>${message}</span>
      <button onclick="this.closest('.toast').remove()" style="margin-left:auto;opacity:.5;font-size:1rem;line-height:1;padding:2px 4px;" aria-label="Dismiss">×</button>
    `;
    container.appendChild(toast);

    setTimeout(() => {
      toast.classList.add('hiding');
      setTimeout(() => toast.remove(), 300);
    }, duration);
  }

  return { init, show,
    success: (m, d) => show(m, 'success', d),
    error:   (m, d) => show(m, 'error', d),
    info:    (m, d) => show(m, 'info', d),
  };
})();

window.Toast = Toast;

/* ============================================================
   Utility helpers
   ============================================================ */
const Utils = {
  /* Format confidence 0–1 → "87%" */
  pct: (v) => `${Math.round(v * 100)}%`,

  /* Title-case a class label: "acne_and_rosacea" → "Acne and Rosacea" */
  formatLabel: (str) =>
    str.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()),

  /* Confidence level bucket */
  confidenceLevel: (v) => {
    if (v >= 0.70) return 'high';
    if (v >= 0.40) return 'medium';
    return 'low';
  },

  /* Persist image file across pages via sessionStorage (base64) */
  storeImage(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = e => {
        try {
          sessionStorage.setItem('tholnalam_image_data', e.target.result);
          sessionStorage.setItem('tholnalam_image_name', file.name);
          sessionStorage.setItem('tholnalam_image_type', file.type);
          sessionStorage.setItem('tholnalam_image_size', file.size);
          resolve(e.target.result);
        } catch (err) { reject(err); }
      };
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });
  },

  retrieveImageDataURL() {
    return sessionStorage.getItem('tholnalam_image_data');
  },

  retrieveImageMeta() {
    return {
      name: sessionStorage.getItem('tholnalam_image_name'),
      type: sessionStorage.getItem('tholnalam_image_type'),
      size: parseInt(sessionStorage.getItem('tholnalam_image_size') || '0', 10),
    };
  },

  dataURLtoFile(dataURL, filename) {
    const arr = dataURL.split(',');
    const mime = arr[0].match(/:(.*?);/)[1];
    const bstr = atob(arr[1]);
    let n = bstr.length;
    const u8arr = new Uint8Array(n);
    while (n--) u8arr[n] = bstr.charCodeAt(n);
    return new File([u8arr], filename, { type: mime });
  },

  storeResults(results) {
    sessionStorage.setItem('tholnalam_results', JSON.stringify(results));
  },

  retrieveResults() {
    try { return JSON.parse(sessionStorage.getItem('tholnalam_results') || 'null'); }
    catch { return null; }
  },

  clearSession() {
    ['tholnalam_image_data','tholnalam_image_name','tholnalam_image_type',
     'tholnalam_image_size','tholnalam_results'].forEach(k => sessionStorage.removeItem(k));
  },

  formatFileSize(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1048576) return `${(bytes/1024).toFixed(1)} KB`;
    return `${(bytes/1048576).toFixed(1)} MB`;
  },
};

window.Utils = Utils;
