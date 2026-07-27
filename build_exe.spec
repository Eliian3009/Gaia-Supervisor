# PyInstaller spec — Gaia-Supervisor (.exe autonome, one-file, windowed)
# Build :  D:\Gaia\.venv\Scripts\python.exe -m PyInstaller build_exe.spec
import os
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

a = Analysis(
    ["gaia_app.py"],
    pathex=[os.getcwd()],
    binaries=[],
    datas=[("static", "static")],
    hiddenimports=[
        "supervisor", "uvicorn", "uvicorn.loops", "uvicorn.protocols",
        "uvicorn.lifespan", "pywin32",
    ] + collect_submodules("PyQt6") + collect_submodules("fastapi")
      + collect_submodules("pydantic") + collect_submodules("cv2"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["PyQt6.Qt6.Qsci", "PyQt6.Qt6.QtDesigner",
               "PyQt6.Qt6.QtQml", "PyQt6.Qt6.QtQuick"],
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
    name="Gaia-Supervisor",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=r"D:\Gaia\assets\gaia.ico",
)
