# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.building.build_main import Analysis
from PyInstaller.building.api import PYZ, EXE, COLLECT

REPO = '.'

a = Analysis(
    ['gaia_opal_run.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('config', 'config'),
        ('data', 'data'),
        ('ui', 'ui'),
    ],
    hiddenimports=[
        'PyQt6.QtCore', 'PyQt6.QtGui', 'PyQt6.QtWidgets',
        'kernel', 'kernel.boot',
        'core', 'core.gaia_common', 'core.opal_boot', 'core.boot_service',
        'modules', 'modules.crash_guard', 'modules.bootstrap',
        'apps', 'ui', 'bus', 'edge', 'voice',
        'scripts', 'boot', 'config',
        'supervisor',
    ],
    hookspath=None,
    hooksconfig={},
    runtime_hooks=None,
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Gaia-Opal-v1.0_Final',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    arch=None,
    entry_point=None,
    icon='icons/gaia-opal.ico' if __import__('os').path.exists('icons/gaia-opal.ico') else None,
    version_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Gaia-Opal-v1.0_Final',
)
