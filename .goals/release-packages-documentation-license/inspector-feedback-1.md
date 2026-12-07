# Inspector Feedback — Iteration 1

**Verdict: FAIL**

## Acceptance criteria

### 1. Bilingual README and screenshots — PASS

- `README.md` is English-first and `README.fa.md` provides a complete Persian companion.
- Both guides reference and package the real application screenshots:
  `docs/screenshots/voice-enhance-en.png` and
  `docs/screenshots/voice-enhance-fa.png`.
- Installation, model, privacy, Docker, and verification details are consistent across both guides.
- Screenshot PNGs are non-empty packaged copies (657,629 and 634,699 bytes) and visibly show the application in English and Persian RTL layouts.

### 2. Restrictive proprietary license — PASS

- `LICENSE` limits original-project use to personal, non-commercial purposes and prohibits commercial use, sale, redistribution, unauthorized copying/modification, and derivative use except where law requires.
- It expressly limits the grant to original Voice Enhance Studio materials.
- It preserves upstream third-party/model rights and prospectively excludes retroactive revocation of historical MIT grants.
- README and README.fa accurately summarize the historical-MIT limitation.

### 3. Third-party notices — PASS

- `THIRD_PARTY_NOTICES.md` separately covers runtime/build components, fonts, model runtimes, model weights, and upstream license terms.
- It explicitly states that the proprietary license does not replace upstream licenses.
- Notices include PyInstaller, Python, frontend libraries, Inno Setup, fonts, and curated model entries.

### 4. Clean Windows x64 package — PASS

- `release/package-v1.0.0` contains portable EXE, installer EXE, English/Persian READMEs, license, third-party notices, release notes, checksums, and both screenshots under `docs/screenshots`.
- The package ZIP lists exactly the package files and contains no stale files or stale build artifacts.
- The portable and installer package copies match the corresponding `release/output` assets by SHA-256:
  - Portable: `cb6700067fcf3320c9a2fea5a2fad8711d0a68842d336575fdf8d5e2e7b21396`
  - Installer: `8b3224b1cc481d8a24e32c4a3a5145eab5d0c966b8c10ae3fc4da7994ad69403`
- The release ZIP SHA-256 is `bfce6c8de509d7ea56ff88fa34f0f2df7f646f29e80635be141f2bc53392d7a1`; `release/output/SHA256SUMS-v1.0.0.txt` records all three output assets correctly.

### 5. Tag-based CI asset selection — PASS

- `.github/workflows/ci.yml` runs the Windows build only for tag refs.
- It verifies exactly four named output assets and verifies the portable, installer, and ZIP against the tag checksum file.
- Its explicit upload list contains only the portable EXE, installer EXE, ZIP, and checksum file.
- Build script refusal against existing named artifacts and package staging prevents accidental reuse/overwrite of stale named outputs.

### 6. GitHub Release, tag, and repository synchronization — FAIL

- The GitHub `v1.0.0` release is **a draft**: `isDraft=true`, `publishedAt=null`, and no published timestamp.
- GitHub's tag ref `refs/tags/v1.0.0` does not exist (`git ls-remote --tags origin` returned no tag and the Git refs API returned 404).
- Local repository has no `v1.0.0` tag.
- A draft release does exist with tag name `v1.0.0`, so the desired tag/release state is not synchronized.
- `HEAD` and `origin/main` both point to `aed79783424c51b0795f259628eee95826ccd6f4`; the branch is synchronized and ahead/behind is zero, but the release tag is absent.
- This fails the requirement for a published GitHub release and the requirement for no pre-existing release/tag collision.
- The draft release's asset set is exactly the four intended names. Their uploaded sizes/digests match the local intended assets:
  - SHA256SUMS-v1.0.0.txt is present as the checksum companion.
  - Portable digest matches `cb670006...`.
  - Installer digest matches `8b3224b1...`.
  - ZIP digest matches `bfce6c8d...`.

## Quality gates

- Python: `python -m pytest` — PASS, 20 tests passed.
- Frontend lint: `npm run lint` — PASS (`oxlint`).
- Frontend build: `npm run build` — PASS (`tsc -b && vite build`, 2212 modules transformed).
- Package ZIP contents — PASS.
- Package and output executable hashes — PASS and synchronized.
- Worktree before inspector process files: clean with respect to product files; only `.goals/...` is untracked.

## Required correction

Create/publish the `v1.0.0` GitHub release from commit `aed79783424c51b0795f259628eee95826ccd6f4`, create the matching `v1.0.0` tag, remove or resolve the existing draft with the same tag name, and publish only the four intended assets listed above. Do not upload stale local build names.
