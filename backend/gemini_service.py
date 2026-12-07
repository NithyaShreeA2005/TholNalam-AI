"""
Optional Gemini Free-Tier Educational Explanation Service.

Privacy and safety guarantees:
- Never sends skin photographs, filenames, or personal medical information to Gemini.
- Receives only the TensorFlow predicted category label and minimal score context.
- Never overrides the local classifier, diagnoses the user, or prescribes treatment.
- Never automatically upgrades or falls back to a paid Gemini model.
"""

import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence

from dotenv import dotenv_values
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types

from backend.inference import MEDICAL_DISCLAIMER

log = logging.getLogger("tholnalam.gemini")

BACKEND_DIR = Path(__file__).resolve().parent
DEFAULT_ENV_PATH = BACKEND_DIR / ".env"
DEFAULT_FREE_TIER_MODEL = "gemini-2.5-flash-lite"

SYSTEM_INSTRUCTION = (
    "You are an educational dermatology information assistant for TholNalam. "
    "A separate local image classifier produced a visual category guess. "
    "Provide ONLY general educational information about that category in plain, compassionate language.\n"
    "Strict rules:\n"
    "1. Do NOT diagnose the user or confirm they have the condition.\n"
    "2. Do NOT prescribe medications, dosages, or personalized treatment plans.\n"
    "3. Do NOT override or re-classify the image.\n"
    "4. Do NOT claim the model's confidence score equals disease probability.\n"
    "5. Do NOT invent symptoms or medical history.\n"
    "6. Encourage evaluation by a qualified dermatologist, especially for changing, painful, or malignant-category lesions.\n"
    "Respond strictly as valid JSON matching the requested schema."
)


@dataclass(frozen=True)
class GeminiConfig:
    """Resolved Gemini configuration read from environment and backend/.env."""

    enabled: bool
    api_key: str
    model: str


def load_gemini_config(env_path: Path = DEFAULT_ENV_PATH) -> GeminiConfig:
    """Read Gemini settings without mutating or printing secrets."""
    file_vals = dotenv_values(env_path) if env_path.exists() else {}

    def _get(key: str, default: str = "") -> str:
        env_val = os.environ.get(key)
        if env_val is not None:
            return env_val.strip()
        file_val = file_vals.get(key)
        return file_val.strip() if file_val is not None else default

    enabled_raw = _get("GEMINI_ENABLED", "false").lower()
    enabled = enabled_raw in {"1", "true", "yes", "on"}
    api_key = _get("GEMINI_API_KEY", "")
    model = _get("GEMINI_MODEL", DEFAULT_FREE_TIER_MODEL) or DEFAULT_FREE_TIER_MODEL

    return GeminiConfig(enabled=enabled, api_key=api_key, model=model)


def _is_valid_key(api_key: str) -> bool:
    return bool(api_key) and api_key.lower() not in {"your_key_here", "placeholder", "changeme"}


def _build_prompt(
    predicted_class: str,
    confidence: float,
    is_uncertain: bool,
    top_predictions: Optional[Sequence[dict]],
) -> str:
    alt_names = []
    if top_predictions:
        alt_names = [
            str(p.get("class_name", "")).strip()
            for p in top_predictions
            if p.get("class_name") and str(p.get("class_name")).strip() != predicted_class
        ][:2]

    uncertainty_context = (
        "The local model flagged this prediction as uncertain/low-confidence."
        if is_uncertain
        else "The local model met its validation confidence threshold, though AI output remains non-diagnostic."
    )
    alt_line = (
        f"Other top visual matches considered by the model: {', '.join(alt_names)}."
        if alt_names
        else ""
    )

    return (
        f"Predicted DermNet visual category: {predicted_class}\n"
        f"Model confidence score (not a clinical probability): {confidence:.1f}%\n"
        f"Uncertainty note: {uncertainty_context}\n"
        f"{alt_line}\n\n"
        "Return a JSON object with these exact keys:\n"
        "- overview: 2-3 sentences explaining what this general skin condition category covers.\n"
        "- common_visual_features: 1-2 sentences describing common general visual characteristics.\n"
        "- uncertainty_note: 1-2 sentences explaining why AI visual scores are not a medical diagnosis and what uncertainty means.\n"
        "- when_to_see_doctor: 1-2 sentences advising when to consult a dermatologist.\n"
        "- general_skin_care_tips: array of 3 short, safe, non-prescriptive general skin-care habits."
    )


