# -*- mode: python ; coding: utf-8 -*-
# PyInstaller — Gaia-OS.exe (Gaia-Opal native, sans console, sans serveur :8001)
# Build (Mini-PC) :  powershell -File .\build_opal_exe.ps1

import os
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None
ROOT = os.getcwd()

datas = []
for folder in ("apps", "core", "modules", "kernel", "boot", "skills", "integrations", "static"):
    src = os.path.join(ROOT, folder)
    if os.path.isdir(src):
        datas.append((src, folder))

hidden = [
    "bootstrap",
    "gaia_common",
    "gaia_opal",
    "gaia_chat",
    "ui_cube",
    "os",
    "supervisor",
] + collect_submodules("PyQt6") + collect_submodules("apps") + collect_submodules("kernel") + collect_submodules("core")

a = Analysis(
    ["gaia_opal.py"],
    pathex=[ROOT],
    binaries=[],
    datas=datas,
    hiddenimports=hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "scipy"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

icon = r"D:\Gaia\assets\gaia.ico"
if not os.path.isfile(icon):
    icon = None

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="Gaia-OS",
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
    icon=icon,
)
