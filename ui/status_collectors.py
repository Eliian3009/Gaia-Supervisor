"""ui/status_collectors.py — Collecte des métriques système pour StatusColumn."""
from __future__ import annotations

import os
import shutil
import json
import subprocess
import socket
from typing import Any, Optional
from urllib.request import urlopen

import gaia_common as gc


def safe_call(fn: Callable[..., Any], default: Any = None) -> Any:
    try:
        return fn()
    except Exception:
        return default


def _rust_system_metrics() -> dict | None:
    """CPU/RAM via gaia-system si la cdylib est chargée (None sinon / tests)."""
    try:
        from modules.gaia_ffi import is_crate_available, system_telemetry

        if not is_crate_available("system"):
            return None
        res = system_telemetry()
        tel = res.get("telemetry") if res.get("ok") else None
        if not isinstance(tel, dict):
            return None
        cpu = tel.get("cpu_usage_percent")
        mem = tel.get("memory_usage_percent")
        return {
            "cpu": int(cpu) if isinstance(cpu, (int, float)) else None,
            "ram": int(mem) if isinstance(mem, (int, float)) else None,
            "host": tel.get("host_name"),
        }
    except Exception:
        return None


def collect_resources() -> dict:
    """Collecte les métriques CPU, RAM, GPU, disque."""
    cpu_pct = ram_pct = gpu_pct = None
    disk_text = "Disque : —"
    summary_parts: list[str] = []

    rust = _rust_system_metrics()
    if rust:
        cpu_pct = rust.get("cpu")
        ram_pct = rust.get("ram")
        if rust.get("host"):
            summary_parts.append(str(rust["host"]))

    diag = safe_call(lambda: __import__("hardware_diag", fromlist=["diagnose"]).diagnose())
    if isinstance(diag, dict):
        cpu = diag.get("cpu") or {}
        ram = diag.get("ram") or {}
        if cpu_pct is None:
            cpu_pct = cpu.get("percent")
        if ram_pct is None:
            ram_pct = ram.get("percent")
        plat = diag.get("platform") or {}
        if plat.get("system") and not rust:
            summary_parts.append(f"{plat.get('system')} {plat.get('release', '')}".strip())

    if cpu_pct is None:
        cpu_pct = safe_call(_cpu_fallback)

    try:
        root = "C:\\" if __import__("os").name == "nt" else "/"
        usage = shutil.disk_usage(root)
        free_gb = usage.free / (1024**3)
        used_pct = int(100 * usage.used / usage.total) if usage.total else 0
        disk_text = f"Disque : {free_gb:.0f} Go libres ({used_pct}% utilisé)"
    except Exception:
        pass

    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
            capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=2,
        )
        if out.returncode == 0 and out.stdout.strip():
            first = out.stdout.strip().split("\n")[0].strip()
            if first.isdigit():
                gpu_pct = int(first)
    except Exception:
        gpu_pct = None

    if cpu_pct is not None:
        summary_parts.append(f"CPU {int(cpu_pct)}%")
    if ram_pct is not None:
        summary_parts.append(f"RAM {int(ram_pct)}%")

    return {
        "cpu": int(cpu_pct) if cpu_pct is not None else None,
        "ram": int(ram_pct) if ram_pct is not None else None,
        "gpu": int(gpu_pct) if gpu_pct is not None else None,
        "disk_text": disk_text,
        "summary": " · ".join(summary_parts) if summary_parts else "Métriques locales",
    }


def _cpu_fallback() -> Optional[int]:
    try:
        load = os.getloadavg()[0]
        cores = os.cpu_count() or 1
        return min(100, int(100 * load / cores))
    except Exception:
        return None


def format_nodes(ping_fn, socket_ok_fn) -> str:
    """Formatte l'état des nœuds du cluster."""
    pc_ip = str(gc.cfg("node_pc_ip", "10.0.0.1"))
    mini_ip = str(gc.cfg("node_minipc_ip", "10.0.0.2"))
    pc_ok = ping_fn(pc_ip, 0.35)
    mini_ok = ping_fn(mini_ip, 0.35)
    lines = [
        _node_line("Puissance", pc_ip, pc_ok),
        _node_line("Mini-PC (tête)", mini_ip, mini_ok),
    ]
    if mini_ok:
        try:
            from core.live_status import probe_ollama

            snap = probe_ollama(timeout=0.8)
            host, port = snap.get("host"), snap.get("port")
            ok = snap.get("ok") is True
            lines.append(
                f"  {'●' if ok else '○'} Ollama {host}:{port} — "
                f"{'en ligne' if ok else 'hors ligne'}"
            )
        except Exception:
            pass
    if not pc_ok and not mini_ok:
        lines.append("  ℹ Mode local / SIM — cluster optionnel")
    return "\n".join(lines)


def _node_line(name: str, ip: str, online: bool) -> str:
    mark = "●" if online else "○"
    state = "en ligne" if online else "hors ligne"
    return f"{mark} {name} ({ip}) — {state}"


def socket_ok(host: str, port: int, timeout: float = 0.4) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        s.close()


