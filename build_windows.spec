# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

block_cipher = None
root = Path(SPECPATH)

excluded_modules = [
    "cv2",
    "IPython",
    "jedi",
    "matplotlib",
    "pandas",
    "_pytest",
    "pytest",
    "pygments",
    "Pygments",
    "hypothesis",
    "mypy",
    "coverage",
    "numpy._pytesttester",
    "numpy._core._multiarray_tests",
    "numpy._core.tests",
    "numpy.lib.tests",
    "numpy.linalg.tests",
    "numpy.ma.tests",
    "numpy.random.tests",
    "numpy.testing",
    "numpy.tests",
    "pydantic.mypy",
    "pydantic.v1.mypy",
    "pydantic.v1._hypothesis_plugin",
    "dotenv.ipython",
    "scipy",
    "speechbrain",
    "tkinter",
    "torch",
    "torchaudio",
    "torchvision",
    "transformers",
    "inworld",
    "resemble_enhance",
]

def forbidden_archive_name(name):
    value = str(name).replace("\\", "/").lower()
    if value.startswith("_pytest") or value.startswith("pytest") or value.startswith("pygments"):
        return True
    if value.startswith("hypothesis") or value.startswith("mypy") or value.startswith("ipython"):
        return True
    if value.startswith("numpy/") and (
        "_pytesttester" in value
        or "/tests/" in "/" + value
        or value.endswith(".tests")
        or "_multiarray_tests" in value
        or "/testing/" in "/" + value
    ):
        return True
    if (
        "pydantic/mypy" in value
        or "pydantic.v1.mypy" in value
        or "pydantic/v1/mypy" in value
        or "pydantic/v1/_hypothesis_plugin" in value
    ):
        return True
    if "dotenv/ipython" in value:
        return True
    return False

def archive_entry_names(entry):
    if isinstance(entry, (tuple, list)):
        return [str(entry[0])]
    return [str(entry)]

a = Analysis(
    [str(root / "launch_windows.py")],
    pathex=[str(root)],
    binaries=[],
    datas=[(str(root / "dist"), "dist")],
    hiddenimports=["multipart", "uvicorn.loops.auto", "uvicorn.protocols.http.auto", "uvicorn.protocols.websockets.auto", "soundfile"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excluded_modules,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

archive_names = set()
for collection in (a.pure, a.binaries, a.datas):
    for entry in collection:
        for name in archive_entry_names(entry):
            archive_names.add(name)

archive_leaks = sorted(name for name in archive_names if forbidden_archive_name(name))
if archive_leaks:
    raise SystemExit(
        "Developer/test modules would enter the frozen archive: "
        + ", ".join(archive_leaks)
    )

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="VoiceEnhanceStudio",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
)
