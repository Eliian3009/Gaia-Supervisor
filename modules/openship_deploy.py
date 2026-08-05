"""
openship_deploy.py — oblien/openship self-host deploy bridge (SIM by default).

Mutative deploy is Autopilot-only unless caller sets force_manual_confirm path.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_OPENSHIP_BACKEND", "real").lower()


def _ssh_config_for(project_id: str) -> dict | None:
    """Lit la config réelle de déploiement depuis state/openship_targets.json.
    Format: {"gaia-opal": {"host":"10.0.0.2","port":22,"user":"gaia","path":"/opt/gaia","key":null}}
    Aucun secret en dur (NORME). Retourne None si non configuré -> fallback SIM."""
    try:
        from core import gaia_common as _gc
        root = Path(_gc.GAIA_BASE)
    except Exception:
        root = Path(os.environ.get("GAIA_BASE", ".")).resolve()
    cfg = root / "state" / "openship_targets.json"
    if not cfg.exists():
        return None
    try:
        data = json.loads(cfg.read_text(encoding="utf-8"))
        return data.get(project_id)
    except Exception:
        return None


def _deploy_real(project_id: str, target: dict, note: str) -> dict:
    """Déploie réellement via rsync+SSH (paramiko optionnel).
    Copie le build local vers target['path'] sur target['host']."""
    try:
        import paramiko
    except Exception:
        return _err(
            "paramiko non installé — déploiement réel impossible",
            code="deploy_unavailable",
        )
    host = target.get("host")
    user = target.get("user", "gaia")
    port = int(target.get("port", 22))
    remote_path = target.get("path", "/opt/gaia")
    local = _base() / "dist" / "Gaia-Opal"
    if not local.exists():
        local = _base()
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(host, port=port, username=user,
                    key_filename=target.get("key"),
                    timeout=15)
        # rsync via ssh (nécessite rsync côté remote)
        import subprocess
        cmd = ["rsync", "-az", "--delete",
               f"{local}/", f"{user}@{host}:{remote_path}/"]
        env = dict(os.environ)
        if target.get("key"):
            env["RSYNC_RSH"] = f"ssh -i {target['key']} -p {port}"
        r = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", text=True, env=env, timeout=120)
        if r.returncode != 0:
            return _err(f"rsync échoué: {r.stderr[:200]}", code="deploy_failed")
        ssh.exec_command(f"systemctl restart gaia-opal || true")
        ssh.close()
        return _ok(project={"id": project_id, "status": "deployed", "host": host},
                   backend="real", mutated=True, note=note or "real deploy")
    except Exception as e:
        return _err(f"deploy réel échoué: {e}", code="deploy_failed")


def _base() -> Path:
    if gc and hasattr(gc, "GAIA_BASE"):
        return Path(gc.GAIA_BASE)
    return Path(os.environ.get("GAIA_BASE", ".")).resolve()


def _data_dir() -> Path:
    d = _base() / "data" / "openship"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _state_path() -> Path:
    return _data_dir() / "projects.json"


def _load() -> dict:
    p = _state_path()
    if not p.exists():
        data = {
            "projects": [
                {"id": "gaia-opal", "name": "Gaia-Opal", "status": "ready", "url": "native://gaia-opal"},
                {"id": "gaia-supervisor", "name": "Gaia-Supervisor", "status": "idle", "url": "sim://supervisor"},
            ]
        }
        p.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return data
    return json.loads(p.read_text(encoding="utf-8"))


def _save(data: dict) -> None:
    _state_path().write_text(json.dumps(data, indent=2), encoding="utf-8")


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def openship_list() -> dict:
    """List Openship projects (SIM)."""
    data = _load()
    return _ok(projects=data.get("projects", []), backend=_BACKEND)


def openship_status(project_id: str = "gaia-opal") -> dict:
    """Status of one project."""
    data = _load()
    for p in data.get("projects", []):
        if p.get("id") == project_id:
            return _ok(project=p, backend=_BACKEND)
    return _err(f"project inconnu: {project_id}", code="not_found")


def openship_deploy(project_id: str = "gaia-opal", note: str = "") -> dict:
    """Deploy réel SSH/rsync si configuré. SIM uniquement si GAIA_ALLOW_SIM=1."""
    try:
        from core.autopilot import allow_mutation

        if not allow_mutation("openship_deploy"):
            return _err(
                "deploy bloqué: Autopilot OFF (trust manual). Active Autopilot ou confirme manuellement.",
                code="trust_blocked",
            )
    except Exception as e:
        return _err(
            f"deploy bloqué: Autopilot indisponible ({e})",
            code="trust_blocked",
        )

    if _BACKEND == "real":
        target = _ssh_config_for(project_id)
        if target:
            return _deploy_real(project_id, target, note)
        return _err(
            f"cible SSH absente pour {project_id} — configure state/openship_targets.json",
            code="deploy_unconfigured",
        )

    try:
        from core.network_backend_pref import sim_allowed
        if not sim_allowed():
            return _err("deploy SIM désactivé — backend réel requis", code="backend_unavailable")
    except Exception:
        return _err("deploy SIM désactivé — backend réel requis", code="backend_unavailable")

    data = _load()
    found = None
    for p in data.get("projects", []):
        if p.get("id") == project_id:
            p["status"] = "deployed"
            p["last_deploy"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            p["note"] = note or "sim deploy"
            found = p
            break
    if not found:
        return _err(f"project inconnu: {project_id}", code="not_found")
    _save(data)
    log = _data_dir() / "deploy.log"
    with log.open("a", encoding="utf-8") as f:
        f.write(f"{found['last_deploy']} deploy {project_id} ok\n")
    return _ok(project=found, backend="sim", mutated=False)


def status() -> dict:
    """Openship bridge status."""
    return _ok(backend=_BACKEND, module="openship_deploy", projects=len(_load().get("projects", [])))


def info() -> dict:
    return status()
