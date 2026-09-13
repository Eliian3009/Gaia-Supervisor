"""Sondes d'état unifiées — une vérité pour ÉTAT LIVE, Chat et Providers.

Toutes les surfaces (badge live, sélecteur de modèle, messages d'erreur)
passent par les mêmes probes HTTP. Aucun libellé « En ligne » n'est figé.
"""
from __future__ import annotations

import json
import os
import socket
import urllib.error
import urllib.request
from typing import Any

import gaia_common as gc


def service_label(ok: bool) -> str:
    return "En ligne" if ok else "Hors ligne"


def format_probe_error(exc: BaseException | str, *, max_len: int = 180) -> str:
    """Erreur lisible : pas de dump urllib/HTTPConnectionPool ni de compteur collé."""
    raw = str(exc or "").strip() or "erreur inconnue"
    low = raw.lower()
    host, port = gc.ollama_host_port()
    if any(tok in raw for tok in ("11434", "/api/tags", "HTTPConnectionPool", "NewConnectionError", "Max retries")):
        return f"Ollama injoignable ({host}:{port})"
    if "connection refused" in low or "errno 111" in low:
        return f"Ollama injoignable ({host}:{port})"
    if "timed out" in low or "timeout" in low:
        return f"Ollama ne répond pas ({host}:{port})"
    # Coupe proprement, sans laisser « Caused by » ni coller un compteur.
    cut = raw.split("(Caused by")[0].split("Caused by")[0].strip(" :")
    cut = " ".join(cut.split())
    if len(cut) > max_len:
        cut = cut[: max_len - 1].rstrip() + "…"
    return cut


def scan_status_text(
    *,
    scanning: bool,
    count: int | None,
    error: str | None,
    kind: str,
) -> str:
    """Un seul libellé : jamais « Scan en cours » + résultat simultanés."""
    if scanning:
        return "Scan en cours…"
    if error:
        return str(error)
    n = 0 if count is None else int(count)
    if n <= 0:
        return f"Aucun {kind}"
    return f"{n} {kind}"


def _urlopen_json(url: str, timeout: float) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        method="GET",
        headers={
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        status = int(getattr(resp, "status", 200) or 200)
        raw = resp.read().decode("utf-8", "replace")
    if status < 200 or status >= 300:
        raise OSError(f"HTTP {status} sur {url}")
    data = json.loads(raw) if raw.strip() else {}
    if not isinstance(data, dict):
        raise ValueError("réponse /api/tags invalide")
    return data


def _ollama_result(*, ok: bool, models: list | None = None, error: str | None = None) -> dict[str, Any]:
    host, port = gc.ollama_host_port()
    return {
        "ok": bool(ok),
        "name": "Ollama",
        "label": service_label(bool(ok)),
        "models": list(models or []),
        "error": error,
        "host": host,
        "port": port,
        "fresh": True,
    }


def probe_ollama(*, timeout: float = 1.5) -> dict[str, Any]:
    """GET /api/tags frais sur ollama_host — jamais de cache ni de défaut « En ligne »."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        timeout = min(float(timeout), 0.35)
    host, port = gc.ollama_host_port()
    if os.environ.get("GAIA_OFFLINE", "").strip().lower() in ("1", "true", "yes"):
        return _ollama_result(ok=False, error="Mode offline forcé")
    url = f"http://{host}:{port}/api/tags"
    try:
        data = _urlopen_json(url, timeout)
        models = []
        for item in data.get("models") or []:
            name = str(item.get("name") or "").strip()
            if not name:
                continue
            size = item.get("size")
            models.append({"name": name, "size": size})
        return _ollama_result(ok=True, models=models)
    except Exception as exc:
        return _ollama_result(ok=False, error=format_probe_error(exc))


def probe_qdrant(*, timeout: float = 1.0) -> dict[str, Any]:
    if os.environ.get("GAIA_TEST_MODE") == "1" and os.environ.get("GAIA_QDRANT_LIVE") != "1":
        return {"ok": False, "name": "Qdrant", "label": "Inactif", "error": "test-mode"}
    if not gc.cfg("qdrant_enabled", False):
        return {"ok": False, "name": "Qdrant", "label": "Inactif", "error": None}
    url = str(gc.cfg("qdrant_url", "http://127.0.0.1:6333")).rstrip("/") + "/healthz"
    try:
        _urlopen_json(url, timeout)
        return {"ok": True, "name": "Qdrant", "label": "Actif", "error": None}
    except Exception:
        # healthz peut renvoyer du texte, pas du JSON
        try:
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                ok = 200 <= getattr(resp, "status", 200) < 300
            return {
                "ok": ok,
                "name": "Qdrant",
                "label": "Actif" if ok else "Inactif",
                "error": None if ok else "hors ligne",
            }
        except Exception as exc:
            return {
                "ok": False,
                "name": "Qdrant",
                "label": "Inactif",
                "error": format_probe_error(exc),
            }


def probe_minipc(*, timeout: float = 0.4) -> dict[str, Any]:
    ip = str(gc.cfg("node_minipc_ip", "10.0.0.2"))
    if os.environ.get("GAIA_SIM") == "1" or os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": False, "name": "Mini-PC", "label": service_label(False), "error": None, "ip": ip}
    try:
        with socket.create_connection((ip, 22), timeout=timeout):
            return {"ok": True, "name": "Mini-PC", "label": service_label(True), "error": None, "ip": ip}
    except Exception:
        try:
            from kernel.node import portable_ping

            ok = bool(portable_ping(ip, timeout=timeout))
        except Exception:
            ok = False
        return {
            "ok": ok,
            "name": "Mini-PC",
            "label": service_label(ok),
            "error": None,
            "ip": ip,
        }


def probe_network() -> dict[str, Any]:
    """Connectivité locale (pas un scan offensif)."""
    if os.environ.get("GAIA_OFFLINE", "").strip().lower() in ("1", "true", "yes"):
        return {"ok": False, "name": "Réseau", "label": "Hors ligne", "error": None}
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(0.2)
        sock.connect(("10.0.0.1", 80))
        sock.close()
        return {"ok": True, "name": "Réseau", "label": "Connecté", "error": None}
    except Exception:
        return {"ok": True, "name": "Réseau", "label": "Local", "error": None}


def probe_open_notebook(*, timeout: float = 1.0) -> dict[str, Any]:
    """Sonde Open Notebook (API :5055). Pas d'HTTP en mode test."""
    name = "Open Notebook"
    if os.environ.get("GAIA_TEST_MODE") == "1" and os.environ.get("GAIA_OPEN_NOTEBOOK_LIVE") != "1":
        return {"ok": False, "name": name, "label": "Inactif", "error": "test-mode"}
    try:
        from modules.open_notebook_client import OpenNotebookClient, open_notebook_cfg

        cfg = open_notebook_cfg()
        if not cfg.get("enabled", True):
            return {"ok": False, "name": name, "label": "Inactif", "error": None}
        res = OpenNotebookClient(cfg=cfg).health(timeout=timeout)
        if res.get("ok"):
            return {"ok": True, "name": name, "label": "En ligne", "error": None}
        return {
            "ok": False,
            "name": name,
            "label": "Hors ligne",
            "error": res.get("error"),
        }
    except Exception as exc:
        return {"ok": False, "name": name, "label": "Hors ligne", "error": format_probe_error(exc)}


def live_services() -> list[dict[str, Any]]:
    """Liste stable pour le panneau ÉTAT LIVE."""
    return [probe_ollama(), probe_qdrant(), probe_minipc(), probe_network(), probe_open_notebook()]
