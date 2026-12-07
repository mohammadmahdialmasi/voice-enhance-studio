import asyncio
import io
import json

import httpx
import numpy as np
import pytest
import soundfile as sf

from backend.app import main
from backend.app.catalog import _endpoint_models


def request(method, url, **kwargs):
    async def send():
        transport = httpx.ASGITransport(app=main.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.request(method, url, **kwargs)

    return asyncio.run(send())


def _wav_bytes():
    buffer = io.BytesIO()
    sf.write(buffer, np.zeros(1600, dtype=np.float32), 16_000, format="WAV")
    return buffer.getvalue()


def test_catalog_lists_curated_hugging_face_models():
    response = request("GET", "/api/models")

    assert response.status_code == 200
    model_ids = {model["id"] for model in response.json()["models"]}
    assert {"inworld-voice-isolator", "resemble-enhance", "sepformer-dns4", "sepformer-wham"} <= model_ids


def test_upload_requires_wav_file():
    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": ("voice.mp3", b"not wav", "audio/mpeg")},
    )

    assert response.status_code == 415
    assert response.json()["detail"] == "Upload a WAV file."


def test_upload_rejects_malformed_wav(monkeypatch):
    monkeypatch.setattr(main, "get_model", lambda model_id: {"available": True})

    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": ("voice.wav", b"not a wav file", "audio/wav")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "The uploaded file is not a readable WAV."


def test_upload_limit_is_enforced_before_wav_decode(monkeypatch):
    monkeypatch.setattr(main, "MAX_UPLOAD_BYTES", 8)

    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": ("voice.wav", b"0123456789", "audio/wav")},
    )

    assert response.status_code == 413
    assert response.json()["detail"].startswith("WAV file exceeds")


def test_enhance_returns_downloadable_wav(monkeypatch):
    monkeypatch.setattr(main, "get_model", lambda model_id: {"available": True})
    monkeypatch.setattr(
        main,
        "process_audio",
        lambda model_id, waveform, sample_rate, original_bytes: (waveform * 0.5, sample_rate),
    )

    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": ("voice.wav", _wav_bytes(), "audio/wav")},
    )

    enhanced, sample_rate = sf.read(io.BytesIO(response.content))
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert response.headers["x-model-id"] == "inworld-voice-isolator"
    assert sample_rate == 16_000
    assert enhanced.shape == (1600,)


def test_endpoint_catalog_does_not_expose_endpoint_url_or_token(monkeypatch):
    endpoint = {
        "id": "my-endpoint",
        "name": "My enhancer",
        "repo": "owner/model",
        "url": "https://private.endpoint.example",
    }
    monkeypatch.setenv("HF_ENDPOINTS", json.dumps([endpoint]))
    monkeypatch.setenv("HF_TOKEN", "hf_test_token")

    response = request("GET", "/api/models")

    assert response.status_code == 200
    entry = next(model for model in response.json()["models"] if model["id"] == "my-endpoint")
    assert entry["available"] is True
    assert "endpoint_url" not in entry
    assert "hf_test_token" not in response.text


def test_endpoint_catalog_requires_https_for_remote_urls(monkeypatch):
    endpoint = {
        "id": "insecure",
        "name": "Insecure endpoint",
        "repo": "owner/model",
        "url": "http://example.com",
    }
    monkeypatch.setenv("HF_ENDPOINTS", json.dumps([endpoint]))

    with pytest.raises(RuntimeError, match="HTTPS"):
        _endpoint_models()


def test_endpoint_catalog_rejects_query_strings(monkeypatch):
    endpoint = {
        "id": "secret-query",
        "name": "Endpoint with query",
        "repo": "owner/model",
        "url": "https://example.com/inference?token=secret",
    }
    monkeypatch.setenv("HF_ENDPOINTS", json.dumps([endpoint]))

    with pytest.raises(RuntimeError, match="HTTPS"):
        _endpoint_models()
