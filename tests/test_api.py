import asyncio
import io
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import httpx
import numpy as np
import pytest
import soundfile as sf

from backend.app import main
from backend.app import catalog, model_download
from backend.app.catalog import _endpoint_models
from backend.app.catalog import get_model_cache_dir
from backend.app.model_download import curated_download_plan


def test_processing_import_does_not_require_scipy():
    script = """
import builtins
original_import = builtins.__import__
def import_without_scipy(name, *args, **kwargs):
    if name == "scipy" or name.startswith("scipy."):
        raise AssertionError("SciPy is optional and must be imported only by SpeechBrain")
    return original_import(name, *args, **kwargs)
builtins.__import__ = import_without_scipy
import backend.app.processing
"""
    subprocess.run(
        [sys.executable, "-c", script],
        cwd=Path(__file__).resolve().parents[1],
        check=True,
    )


def request(method, url, **kwargs):
    async def send():
        transport = httpx.ASGITransport(app=main.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.request(method, url, **kwargs)

    return asyncio.run(send())


def _audio_bytes(audio_format="WAV"):
    buffer = io.BytesIO()
    sf.write(buffer, np.zeros(1600, dtype=np.float32), 16_000, format=audio_format)
    return buffer.getvalue()


def test_catalog_lists_curated_hugging_face_models():
    response = request("GET", "/api/models")

    assert response.status_code == 200
    model_ids = {model["id"] for model in response.json()["models"]}
    assert {"inworld-voice-isolator", "resemble-enhance", "sepformer-dns4", "sepformer-wham"} <= model_ids


def test_upload_rejects_unsupported_file_type():
    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": ("voice.aac", b"not audio", "audio/aac")},
    )

    assert response.status_code == 415
    assert "WAV, MP3, FLAC, or OGG" in response.json()["detail"]


def test_upload_rejects_malformed_wav(monkeypatch):
    monkeypatch.setattr(main, "get_model", lambda model_id: {"available": True})

    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": ("voice.wav", b"not a wav file", "audio/wav")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "The uploaded file is not a readable WAV audio file."


@pytest.mark.parametrize(("extension", "audio_format"), [(".flac", "FLAC"), (".ogg", "OGG")])
def test_compressed_audio_formats_return_downloadable_wav(monkeypatch, extension, audio_format):
    monkeypatch.setattr(main, "get_model", lambda model_id: {"available": True})
    received = {}

    def process(model_id, waveform, sample_rate, original_bytes):
        received["input"] = original_bytes
        return waveform, sample_rate

    monkeypatch.setattr(main, "process_audio", process)

    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": (f"voice{extension}", _audio_bytes(audio_format), "application/octet-stream")},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert received["input"].startswith(b"RIFF")
    assert response.content.startswith(b"RIFF")


def test_mp3_extension_is_decoded_and_returned_as_wav(monkeypatch):
    monkeypatch.setattr(main, "get_model", lambda model_id: {"available": True})
    info = SimpleNamespace(sample_rate=16_000, nchannels=1, num_frames=1_600)
    decoded = SimpleNamespace(samples=np.zeros(1_600, dtype=np.float32))
    monkeypatch.setattr(main.miniaudio, "mp3_get_info", lambda audio: info)
    monkeypatch.setattr(main.miniaudio, "decode", lambda *args, **kwargs: decoded)
    monkeypatch.setattr(
        main,
        "process_audio",
        lambda model_id, waveform, sample_rate, original_bytes: (waveform, sample_rate),
    )

    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": ("voice.mp3", b"mp3 fixture", "audio/mpeg")},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert response.content.startswith(b"RIFF")


def test_upload_rejects_malformed_mp3(monkeypatch):
    monkeypatch.setattr(main, "get_model", lambda model_id: {"available": True})

    def reject_mp3(audio):
        raise main.miniaudio.DecodeError("invalid MP3")

    monkeypatch.setattr(main.miniaudio, "mp3_get_info", reject_mp3)

    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": ("voice.mp3", b"not an MP3", "audio/mpeg")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "The uploaded file is not a readable MP3 audio file."


def test_upload_limit_is_enforced_before_wav_decode(monkeypatch):
    monkeypatch.setattr(main, "MAX_UPLOAD_BYTES", 8)

    response = request(
        "POST",
        "/api/enhance",
        data={"model_id": "inworld-voice-isolator"},
        files={"audio": ("voice.wav", b"0123456789", "audio/wav")},
    )

    assert response.status_code == 413
    assert response.json()["detail"].startswith("Audio file exceeds")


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
        files={"audio": ("voice.wav", _audio_bytes(), "audio/wav")},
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


def test_download_cache_is_outside_install_directory(monkeypatch, tmp_path):
    monkeypatch.setenv("VOICE_ENHANCE_CACHE", str(tmp_path / "cache"))
    cache = get_model_cache_dir()
    assert cache == (tmp_path / "cache").resolve()
    assert "Program Files" not in str(cache)


