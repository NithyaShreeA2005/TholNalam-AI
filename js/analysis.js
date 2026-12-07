/* ============================================================
   TholNalam – analysis.js
   AI processing screen: stages + API call
   ============================================================ */

document.addEventListener('DOMContentLoaded', async () => {
  const stages = [
    { id: 'stage-prep',    label: 'Image preparation' },
    { id: 'stage-extract', label: 'Visual feature extraction' },
    { id: 'stage-classify',label: 'AI classification' },
    { id: 'stage-prepare', label: 'Result preparation' },
  ];

  /* ── Verify we have an image ── */
  const dataURL = Utils.retrieveImageDataURL();
  const meta    = Utils.retrieveImageMeta();

  if (!dataURL) {
    window.location.href = 'upload.html';
    return;
  }

  /* ── Helper: set stage state ── */
  function setStage(index, state) {
    stages.forEach((s, i) => {
      const el = document.getElementById(s.id);
      if (!el) return;
      el.classList.remove('active', 'done');
      if (i < index) el.classList.add('done');
      if (i === index && state === 'active') el.classList.add('active');
    });
  }

  function delay(ms) { return new Promise(r => setTimeout(r, ms)); }

  /* ── Error display ── */
  function handleError(message) {
    const errorDiv = document.getElementById('analysisError');
    if (errorDiv) {
      errorDiv.innerHTML = `
        <div class="disclaimer disclaimer--error">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
          <div>
            <strong>Analysis failed</strong><br>${message}
            <br><a href="upload.html" class="btn btn--sm btn--secondary" style="margin-top:12px;display:inline-flex">Try Again</a>
          </div>
        </div>`;
      errorDiv.classList.remove('hidden');
    }
    document.getElementById('analysisPulse')?.classList.add('hidden');
  }

  /* ── Backend warning banner ── */
  function showBackendWarning() {
    const errorDiv = document.getElementById('analysisError');
    if (errorDiv) {
      errorDiv.innerHTML = `
        <div class="disclaimer disclaimer--error">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
          <div>
            <strong>Backend server not running</strong><br>
            The TholNalam AI backend is not reachable at <code>http://localhost:8000</code>.<br>
            Please start it with:<br>
            <code style="display:block;margin-top:6px;background:rgba(0,0,0,.08);padding:6px 10px;border-radius:6px;font-size:0.85em">cd backend &amp;&amp; uvicorn main:app --port 8000</code>
            <a href="upload.html" class="btn btn--sm btn--secondary" style="margin-top:12px;display:inline-flex">Go Back</a>
          </div>
        </div>`;
      errorDiv.classList.remove('hidden');
    }
    document.getElementById('analysisPulse')?.classList.add('hidden');
  }

  /* ── Run analysis ── */
  async function runAnalysis() {
    // Pre-flight: verify backend is reachable before starting stage animations
    const backendOk = await API.healthCheck();
    if (!backendOk) {
      showBackendWarning();
      return;
    }

    setStage(0, 'active');
    await delay(600);
    setStage(1, 'active');
    await delay(500);
    setStage(2, 'active');

    // Reconstruct File from stored data
    let file;
    try {
      file = Utils.dataURLtoFile(dataURL, meta.name || 'skin_image.jpg');
    } catch {
      handleError('Could not prepare the image for analysis.');
      return;
    }

    let result;
    try {
      result = await API.predict(file);
    } catch (err) {
      // Surface the actual error message – no mock fallback
      const userMsg = err.message || 'Analysis failed. Please try again.';
      handleError(userMsg);
      return;
    }

    setStage(3, 'active');
    await delay(600);
    stages.forEach((_, i) => setStage(i, 'done'));

    Utils.storeResults(result);
    await delay(400);
    window.location.href = 'results.html';
  }

  runAnalysis();
});
