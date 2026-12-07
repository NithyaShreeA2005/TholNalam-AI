"""Comprehensive automated tests for TholNalam backend, Gemini service, and frontend contract."""

import io
import json
import sys
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient
from google.genai import errors as genai_errors
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.gemini_service import generate_educational_explanation
from backend.inference import assess_uncertainty, validate_and_preprocess_image
from backend.main import app
from backend.model_loader import (
    ModelNotReadyError,
    load_model_bundle,
    reset_model_cache,
)
from training.preprocess import preprocess_pil_image


def _make_image_bytes(fmt: str = "JPEG", size=(120, 120), mode="RGB", color=(180, 110, 95)) -> bytes:
    buf = io.BytesIO()
    img = Image.new(mode, size, color=color)
    img.save(buf, format=fmt)
    data = buf.getvalue()
    # Ensure test image exceeds MIN_UPLOAD_BYTES (512 bytes)
    if len(data) < 600 and fmt in {"PNG", "BMP"}:
        noisy = np.random.default_rng(42).integers(0, 256, size=(size[1], size[0], 3), dtype=np.uint8)
        buf = io.BytesIO()
        Image.fromarray(noisy, mode="RGB").save(buf, format=fmt)
        data = buf.getvalue()
    elif len(data) < 600:
        noisy = np.random.default_rng(42).integers(0, 256, size=(size[1], size[0], 3), dtype=np.uint8)
        buf = io.BytesIO()
        Image.fromarray(noisy, mode="RGB").save(buf, format=fmt, quality=95)
        data = buf.getvalue()
    return data


def test_model_loading_and_class_mapping():
    reset_model_cache()
    bundle = load_model_bundle()
    meta = json.loads((PROJECT_ROOT / "models" / "class_indices.json").read_text(encoding="utf-8"))

    assert bundle.class_names == meta["class_names"]
    assert len(bundle.class_names) == 23
    assert int(bundle.model.output_shape[-1]) == 23
    assert bundle.img_size == (224, 224)
    assert bundle.preprocessing == meta["preprocessing"]


def test_missing_model_files_raises(tmp_path: Path):
    reset_model_cache()
    missing_model = tmp_path / "does_not_exist.keras"
    missing_json = tmp_path / "missing.json"
    try:
        try:
            load_model_bundle(model_path=missing_model, class_json_path=missing_json)
            assert False, "Expected ModelNotReadyError"
        except ModelNotReadyError:
            pass
    finally:
        reset_model_cache()


def test_preprocessing_matches_training_pipeline():
    reset_model_cache()
    bundle = load_model_bundle()
    raw = _make_image_bytes("PNG", size=(150, 90))
    arr_backend = validate_and_preprocess_image(raw, "image/png", bundle)
    with Image.open(io.BytesIO(raw)) as pil_img:
        arr_train = preprocess_pil_image(pil_img, bundle.preprocessing, bundle.img_size)

    assert arr_backend.shape == (1, 224, 224, 3)
    assert np.allclose(arr_backend[0], arr_train, atol=1e-5)


def test_uncertainty_handling():
    reset_model_cache()
    bundle = load_model_bundle()

    lvl_low, unc_low, reason_low = assess_uncertainty(0.30, 0.25, bundle)
    assert lvl_low == "low"
    assert unc_low is True
    assert reason_low is not None

    lvl_margin, unc_margin, reason_margin = assess_uncertainty(0.52, 0.46, bundle)
    assert lvl_margin == "low"
    assert unc_margin is True
    assert "closely scored" in reason_margin

    lvl_high, unc_high, reason_high = assess_uncertainty(0.85, 0.08, bundle)
    assert lvl_high == "high"
    assert unc_high is False
    assert reason_high is None


