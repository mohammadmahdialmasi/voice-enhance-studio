# Inspector Feedback — Iteration 1

**Product commit:** `c2d7c09bff8e587cc5b26de1e53ba3f248ef44d5`
**Verdict: FAIL**

## Blocking finding

The live Hugging Face metadata/download path is broken for the current API response shape, so the primary model-size and on-demand download acceptance criteria are not met.

In `backend/app/catalog.py`, `fetch_model_metadata()` creates the `httpx.Client` in a `with` block, then processes sibling records after that block. Current live Hugging Face responses for all four curated repositories omit each sibling's `size`. The fallback therefore calls `client.head()` after the client has closed. I confirmed the resulting exception is `RuntimeError("Cannot send a request, as the client has been closed.")`, which is wrapped as `Unable to reach Hugging Face model metadata.` The live API returned HTTP 200; this is a client-lifecycle defect, not an offline condition.

Evidence:

- Direct live requests to all four curated repositories returned HTTP 200. Supported weight/config sibling records had `size: null`/no `size` (for example `denoiser.safetensors`, `brain.ckpt`, and `config.json`).
- The packaged app's `/api/models` returned all four curated models with `download.status = "offline"` and the generic metadata error, despite successful HTTP 200 metadata GETs in its logs.
- A POST to `/api/models/inworld-voice-isolator/download` returned HTTP 200 but terminated the response before any NDJSON event (`curl: (18) transfer closed with outstanding read data remaining`). The UI cannot receive progress or the stream's structured error.
- This blocks size display and real downloads. The metadata test should cover missing `size` fields and assert successful HEAD size fallback while the client remains open; download tests should verify errors are streamed rather than aborting the response.

## Verification results

| Area | Result and evidence |
|---|---|
| Python tests | `python -m pytest`: **16 passed**, 1 third-party AnyIO deprecation warning. Existing tests do not exercise the missing-size/closed-client case or successful streaming. |
| Frontend checks | `npm run lint`: **passed**. `npm run build`: **passed**. |
| Packaged frontend/API | Freshly built portable executable and freshly compiled installer-built app both served `/` and `/api/health` with HTTP 200. Bundled JS and CSS each returned HTTP 200 and contained the expected UI. |
| Runtime prerequisites | Both smoke launches worked with `PATH=C:\WINDOWS\System32;C:\WINDOWS`, excluding Python and Node locations. |
| Loopback and paths | Portable app served on `127.0.0.1:51465`; installed app served on `127.0.0.1:61596`. `netstat` showed loopback listeners only. Both were launched from paths containing spaces. |
| Installer and cache | Inno Setup compiled the current PyInstaller output. A silent user-mode install into a scoped path with spaces completed; the installed executable passed the same API/frontend checks. The install directory contained only the app and uninstaller files; the explicitly configured user cache was outside it. The scoped install was subsequently uninstalled. |
| Curated downloads | Ad-hoc mocked checks passed for curated-repository restriction, supported/safe file filtering, offline metadata error conversion, and `started`/`progress`/`complete` events with files stored under the configured cache. An arbitrary model ID was rejected by the API with HTTP 404. These checks do not replace committed regression tests. |
| Artifacts | Existing `release/output/VoiceEnhanceStudio-1.0.0-Windows-x64-Portable.exe` exists (334,813,101 bytes); `VoiceEnhanceStudio-1.0.0-Windows-x64-Setup.exe` exists (332,817,184 bytes). The fresh PyInstaller output was 334,813,349 bytes and was the executable used for the smoke tests; the fresh Inno Setup smoke build was 332,815,684 bytes. |

## Packaging caveat

The `.\build_windows.ps1` run completed npm build, dependency setup, and PyInstaller successfully, but exited while copying over the existing portable output because that file was locked by a pre-existing app process (PID 3164). I did not terminate that unrelated process. I copied the fresh PyInstaller output to a scoped smoke path and compiled the installer from that output with Inno Setup; both resulting apps were exercised successfully. Thus the individual build and installer stages were checked, but the end-to-end script did not finish in this workspace.

## Required follow-up

Keep the metadata client alive for HEAD fallbacks (or use another valid size-resolution strategy), then add regression tests for live-shaped metadata with absent sizes and for the download stream's progress/error contract. Re-run all three quality gates and repeat the packaged download smoke test before marking the goal complete.
