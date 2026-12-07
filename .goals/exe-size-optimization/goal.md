# Goal: Reduce Windows Executable Size Safely

## User Request

The user asks to recheck the project files, commits, and packages, and reduce the portable executable/installer size if possible without loss of quality or functionality.

## Refined Goal

Audit the Windows packaging dependency graph and produce smaller portable and installer executables without removing any feature available in the existing packaged app. Build from a clean, isolated environment so unrelated packages in a developer's global Python installation cannot leak into the release. Preserve full source-install support for optional offline inference models and their dependencies.

## Acceptance Criteria

- [ ] Identify and remove only accidental or unused dependencies from the packaged application; preserve its frontend, local API, WAV/MP3/FLAC/OGG processing, Hugging Face model catalogue/metadata/download manager, configured endpoint processing, and installer/portable launch behavior.
- [ ] Keep optional model inference working for source installs with the relevant extras; place model-specific dependencies such as SciPy in the appropriate optional extra and import them only when that model is used.
- [ ] Build portable and installer executables from an isolated Windows build environment, without inheriting packages such as Torch/OpenCV/Jupyter from global Python.
- [ ] Reduce the portable executable by at least 50% from the current 334,813,834-byte baseline while preserving all currently packaged features; publish the matching smaller installer too.
- [ ] Run backend tests, frontend lint/build, verify catalog and download functionality, and smoke-test both new executables from paths with spaces, loopback-only, without system Python or Node in PATH.
- [ ] Document the build isolation, size reduction, and the fact that optional local inference runtimes remain separate from the base app.
- [ ] Commit and push verified changes; keep generated builds out of source control and retain previous artifacts.

## Scope Boundaries

**In scope:**
- PyInstaller build isolation/spec and directly related dependency manifests/import placement.
- Windows build artifacts and packaging documentation; focused tests and smoke checks.

**Out of scope:**
- Removing currently available user-facing features, changing model quality/settings, or altering model weights.
- Bundling heavyweight optional inference runtimes or model weights into the base app.
- Unrelated source cleanup or deleting existing release artifacts.

## Applicable Project Conventions

**Quality gate command:**
- `python -m pytest`
- `npm run lint`
- `npm run build`
- `.\build_windows.ps1 -ArtifactSuffix <unique-name>`

**Commit convention:**
- Conventional commits; builder/inspector commits retain `[B]`/`[I]` markers and `Assisted-by:` trailers.

**Guidelines:**
- No `AGENTS.md`, `CONSTITUTION.md`, or applicable repository guidelines were found in prior reviews.

**Rules:**
- Preserve privacy-by-default processing, curated model-download restrictions, and loopback-only service binding. Do not overwrite or terminate any pre-existing executable/process.
