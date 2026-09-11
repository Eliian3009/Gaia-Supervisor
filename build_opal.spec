# -*- mode: python ; coding: utf-8 -*-
"""
Gaia-Opal v11.0.0 — Spec PyInstaller
Build : pyinstaller build_opal.spec --noconfirm --clean
"""
from PyInstaller.building.build_main import Analysis
from PyInstaller.building.api import PYZ, EXE, COLLECT
import os
from pathlib import Path

REPO = Path('.')


def _existing_binaries():
    out = []
    for name in ("gaia_network.dll", "libgaia_network.so"):
        src = REPO / "modules" / name
        if src.is_file():
            out.append((str(src), "modules"))
    return out


def _existing_datas():
    out = []
    for name in ("config", "ui", "skills"):
        if (REPO / name).exists():
            out.append((name, name))
    for optional in ("data", "icons"):
        if (REPO / optional).exists():
            out.append((optional, optional))
    return out


a = Analysis(
    ['gaia_opal_run.py'],
    pathex=[],
    binaries=_existing_binaries(),
    datas=_existing_datas(),
    hiddenimports=[
        # PyQt6
        'PyQt6.QtCore', 'PyQt6.QtGui', 'PyQt6.QtWidgets',
        'PyQt6.QtMultimedia', 'PyQt6.QtNetwork',
        # Kernel / Core
        'kernel', 'kernel.boot',
        'core', 'core.gaia_common', 'core.opal_boot', 'core.boot_service',
        'core.gaia_chat', 'core.intent_router', 'core.cache',
        'core.autopilot', 'core.confirm_tokens', 'core.i18n',
        'core.gaia_apps_manifest', 'core.eval_models',
        'core.automation_rules', 'core.autonomous_planner',
        'core.companion_vibes', 'core.episodic_memory',
        'core.feedback_learning', 'core.feedback_lora',
        'core.function_calling', 'core.gaia_secrets',
        'core.help_context', 'core.integration_hub',
        'core.integrations_registry', 'core.keymap',
        'core.high_availability', 'core.degraded_mode',
        'core.env_guard', 'core.error_log', 'core.eval_loop',
        'core.exceptions', 'core.friendly_reply',
        'core.future_stubs', 'core.gaia_backup',
        'core.gaia_real_env', 'core.gdpr', 'core.action_log',
        'core.audit_log', 'core.audit_trail', 'core.auto_diag',
        'core.auto_review', 'core.behavioral', 'core.benchmark',
        'core.bootstrap', 'core.creations_bus', 'core.data_export',
        'core.defect_log', 'core.devdocs', 'core.device_profiles',
        'core.dpi', 'core.encryption_at_rest', 'core.enterprise',
        'core.image_models', 'core.interaction_observer',
        'core.telemetry', 'core.prompt_contract',
        'core.presence', 'core.personal_tracker',
        'core.product_finalize', 'core.product_suite',
        'core.profiles', 'core.proxy_manager',
        'core.public_api', 'core.public_api_v2',
        'core.release_v300', 'core.registry_v300',
        'core.ruview_bridge', 'core.sandbox',
        'core.security_suite', 'core.self_tuning',
        'core.settings_hub', 'core.smart_agenda',
        'core.sync_agenda', 'core.task_canvas',
        'core.unreal_bridge', 'core.usb_programmer',
        'core.usb_watch', 'core.web_monitor',
        'core.wifi_force_recovery', 'core.worldmonitor_feed',
        'core.network_force_recovery', 'core.omniroute_local',
        'core.openship_deploy', 'core.orca_orchestrator',
        'core.outlines_pipeline', 'core.pdf_tools',
        'core.notifications', 'core.notes_agent',
        'core.notes_store', 'core.mount_smb',
        'core.multi_llm_orchestrator', 'core.mcp_client',
        'core.mcp_server', 'core.mobile_app',
        'core.mobile_gateway', 'core.mobile_sync',
        'core.markitdown_ingest', 'core.litellm_pipeline',
        'core.litellm_router', 'core.lora_finetune',
        'core.learning_resources', 'core.instructor_pipeline',
        'core.image_rag', 'core.image_gen',
        'core.image_gen_cli', 'core.image_generator',
        'core.image_perf', 'core.image_quality',
        'core.home_model', 'core.hf_spaces_bridge',
        'core.hf_spaces_tools', 'core.health_dash',
        'core.hardware_diag', 'core.google_calendar',
        'core.github', 'core.github_search',
        'core.gaia_agents', 'core.gaia_coder',
        'core.gaia_dreams', 'core.gaia_dreams_image',
        'core.gaia_ffi', 'core.gaia_mesh',
        'core.gaia_notify', 'core.gaia_offload',
        'core.gaia_rust_bridge', 'core.gaia_sim',
        'core.gaia_standardizer', 'core.gaia_trace_export',
        'core.frigate_bridge', 'core.files',
        'core.face_config', 'core.face_consolidate',
        'core.face_engine', 'core.face_recognition',
        'core.face_uniface', 'core.family_report',
        'core.energy_autonomy', 'core.episodic_memory',
        'core.daily_agent', 'core.dashboard_families',
        'core.deeptutor_module', 'core.devices',
        'core.document_rag', 'core.domotic',
        'core.dspy_pipeline', 'core.dspy_pipelines',
        'core.email_client', 'core.crawl4ai_store',
        'core.creations_bus', 'core.creative',
        'core.crash_guard', 'core.contextual_voice',
        'core.contacts_agent', 'core.contacts_store',
        'core.code_review_graph_bridge', 'core.code_review_supervisor',
        'core.code_reviewer', 'core.comfyui_client',
        'core.chat_api', 'core.chat_history',
        'core.chat_pwa', 'core.calendar_agent',
        'core.calendar_store', 'core.cam_ext',
        'core.camera_manager', 'core.boot_splash',
        'core.ble_scan', 'core.bluetooth_devices',
        'core.backup', 'core.backup_encryption',
        'core.backup_integrity', 'core.backup_mobile',
        'core.auto_eval', 'core.autonomy_suite',
        'core.alerts', 'core.api_security',
        'core.archive_manager', 'core.account_sync',
        'core.agent_loop', 'core.qdrant_index',
        'core.vector_store', 'core.vision_3d',
        'core.vision_engine', 'core.voice_assistant',
        'core.voice_engine', 'core.provider_manager',
        'core.network_control', 'core.network_devices',
        'core.gaia_3d', 'core.rag_docs',
        'core.oauth_graph', 'core.oauth_qr',
        # Apps
        'apps', 'apps.registry', 'apps.base', 'apps.tool_catalog',
        'apps.gaia_hub', 'apps.gaia_hub.panel',
        'apps.creation_hub', 'apps.creation_hub.panel',
        'apps.connection_hub', 'apps.connection_hub.panel',
        'apps.pentest_hub', 'apps.pentest_hub.panel',
        'apps.rag', 'apps.rag.panel',
        'apps.settings', 'apps.settings.panel',
        'apps.notes', 'apps.notes.panel',
        'apps.contacts', 'apps.contacts.panel',
        'apps.autopilot', 'apps.autopilot.panel',
        'apps.skills_hub', 'apps.skills_hub.panel',
        'apps.plugins', 'apps.plugins.panel',
        'apps.codegraph', 'apps.codegraph.panel',
        'apps.deploy', 'apps.deploy.panel',
        'apps.sense', 'apps.sense.panel',
        'apps.world', 'apps.world.panel',
        'apps.fleet', 'apps.fleet.panel',
        'apps.files', 'apps.files.panel',
        'apps.knowledge', 'apps.knowledge.panel',
        'apps.terminal', 'apps.terminal.panel',
        'apps.agenda', 'apps.agenda.panel',
        'apps.network', 'apps.network.panel',
        'apps.mail', 'apps.mail.panel',
        'apps.studio3d', 'apps.studio3d.panel',
        'apps.unreal', 'apps.unreal.panel',
        'apps.dreams', 'apps.dreams.panel',
        'apps.imagegen', 'apps.imagegen.panel',
        'apps.health', 'apps.health.panel',
        'apps.system_panel', 'apps.system_panel.panel',
        'apps.github', 'apps.github.panel',
        'apps.vision', 'apps.vision.panel',
        'apps.voice', 'apps.voice.panel',
        'apps.home', 'apps.home.panel',
        # UI
        'ui', 'ui.card_styles', 'ui.color_constants',
        'ui.ui_cube',
        # Misc
        'bus', 'edge', 'voice',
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
    name='Gaia-Opal-1.0_Final',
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
    name='Gaia-Opal-1.0_Final',
)
