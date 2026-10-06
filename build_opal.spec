# -*- mode: python ; coding: utf-8 -*-
import sys, os
from pathlib import Path

ROOT = os.path.abspath(os.getcwd())
datas = []

# Inclusion des assets d'atelier (logos gravés, cadrans Bourdon, plaques)
assets_dir = os.path.join(ROOT, 'assets')
if os.path.exists(assets_dir):
    datas.append((assets_dir, 'assets'))

# Dossiers sources de l'application
for folder in ['ui', 'modules', 'core', 'apps', 'config', 'skills']:
    p = os.path.join(ROOT, folder)
    if os.path.exists(p):
        datas.append((p, folder))

for f in ['gaia.json', 'VERSION']:
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        datas.append((p, '.'))

binaries = []
rust_release = os.path.join(ROOT, 'rust', 'target', 'release')
for ext in ['*.pyd', '*.dll']:
    import glob
    for b in glob.glob(os.path.join(rust_release, ext)):
        binaries.append((b, '.'))

hidden_imports = [
    'PyQt6', 'PyQt6.QtCore', 'PyQt6.QtGui', 'PyQt6.QtWidgets', 'PyQt6.QtNetwork',
    'PyQt6.sip', 'requests', 'urllib3', 'PIL', 'PIL.Image', 'psutil'
]

# Exclusion stricte des modules lourds dont les DLL sont bloquées par Windows 11
excludes = [
    'torch', 'transformers', 'cv2', 'opencv', 'sklearn', 'scipy', 'regex',
    'matplotlib', 'tkinter', 'pytest', 'dask', 'narwhals', 'cupy',
    'core.feedback_lora', 'core.feedback_learning'
]

a = Analysis(
    ['gaia_opal.py'],
    pathex=[ROOT],
    binaries=binaries,
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

icon_path = os.path.join(ROOT, 'assets', 'icons', 'gravure', 'logo.ico')
if not os.path.exists(icon_path):
    icon_path = None

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Gaia-Opal-1.0_Final',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    icon=icon_path,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Gaia-Opal-1.0_Final',
)
