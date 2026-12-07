# Voice Enhance Studio

**A private-by-default, bilingual studio for cleaning speech with multiple AI models.**

Upload a WAV, MP3, FLAC, or OGG file, choose a supported model, preview the result, and download an enhanced WAV. The interface is available in English and Persian. Audio enhancement works directly from the waveform; the app does not transcribe speech or require language detection.

## Features

- Responsive React + TypeScript interface with English/Persian UI and automatic RTL layout.
- WAV, MP3, FLAC, and OGG upload with size, duration, sample-rate, channel, and invalid-audio checks; results are always WAV.
- Local model adapters for Inworld Voice Isolator, Resemble Enhance, and SpeechBrain SepFormer.
- Optional Hugging Face Inference Endpoint adapters for your own compatible hosted models.
- Local inference stays on your machine. Hosted endpoint models receive audio only after you configure and select one.
- One-click output preview and WAV download.

## Model catalogue

| Model | Hugging Face model card | Integration | Language information | License |
|---|---|---|---|---|
| Inworld Voice Isolator | [inworld/voice-isolator](https://huggingface.co/inworld/voice-isolator) | Local, optional `inworld-voice-isolation` package | Multilingual training data; designed to isolate a foreground voice | Apache-2.0 |
| Resemble Enhance | [ResembleAI/resemble-enhance](https://huggingface.co/ResembleAI/resemble-enhance) | Local, optional `resemble-enhance` package | No language prompt is required; the model card tags English training data | MIT |
| SepFormer DNS-4 | [speechbrain/sepformer-dns4-16k-enhancement](https://huggingface.co/speechbrain/sepformer-dns4-16k-enhancement) | Local, optional SpeechBrain package | Model card lists English, German, Russian, French, Italian, and Spanish | Apache-2.0 |
| SepFormer WHAM! | [speechbrain/sepformer-wham16k-enhancement](https://huggingface.co/speechbrain/sepformer-wham16k-enhancement) | Local, optional SpeechBrain package | Trained on English WHAM! data | Apache-2.0 |
| Your Hugging Face endpoint | Select a compatible audio-to-audio endpoint in `.env` | Remote HTTPS endpoint, configured by you | As documented by the model author | Check the model card and endpoint terms |

Model availability is detected at runtime. Optional local models appear in the UI with their exact installation command. Model cards, licences, training data, and quality differ; no model is guaranteed to perform equally well for every language or recording.

### Other Hugging Face candidates

- [NVIDIA NemotronLabs RE-USE](https://huggingface.co/nvidia/NVIDIA-NemotronLabs-RE-USE) is explicitly described by NVIDIA as multilingual and language-agnostic, but its model card requires a custom PyTorch/Mamba inference setup and uses the OpenMDW-1.1 licence. It is not a built-in local adapter; deploy a compatible audio-to-audio endpoint to add it.
- [Speech Enhancement with Score-Based Generative Models](https://huggingface.co/sp-uhh/speech-enhancement-sgmse) is another audio-to-audio research model, but its repository uses its own inference stack and large checkpoints. It is not a drop-in Transformers pipeline.

### Adding more Hugging Face models

The app intentionally does not download and execute arbitrary model repository code. To use another compatible `audio/wav` → `audio/wav` model, deploy it as a Hugging Face Inference Endpoint, then configure it in `.env`:

```dotenv
HF_TOKEN=hf_your_read_token
HF_ENDPOINTS=[{"id":"my-model","name":"My speech enhancer","repo":"owner/model","url":"https://my-endpoint.endpoints.huggingface.cloud","license":"See model card","languages":"See model card"}]
```

`HF_ENDPOINTS` is a JSON array, so you can configure multiple endpoints. Endpoint URLs must use HTTPS (HTTP is accepted only for localhost). Tokens are read from the environment, never returned by the API or stored in source control. Hosted endpoints receive the uploaded audio; use only endpoints you trust.

## Run locally

Requirements: Python 3.11+, Node.js 20.19+ or 22.12+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e ".[inworld]"
```

For hosted models, copy `.env.example` to `.env` and add your Hugging Face token and endpoint configuration. Local models do not require a Hugging Face token.

Install any additional local model runners you want:

```powershell
python -m pip install -e ".[resemble]"
python -m pip install -e ".[speechbrain]"
```

Start the API and web app in separate terminals:

```powershell
# Terminal 1, from the project root
python -m uvicorn backend.app.main:app --reload

# Terminal 2, from the project root
npm ci
npm run dev
```

Open the Vite URL (usually `http://localhost:5173`). The API is available at `http://localhost:8000`; its interactive docs are at `/docs`.

The first run of a local model downloads its weights. Inference speed and memory use depend on the selected model and available hardware. PyTorch must be installed with a build compatible with your operating system and hardware before installing the relevant model extra.

Audio uploads are limited to 32 MB, 10 minutes, 8–96 kHz, and mono or stereo. MP3 is decoded by the bundled `miniaudio` dependency; WAV, FLAC, and OGG use `soundfile`/libsndfile. Hugging Face endpoints receive normalized mono WAV audio even when the uploaded file used another supported format.

## Windows portable app and installer

The supported Windows distribution target is Windows x64. Build prerequisites are Windows 10/11 x64, the Python 3.13 launcher (`py -3.13`), Node.js 22, and Inno Setup 6 for the installer (PyInstaller is installed from the build extra). The build script creates a fresh, isolated `.build-venv-<suffix>` environment, installs only the app and `[build]` dependencies there, and uses a separate PyInstaller work/output directory for each artifact suffix. Tests run separately outside the build venv. The script refuses to overwrite an existing artifact or build directory. This prevents unrelated packages and test/developer tooling in a developer Python installation from entering the release. The spec explicitly excludes test/developer modules and asserts at build and archive-audit time that forbidden modules did not enter the frozen app. The self-contained launcher requires no Node.js or system Python installation to run.

```powershell
.\build_windows.ps1 -ArtifactSuffix SizeOptimized2
```

Artifacts are written to `release/output`:

- `VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized2-Portable.exe`
- `VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized2-Setup.exe`

The isolated `SizeOptimized2` build measured 28,740,866 bytes for the portable app and 30,523,279 bytes for the installer. The portable app is 91.42% smaller than the earlier 334,813,834-byte release; exact size can vary with Python and dependency versions.

The portable executable and per-user installer start a server only on `127.0.0.1`, open the bundled frontend automatically, and support paths containing spaces. The installer writes the application under `%LOCALAPPDATA%\Programs\Voice Enhance Studio`; it does not require administrator privileges. Model weights and cache data are not installed into the application directory. They are stored at `%LOCALAPPDATA%\VoiceEnhanceStudio\cache\models` (or `VOICE_ENHANCE_CACHE` when set). Model cache locations are outside the application bundle and can be deleted manually.

The app fetches read-only Hugging Face model metadata to show repository file sizes and cache state. Metadata failures are shown gracefully and do not stop the app. Download actions are explicit and restricted to curated model IDs: the backend refuses unknown repositories and rejects unsafe or unsupported file paths. Downloads use atomic `.part` files and report progress/errors in the UI. No model weights are included in either Windows artifact.

Weights are separate from inference dependencies. Downloading a curated model's files does not install its optional Python runner. Inworld, Resemble Enhance, and SpeechBrain require their separately installed model packages/PyTorch stacks; the UI identifies the exact optional setup command and runtime availability. These optional inference runtimes, SciPy (used only by SpeechBrain), and unrelated development/scientific packages are excluded from the base Windows app to keep it small. Source installations retain full local inference support when the corresponding extra is installed (including `.[speechbrain]`). The packaged application does not bundle those inference dependencies, so inference may require a separate supported Python environment and/or compatible hardware runtime. Hosted Hugging Face endpoints remain opt-in and receive uploaded audio only when configured and selected.

Privacy: the downloaded weights and cache stay local, uploaded audio is processed by the loopback API and is not uploaded to a third party except by an explicitly configured hosted endpoint. The web server listens only on loopback and never on LAN or public interfaces.

## Docker

```bash
docker build -t voice-enhance-studio .
docker run --rm -p 7860:7860 --env-file .env -v voice-model-cache:/root/.cache voice-enhance-studio
```

Open `http://localhost:7860`. The image installs the Inworld local adapter; model weights are cached in the mounted volume. For NVIDIA GPU inference, configure a compatible CUDA/PyTorch runtime and Docker GPU access.

## Tests and checks

```bash
python -m pip install -e ".[test]"
python -m pytest
npm run lint
npm run build
```

## Privacy and security

- Uploaded audio is held in memory or a temporary upload file for the duration of a request; the application does not keep an audio library or user account.
- Local inference runs on the machine hosting this application.
- Hugging Face endpoint requests are sent only when the corresponding endpoint model is selected.
- Endpoint definitions are administrator-controlled environment configuration; request users cannot supply arbitrary URLs.
- Never commit `.env`, API tokens, model weights, or private recordings.
- Review each model's license and model card before production or commercial use.
- If exposing a self-hosted instance publicly, add authentication, request quotas, and infrastructure-level upload limits before deployment.

## References

- [Inworld Voice Isolator model card](https://huggingface.co/inworld/voice-isolator)
- [Resemble Enhance model card](https://huggingface.co/ResembleAI/resemble-enhance)
- [SpeechBrain DNS-4 model card](https://huggingface.co/speechbrain/sepformer-dns4-16k-enhancement)
- [SpeechBrain WHAM! model card](https://huggingface.co/speechbrain/sepformer-wham16k-enhancement)