def test_fastapi_startup_health_and_image_uploads():
    reset_model_cache()
    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        hdata = health.json()
        assert hdata["status"] == "ok"
        assert hdata["model_loaded"] is True
        assert hdata["classes"] == 23

        # Valid JPEG and PNG uploads
        for fname, fmt, mime in [
            ("sample.jpg", "JPEG", "image/jpeg"),
            ("sample.png", "PNG", "image/png"),
        ]:
            img_bytes = _make_image_bytes(fmt, size=(160, 160))
            res = client.post(
                "/api/analyze",
                files={"image": (fname, img_bytes, mime)},
            )
            assert res.status_code == 200
            body = res.json()
            assert body["success"] is True
            assert body["predicted_class"] in load_model_bundle().class_names
            assert isinstance(body["confidence"], float)
            assert 0.0 <= body["confidence"] <= 100.0
            assert body["confidence_level"] in {"high", "medium", "low"}
            assert isinstance(body["is_uncertain"], bool)
            assert len(body["top_predictions"]) == 3
            confs = [p["confidence"] for p in body["top_predictions"]]
            assert confs == sorted(confs, reverse=True)
            assert body["top_predictions"][0]["class"] == body["predicted_class"]
            assert "not a medical diagnostic tool" in body["disclaimer"].lower()

        # Empty file -> 400
        res_empty = client.post("/api/analyze", files={"image": ("empty.jpg", b"", "image/jpeg")})
        assert res_empty.status_code == 400

        # Tiny file -> 400
        res_small = client.post("/api/analyze", files={"image": ("tiny.jpg", b"1234", "image/jpeg")})
        assert res_small.status_code == 400

        # Unsupported MIME -> 415
        res_txt = client.post("/api/analyze", files={"image": ("note.txt", b"hello" * 200, "text/plain")})
        assert res_txt.status_code == 415

        # Unsupported GIF format disguised as image/jpeg -> 415
        gif_bytes = _make_image_bytes("GIF", size=(100, 100))
        res_gif = client.post("/api/analyze", files={"image": ("anim.jpg", gif_bytes, "image/jpeg")})
        assert res_gif.status_code == 415

        # Corrupted JPEG -> 422
        res_corrupt = client.post(
            "/api/analyze",
            files={"image": ("bad.jpg", b"\xff\xd8\xff\xe0corrupted_jpeg_bytes" * 40, "image/jpeg")},
        )
        assert res_corrupt.status_code == 422


