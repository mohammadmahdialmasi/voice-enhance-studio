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
    "pytest",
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
