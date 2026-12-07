import io
import logging
import os
import tempfile
from functools import lru_cache
from pathlib import Path

import httpx
import numpy as np
import soundfile as sf

from .catalog import get_model, get_model_cache_dir

logger = logging.getLogger(__name__)
MAX_ENDPOINT_RESPONSE_BYTES = 64 * 1024 * 1024


class ModelNotInstalledError(RuntimeError):
    pass


def _device() -> str:
    import torch

    return "cuda" if torch.cuda.is_available() else "cpu"


def _to_numpy(waveform: object) -> np.ndarray:
    if hasattr(waveform, "detach"):
        waveform = waveform.detach().cpu().numpy()
    result = np.asarray(waveform, dtype=np.float32).squeeze()
    if result.ndim != 1 or result.size == 0:
        raise ValueError("The selected model returned an empty or unsupported audio shape.")
    if not np.isfinite(result).all():
        raise ValueError("The selected model returned audio containing NaN or infinity.")
    return result


@lru_cache(maxsize=1)
def _load_inworld():
    from inworld import voice_isolation

    return voice_isolation.VoiceIsolator("inworld/voice-isolator")


@lru_cache(maxsize=1)
def _load_resemble():
    from resemble_enhance.enhancer.inference import load_enhancer

    return load_enhancer(None, _device())


@lru_cache(maxsize=2)
def _load_speechbrain(repo_id: str):
    from speechbrain.inference.separation import SepformerSeparation

    cache_dir = get_model_cache_dir() / "models" / repo_id.replace("/", "--")
    return SepformerSeparation.from_hparams(
        source=repo_id,
        savedir=str(cache_dir),
        run_opts={"device": _device()},
    )


def _enhance_inworld(waveform: np.ndarray, sample_rate: int) -> tuple[np.ndarray, int]:
    import torch

    enhancer = _load_inworld()
    audio = torch.from_numpy(waveform)
    enhanced = enhancer.isolate(audio, sample_rate)
    return _to_numpy(enhanced), sample_rate


def _enhance_resemble(waveform: np.ndarray, sample_rate: int) -> tuple[np.ndarray, int]:
    import torch
    from resemble_enhance.enhancer.inference import enhance

    enhanced, output_rate = enhance(
        torch.from_numpy(waveform),
        sample_rate,
        _device(),
        nfe=32,
        solver="midpoint",
        lambd=0.0,
        tau=0.5,
    )
    return _to_numpy(enhanced), output_rate


def _enhance_speechbrain(
    waveform: np.ndarray,
    sample_rate: int,
    repo_id: str,
) -> tuple[np.ndarray, int]:
    from scipy.signal import resample_poly

    model = _load_speechbrain(repo_id)
    target_rate = 16_000
    if sample_rate != target_rate:
        divisor = np.gcd(sample_rate, target_rate)
        waveform = resample_poly(waveform, target_rate // divisor, sample_rate // divisor).astype(np.float32)

    with tempfile.TemporaryDirectory(prefix="voice-enhance-") as temp_dir:
        input_path = Path(temp_dir) / "input.wav"
        sf.write(input_path, waveform, target_rate, subtype="PCM_16")
        separated = model.separate_file(path=str(input_path))
    if separated.ndim == 3:
        separated = separated[:, :, 0]
    return _to_numpy(separated), target_rate


def _enhance_hf_endpoint(
    waveform_bytes: bytes,
    endpoint: str,
) -> tuple[np.ndarray, int]:
    token = os.getenv("HF_TOKEN")
    if not token:
        raise ModelNotInstalledError("Set HF_TOKEN to use this Hugging Face endpoint.")

    try:
        with httpx.stream(
            "POST",
            endpoint,
            content=waveform_bytes,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "audio/wav",
                "Accept": "audio/wav",
            },
            timeout=httpx.Timeout(600.0, connect=15.0),
            follow_redirects=False,
        ) as response:
            response.raise_for_status()
            content = bytearray()
            for chunk in response.iter_bytes():
                content.extend(chunk)
                if len(content) > MAX_ENDPOINT_RESPONSE_BYTES:
                    raise RuntimeError("Hugging Face endpoint response exceeds the 64 MB output limit.")
    except httpx.HTTPError as exc:
        logger.exception("Hugging Face endpoint request failed.")
        raise RuntimeError("Hugging Face endpoint request failed. Check the server logs and endpoint configuration.") from exc

    try:
        enhanced, output_rate = sf.read(io.BytesIO(content), dtype="float32", always_2d=True)
    except (RuntimeError, ValueError) as exc:
        raise RuntimeError("The configured endpoint did not return a readable WAV file.") from exc
    return _to_numpy(enhanced.mean(axis=1)), output_rate


def process_audio(
    model_id: str,
    waveform: np.ndarray,
    sample_rate: int,
    original_bytes: bytes,
) -> tuple[np.ndarray, int]:
    model = get_model(model_id)
    if model is None:
        raise ValueError(f"Unknown model: {model_id}")
    if not model["available"]:
        raise ModelNotInstalledError(f"Model dependencies are missing. Install with: {model['install_command']}")

    engine = model["engine"]
    if engine == "inworld":
        return _enhance_inworld(waveform, sample_rate)
    if engine == "resemble":
        return _enhance_resemble(waveform, sample_rate)
    if engine == "speechbrain":
        return _enhance_speechbrain(waveform, sample_rate, model["repo"])
    if engine == "hf-endpoint":
        return _enhance_hf_endpoint(original_bytes, model["endpoint_url"])
    raise ValueError(f"Unsupported model engine: {engine}")
