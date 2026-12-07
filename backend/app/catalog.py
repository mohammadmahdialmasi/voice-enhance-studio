import json
import os
import time
from importlib.util import find_spec
from typing import Any
from urllib.parse import urlparse
from pathlib import Path

import httpx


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

HF_API_TIMEOUT_SECONDS = 10
_METADATA_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}

DOWNLOAD_SUFFIXES = (".safetensors", ".bin", ".pt", ".ckpt", ".onnx")
DOWNLOAD_CONFIG_NAMES = {
    "config.json",
    "preprocessor_config.json",
    "generation_config.json",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
    "merges.txt",
}


def get_model_cache_dir() -> Path:
    override = os.getenv("VOICE_ENHANCE_CACHE")
    if override:
        return Path(override).expanduser().resolve()
    if os.name == "nt":
        root = os.getenv("LOCALAPPDATA")
        if root:
            return (Path(root) / "VoiceEnhanceStudio" / "cache").resolve()
    return (Path.home() / ".cache" / "voice-enhance-studio").resolve()


def _download_files(repo: str, cache_dir: Path) -> list[dict[str, Any]]:
    model_dir = cache_dir / "models" / repo.replace("/", "--")
    files: list[dict[str, Any]] = []
    cached = _METADATA_CACHE.get(repo)
    if not cached:
        return files
    siblings = cached[1].get("siblings", [])
    if not isinstance(siblings, list):
        return files
    for sibling in siblings:
        if not isinstance(sibling, dict):
            continue
        rfilename = sibling.get("rfilename")
        if not isinstance(rfilename, str):
            continue
        safe = rfilename.replace("\\", "/")
        name = safe.rsplit("/", 1)[-1]
        if name not in DOWNLOAD_CONFIG_NAMES and not safe.lower().endswith(DOWNLOAD_SUFFIXES):
            continue
        target = (model_dir / Path(*safe.split("/"))).resolve()
        if not target.is_relative_to(model_dir.resolve()):
            continue
        size = sibling.get("size")
        files.append({
            "path": safe,
            "size": size if isinstance(size, int) and size >= 0 else None,
            "downloaded": target.is_file() and target.stat().st_size > 0,
        })
    return files


def fetch_model_metadata(repo: str) -> dict[str, Any]:
    if repo not in {model["repo"] for model in LOCAL_MODELS}:
        raise ValueError("Metadata requests are restricted to curated repositories.")
    now = time.monotonic()
    cached = _METADATA_CACHE.get(repo)
    if cached and now - cached[0] < 300:
        return cached[1]
    try:
        with httpx.Client(timeout=httpx.Timeout(HF_API_TIMEOUT_SECONDS, connect=5), follow_redirects=True) as client:
            response = client.get(f"https://huggingface.co/api/models/{repo}")
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict):
                raise RuntimeError("Hugging Face returned invalid model metadata.")
            siblings = data.get("siblings")
            if not isinstance(siblings, list):
                siblings = []
            normalized = {
                "siblings": [],
                "sha": data.get("sha"),
            }
            for item in siblings:
                if not isinstance(item, dict) or not isinstance(item.get("rfilename"), str):
                    continue
                rfilename = item["rfilename"].replace("\\", "/")
                name = rfilename.rsplit("/", 1)[-1]
                if name not in DOWNLOAD_CONFIG_NAMES and not rfilename.lower().endswith(DOWNLOAD_SUFFIXES):
                    continue
                if rfilename.startswith("/") or ".." in rfilename.split("/"):
                    continue
                size = item.get("size")
                if not isinstance(size, int) or size < 0:
                    try:
                        head = client.head(
                            f"https://huggingface.co/{repo}/resolve/main/{rfilename}",
                            timeout=5.0,
                        )
                        head.raise_for_status()
                        content_length = head.headers.get("content-length")
                        linked_size = head.headers.get("x-linked-size")
                        header_size = linked_size or content_length
                        size = int(header_size) if header_size and header_size.isdigit() else None
                    except (httpx.HTTPError, ValueError):
                        size = None
                normalized["siblings"].append({"rfilename": rfilename, "size": size})
        _METADATA_CACHE[repo] = (now, normalized)
        return normalized
    except (httpx.HTTPError, json.JSONDecodeError, RuntimeError) as exc:
        raise RuntimeError("Unable to reach Hugging Face model metadata.") from exc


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
    cache_dir = get_model_cache_dir()
    for model in models:
        model["available"] = _engine_available(model["engine"])
        model["install_command"] = INSTALL_EXTRAS[model["install"]]
        if model["engine"] in {"inworld", "resemble", "speechbrain"}:
            try:
                metadata = fetch_model_metadata(model["repo"])
                files = _download_files(model["repo"], cache_dir)
                model["download"] = {
                    "status": "online",
                    "size_bytes": sum(f["size"] or 0 for f in files),
                    "downloaded_bytes": sum(f["size"] or 0 for f in files if f["downloaded"]),
                    "downloaded": bool(files) and all(f["downloaded"] for f in files),
                    "file_count": len(files),
                }
            except RuntimeError as exc:
                files = _download_files(model["repo"], cache_dir)
                model["download"] = {
                    "status": "offline",
                    "error": str(exc),
                    "size_bytes": None,
                    "downloaded_bytes": sum(f["size"] or 0 for f in files if f["downloaded"]),
                    "downloaded": bool(files) and all(f["downloaded"] for f in files),
                    "file_count": len(files),
                }
        else:
            model["download"] = {
                "status": "hosted",
                "size_bytes": None,
                "downloaded": False,
                "file_count": 0,
            }
    return models


def get_model(model_id: str) -> dict[str, Any] | None:
    return next((model for model in list_models() if model["id"] == model_id), None)
