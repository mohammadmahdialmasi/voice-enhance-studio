# Goal: Ship a Windows Portable App and Installer

## User Request

The user wants the application fully checked and any problems fixed, then packaged as a portable Windows executable and a normal installer. They also want the app to fetch local AI model sizes online, show them, and let users choose which model files to download.

## Refined Goal

Deliver a reproducible Windows x64 distribution for Voice Enhance Studio: a portable executable and a per-user installer executable that run without requiring Node.js or a system Python installation. The app must safely retrieve current metadata for its curated Hugging Face models, display model download sizes and availability, and let users download model files on demand with clear progress and errors. Keep large weights out of the application installer, store user data and model cache outside the install directory, and accurately disclose any optional inference runtime that is not bundled.

## Acceptance Criteria

- [ ] A Windows x64 portable application executable and a Windows installer executable can be built reproducibly; both launch the bundled frontend and API on loopback without Node.js or a system Python prerequisite.
- [ ] The app fetches file-size metadata for the curated Hugging Face model repositories and displays useful per-model download sizes and model-cache/download state, including graceful offline/error behavior.
- [ ] Users can explicitly download a curated model's required files with visible progress; files are stored in the application user's cache, and the download mechanism cannot accept arbitrary repository IDs or paths.
- [ ] The packaged app and installer work from paths with spaces and do not write model/cache/user data into the installation directory. The server is not exposed on non-loopback interfaces.
- [ ] Existing local inference adapters and endpoint behavior remain intact; the UI clearly distinguishes downloaded model weights from inference dependencies/runtime availability.
- [ ] Tests cover model metadata, download safety/progress/error behavior, and packaged path/launcher behavior as practical; Python tests, frontend lint, and production build pass.
- [ ] Documentation explains how to build and use both Windows distributions, model-size/download behavior, cache location, optional inference runtime limitations, and privacy.
- [ ] The verified changes are committed and pushed to the configured remote; generated installer and portable artifacts are available in the workspace or CI release artifacts.

## Scope Boundaries

**In scope:**
- Windows x64 portable executable and user-level installer packaging, reproducible scripts/specs, and CI artifact publishing.
- Safe online metadata and on-demand download support for the four curated Hugging Face model repositories.
- Startup/asset paths, model/cache storage, UI, tests, and directly related documentation.

**Out of scope:**
- Bundling multi-gigabyte model weights into the executable or installer.
- Guaranteeing local inference on every device without the selected model's optional runtime dependencies; availability must be explicit.
- macOS/Linux desktop installers, user accounts, audio cloud storage, or arbitrary third-party model-code execution.

## Applicable Project Conventions

**Quality gate command:**
- `python -m pytest`
- `npm run lint`
- `npm run build`

**Commit convention:**
- Conventional commits; builder/inspector iteration commits retain their `[B]`/`[I]` marker and `Assisted-by:` trailer.

**Guidelines:**
- No `AGENTS.md`, `CONSTITUTION.md`, or applicable repository guidelines were found in the prior repository review.

**Rules:**
- Keep model downloads restricted to the curated catalogue, never commit credentials or model weights, preserve local-by-default audio processing, and bind the local service to loopback only.
