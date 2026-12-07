# Inspector Feedback — Iteration 2

**Product commit:** `ed412470d1aa9d1aa1d6e858938f6bd6bbc679d0`
**Verdict: FAIL**

## Summary

The `SizeOptimized2` portable executable and installer exist, meet the size
target, and pass the requested quality gates and packaged runtime smoke checks.
However, a recursive audit of the frozen archive still finds
`pydantic.v1.mypy`, a Pydantic mypy plugin. The goal explicitly requires
excluding Pydantic plugins and developer/test modules, so the build is not yet
clean and this iteration cannot pass.

## Verification evidence

### Quality gates

- `python -m pytest`: **20 passed**, with one existing
  `PytestRemovedIn10Warning` from the AnyIO pytest plugin. The initial attempt
  before the frontend build failed collection because `dist/assets` did not
  exist; after `npm run build`, the requested rerun passed.
- `npm run lint`: **passed**.
- `npm run build`: **passed** (`tsc -b`; Vite 8.4.1 transformed 2,212
  modules).

### Artifact sizes

Measured in `release/output`:

| Artifact | Bytes | Reduction vs. 334,813,834-byte baseline |
|---|---:|---:|
| `VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized2-Portable.exe` | 28,740,866 | 91.4159% |
| `VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized2-Setup.exe` | 30,523,279 | 90.8835% |

The portable saves **306,072,968 bytes**; the 50% threshold is **167,406,917
bytes**, so the size criterion passes. The portable executable has the same
SHA-256 as `release/windows-onedir-SizeOptimized2/VoiceEnhanceStudio.exe`:
`1D5B4EDE5ED40AD1EA30C609C7FFFCD143AAD6D4B2B86670581BD89329CC9FF5`.

### Recursive frozen archive audit — blocking issue

Inspected the portable executable recursively with
`.build-venv-SizeOptimized2\Scripts\pyi-archive_viewer.exe -r -b`. Of 1,166
listed archive lines, the forbidden-module search found **one** match:

- `pydantic.v1.mypy`

This is a Pydantic mypy plugin and is not excluded by the current spec/build
audit, which checks `pydantic.mypy` but not `pydantic.v1.mypy`. The other
requested exclusions were absent: `_pytest`, Pygments, NumPy test helpers and
test modules, `pydantic.mypy`, `pydantic.v1._hypothesis_plugin`,
`dotenv.ipython`, Torch/Torchvision, OpenCV, SciPy, SpeechBrain, Inworld,
Resemble Enhance, and Transformers. `numpy.libs\libscipy_openblas...dll` is
NumPy's bundled OpenBLAS runtime, not the SciPy package.

### Portable and installer smoke tests

Both artifacts were exercised from paths containing spaces. The setup was run
from a spaced path, installed into a spaced path, and uninstalled successfully.
Both portable and installed apps ran with
`PATH=C:\WINDOWS\System32;C:\WINDOWS`, excluding Python and Node:

- UI HTML and bundled JS (250,889 bytes) / CSS (21,082 bytes): HTTP 200.
- `/api/health`: HTTP 200, `{"status":"ok"}`.
- `/api/models`: HTTP 200; all four curated models and a configured local
  endpoint appeared. Endpoint URL/token were not exposed. The four curated
  repositories reported online metadata.
- `/api/models/inworld-voice-isolator/cache` returned the expected cache
  contract. Download response was NDJSON with `started`, two cached `file`
  events, then `complete`. One-byte inspector cache sentinels prevented any
  model-weight download.
- WAV, FLAC, OGG, and a valid MP3 fixture each completed through a local mock
  endpoint and returned a readable 16 kHz WAV.
- The observed app listener was loopback-only: portable
  `127.0.0.1:54318`; installed app `127.0.0.1:56073`.
- Silent setup and uninstall both exited 0; installed executable size was
  28,740,866 bytes.

No full model payloads were downloaded and no real inference model was run.

### Source-install optional model support

The reviewed packaging commit changes only `README.md`, `build_windows.ps1`,
and `build_windows.spec`; model runtime source is unchanged. `pyproject.toml`
still declares the `inworld`, `resemble`, and `speechbrain` extras, including
`scipy>=1.12` in `[speechbrain]`. SciPy is imported only inside
`_enhance_speechbrain`; the Inworld, Resemble, and SpeechBrain engines are
loaded in their model-specific paths. A direct helper check with installed
SciPy and a stub SpeechBrain model resampled 800 frames at 8 kHz to 1,600
frames at 16 kHz. The actual optional engines (`speechbrain`, `torchaudio`,
`inworld`, and `resemble_enhance`) were not installed, so real inference was
not exercised.

## Required follow-up

Exclude `pydantic.v1.mypy` and include it in the build/archive assertions, then
rebuild under a new suffix and repeat the recursive audit and affected smoke
checks. The size and runtime acceptance criteria otherwise pass.

## Prior feedback reviewed

Read this goal's iteration-1 feedback and both related Windows portable
distribution inspector feedback files (iterations 1 and 2).
