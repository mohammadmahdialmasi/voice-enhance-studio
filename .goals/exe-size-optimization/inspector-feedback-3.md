# Inspector Feedback — Iteration 3

**Product commit reviewed:** `9e57c0e`
**Verdict: PASS**

## Summary

The iteration-3 change explicitly excludes `pydantic.v1.mypy` in both the
PyInstaller spec and the build-time archive assertion. A recursive audit of
the `SizeOptimized3` portable archive found none of the requested development,
test, scientific, or optional inference packages. Both artifacts exceed the
50% reduction target, and the portable and installed applications passed
spaced-path, restricted-PATH, loopback, UI, API, model-catalog, download, and
audio smoke checks.

## Artifact size and identity

Baseline: **334,813,834 bytes**; maximum passing size at 50% reduction:
**167,406,917 bytes**.

| Artifact | Bytes | Saved vs. baseline | Reduction | Result |
|---|---:|---:|---:|---|
| `VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized3-Portable.exe` | 27,442,652 | 307,371,182 | 91.8036% | PASS |
| `VoiceEnhanceStudio-1.0.0-Windows-x64-SizeOptimized3-Setup.exe` | 29,232,037 | 305,581,797 | 91.2692% | PASS |

Both files exist in `release/output`. The portable SHA-256 is
`B62F9B72F6A5240511CFA5274FAD29C55BEF33B09DED005E0E1C0ABD545F0B66`; it
matches the `release/windows-onedir-SizeOptimized3/VoiceEnhanceStudio.exe`
byte-for-byte. The installer SHA-256 is
`0E565DBBA3C14112F2A796307574AC32C95C2BDA8A0582C30D99FD521D4B60DA`.

## Quality gates

- `python -m pytest`: **20 passed**, with one existing AnyIO
  `PytestRemovedIn10Warning`.
- `npm run lint`: **passed**.
- `npm run build`: **passed**; Vite transformed 2,212 modules and emitted the
  expected JS and CSS assets.

## Recursive archive and build-audit review

Ran `.build-venv-SizeOptimized3\Scripts\pyi-archive_viewer.exe -r -b` against
the portable executable. The recursive listing contained **980 entries** and
the independent forbidden-pattern search found **zero hits** for:

- `_pytest`, Pygments, NumPy test helpers/modules, or `_multiarray_tests`;
- `pydantic.mypy`, `pydantic.v1.mypy`, or Pydantic's Hypothesis plugin;
- `dotenv.ipython` or IPython;
- Torch/TorchAudio/TorchVision, OpenCV, SciPy, SpeechBrain, Inworld,
  Resemble Enhance, Transformers, ONNX Runtime, TensorFlow, or Keras.

Review of `build_windows.spec` and `build_windows.ps1` confirms that the
specification excludes `pydantic.v1.mypy` and its archive-name check covers
both dotted and path-form names. The PowerShell post-build assertion includes
the newly excluded plugin as well as the earlier leaks. A broad text search
also returned NumPy's `numpy.libs\libscipy_openblas64_...dll`; this is NumPy's
bundled OpenBLAS library, not the SciPy package or a SciPy module.

## Portable and installed application smoke checks

Copied and launched the portable executable from a path containing spaces.
Installed the setup executable into a separate spaced path, launched the
installed application, and uninstalled it. Both applications ran with
`PATH=C:\Windows\System32;C:\Windows`, so system Python and Node were not
available to the app.

For **both** portable and installed builds:

- UI HTML, JavaScript, and CSS returned HTTP 200.
- `/api/health` returned `{"status":"ok"}`.
- `/api/models` listed all four curated models and a configured local
  Hugging Face endpoint; endpoint URL and token were not exposed.
- The model-cache endpoint returned its cache location and state. The curated
  download stream returned `started`, cached-file events, and `complete`;
  an arbitrary model download was rejected with 404. One-byte inspector cache
  sentinels prevented downloading model weights.
- WAV, FLAC, and OGG uploads round-tripped through a local mock endpoint and
  returned WAV output. Malformed MP3 was rejected with 400.
- The application listener was loopback-only: portable
  `127.0.0.1:61942`; installed `127.0.0.1:61557`.

Installer and uninstaller both exited **0**; the installed executable was
removed on uninstall. The existing backend MP3 response test passed in the
Python test run, and iteration-2 feedback records a successful valid-MP3
round-trip through a mock endpoint. A valid MP3 fixture was not regenerated
for this iteration because neither an encoder nor a fixture is present in the
workspace; only malformed-MP3 rejection was freshly exercised here.

## Source-install optional runtimes

The reviewed aggregate product diff preserves the `inworld`, `resemble`, and
`speechbrain` extras. SciPy is absent from base dependencies and remains in
`[speechbrain]`; `scipy.signal.resample_poly` is imported only inside the
SpeechBrain helper. Inworld, Resemble, and SpeechBrain imports remain confined
to their model-specific paths. The test that imports `backend.app.processing`
while blocking SciPy imports passed. Optional inference packages and model
weights were not installed or run; they remain intentionally outside the
base Windows bundle.

## Caveats

No full model weights were downloaded and no real inference runtime was run.
Model metadata requests were read-only. No product files were changed by this
inspection.

## Prior feedback and final verdict

Read both prior feedback files. Their blockers were respectively leaked
developer/test modules and `pydantic.v1.mypy`; this archive has none of the
identified leaks. With the size, quality-gate, runtime, loopback, installer,
and optional-extra evidence above, iteration 3 **PASSes**.