def format_devices() -> str:
    """Formatte l'état des périphériques (caméras, audio)."""
    lines: list[str] = []
    try:
        from devices import list_audio_devices, list_cameras
        from core.ui_text import format_device_row

        cams = list_cameras()
        for c in cams[:3]:
            name = c.get("name") if isinstance(c, dict) else str(c)
            row = format_device_row("Caméra", str(name), "OK")
            lines.append(f"📷 {row['nom']} · {row['etat']}")
        if not cams:
            lines.append("📷 Aucune caméra")
        audio = list_audio_devices()
        if isinstance(audio, dict) and not audio.get("error"):
            for m in (audio.get("mics") or [])[:2]:
                lines.append(f"🎤 {(m.get('name') or 'Micro')[:26]} ✓")
            for s in (audio.get("speakers") or [])[:1]:
                lines.append(f"🔊 {(s.get('name') or 'Sortie')[:26]} ✓")
        elif isinstance(audio, dict) and audio.get("error"):
            lines.append(f"🎤 {str(audio['error'])[:40]}")
    except Exception as exc:
        lines.append(f"Erreur : {exc}")
    return "\n".join(lines) if lines else "Aucun périphérique détecté"


def _rust_network_line() -> str | None:
    """Ligne télémétrie native (interfaces + connectivité) si DLL présente."""
    try:
        from modules.gaia_ffi import is_crate_available, network_telemetry

        if not is_crate_available("network"):
            return None
        res = network_telemetry()
        tel = res.get("telemetry") if res.get("ok") else None
        if not isinstance(tel, dict):
            return None
        n_if = tel.get("interfaces_count", "?")
        conn = tel.get("connectivity", "?")
        return f"🖧 {n_if} interface(s) · {conn} [rust]"
    except Exception:
        return None


def format_network() -> str:
    """Formatte l'état du réseau (Wi-Fi, Bluetooth)."""
    lines: list[str] = []
    rust_line = _rust_network_line()
    if rust_line:
        lines.append(rust_line)
    try:
        try:
            from network_devices import wifi_status
        except Exception:
            from modules.network_devices import wifi_status
        st = wifi_status()
        if isinstance(st, dict):
            data = st.get("result") if isinstance(st.get("result"), dict) else st
            if st.get("ok") or data.get("connected") is not None:
                if data.get("connected") and data.get("ssid"):
                    sig = data.get("signal")
                    sig_txt = f" · {sig}%" if sig is not None else ""
                    backend = data.get("backend", "")
                    lines.append(f"📶 {data['ssid']}{sig_txt} [{backend}]")
                else:
                    lines.append(f"📶 Non connecté [{data.get('backend', 'local')}]")
            else:
                lines.append(f"📶 {str(st.get('error', 'indisponible'))[:42]}")
    except Exception as exc:
        lines.append(f"📶 {exc}")
    try:
        try:
            from bluetooth_devices import bt_status
        except Exception:
            from modules.bluetooth_devices import bt_status
        bt = bt_status()
        if isinstance(bt, dict):
            data = bt.get("result") if isinstance(bt.get("result"), dict) else bt
            if bt.get("ok") or data:
                connected = data.get("connected_devices") or []
                if connected:
                    names = ", ".join(
                        (d.get("name") if isinstance(d, dict) else str(d)) for d in connected[:2]
                    )
                    lines.append(f"📡 BT : {names[:40]}")
                else:
                    lines.append(f"📡 BT : {data.get('paired_count', 0)} appairé(s)")
            else:
                lines.append(f"📡 BT : {str(bt.get('error', '—'))[:36]}")
    except Exception:
        lines.append("📡 BT : module local")
    return "\n".join(lines) if lines else "Réseau local — scannez depuis le module Réseau"


def format_usb() -> str:
    """Formatte l'état des périphériques USB."""
    try:
        from usb_watch import scan
        data = scan()
        if not isinstance(data, dict):
            return "Scan USB indisponible"
        pnp = data.get("count_pnp", 0)
        open_c = data.get("count_open", 0)
        lines = [f"PnP : {pnp} périphérique(s) · Flux : {open_c}"]
        for d in (data.get("cameras_pnp") or [])[:2]:
            lines.append(f"  · {(d.get('name') or 'USB')[:28]}")
        return "\n".join(lines)
    except Exception as exc:
        return f"USB : {str(exc)[:48]}"


def format_mail() -> str:
    """Formatte l'état de la boîte mail."""
    try:
        from oauth_graph import graph_enabled, unread_count
        from oauth_qr import has_token
        if not graph_enabled() or not has_token("microsoft"):
            return "Microsoft Graph : non connecté\nConfigurez l'onglet Courriel → OAuth"
        res = unread_count(folder="INBOX")
        if not res.get("ok"):
            return f"Graph : {str(res.get('error', '—'))[:48]}"
        unread = int(res.get("unread") or 0)
        total = int(res.get("total") or 0)
        try:
            from core.mail_unread_state import should_notify, update_unread
            update_unread(unread)
            if should_notify(unread):
                try:
                    from gaia_notify import mail_unread_event
                    from oauth_graph import profile
                    prof = profile()
                    mailbox = prof.get("mail") or prof.get("user_principal_name") or ""
                    mail_unread_event(unread, mailbox)
                except Exception:
                    pass
        except Exception:
            pass
        if unread:
            return f"🔴 {unread} non lu · {total} message(s) en boîte"
        return f"✅ Boîte à jour · {total} message(s)"
    except Exception as exc:
        return f"Courriel : {str(exc)[:48]}"


def fetch_monitoring(monitor_host: str, monitor_port: int) -> dict:
    """Récupère les métriques du monitoring."""
    try:
        with urlopen(f"http://{monitor_host}:{monitor_port}/health", timeout=3) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return {"ok": False, "mesh_nodes": 0, "gpu_available": False}
