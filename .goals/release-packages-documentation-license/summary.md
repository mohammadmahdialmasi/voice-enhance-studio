# Goal Summary: First Public Release

## Outcome

The first public release, [v1.0.0](https://github.com/mohammadmahdialmasi/voice-enhance-studio/releases/tag/v1.0.0), is published. The `v1.0.0` tag points to `7ffc67816a58a6934a3bd6625f922d2fb0af83fc`; the tag-triggered GitHub Actions run passed.

## Acceptance criteria

- Added an English-first [README](../../README.md), a complete [Persian README](../../README.fa.md), and real English and Persian screenshots in `docs/screenshots/`.
- Replaced the project's future-use license with restrictive personal, non-commercial terms for original project materials, explicitly preserving historical MIT grants and separate third-party/model licenses.
- Added [third-party notices](../../THIRD_PARTY_NOTICES.md) covering dependencies, fonts, model runtimes, and model weights.
- Packaged the portable executable, installer, bilingual documentation, screenshots, legal notices, release notes, and SHA-256 manifest in the Windows x64 release ZIP. The installer includes the relevant documentation and legal notices.
- Updated tag-based CI to build and publish only explicitly named release assets and verify their checksums.
- Published the release with exactly four assets: portable executable, installer, package ZIP, and checksum manifest.
- Python tests (20), frontend lint, frontend production build, package/hash checks, and tag-triggered Windows release workflow all passed.

## Iterations

1. **FAIL:** Documentation, license, package, and checks passed, but the existing GitHub release was a draft without a matching tag.
2. **PASS:** Added CI handling for the existing draft, created/pushed the matching tag, and published the release. Independent verification confirmed the tag target, asset set, checksums, and successful workflow.

## Published assets

| Asset | SHA-256 |
|---|---|
| `VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0-Portable.exe` | `2ad0f876aa16db563a20114eac6b1e5749311ceda64cf1f3914a09b291ef64cc` |
| `VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0-Setup.exe` | `a5b6e1f85035d4bdda5a0cfa7eb93b90de840b5b18c3b18450e635ba71797c6a` |
| `VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0.zip` | `43c6d3a1b9f659a046c776a7b2f69c20dacfaeba9a7c0d6a079ff7aed5ad54ec` |

The release also includes `SHA256SUMS-v1.0.0.txt`, which contains the three asset hashes above.

## Recommendations and limitations

- The new license does not revoke MIT rights granted to historical public revisions, and third-party/model terms remain independent. Have counsel review the license if it will be relied on commercially.
- Model weights and optional inference runtimes are not bundled; users should check each model's license and acquire any required runtime separately.
- The portable executable is approximately 29 MB, the installer approximately 32 MB, and the complete ZIP approximately 61 MB.
