# Voice Enhance Studio 1.0.0

Voice Enhance Studio is a private-by-default, bilingual speech-enhancement application for Windows. It provides a clean interface for uploading an audio recording, choosing an available model, previewing the output, and downloading a WAV file.

**Release highlights**

- English and Persian interface with automatic right-to-left layout
- WAV, MP3, FLAC, and OGG input; enhanced output is always WAV
- Local model adapters plus administrator-configured Hugging Face endpoints
- Loopback-only Windows server and no user account or audio library
- Portable executable and per-user Windows installer
- No model weights bundled; curated weights remain separate downloads

## Screenshots

### English interface

![Voice Enhance Studio shown in English](docs/screenshots/voice-enhance-en.png)

### Persian interface

![Voice Enhance Studio shown in Persian with right-to-left layout](docs/screenshots/voice-enhance-fa.png)

نسخهٔ فارسی راهنما: [README.fa.md](README.fa.md)

## Install Windows x64

Use either Windows distribution; neither requires model weights at installation time.

### Portable

1. Download `VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0-Portable.exe`.
2. Verify it against `SHA256SUMS-v1.0.0.txt`.
3. Move it anywhere and run it.

### Installer

1. Download `VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0-Setup.exe`.
2. Verify it against `SHA256SUMS-v1.0.0.txt`.
3. Run the installer. It performs a per-user installation under `%LOCALAPPDATA%\Programs\Voice Enhance Studio` and does not require administrator privileges.

The application starts a server only on `127.0.0.1`, opens the bundled interface, and does not listen on LAN or public interfaces.

## Using the application

1. Upload a supported audio file (maximum 32 MB and 10 minutes).
2. Choose an available model.
3. Preview the enhanced result.
4. Download the result as WAV.

Input channels must be mono or stereo. Sampling rates from 8 kHz to 96 kHz are accepted. MP3 uses the bundled `miniaudio` decoder; WAV, FLAC, and OGG use `soundfile`/libsndfile.

Model availability is detected at runtime. Some local models need separately installed inference packages and compatible PyTorch hardware support. Downloading model weights does not install an inference package. The Windows release intentionally excludes optional model runtimes and model weights.

## Model catalogue

| Model | Integration | Upstream license to check | Notes |
|---|---|---|---|
| Inworld Voice Isolator | Optional local package | Apache-2.0 | Multilingual foreground-voice isolation |
| Resemble Enhance | Optional local package | MIT | English-tagged training data; no language prompt |
| SepFormer DNS-4 | Optional SpeechBrain package | Apache-2.0 | English, German, Russian, French, Italian, and Spanish |
| SepFormer WHAM! | Optional SpeechBrain package | Apache-2.0 | English WHAM! training data |
| Your Hugging Face endpoint | Opt-in remote HTTPS endpoint | Check model card and endpoint terms | Uploaded audio is sent only after configuration and selection |

Model quality and license terms vary. The application makes no guarantee for every language or recording. Curated model metadata and weights are not copied into this repository.

## Privacy

- Uploaded audio is processed through the loopback API and is not retained as a library or uploaded to a third party.
- Hosted Hugging Face endpoints receive normalized mono WAV audio only when explicitly configured and selected.
- Endpoint URLs and tokens are administrator environment settings; request users cannot supply arbitrary URLs.
- Model cache data is stored outside the app bundle:
  - `%LOCALAPPDATA%\VoiceEnhanceStudio\cache\models`
  - or a directory selected with `VOICE_ENHANCE_CACHE`
- Never commit `.env`, API tokens, model weights, or private recordings.
- Review model and endpoint terms before production or commercial use.

## Hosted endpoint configuration

Copy `.env.example` to `.env` and set `HF_TOKEN` and `HF_ENDPOINTS`. Keep endpoint URLs on HTTPS; HTTP is accepted only for localhost. Tokens are used by the server and are never returned by the API.

```dotenv
HF_TOKEN=hf_your_read_token
HF_ENDPOINTS=[{"id":"my-model","name":"My speech enhancer","repo":"owner/model","url":"https://my-endpoint.endpoints.huggingface.cloud","license":"See model card","languages":"See model card"}]
```

## Run from source

Requirements: Python 3.11+ and Node.js 20.19+ or 22.12+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e ".[inworld]"
npm ci
```

Start the API and web application in separate terminals:

```powershell
# Terminal 1
python -m uvicorn backend.app.main:app --reload

# Terminal 2
npm run dev
```

Open the Vite URL, normally `http://localhost:5173`. API documentation is at `http://localhost:8000/docs`.

Optional local runner extras:

```powershell
python -m pip install -e ".[resemble]"
python -m pip install -e ".[speechbrain]"
```

## Docker

```bash
docker build -t voice-enhance-studio .
docker run --rm -p 7860:7860 --env-file .env -v voice-model-cache:/root/.cache voice-enhance-studio
```

Open `http://localhost:7860`. The image includes the Inworld adapter; model weights are not included and must be downloaded or otherwise provided separately.

## Verification

```powershell
python -m pytest
npm run lint
npm run build
.\build_windows.ps1 -ArtifactSuffix v1.0.0
Get-FileHash .\release\output\VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0-*.exe -Algorithm SHA256
Get-FileHash .\release\output\VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0.zip -Algorithm SHA256
```

Build prerequisites are Windows 10/11 x64, Python 3.13, Node.js 22, and Inno Setup 6.

## Legal information

- [LICENSE](LICENSE) governs original project materials.
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) lists upstream component, font, runtime, and model information.
- Third-party and model licenses remain independent of the project license.
- Earlier public revisions that carried the MIT License remain governed by that historical grant. This license change does not revoke MIT permissions retroactively; it applies to future distributions by the copyright holder.

## Model references

- [Inworld Voice Isolator](https://huggingface.co/inworld/voice-isolator)
- [Resemble Enhance](https://huggingface.co/ResembleAI/resemble-enhance)
- [SepFormer DNS-4](https://huggingface.co/speechbrain/sepformer-dns4-16k-enhancement)
- [SepFormer WHAM!](https://huggingface.co/speechbrain/sepformer-wham16k-enhancement)
