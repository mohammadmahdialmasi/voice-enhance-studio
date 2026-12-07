# Third-Party Notices

Voice Enhance Studio incorporates or may invoke independently licensed software,
fonts, and model artifacts. Their upstream notices and terms continue to apply.
The proprietary project license applies only to original Voice Enhance Studio
materials. It does not replace or supersede any upstream license.

## Software runtime and libraries

The Windows build is created with PyInstaller and includes or may load the
following runtime families. Installations created from source may include
additional packages selected by the corresponding extras.

| Component | Upstream license / notice |
|---|---|
| PyInstaller and bootloader | GNU General Public License v2 with the PyInstaller Bootloader Exception for redistribution of frozen applications; see upstream project files |
| Python and the Python standard library | PSF License |
| FastAPI | MIT License |
| Uvicorn | BSD-style license |
| NumPy | BSD 3-Clause License |
| python-soundfile / SoundFile | BSD 3-Clause License |
| libsndfile | LGPL-2.1-or-later |
| miniaudio / miniaudio Python bindings | See upstream package: miniaudio is commonly distributed under public-domain/MIT terms; confirm the installed package version |
| HTTPX | BSD 3-Clause License |
| python-multipart | Apache-2.0 |
| python-dotenv | BSD-3-Clause License |
| React | MIT License |
| React DOM | MIT License |
| Vite | MIT License |
| TypeScript | Apache-2.0 |
| Lucide | ISC License |
| Oxlint | MIT License |
| Inno Setup | Inno Setup License; the compiler is a separate build tool |

The exact installed dependency versions, transitive dependencies, and complete
license texts must be obtained from the packages distributed upstream. This
document is a notice index, not a grant or replacement of upstream terms.

## Optional model runtimes

These runtimes are not bundled in the base Windows release:

- PyTorch / torchaudio: upstream license and notices; separate installation
- SpeechBrain: Apache-2.0
- SciPy: BSD-3-Clause; used only by compatible SpeechBrain integrations
- Resemble Enhance: upstream MIT license for its repository as stated in its model card
- Inworld Voice Isolator package: Apache-2.0 model package; verify package and model terms
- Hugging Face clients/endpoints: packages and endpoint services remain separately licensed

## Fonts

The interface bundles web-font packages and includes their font files in source/build
outputs where applicable:

- DM Sans: SIL Open Font License 1.1
- Manrope: SIL Open Font License 1.1
- Vazirmatn: SIL Open Font License 1.1

SIL OFL font use includes upstream copyright and license notices; the OFL permits
bundling and redistribution when its conditions are met. Verify the installed
font package metadata and retain its upstream notice text.

## Curated models and weights

No model weights are included in this source repository or Windows release. The
application does not download arbitrary repositories. A separate curated download
requires explicit action and remains under the model author's terms.

| Model | Model-card location | Model license/terms |
|---|---|---|
| Inworld Voice Isolator | https://huggingface.co/inworld/voice-isolator | Apache-2.0; verify current card and package terms |
| Resemble Enhance | https://huggingface.co/ResembleAI/resemble-enhance | MIT; verify current card and package terms |
| SepFormer DNS-4 | https://huggingface.co/speechbrain/sepformer-dns4-16k-enhancement | Apache-2.0 |
| SepFormer WHAM! | https://huggingface.co/speechbrain/sepformer-wham16k-enhancement | Apache-2.0 |
| NVIDIA NemotronLabs RE-USE | https://huggingface.co/nvidia/NVIDIA-NemotronLabs-RE-USE | OpenMDW-1.1; hosted candidate only, not a built-in adapter |
| Arbitrary Hugging Face endpoint | User-configured model card | Model author and endpoint terms govern |

Hugging Face metadata or model downloads may be subject to Hugging Face terms,
model-card restrictions, acceptable-use policies, and applicable export or data
laws. Internet metadata and weights are separate from the application binary.

## Privacy and attribution

No audio upload or model request occurs in the base loopback workflow unless the
user configures and selects a hosted endpoint. Third-party components receive no
special rights from this project license.
