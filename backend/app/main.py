import io
import logging
import os
from pathlib import Path

import numpy as np
import soundfile as sf
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response

from .catalog import get_model, list_models
from .processing import ModelNotInstalledError, process_audio

load_dotenv()
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

MAX_UPLOAD_BYTES = 32 * 1024 * 1024
MAX_DURATION_SECONDS = 600

app = FastAPI(title="Voice Enhance Studio", version="1.0.0")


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


@app.post("/api/enhance")
def enhance(
    audio: UploadFile = File(...),
    model_id: str = Form(...),
):
    if Path(audio.filename or "").suffix.lower() != ".wav":
        raise HTTPException(status_code=415, detail="Upload a WAV file.")

    raw_audio = audio.file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw_audio) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="WAV file exceeds the 32 MB upload limit.")
    if not raw_audio:
        raise HTTPException(status_code=400, detail="The uploaded WAV file is empty.")

    model = get_model(model_id)
    if model is None:
        raise HTTPException(status_code=404, detail="The selected model is not in the model catalog.")
    if not model["available"]:
        raise HTTPException(status_code=503, detail=f"Install model dependencies with: {model['install_command']}")

    try:
        waveform, sample_rate = sf.read(io.BytesIO(raw_audio), dtype="float32", always_2d=True)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail="The uploaded file is not a readable WAV.") from exc

    if waveform.size == 0 or sample_rate < 8_000 or sample_rate > 96_000:
        raise HTTPException(status_code=400, detail="WAV must contain audio sampled between 8 and 96 kHz.")
    if waveform.shape[1] > 2:
        raise HTTPException(status_code=400, detail="Only mono or stereo WAV files are supported.")
    if waveform.shape[0] / sample_rate > MAX_DURATION_SECONDS:
        raise HTTPException(status_code=413, detail="WAV duration exceeds the 10 minute limit.")
    if not np.isfinite(waveform).all():
        raise HTTPException(status_code=400, detail="WAV samples must not contain NaN or infinity.")

    mono = np.ascontiguousarray(waveform.mean(axis=1), dtype=np.float32)
    try:
        enhanced, output_rate = process_audio(model_id, mono, sample_rate, raw_audio)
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


FRONTEND_DIR = Path(__file__).resolve().parents[2] / "dist"
if FRONTEND_DIR.is_dir():
    from fastapi.staticfiles import StaticFiles

    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")

    @app.get("/{path:path}")
    def frontend(path: str):
        requested = (FRONTEND_DIR / path).resolve()
        if requested.is_relative_to(FRONTEND_DIR.resolve()) and requested.is_file():
            return FileResponse(requested)
        return FileResponse(FRONTEND_DIR / "index.html")