def test_gemini_disabled_and_missing_key(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("GEMINI_ENABLED", "false")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    empty_env = tmp_path / ".env"

    res_disabled = generate_educational_explanation(
        predicted_class="Eczema Photos",
        confidence=72.0,
        env_path=empty_env,
    )
    assert res_disabled["success"] is True
    assert res_disabled["available"] is False
    assert "disabled" in res_disabled["message"].lower()

    monkeypatch.setenv("GEMINI_ENABLED", "true")
    res_missing_key = generate_educational_explanation(
        predicted_class="Eczema Photos",
        confidence=72.0,
        env_path=empty_env,
    )
    assert res_missing_key["success"] is True
    assert res_missing_key["available"] is False
    assert "not configured" in res_missing_key["message"].lower()


def test_gemini_success_quota_and_auth_failures(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("GEMINI_ENABLED", "true")
    monkeypatch.setenv("GEMINI_API_KEY", "test-secret-key-should-never-leak")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.5-flash-lite")

    class _FakeResponse:
        text = json.dumps(
            {
                "overview": "Eczema refers to inflammatory skin conditions causing dry, itchy patches.",
                "common_visual_features": "Redness, scaling, and dry patches.",
                "uncertainty_note": "AI scores reflect visual similarity only and are not a diagnosis.",
                "when_to_see_doctor": "Consult a dermatologist for persistent or worsening symptoms.",
                "general_skin_care_tips": [
                    "Use gentle fragrance-free cleansers.",
                    "Moisturize regularly.",
                    "Avoid scratching irritated skin.",
                ],
            }
        )

    class _FakeClientOK:
        class models:
            @staticmethod
            def generate_content(**kwargs):
                assert "Eczema Photos" in kwargs["contents"]
                return _FakeResponse()

    res_ok = generate_educational_explanation(
        predicted_class="Eczema Photos",
        confidence=68.5,
        is_uncertain=False,
        env_path=tmp_path / ".env",
        client_factory=lambda _k: _FakeClientOK(),
    )
    assert res_ok["success"] is True
    assert res_ok["available"] is True
    assert res_ok["model_used"] == "gemini-2.5-flash-lite"
    assert "inflammatory" in res_ok["explanation"]["overview"].lower()

    class _FakeClientQuota:
        class models:
            @staticmethod
            def generate_content(**kwargs):
                raise genai_errors.APIError(
                    429,
                    {"error": {"message": "Quota exceeded", "status": "RESOURCE_EXHAUSTED"}},
                    None,
                )

    res_quota = generate_educational_explanation(
        predicted_class="Eczema Photos",
        confidence=68.5,
        env_path=tmp_path / ".env",
        client_factory=lambda _k: _FakeClientQuota(),
    )
    assert res_quota["success"] is True
    assert res_quota["available"] is False
    assert "rate limit" in res_quota["message"].lower() or "quota" in res_quota["message"].lower()
    assert "test-secret-key-should-never-leak" not in json.dumps(res_quota)

    class _FakeClientAuth:
        class models:
            @staticmethod
            def generate_content(**kwargs):
                raise genai_errors.APIError(
                    401,
                    {"error": {"message": "Invalid API key", "status": "UNAUTHENTICATED"}},
                    None,
                )

    res_auth = generate_educational_explanation(
        predicted_class="Eczema Photos",
        confidence=68.5,
        env_path=tmp_path / ".env",
        client_factory=lambda _k: _FakeClientAuth(),
    )
    assert res_auth["success"] is True
    assert res_auth["available"] is False
    assert "authentication failed" in res_auth["message"].lower()
    assert "test-secret-key-should-never-leak" not in json.dumps(res_auth)


def test_explain_endpoint_graceful_fallback_via_http(monkeypatch):
    monkeypatch.setenv("GEMINI_ENABLED", "false")
    reset_model_cache()
    with TestClient(app) as client:
        res = client.post(
            "/api/explain",
            json={
                "predicted_class": "Eczema Photos",
                "confidence": 65.0,
                "is_uncertain": False,
                "top_predictions": [{"class_name": "Eczema Photos", "confidence": 65.0}],
            },
        )
        assert res.status_code == 200
        data = res.json()
        assert data["success"] is True
        assert data["available"] is False
        assert "not a medical diagnostic tool" in data["disclaimer"].lower()

        bad = client.post(
            "/api/explain",
            json={"predicted_class": "NotARealClass", "confidence": 50.0},
        )
        assert bad.status_code == 400


def test_frontend_contract_and_23_class_coverage():
    api_js = (PROJECT_ROOT / "js" / "api.js").read_text(encoding="utf-8")
    assert "/api/analyze" in api_js
    assert "/api/explain" in api_js
    assert "/api/health" in api_js

    results_html = (PROJECT_ROOT / "results.html").read_text(encoding="utf-8")
    for required_id in (
        'id="predictedCondition"',
        'id="confidenceScore"',
        'id="topPredictions"',
        'id="uncertaintyBanner"',
        'id="understandResultBtn"',
        'id="geminiExplanationBox"',
        'src="js/api.js"',
    ):
        assert required_id in results_html

    results_js = (PROJECT_ROOT / "js" / "results.js").read_text(encoding="utf-8")
    meta = json.loads((PROJECT_ROOT / "models" / "class_indices.json").read_text(encoding="utf-8"))
    for cname in meta["class_names"]:
        assert f"'{cname}'" in results_js


def test_skin_conditions_gallery_assets_and_no_infographic():
    html = (PROJECT_ROOT / "skin-conditions.html").read_text(encoding="utf-8")
    assert "skin-conditions-infographic.jpg" not in html
    assert "infographicLightbox" not in html
    assert 'id="conditionsGrid"' in html
    assert 'id="conditionSearch"' in html
    assert 'id="filterPills"' in html

    # Original infographic asset remains untouched on disk for reference
    assert (PROJECT_ROOT / "assets" / "images" / "skin-conditions-infographic.jpg").exists()

    cond_js = (PROJECT_ROOT / "js" / "conditions.js").read_text(encoding="utf-8")
    assert "emoji" not in cond_js

    meta = json.loads((PROJECT_ROOT / "models" / "class_indices.json").read_text(encoding="utf-8"))
    import re
    ids = re.findall(r"id:\s*'([^']+)'", cond_js)
    imgs = re.findall(r"image:\s*'([^']+)'", cond_js)
    assert ids == meta["class_names"]
    assert len(imgs) == 23
    assert len(set(imgs)) == 23
    for rel_path in imgs:
        p = PROJECT_ROOT / rel_path
        assert p.exists(), f"Missing condition image: {p}"
        with Image.open(p) as im:
            assert im.size[0] >= 400 and im.size[1] >= 250

