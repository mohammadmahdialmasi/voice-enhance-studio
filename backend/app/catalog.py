import json
import os
from importlib.util import find_spec
from typing import Any
from urllib.parse import urlparse


LOCAL_MODELS: list[dict[str, Any]] = [
    {
        "id": "inworld-voice-isolator",
        "name": "Inworld Voice Isolator",
        "repo": "inworld/voice-isolator",
        "engine": "inworld",
        "license": "Apache-2.0",
        "languages": "Multilingual",
        "summary": {
            "en": "Multilingual voice isolation for noisy recordings; keeps the foreground speaker.",
            "fa": "جداسازی گفتار چندزبانه از نویز؛ صدای گوینده‌ی اصلی را حفظ می‌کند.",
        },
        "install": "inworld",
        "featured": True,
    },
    {
        "id": "resemble-enhance",
        "name": "Resemble Enhance",
        "repo": "ResembleAI/resemble-enhance",
        "engine": "resemble",
        "license": "MIT",
        "languages": "English-tagged model card",
        "summary": {
            "en": "No language prompt required; the model card tags English training data.",
            "fa": "به انتخاب زبان نیاز ندارد؛ در کارت مدل، داده‌های آموزشی انگلیسی ذکر شده‌اند.",
        },
        "install": "resemble",
        "featured": False,
    },
    {
        "id": "sepformer-dns4",
        "name": "SepFormer DNS-4",
        "repo": "speechbrain/sepformer-dns4-16k-enhancement",
        "engine": "speechbrain",
        "license": "Apache-2.0",
        "languages": "en · de · ru · fr · it · es",
        "summary": {
            "en": "Speech enhancement trained on the DNS-4 challenge dataset.",
            "fa": "بهبود گفتار با مدلی آموزش‌دیده روی مجموعه‌داده‌ی DNS-4.",
        },
        "install": "speechbrain",
        "featured": False,
    },
    {
        "id": "sepformer-wham",
        "name": "SepFormer WHAM!",
        "repo": "speechbrain/sepformer-wham16k-enhancement",
        "engine": "speechbrain",
        "license": "Apache-2.0",
        "languages": "English training data",
        "summary": {
            "en": "A lightweight 16 kHz speech-enhancement checkpoint trained on WHAM! data.",
            "fa": "مدل بهبود گفتار ۱۶ کیلوهرتز آموزش‌دیده با داده‌های WHAM!.",
        },
        "install": "speechbrain",
        "featured": False,
    },
]

INSTALL_EXTRAS = {
    "inworld": "pip install -e \".[inworld]\"",
    "resemble": "pip install -e \".[resemble]\"",
    "speechbrain": "pip install -e \".[speechbrain]\"",
    "endpoint": "Configure a Hugging Face Inference Endpoint in HF_ENDPOINTS.",
}


def _endpoint_models() -> list[dict[str, Any]]:
    raw_endpoints = os.getenv("HF_ENDPOINTS", "[]")
    try:
        endpoints = json.loads(raw_endpoints)
    except json.JSONDecodeError as exc:
        raise RuntimeError("HF_ENDPOINTS must contain a valid JSON array.") from exc
    if not isinstance(endpoints, list):
        raise RuntimeError("HF_ENDPOINTS must contain a JSON array.")

    models = []
    for endpoint in endpoints:
        if not isinstance(endpoint, dict):
            raise RuntimeError("Each HF_ENDPOINTS entry must be a JSON object.")
        for field in ("id", "name", "repo", "url"):
            if not isinstance(endpoint.get(field), str) or not endpoint[field].strip():
                raise RuntimeError(f"Each Hugging Face endpoint requires a non-empty '{field}'.")
        parsed_url = urlparse(endpoint["url"])
        if (
            parsed_url.scheme not in {"https", "http"}
            or parsed_url.username is not None
            or parsed_url.password is not None
            or parsed_url.query
            or parsed_url.fragment
            or (parsed_url.scheme != "https" and parsed_url.hostname not in {"localhost", "127.0.0.1"})
        ):
            raise RuntimeError(
                "Endpoint URLs must use HTTPS (HTTP is limited to localhost) and must not include credentials, "
                "query strings, or fragments."
            )
        models.append(
            {
                "id": endpoint["id"],
                "name": endpoint["name"],
                "repo": endpoint["repo"],
                "engine": "hf-endpoint",
                "endpoint_url": endpoint["url"],
                "license": endpoint.get("license", "Check model card"),
                "languages": endpoint.get("languages", "As documented by the model author"),
                "summary": {
                    "en": endpoint.get("summary_en", "Your configured Hugging Face inference endpoint."),
                    "fa": endpoint.get("summary_fa", "مدل تنظیم‌شده‌ی شما در Hugging Face Inference Endpoint."),
                },
                "install": "endpoint",
                "featured": False,
            }
        )
    ids = [model["id"] for model in [*LOCAL_MODELS, *models]]
    if len(ids) != len(set(ids)):
        raise RuntimeError("Model IDs in HF_ENDPOINTS must be unique and must not shadow built-in models.")
    return models


def _engine_available(engine: str) -> bool:
    if engine == "inworld":
        return find_spec("inworld") is not None
    if engine == "resemble":
        return find_spec("resemble_enhance") is not None and find_spec("torch") is not None
    if engine == "speechbrain":
        return find_spec("speechbrain") is not None and find_spec("torchaudio") is not None
    if engine == "hf-endpoint":
        token = os.getenv("HF_TOKEN", "")
        return bool(token and not token.startswith("hf_your_"))
    return False


def list_models() -> list[dict[str, Any]]:
    models = [*LOCAL_MODELS, *_endpoint_models()]
    for model in models:
        model["available"] = _engine_available(model["engine"])
        model["install_command"] = INSTALL_EXTRAS[model["install"]]
    return models


def get_model(model_id: str) -> dict[str, Any] | None:
    return next((model for model in list_models() if model["id"] == model_id), None)
