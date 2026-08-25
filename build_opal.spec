# -*- mode: python ; coding: utf-8 -*-
# Gaia-Opal RELEASE — one-folder CONSOLE (fenetre cachee au boot)
# - excludes modules cv2/torch (devices/face_engine/faces/cam_ext/usb_watch)
# - NE bundlise PAS les DLLs VC++ runtime (VCRUNTIME/MSVCP/api-ms-win) :
#   fournies par le système Windows -> évite conflit de version -> EXIT=127
import sys, os
from pathlib import Path

ROOT = Path(SPECPATH).resolve()

_version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
_dist_name = f'Gaia-Opal-{_version}'

EXCLUDE_MODS = [
    'tkinter', 'matplotlib', 'PIL', 'cv2', 'scipy', 'pandas',
    'torch', 'ctranslate2', 'onnxruntime', 'onnx', 'transformers',
    'av', 'tokenizers', 'tensorboard', 'protobuf',
    'piper', 'espeak', 'espeakng', 'safetensors', 'hf_xet',
    'face_engine', 'devices', 'modules.devices', 'modules.face_engine',
    'core.routers.faces',
    'PyQt6.QtSensors', 'PyQt6.QtSerialPort', 'PyQt6.QtXml',
    'PyQt6.QtWebKit', 'PyQt6.QtWebEngine', 'PyQt6.QtMultimedia',
    'PyQt6.QtBluetooth', 'PyQt6.QtNetwork', 'PyQt6.QtSql',
    'PyQt6.QtTest', 'PyQt6.QtDBus', 'PyQt6.QtQml', 'PyQt6.QtQuick',
    'PyQt6.QtUiTools',
]

BAD_PY = ('devices.py', 'face_engine.py', 'faces.py')
# DLLs runtime a NE PAS bundliser (fournies par Windows) -> évite EXIT=127
BAD_DLL = ('vcruntime', 'msvcp', 'api-ms-win', 'concrt', 'ucrtbase', 'vcruntime140_1')

a = Analysis(
    [str(ROOT / 'gaia_opal.py')],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ROOT / 'kernel'), 'kernel'),
        (str(ROOT / 'core'), 'core'),
        (str(ROOT / 'core' / 'server_life.py'), 'core'),
        (str(ROOT / 'modules'), 'modules'),
        (str(ROOT / 'edge'), 'edge'),
        (str(ROOT / 'ui'), 'ui'),
        (str(ROOT / 'core' / 'bootstrap.py'), 'core'),
        (str(ROOT / 'core' / 'gaia_chat.py'), 'core'),
        (str(ROOT / 'core' / 'bootstrap.py'), '.'),
        (str(ROOT / 'core' / 'gaia_chat.py'), '.'),
        (str(ROOT / 'apps'), 'apps'),
        (str(ROOT / 'assets'), 'assets'),
        (str(ROOT / 'config' / 'gaia.json.example'), 'config'),
        (str(ROOT / 'gaia.json.example'), '.'),
        (str(ROOT / 'VERSION'), '.'),
        (str(ROOT / 'VERSION_MANIFEST.json'), '.'),
    ],
    hiddenimports=[
        'PyQt6.QtWidgets', 'PyQt6.QtCore', 'PyQt6.QtGui', 'PyQt6.QtSvg',
        'ui.skin_icons', 'ui.skin_selector', 'ui.skin_concept_button', 'ui.expert_shell',
        'bootstrap', 'gaia_chat', 'ui_cube', 'apps', 'apps.registry', 'apps.base',
        'apps.network.panel', 'apps.mail.panel', 'apps.agenda.panel',
        'ui.status_column', 'ui.expert_sidebar', 'ui.novice_home',
        'ui.card_styles', 'ui.widgets.wasteland_textures',
        # Refonte UI 2026-08-25 (surfaces 5 types / Ctrl+K / NavTwoTier)
        'ui.surface_views', 'ui.compose_canvas', 'ui.surface_mode_bar',
        'ui.insight_rail', 'ui.command_palette', 'ui.shell_chrome',
        'ui.minimal_qss', 'ui.monitoring_dashboard', 'ui.gaia_minimal',
        'ui.ambient_paint', 'ui.nav_two_tier', 'ui.center_stage',
        'ui.agent_tokens', 'ui.amber_glass', 'ui.amber_glass_pill',
        'ui.connection_status_bar', 'ui.controls', 'ui.dpi',
        'ui.hardware_gauge', 'ui.live_creations', 'ui.media_bar',
        'ui.skin_layouts', 'ui.bundle', 'ui.theme', 'ui_cube',
        'ui',
        'ui.ui_typography', 'ui.insight_mount', 'ui.pill_metrics',
        'scripts.skin_interface_unifiee',
        'modules.image_gen', 'modules.image_gen_cli',
        'core.error_log', 'core.server_life', 'gaia_common',
        'core.defect_log',
        'core.ui_skin',
        'kernel', 'kernel.tool', 'kernel.config', 'kernel.kernel',
        'kernel.service', 'kernel.eventbus', 'kernel.ipc',
        'kernel.scheduler', 'kernel.sysapi', 'kernel.node',
        'kernel.gaia', 'kernel.boot', 'kernel.router',
        'kernel.audit', 'kernel.scaffolder', 'kernel.vault',
        # V700 — autonomie
        'kernel.ora_loop', 'kernel.mesh_recovery',
        'modules.self_tuning', 'modules.episodic_memory',
        'numpy',
    ],
    hookspath=[],
    hooksconfig={},
    excludes=EXCLUDE_MODS,
    noarchive=False,
)

a.datas = [d for d in a.datas if not any(part in d[0].lower() for part in BAD_PY)
           # V2000 — exclude heavy packages non bundlees
           and not any(d[0].lower().startswith(x) for x in [
               'triton','pyarrow','bitsandbytes','onnxruntime','tokenizers','torch.',
               'kornia_rs','pypdfium2_raw','botocore','sklearn','pdfminer',
               'kornia','parquet','pypdfium2','torchvision',
           ])]
a.binaries = [b for b in a.binaries if not any(part in b[0].lower() for part in BAD_DLL)]
# V2000 — exclude heavy DLLs (torch/triton/pyarrow — pas bundles)
_HEAVY_DLLS = ('torch_cpu', 'triton', 'pyarrow', 'pymupdf', 'bitsandbytes', 'onnxruntime', 'libopenblas', 'libtorch', 'arrow')
a.binaries = [b for b in a.binaries if not any(h in b[0].lower() for h in _HEAVY_DLLS)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=_dist_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name=_dist_name,
)
