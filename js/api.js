/* ============================================================
   TholNalam – api.js
   Flask backend integration layer
   ============================================================ */

const API = (() => {
  /* ── Configuration ── */
  const BASE_URL = '';           // same origin; set to 'http://localhost:5000' for dev
  const PREDICT_ENDPOINT = `${BASE_URL}/api/predict`;
  const TIMEOUT_MS = 60000;      // 60 s

  /* ── State ── */
  let _currentController = null;

  /* ── Helpers ── */
  function abortPrevious() {
    if (_currentController) { _currentController.abort(); }
    _currentController = new AbortController();
    return _currentController;
  }

  function withTimeout(promise, ms) {
    const timeout = new Promise((_, reject) =>
      setTimeout(() => reject(new Error('Request timed out. Please try again.')), ms)
    );
    return Promise.race([promise, timeout]);
  }

  /* ── Predict ── */
  async function predict(imageFile, onProgress) {
    const controller = abortPrevious();
    const signal = controller.signal;

    // Build FormData
    const formData = new FormData();
    formData.append('image', imageFile);

    // Optional progress simulation while request is in-flight
    let progressInterval = null;
    if (typeof onProgress === 'function') {
      let pct = 0;
      progressInterval = setInterval(() => {
        pct = Math.min(pct + Math.random() * 12, 85);
        onProgress(Math.round(pct));
      }, 400);
    }

    try {
      const fetchPromise = fetch(PREDICT_ENDPOINT, {
        method: 'POST',
        body: formData,
        signal,
        // Do NOT set Content-Type; browser sets multipart boundary automatically
      });

      const response = await withTimeout(fetchPromise, TIMEOUT_MS);
      clearInterval(progressInterval);
      if (typeof onProgress === 'function') onProgress(100);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new APIError(
          errorData.error || `Server responded with ${response.status}`,
          response.status,
          errorData
        );
      }

      const data = await response.json();

      // Validate response shape
      if (!data.success) {
        throw new APIError(data.error || 'The model returned an unsuccessful response.', 422, data);
      }
      if (typeof data.confidence !== 'number') {
        throw new APIError('Unexpected response format from server.', 500, data);
      }

      return normalizeResponse(data);

    } catch (err) {
      clearInterval(progressInterval);
      if (err.name === 'AbortError') {
        throw new APIError('Request was cancelled.', 0, {});
      }
      if (err instanceof APIError) throw err;
      // Network or fetch error
      throw new APIError(
        'Could not reach the analysis server. Please check your connection and try again.',
        0,
        { originalError: err.message }
      );
    }
  }

  /* ── Normalize / sanitize API response ── */
  function normalizeResponse(raw) {
    return {
      success: true,
      predictedClass: String(raw.predicted_class || '').trim(),
      confidence: Number(raw.confidence) || 0,
      topPredictions: Array.isArray(raw.top_predictions)
        ? raw.top_predictions.slice(0, 3).map(p => ({
            className: String(p.class || p.class_name || '').trim(),
            confidence: Number(p.confidence) || 0,
          }))
        : [],
      raw,
    };
  }

  /* ── Custom Error Class ── */
  class APIError extends Error {
    constructor(message, status, data) {
      super(message);
      this.name    = 'APIError';
      this.status  = status;
      this.data    = data;
    }
  }

  /* ── Health Check ── */
  async function healthCheck() {
    try {
      const res = await fetch(`${BASE_URL}/api/health`, { method: 'GET' });
      return res.ok;
    } catch { return false; }
  }

  /* ── Cancel any in-flight request ── */
  function cancel() {
    if (_currentController) { _currentController.abort(); }
  }

  return { predict, healthCheck, cancel, APIError };
})();

window.API = API;
