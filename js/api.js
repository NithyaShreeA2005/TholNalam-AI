/* TholNalam - FastAPI backend integration layer */

const API = (() => {
  const BASE_URL = 'http://localhost:8000';
  const PREDICT_ENDPOINT = `${BASE_URL}/api/analyze`;
  const EXPLAIN_ENDPOINT = `${BASE_URL}/api/explain`;
  const HEALTH_ENDPOINT = `${BASE_URL}/api/health`;
  const TIMEOUT_MS = 60000;
  const EXPLAIN_TIMEOUT_MS = 25000;

  let _currentController = null;

  function abortPrevious() {
    if (_currentController) {
      _currentController.abort();
    }
    _currentController = new AbortController();
    return _currentController;
  }

  function withTimeout(promise, ms) {
    const timeout = new Promise((_, reject) =>
      setTimeout(() => reject(new Error('Request timed out. Please try again.')), ms)
    );
    return Promise.race([promise, timeout]);
  }

  class APIError extends Error {
    constructor(message, status, data) {
      super(message);
      this.name = 'APIError';
      this.status = status;
      this.data = data;
    }
  }

  async function predict(imageFile, onProgress) {
    const controller = abortPrevious();
    const signal = controller.signal;

    const formData = new FormData();
    formData.append('image', imageFile);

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
      });

      const response = await withTimeout(fetchPromise, TIMEOUT_MS);
      clearInterval(progressInterval);
      if (typeof onProgress === 'function') onProgress(100);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new APIError(
          errorData.error || errorData.detail || `Server responded with ${response.status}`,
          response.status,
          errorData
        );
      }

      const data = await response.json();
      if (!data.success || typeof data.confidence !== 'number') {
        throw new APIError(
          data.error || 'Unexpected response format from server.',
          500,
          data
        );
      }

      return normalizeResponse(data);
    } catch (err) {
      clearInterval(progressInterval);
      if (err.name === 'AbortError') {
        throw new APIError('Request was cancelled.', 0, {});
      }
      if (err instanceof APIError) throw err;
      throw new APIError(
        'Could not reach the analysis server. Please check that the backend is running.',
        0,
        { originalError: err.message }
      );
    }
  }

  function normalizeResponse(raw) {
    const toFraction = v => (Number(v) || 0) / 100;
    const confidencePct = Number(raw.confidence) || 0;
    return {
      success: true,
      predictedClass: String(raw.predicted_class || '').trim(),
      confidence: toFraction(confidencePct),
      confidencePercent: confidencePct,
      confidenceLevel: raw.confidence_level || null,
      isUncertain: Boolean(raw.is_uncertain),
      uncertaintyReason: raw.uncertainty_reason || null,
      modelName: raw.model_name || 'efficientnet_b0',
      disclaimer: raw.disclaimer || '',
      topPredictions: Array.isArray(raw.top_predictions)
        ? raw.top_predictions.slice(0, 3).map(p => ({
            className: String(p.class || p.class_name || '').trim(),
            confidence: toFraction(p.confidence),
            confidencePercent: Number(p.confidence) || 0,
          }))
        : [],
      raw,
    };
  }

  async function explain(payload) {
    const body = {
      predicted_class: payload.predictedClass,
      confidence: Number(payload.confidencePercent ?? (payload.confidence * 100)) || 0,
      is_uncertain: Boolean(payload.isUncertain),
      top_predictions: Array.isArray(payload.topPredictions)
        ? payload.topPredictions.slice(0, 3).map(p => ({
            class_name: p.className,
            confidence: Number(p.confidencePercent ?? (p.confidence * 100)) || 0,
          }))
        : [],
    };

    try {
      const response = await withTimeout(
        fetch(EXPLAIN_ENDPOINT, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body),
        }),
        EXPLAIN_TIMEOUT_MS
      );

      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        return {
          success: false,
          available: false,
          message: data.detail || data.error || `Service unavailable (${response.status}).`,
        };
      }
      return data;
    } catch (err) {
      return {
        success: false,
        available: false,
        message: 'Could not reach the educational explanation service. Core predictions remain valid.',
      };
    }
  }

  async function healthCheck() {
    try {
      const res = await fetch(HEALTH_ENDPOINT, { method: 'GET' });
      if (!res.ok) return false;
      const data = await res.json().catch(() => ({}));
      return data.model_loaded !== false;
    } catch {
      return false;
    }
  }

  function cancel() {
    if (_currentController) {
      _currentController.abort();
    }
  }

  return { predict, explain, healthCheck, cancel, APIError };
})();

window.API = API;
