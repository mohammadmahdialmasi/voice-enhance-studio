# Goal: Prepare the First Public Release

## User Request

The user wants the release/package setup cleaned up and made consistent, the README improved with real screenshots of the application in both languages, the portable and installer executables placed in the appropriate package/release, and the project's license changed to prohibit sale, commercial use, and unauthorized copying.

## Refined Goal

Prepare a coherent first GitHub release for Voice Enhance Studio: bilingual English/Persian documentation with real interface screenshots, a clean Windows x64 portable/installer package with checksums and legal notices, and a proprietary non-commercial license for original project materials. Keep third-party component/model licenses separate and disclose that changing the license cannot retroactively revoke MIT rights attached to earlier public revisions.

## Acceptance Criteria

- [ ] README provides a clear English-first entry point and a complete Persian companion, with the supplied real English and Persian UI screenshots and consistent installation/model/privacy details.
- [ ] Replace the project's MIT license for future distributions with a clear restrictive proprietary license: personal non-commercial use only, no commercial use, sale, redistribution, or unauthorized copying/modification. Clearly scope the license to original project materials and state the historical MIT limitation.
- [ ] Add a third-party notices document for bundled runtime/build components, fonts, model runtimes, and model weights; do not claim the proprietary license overrides their upstream licenses.
- [ ] Produce a clean Windows x64 release package containing the optimized portable executable, installer executable, bilingual docs/screenshots, license/notices, and SHA-256 checksums. Include the installer documentation where appropriate.
- [ ] Configure tag-based CI to build and publish only the intended release assets, without uploading stale artifacts from previous local builds.
- [ ] Create and verify a GitHub Release using the current optimized executables; the repository must contain no pre-existing release/tag collision.
- [ ] Run Python tests, frontend lint/build, verify checksums/package contents and release assets, and leave the worktree clean and synchronized.

## Scope Boundaries

**In scope:**
- README.md, README.fa.md, screenshots, release notes, license/notices, release packaging and tag workflow.
- Final optimized Windows x64 EXE/installer assets and GitHub release publication.

**Out of scope:**
- Claiming to prevent technically possible copying or providing legal advice.
- Applying the new license retroactively to prior public commits or overriding licenses of third-party packages/models.
- Changing audio/model-processing behavior or bundling inference runtimes/weights into the release.

## Applicable Project Conventions

**Quality gate command:**
- `python -m pytest`
- `npm run lint`
- `npm run build`
- `.\build_windows.ps1 -ArtifactSuffix <release-name>`

**Commit convention:**
- Conventional commits; builder/inspector iteration commits retain `[B]`/`[I]` markers and `Assisted-by:` trailers.

**Guidelines:**
- No `AGENTS.md`, `CONSTITUTION.md`, or applicable repository guidelines were found in prior reviews.

**Rules:**
- Do not overwrite or delete previous release artifacts; upload only explicitly named current assets. Preserve third-party license notices, user privacy, and the existing model/runtime limitations.