def test_download_rejects_unknown_model():
    response = request("POST", "/api/models/not-a-curated-model/download")
    assert response.status_code == 404


def test_curated_download_plan_rejects_arbitrary_repository(monkeypatch):
    with pytest.raises(ValueError, match="restricted"):
        catalog.fetch_model_metadata("evil/model")


def test_metadata_resolves_missing_live_sibling_sizes_while_client_is_open(monkeypatch):
    repo = "inworld/voice-isolator"
    monkeypatch.setattr(catalog, "_METADATA_CACHE", {})
    monkeypatch.setattr(
        catalog,
        "LOCAL_MODELS",
        [{"repo": repo}],
    )

    class Response:
        def __init__(self, data=None, headers=None):
            self.data = data
            self.headers = headers or {}

        def raise_for_status(self):
            return None

        def json(self):
            return self.data

    class Client:
        is_open = False

        def __init__(self, **kwargs):
            self.head_requests = []

        def __enter__(self):
            self.is_open = True
            return self

        def __exit__(self, *args):
            self.is_open = False

        def get(self, url):
            return Response(
                {
                    "sha": "abc123",
                    "siblings": [
                        {"rfilename": "denoiser.safetensors"},
                        {"rfilename": "config.json", "size": None},
                        {"rfilename": "README.md"},
                    ],
                }
            )

        def head(self, url, **kwargs):
            assert self.is_open, "HEAD fallback must use the still-open client"
            self.head_requests.append(url)
            size = "123456" if url.endswith("denoiser.safetensors") else "42"
            return Response(headers={"content-length": size})

    client = Client()
    monkeypatch.setattr(catalog.httpx, "Client", lambda **kwargs: client)

    metadata = catalog.fetch_model_metadata(repo)

    assert metadata == {
        "sha": "abc123",
        "siblings": [
            {"rfilename": "denoiser.safetensors", "size": 123456},
            {"rfilename": "config.json", "size": 42},
        ],
    }
    assert len(client.head_requests) == 2
    assert client.is_open is False


def test_download_plan_only_accepts_safe_supported_files(monkeypatch):
    monkeypatch.setattr(
        "backend.app.model_download.fetch_model_metadata",
        lambda repo: {
            "siblings": [
                {"rfilename": "config.json", "size": 100},
                {"rfilename": "model.safetensors", "size": 1_000},
                {"rfilename": "README.md", "size": 500},
                {"rfilename": "../escape.bin", "size": 500},
            ]
        },
    )
    plan = curated_download_plan("inworld/voice-isolator")
    assert plan == [("config.json", 100), ("model.safetensors", 1_000)]


def test_download_stream_reports_progress_and_completion(monkeypatch, tmp_path):
    monkeypatch.setenv("VOICE_ENHANCE_CACHE", str(tmp_path / "cache"))
    monkeypatch.setattr(
        main,
        "get_model",
        lambda model_id: {"engine": "inworld", "repo": "inworld/voice-isolator"},
    )
    monkeypatch.setattr(
        model_download,
        "fetch_model_metadata",
        lambda repo: {"siblings": [{"rfilename": "weights/model.bin", "size": 6}]},
    )

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def raise_for_status(self):
            return None

        def iter_bytes(self, chunk_size):
            yield b"abc"
            yield b"def"

    class Client:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def stream(self, method, url):
            assert method == "GET"
            assert url.endswith("/weights/model.bin")
            return Response()

    monkeypatch.setattr(model_download.httpx, "Client", Client)

    response = request("POST", "/api/models/inworld-voice-isolator/download")
    events = [json.loads(line) for line in response.text.splitlines()]

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/x-ndjson")
    assert [event["event"] for event in events] == [
        "started",
        "progress",
        "progress",
        "complete",
    ]
    assert events[0] == {"event": "started", "file_count": 1, "total": 6}
    assert [event["downloaded"] for event in events[1:3]] == [3, 6]
    assert events[-1] == {"event": "complete", "downloaded": 6}
    assert (
        tmp_path / "cache" / "models" / "inworld--voice-isolator" / "weights" / "model.bin"
    ).read_bytes() == b"abcdef"


def test_download_metadata_failure_is_a_valid_error_stream(monkeypatch):
    monkeypatch.setattr(
        main,
        "get_model",
        lambda model_id: {"engine": "inworld", "repo": "inworld/voice-isolator"},
    )
    monkeypatch.setattr(
        model_download,
        "fetch_model_metadata",
        lambda repo: (_ for _ in ()).throw(RuntimeError("metadata unavailable")),
    )

    response = request("POST", "/api/models/inworld-voice-isolator/download")
    events = [json.loads(line) for line in response.text.splitlines()]

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/x-ndjson")
    assert events == [{"event": "error", "error": "metadata unavailable"}]
