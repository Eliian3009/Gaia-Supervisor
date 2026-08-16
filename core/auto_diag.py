"""core/auto_diag.py — V168 : auto-diagnostic.

Détecte automatiquement les problèmes courants du système Gaia et propose
des actions correctives — exécutable à la demande ou intégré au panneau
Système (V145) / aux règles (V148).

  - run()                  : diagnostic complet (checkers + verdict)
  - check_ollama()         : Ollama joignable ? modèles dispo ?
  - check_qdrant()         : Qdrant (RAG) joignable ?
  - check_peer()           : nœud distant (V145) en ligne ?
  - check_disk()           : espace disque restant ?
  - check_backup()         : backup récent (V146) ?
  - check_camera()         : chaîne caméra (V112) fonctionnelle ?

Chaque checker retourne {ok, status, detail, fix} — jamais d'exception
(Trust=0 : un service en panne ne fait pas planter le diagnostic).
"""
from __future__ import annotations

import shutil
import socket
import time
import os
from typing import Any, Dict, List

_TIMEOUT_S = 1.5


def _tcp(host: str, port: int, timeout: float = _TIMEOUT_S) -> bool:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        finally:
            s.close()
    except Exception:
        return False


def _ollama_host() -> str:
    import os
    try:
        import gaia_common as gc
        h = os.environ.get("OLLAMA_HOST") or gc.cfg("ollama_host", "127.0.0.1:11434")
    except Exception:
        h = os.environ.get("OLLAMA_HOST", "127.0.0.1:11434")
    h = str(h)
    if h.startswith("http"):
        h = h.split("://", 1)[1]
    if h.startswith("0.0.0.0"):
        h = "127.0.0.1" + h[7:]
    return h


def check_ollama() -> Dict[str, Any]:
    hostport = _ollama_host()
    host, _, port_s = hostport.partition(":")
    try:
        port = int(port_s or 11434)
    except ValueError:
        port = 11434
    ok = _tcp(host, port)
    return {"ok": ok, "status": "ok" if ok else "ko",
            "detail": f"Ollama {host}:{port}",
            "fix": None if ok else "Démarrer Ollama (ollama serve) ou vérifier OLLAMA_HOST"}


def check_qdrant() -> Dict[str, Any]:
    try:
        import gaia_common as gc
        url = str(gc.cfg("qdrant_url", "http://127.0.0.1:6333"))
    except Exception:
        url = "http://127.0.0.1:6333"
    hostport = url.replace("http://", "").replace("https://", "").split("/")[0]
    host, _, port_s = hostport.partition(":")
    try:
        port = int(port_s or 6333)
    except ValueError:
        port = 6333
    ok = _tcp(host, port)
    return {"ok": ok, "status": "ok" if ok else "ko",
            "detail": f"Qdrant {host}:{port} (RAG)",
            "fix": None if ok else "Démarrer gaia-qdrant (docker start gaia-qdrant)"}


def check_peer() -> Dict[str, Any]:
    try:
        from core import observability as obs
        p = obs.peer_status(timeout=1.2)
        ok = p.get("ok") is True
        return {"ok": ok, "status": "ok" if ok else "ko",
                "detail": p.get("peer_target", "nœud distant"),
                "fix": None if ok else "Vérifier le lien RJ45 (V145) et le transport sur le Mini-PC"}
    except Exception as exc:
        return {"ok": False, "status": "ko", "detail": f"peer: {exc}",
                "fix": "Vérifier core/observability"}


def check_disk(min_free_gb: float = 5.0) -> Dict[str, Any]:
    try:
        # Portable (Windows != "/") : racine du disque courant
        root = os.path.splitdrive(os.getcwd())[0] + os.sep if os.name == "nt" else "/"
        total, used, free = shutil.disk_usage(root)
        free_gb = free / 1e9
        ok = free_gb >= min_free_gb
        return {"ok": ok, "status": "ok" if ok else "warn",
                "detail": f"{free_gb:.1f} Go libres (seuil {min_free_gb} Go)",
                "fix": None if ok else "Libérer de l'espace (backups, logs)"}
    except Exception as exc:
        return {"ok": False, "status": "ko", "detail": f"disk: {exc}", "fix": None}


def check_backup(max_age_days: int = 7) -> Dict[str, Any]:
    try:
        from core.gaia_backup import list_backups
        backups = list_backups()
        if not backups:
            return {"ok": False, "status": "ko", "detail": "aucun backup",
                    "fix": "Lancer gaia backup (V146)"}
        newest = backups[0]["name"]
        ts = newest.replace("gaia_", "").split("_")[0]
        import datetime
        d = datetime.datetime.strptime(ts, "%Y%m%d").date()
        age = (datetime.date.today() - d).days
        ok = age <= max_age_days
        return {"ok": ok, "status": "ok" if ok else "warn",
                "detail": f"dernier backup il y a {age} j",
                "fix": None if ok else "Lancer gaia backup (V146)"}
    except Exception as exc:
        return {"ok": False, "status": "ko", "detail": f"backup: {exc}", "fix": None}


def check_camera() -> Dict[str, Any]:
    try:
        from modules import frigate_bridge as fb
        r = fb.get_events(limit=1)
        ok = r.get("ok") is True
        return {"ok": ok, "status": "ok" if ok else "ko",
                "detail": r.get("source", "frigate"),
                "fix": None if ok else "Vérifier mediamtx/ffmpeg/conteneur frigate (V112)"}
    except Exception as exc:
        return {"ok": False, "status": "ko", "detail": f"camera: {exc}",
                "fix": "Vérifier la chaîne caméra (V112)"}


_CHECKERS = [
    ("ollama", "check_ollama"),
    ("qdrant", "check_qdrant"),
    ("peer", "check_peer"),
    ("disk", "check_disk"),
    ("backup", "check_backup"),
    ("camera", "check_camera"),
]


def run() -> Dict[str, Any]:
    """Diagnostic complet. Retourne {ok, score, checks, verdict}.

    Les checkers sont résolus dynamiquement via globals() (testable :
    monkeypatch d'un checker pris en compte).
    """
    results = {}
    g = globals()
    for name, fn_name in _CHECKERS:
        fn = g.get(fn_name)
        if fn is None:
            results[name] = {"ok": False, "status": "ko",
                             "detail": f"checker manquant: {fn_name}", "fix": None}
            continue
        try:
            results[name] = fn()
        except Exception as exc:
            results[name] = {"ok": False, "status": "ko",
                             "detail": str(exc)[:100], "fix": None}
    n_ok = sum(1 for r in results.values() if r.get("ok"))
    n = len(results)
    score = round(100 * n_ok / n) if n else 100
    ko = [name for name, r in results.items() if not r.get("ok")]
    verdict = "nominal" if score == 100 else ("dégradé" if score >= 60 else "critique")
    return {"ok": score >= 60, "score": score, "verdict": verdict,
            "checks": results, "ko": ko,
            "fixes": [r.get("fix") for r in results.values()
                      if not r.get("ok") and r.get("fix")]}


def status() -> Dict[str, Any]:
    return {"module": "auto_diag.py", "checkers": [n for n, _ in _CHECKERS]}


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, ensure_ascii=False, default=str))
