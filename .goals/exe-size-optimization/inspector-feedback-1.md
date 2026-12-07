# Inspector Feedback — Iteration 1

## Verdict: FAIL

The large size-reduction target and runtime smoke checks pass, but the frozen
portable archive still contains substantial developer/test tooling. This
violates the request to independently exclude accidental developer modules and
means the build is not yet a clean runtime-only package.

## Evidence

### Quality gates

- `python -m pytest` (Python 3.14.6): **20 passed**, with one existing
  `PytestRemovedIn10Warning` from the AnyIO pytest plugin.
- `.build-venv-SizeOptimized\Scripts\python.exe -m pytest` (isolated Python
  3.13.9): **20 passed**.
- `npm run lint`: **passed**.
- `npm run build`: **passed** (`tsc -b`, Vite 8.4.1; 2,212 modules
  transformed).
- The built frontend included a 250,889-byte JavaScript bundle and a 21,082-byte
  CSS bundle; both were served successfully by each executable.

### Artifact sizes

Measured in `release\output`:

| Artifact | Bytes | Reduction vs. 334,813,834-byte baseline |
|---|---:|---:|
| `VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized-Portable.exe` | 30,990,654 | 90.74% |
| `VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized-Setup.exe` | 32,760,688 | 90.22% |

Both meet the 50% reduction threshold. The README's stated sizes match.

### Frozen archive audit — blocking issue

Inspected the portable executable recursively with the isolated environment's
`pyi-archive_viewer.exe -r -b`. The archive does not contain the heavyweight
optional inference packages (`torch`, `torchaudio`, `torchvision`, `cv2`,
`scipy`, `speechbrain`, `inworld`, `resemble_enhance`, or `transformers`), and
the actual `IPython` package was not present. However, the archive does contain
developer/test-only modules, despite `pytest` being listed in the PyInstaller
exclusions:

- `_pytest`, `_pytest._version`, and `_pytest.outcomes` (3 archive entries).
- **340 Pygments archive entries**, including its lexer and style collections.
- `numpy._pytesttester` and NumPy's `_multiarray_tests` extension.
- `pydantic.mypy` and `pydantic.v1._hypothesis_plugin`.
- `dotenv.ipython`, a separate python-dotenv integration module (not the
  `IPython` package).

The isolated build venv contains pytest and its test dependencies because the
build script installs `.[build,test]` before running PyInstaller. The spec
excludes `pytest` but not `_pytest` or the other test/developer modules. The
archive therefore still includes unrelated tooling from the build environment.
Please remove these modules from the frozen package or keep test dependencies
out of the environment used for the PyInstaller analysis, then inspect the
rebuilt archive again. `numpy.libs\libscipy_openblas64_...dll` is NumPy's
bundled OpenBLAS library; it is not the SciPy package.

### Executable and installer smoke checks

Both published executables were copied/run from paths containing spaces, with
`PATH` restricted to `C:\WINDOWS\System32;C:\WINDOWS` (no Python or Node.js):

- Portable executable: started; `/api/health` returned `{"status":"ok"}`.
- Installer: ran silently in per-user mode into an Inspector-scoped path with
  spaces, installed the 30,990,654-byte executable, and uninstalled cleanly
  (setup and uninstall exit codes 0).
- Both applications served the frontend HTML and its JS/CSS assets.
- Both listened on a verified `127.0.0.1` address only:
  portable `127.0.0.1:63590`, installed app `127.0.0.1:63616`.
- The four curated local models plus a configured hosted endpoint appeared in
  `/api/models`. Model metadata/cache response shape and endpoint URL/token
  redaction were checked. Public Hugging Face metadata requests succeeded.
- The curated download route returned the expected `started`, cached-file, and
  `complete` NDJSON events. Tiny Inspector-only cache sentinels prevented
  downloading model weights; unknown repositories returned 404.
- WAV, FLAC, and OGG requests completed through a local mock endpoint and
  returned WAV output. Malformed WAV, MP3, FLAC, and OGG each returned 400;
  unsupported AAC returned 415 and an unknown model returned 404.

No valid MP3 fixture could be produced because an MP3 encoder (`ffmpeg`/LAME)
was unavailable. The backend's existing mocked MP3 decode/response test passed.
No actual model weights or optional inference runtimes were installed or
downloaded. The existing pre-task baseline executable process was left running;
only Inspector-launched processes were stopped.

### Optional SpeechBrain dependency

- `pyproject.toml` keeps SciPy out of base dependencies and declares
  `speechbrain>=1.0`, `torchaudio>=2.1`, and `scipy>=1.12` in the
  `speechbrain` extra. The Inworld and Resemble extras remain present.
- `requirements.txt` also no longer declares base SciPy.
- `test_processing_import_does_not_require_scipy` passed in both test runs.
- Independently exercised `_enhance_speechbrain` using real SciPy 1.18.1 and a
  stub model: an 8 kHz/800-frame input was resampled to 16 kHz/1,600 frames,
  passed to the model, and returned at 16 kHz.

## Required follow-up

Remove or prevent the developer/test modules identified above from entering the
PyInstaller archive, rebuild with a new artifact suffix, and repeat archive
inspection and the relevant smoke/size checks. The current artifacts are
already below the size threshold, but this iteration cannot pass while those
unrelated modules remain bundled.