def _parse_explanation_json(raw_text: str) -> dict:
    """Parse structured JSON text from Gemini and ensure required keys exist."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    parsed = json.loads(cleaned)
    tips = parsed.get("general_skin_care_tips")
    if not isinstance(tips, list) or not tips:
        tips = [
            "Avoid picking, scratching, or applying unprescribed harsh products to the affected skin.",
            "Protect the skin gently with mild cleansers and broad-spectrum sun protection as advised.",
            "Take note of any changes in size, colour, bleeding, or discomfort to share with a clinician.",
        ]

    return {
        "overview": str(parsed.get("overview", "")).strip(),
        "common_visual_features": str(parsed.get("common_visual_features", "")).strip(),
        "uncertainty_note": str(parsed.get("uncertainty_note", "")).strip(),
        "when_to_see_doctor": str(parsed.get("when_to_see_doctor", "")).strip(),
        "general_skin_care_tips": [str(t).strip() for t in tips[:5] if str(t).strip()],
    }


def generate_educational_explanation(
    predicted_class: str,
    confidence: float,
    is_uncertain: bool = False,
    top_predictions: Optional[Sequence[dict]] = None,
    allowed_classes: Optional[Sequence[str]] = None,
    env_path: Path = DEFAULT_ENV_PATH,
    client_factory=None,
) -> dict:
    """
    Generate optional educational explanation via the official Google Gen AI SDK.
    Degrades gracefully if disabled, unconfigured, rate-limited, or unreachable.
    """
    if allowed_classes and predicted_class not in allowed_classes:
        return {
            "success": False,
            "available": False,
            "model_used": None,
            "predicted_class": predicted_class,
            "explanation": None,
            "message": "Unrecognized classification category.",
            "disclaimer": MEDICAL_DISCLAIMER,
        }

    cfg = load_gemini_config(env_path=env_path)

    if not cfg.enabled:
        return {
            "success": True,
            "available": False,
            "model_used": None,
            "predicted_class": predicted_class,
            "explanation": None,
            "message": "Gemini educational explanations are disabled on the server.",
            "disclaimer": MEDICAL_DISCLAIMER,
        }

    if not _is_valid_key(cfg.api_key):
        return {
            "success": True,
            "available": False,
            "model_used": None,
            "predicted_class": predicted_class,
            "explanation": None,
            "message": "Gemini API key is not configured in backend/.env.",
            "disclaimer": MEDICAL_DISCLAIMER,
        }

    prompt = _build_prompt(predicted_class, confidence, is_uncertain, top_predictions)

    try:
        client = (
            client_factory(cfg.api_key)
            if client_factory is not None
            else genai.Client(
                api_key=cfg.api_key,
                http_options=genai_types.HttpOptions(timeout=20000),
            )
        )
        response = client.models.generate_content(
            model=cfg.model,
            contents=prompt,
            config=genai_types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.3,
                max_output_tokens=600,
                response_mime_type="application/json",
            ),
        )
        raw_text = getattr(response, "text", None) or ""
        explanation = _parse_explanation_json(raw_text)
        if not explanation["overview"]:
            raise ValueError("Gemini returned an empty overview.")

        return {
            "success": True,
            "available": True,
            "model_used": cfg.model,
            "predicted_class": predicted_class,
            "explanation": explanation,
            "message": None,
            "disclaimer": MEDICAL_DISCLAIMER,
        }

    except genai_errors.APIError as exc:
        code = getattr(exc, "code", None)
        status_text = str(getattr(exc, "status", "") or "").upper()
        if code in (401, 403) or "PERMISSION_DENIED" in status_text or "UNAUTHENTICATED" in status_text:
            msg = "Gemini authentication failed. Please verify GEMINI_API_KEY in backend/.env."
        elif code == 429 or "RESOURCE_EXHAUSTED" in status_text:
            msg = "Gemini free-tier rate limit or quota reached. Please try again later."
        elif code == 404 or "NOT_FOUND" in status_text:
            msg = f"Configured Gemini model '{cfg.model}' is unavailable to this API project."
        else:
            msg = "Gemini educational service is temporarily unavailable."

        log.warning("Gemini APIError handled gracefully | code=%s status=%s", code, status_text)
        return {
            "success": True,
            "available": False,
            "model_used": cfg.model,
            "predicted_class": predicted_class,
            "explanation": None,
            "message": msg,
            "disclaimer": MEDICAL_DISCLAIMER,
        }

    except Exception as exc:
        log.warning("Gemini explanation fallback triggered | error=%s", type(exc).__name__)
        return {
            "success": True,
            "available": False,
            "model_used": cfg.model,
            "predicted_class": predicted_class,
            "explanation": None,
            "message": "Educational explanation could not be generated right now. Core AI predictions remain unaffected.",
            "disclaimer": MEDICAL_DISCLAIMER,
        }
