# PyInstaller spec — Gaia-Supervisor (one-folder, build RAPIDE)
# cv2 (opencv) exclu du bundle -> copie manuelle dans D:\Gaia\bin\lib\ au deploy.
# Build :  D:\Gaia\.venv\Scripts\python.exe -m PyInstaller build_exe_folder.spec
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
        "uvicorn.lifespan",
    ] + collect_submodules("PyQt6") + collect_submodules("fastapi")
      + collect_submodules("pydantic"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["cv2", "numpy", "torch", "av", "ctranslate2",
               "PyQt6.Qt6.Qsci", "PyQt6.Qt6.QtDesigner",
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
    [],
    exclude_binaries=True,
    name="Gaia-Supervisor",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=r"D:\Gaia\assets\gaia.ico",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Gaia-Supervisor",
)
