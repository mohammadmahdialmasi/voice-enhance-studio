# Windows Executable Size — Completion Summary

## Result

The Windows packaging build now uses an isolated, test-free environment and excludes unused developer and optional inference modules from the frozen application. The source-install model extras remain intact, with SciPy loaded only for SpeechBrain processing. The new portable executable is **27,442,652 bytes**, down from **334,813,834 bytes** (**91.80% smaller**, saving 307,371,182 bytes). The matching installer is **29,232,037 bytes**.

## Acceptance criteria

1. **No runtime feature removed:** Preserved the bundled frontend/API, WAV/MP3/FLAC/OGG paths, model metadata/download manager, configured endpoints, and local launch behavior. Both artifacts passed loopback, UI/API, and restricted-PATH smoke tests.
2. **Optional source inference preserved:** Inworld, Resemble, and SpeechBrain extras remain available for source installs; SciPy moved to the SpeechBrain extra and its import is lazy.
3. **Isolated build:** The Windows build uses an isolated environment without test dependencies and applies explicit PyInstaller exclusions plus a forbidden-module archive audit.
4. **Size target:** Portable and installer artifacts each exceed 90% reduction against the previous portable baseline.
5. **Verification:** `python -m pytest` passed (**20 tests**); `npm run lint` and `npm run build` passed. The recursive archive audit found zero prohibited development, test, scientific, or model-runtime modules.
6. **Documentation:** README describes isolated packaging, updated sizes, and the optional runtime limitation.
7. **Commit and push:** Product changes are committed; the final push is pending.

## Iteration history

- **Iteration 1 — FAIL:** A global Python environment leaked heavyweight libraries such as Torch, OpenCV, SciPy, Transformers, pandas, and Jupyter into the executable.
- **Iteration 2 — FAIL:** The build environment still included test tooling, leaving Pygments and test/plugin modules in the archive.
- **Iteration 3 — FAIL:** One Pydantic v1 mypy plugin remained in the archive.
- **Iteration 3 — PASS:** Built from an isolated test-free environment, added the final plugin exclusion and archive assertion, then independently verified both executable artifacts and application behavior.

## Artifacts

- Portable: `release/output/VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized3-Portable.exe` — 27,442,652 bytes.
- Installer: `release/output/VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized3-Setup.exe` — 29,232,037 bytes.

## Limitations

The executables intentionally omit model weights and optional inference runtimes. The curated model downloader and hosted endpoint functionality remain; real model inference was not run during this size-focused verification.
