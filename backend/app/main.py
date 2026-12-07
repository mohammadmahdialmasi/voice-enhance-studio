import io
import logging
import os
import sys
from pathlib import Path

import miniaudio
import numpy as np
import soundfile as sf
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response, StreamingResponse

from .catalog import get_model, get_model_cache_dir, list_models
from .processing import ModelNotInstalledError, process_audio
from .model_download import stream_curated_download

load_dotenv()
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

MAX_UPLOAD_BYTES = 32 * 1024 * 1024
MAX_DURATION_SECONDS = 600
SUPPORTED_AUDIO_FORMATS = {
    ".wav": "WAV",
    ".mp3": "MP3",
    ".flac": "FLAC",
    ".ogg": "OGG",
}

app = FastAPI(title="Voice Enhance Studio", version="1.0.0")


def _read_audio(raw_audio: bytes, audio_format: str) -> tuple[np.ndarray, int, int]:
    if audio_format == "MP3":
        info = miniaudio.mp3_get_info(raw_audio)
        sample_rate, channels, frames = info.sample_rate, info.nchannels, info.num_frames
        if sample_rate < 8_000 or sample_rate > 96_000:
            raise HTTPException(status_code=400, detail="Audio must be sampled between 8 and 96 kHz.")
        if channels not in (1, 2):
            raise HTTPException(status_code=400, detail="Only mono or stereo audio is supported.")
        if frames / sample_rate > MAX_DURATION_SECONDS:
            raise HTTPException(status_code=413, detail="Audio duration exceeds the 10 minute limit.")
        decoded = miniaudio.decode(
            raw_audio,
            output_format=miniaudio.SampleFormat.FLOAT32,
            nchannels=channels,
            sample_rate=sample_rate,
        )
        waveform = np.asarray(decoded.samples, dtype=np.float32).reshape(-1, channels)
        return waveform, sample_rate, channels

    info = sf.info(io.BytesIO(raw_audio))
    sample_rate, channels, frames = info.samplerate, info.channels, info.frames
    if sample_rate < 8_000 or sample_rate > 96_000:
        raise HTTPException(status_code=400, detail="Audio must be sampled between 8 and 96 kHz.")
    if channels not in (1, 2):
        raise HTTPException(status_code=400, detail="Only mono or stereo audio is supported.")
    if frames / sample_rate > MAX_DURATION_SECONDS:
        raise HTTPException(status_code=413, detail="Audio duration exceeds the 10 minute limit.")
    waveform, sample_rate = sf.read(io.BytesIO(raw_audio), dtype="float32", always_2d=True)
    return waveform, sample_rate, channels


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/models")
def models():
    return {
        "models": [
            {key: value for key, value in model.items() if key != "endpoint_url"}
            for model in list_models()
        ]
    }


@app.get("/api/models/{model_id}/cache")
def model_cache(model_id: str):
    model = get_model(model_id)
    if model is None or model["engine"] not in {"inworld", "resemble", "speechbrain"}:
        raise HTTPException(status_code=404, detail="The selected model is not downloadable.")
    return {
        "model_id": model_id,
        "cache_location": str(get_model_cache_dir()),
        "download": model["download"],
    }


@app.post("/api/models/{model_id}/download")
def download_model(model_id: str):
    model = get_model(model_id)
    if model is None or model["engine"] not in {"inworld", "resemble", "speechbrain"}:
        raise HTTPException(status_code=404, detail="Downloads are restricted to curated local models.")
    return StreamingResponse(
        stream_curated_download(model["repo"]),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )


@app.post("/api/enhance")
def enhance(
    audio: UploadFile = File(...),
    model_id: str = Form(...),
):
    audio_format = SUPPORTED_AUDIO_FORMATS.get(Path(audio.filename or "").suffix.lower())
    if audio_format is None:
        raise HTTPException(status_code=415, detail="Upload a WAV, MP3, FLAC, or OGG audio file.")

    raw_audio = audio.file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw_audio) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Audio file exceeds the 32 MB upload limit.")
    if not raw_audio:
        raise HTTPException(status_code=400, detail="The uploaded audio file is empty.")

    model = get_model(model_id)
    if model is None:
        raise HTTPException(status_code=404, detail="The selected model is not in the model catalog.")
    if not model["available"]:
        raise HTTPException(status_code=503, detail=f"Install model dependencies with: {model['install_command']}")

    try:
        waveform, sample_rate, channels = _read_audio(raw_audio, audio_format)
    except (RuntimeError, ValueError, miniaudio.MiniaudioError) as exc:
        raise HTTPException(
            status_code=400,
            detail=f"The uploaded file is not a readable {audio_format} audio file.",
        ) from exc

    if waveform.size == 0 or sample_rate < 8_000 or sample_rate > 96_000:
        raise HTTPException(status_code=400, detail="Audio must contain samples between 8 and 96 kHz.")
    if waveform.shape[0] / sample_rate > MAX_DURATION_SECONDS:
        raise HTTPException(status_code=413, detail="Audio duration exceeds the 10 minute limit.")
    if not np.isfinite(waveform).all():
        raise HTTPException(status_code=400, detail="Audio samples must not contain NaN or infinity.")

    mono = np.ascontiguousarray(waveform.mean(axis=1), dtype=np.float32)
    try:
        endpoint_input = io.BytesIO()
        sf.write(endpoint_input, mono, sample_rate, format="WAV", subtype="PCM_16")
        enhanced, output_rate = process_audio(model_id, mono, sample_rate, endpoint_input.getvalue())
        output = io.BytesIO()
        sf.write(output, enhanced, output_rate, format="WAV", subtype="PCM_16")
    except ModelNotInstalledError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Audio enhancement failed for model %s.", model_id)
        raise HTTPException(status_code=500, detail="Audio enhancement failed. Check the server logs.") from exc

    return Response(
        content=output.getvalue(),
        media_type="audio/wav",
        headers={
            "Content-Disposition": 'attachment; filename="enhanced.wav"',
            "X-Model-Id": model_id,
            "X-Sample-Rate": str(output_rate),
        },
    )


FRONTEND_DIR = (
    Path(sys._MEIPASS) / "dist"
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")
    else Path(__file__).resolve().parents[2] / "dist"
)
if FRONTEND_DIR.is_dir():
    from fastapi.staticfiles import StaticFiles

    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")

    @app.get("/{path:path}")
    def frontend(path: str):
        requested = (FRONTEND_DIR / path).resolve()
        if requested.is_relative_to(FRONTEND_DIR.resolve()) and requested.is_file():
            return FileResponse(requested)
        return FileResponse(FRONTEND_DIR / "index.html")
