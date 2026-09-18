"""core/trust_mode.py — Politique Trust=0 / Trust=1 pour Gaia-Supervisor.

Trust=0 (défaut) : toute mutation hors zone verte exige confirmation humaine
                   (jeton HMAC single-use, cf. core/confirm_tokens.py).

Trust=1 (activable) : mode autonomie SUPERVISÉE.
  - Activation UNIQUEMENT après confirmation explicite utilisateur
    (set_mode("trust1", user_confirmed=True)). Jamais silencieux.
  - Même en Trust=1, toute action hors zone verte exige ENCORE
    une confirmation utilisateur (needs_confirm=True).
  - Ce que Trust=1 ajoute : journal obligatoire, budget, sandbox,
    undo 5 min prêt pour les actions ambre une fois confirmées,
    et statut visible pour l'opérateur.

Liste rouge : toujours confirmation, jamais d'auto-exécution.
Le mode Trust=1 n'est PAS persistant : au redémarrage → Trust=0.
Kill-switch : set_mode("trust0") (sans confirmation requise pour redescendre).
"""
from __future__ import annotations

import json
import os
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

Zone = Literal["green", "amber", "red"]
Mode = Literal["trust0", "trust1"]

_LOCK = threading.RLock()
_MODE: Mode = "trust0"
# Env ne force PLUS Trust=1 tout seul — il signale seulement une intention UI.
_ENV_SUGGESTS_TRUST1 = (os.environ.get("GAIA_TRUST_MODE") or "").strip().lower() == "trust1"

_RED = frozenset({
    "confirm_send", "mail_confirm_send", "graph_send_draft",
    "graph_reply", "graph_forward", "delete_message", "graph_delete_message",
    "wifi_connect", "wifi_disconnect", "wifi_force",
    "bt_pair", "bt_connect", "bt_disconnect", "bt_force",
    "os.system", "os.popen", "subprocess.run", "subprocess.Popen",
    "openship_deploy", "orca_spawn",
    "vault_delete", "notes_delete", "contacts_delete",
})

_AMBER = frozenset({
    "mount_smb", "unmount_smb",
    "unreal_build", "unreal_write_source",
    "hf_image_gen", "hf_image_edit", "hf_scene_describe",
    "hf_ocr", "hf_mesh_3d", "hf_tts", "hf_transcribe",
    "config:write", "set_cfg",
    "workspace_register", "index_workspace",
})

_GREEN = frozenset({
    "list_cameras", "list_devices", "list_workspaces", "list_notes",
    "list_contacts", "list_events", "search_knowledge", "docs_query",
    "get_indexed_file", "index_info", "diagnose", "health_snapshot",
    "telemetry_summary", "get_status", "wifi_status", "bt_status",
    "notes_add", "notes_update", "contacts_add", "contacts_update",
    "calendar_add", "calendar_update", "draft", "remember", "remember_fact",
    "index_docs", "index_workspace_file", "rag_query",
    "generate", "illustrate", "dream_cycle", "speak",
    "image_gen", "image_variant", "stl_generate",
    "skills_list", "skills_get", "skills_match",
})

_DEFAULT_BUDGET_PER_MIN = 20
_DEFAULT_BUDGET_PER_HOUR = 200
_ACTION_LOG: deque[float] = deque(maxlen=2048)
_JOURNAL_NAME = "actions-trust1.jsonl"


def _base() -> Path:
    if gc is not None and getattr(gc, "GAIA_BASE", None):
        return Path(str(gc.GAIA_BASE))
    return Path(os.environ.get("GAIA_BASE", ".")).resolve()


def _journal_path() -> Path:
    d = _base() / "logs"
    d.mkdir(parents=True, exist_ok=True)
    return d / _JOURNAL_NAME


def _allowed_write_roots() -> list[Path]:
    base = _base()
    roots = [
        base / "memory",
        base / "output",
        base / "knowledge_ingest",
        base / "data",
        base / "state" / "undo",
    ]
    try:
        ws_file = base / "state" / "workspaces.json"
        if ws_file.is_file():
            for entry in json.loads(ws_file.read_text(encoding="utf-8")).get("workspaces", []):
                p = entry.get("root_path")
                if p:
                    roots.append(Path(p))
    except Exception:
        pass
    return [r.resolve() for r in roots if r.exists() or r.parent.exists()]


def _is_writable(path: Path) -> bool:
    try:
        target = path.resolve()
    except Exception:
        return False
    for root in _allowed_write_roots():
        try:
            target.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def _budget_ok() -> tuple[bool, str]:
    now = time.time()
    with _LOCK:
        while _ACTION_LOG and now - _ACTION_LOG[0] > 3600:
            _ACTION_LOG.popleft()
        last_min = sum(1 for t in _ACTION_LOG if now - t <= 60)
        last_hour = len(_ACTION_LOG)
    if last_min >= _DEFAULT_BUDGET_PER_MIN:
        return False, f"budget minute atteint ({last_min}/{_DEFAULT_BUDGET_PER_MIN})"
    if last_hour >= _DEFAULT_BUDGET_PER_HOUR:
        return False, f"budget heure atteint ({last_hour}/{_DEFAULT_BUDGET_PER_HOUR})"
    return True, ""


def _record_action() -> None:
    with _LOCK:
        _ACTION_LOG.append(time.time())


def _journal(entry: dict[str, Any]) -> None:
    entry.setdefault("ts", time.time())
    entry.setdefault("mode", _MODE)
    try:
        with _journal_path().open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\\n")
    except Exception:
        pass


def mode() -> Mode:
    return _MODE


def env_suggests_trust1() -> bool:
    """True si GAIA_TRUST_MODE=trust1 — intention seulement, pas d'activation."""
    return _ENV_SUGGESTS_TRUST1


def set_mode(new_mode: Mode, *, user_confirmed: bool = False) -> dict[str, Any]:
    """Change le mode Trust.

    Monter en Trust=1 exige user_confirmed=True (dialogue UI Oui/Non).
    Redescendre en Trust=0 est toujours libre (kill-switch).
    """
    global _MODE
    if new_mode not in ("trust0", "trust1"):
        return {"ok": False, "error": f"mode inconnu: {new_mode}"}

    if new_mode == "trust1" and not user_confirmed:
        return {
            "ok": False,
            "error": "confirmation utilisateur requise pour activer Trust=1",
            "needs_confirm": True,
            "mode": _MODE,
        }

    with _LOCK:
        prev = _MODE
        _MODE = new_mode
    _journal({
        "action": "mode_change",
        "from": prev,
        "to": new_mode,
        "user_confirmed": bool(user_confirmed),
    })
    return {"ok": True, "mode": new_mode, "from": prev}


def zone_for(tool: str) -> Zone:
    name = tool.split(".")[-1]
    if name in _RED:
        return "red"
    if name in _AMBER:
        return "amber"
    if name in _GREEN:
        return "green"
    return "red"  # fail-safe : non classé = rouge


@dataclass
class Decision:
    allowed: bool
    zone: Zone
    reason: str = ""
    needs_confirm: bool = False
    undo_token: Optional[str] = None
    meta: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "allowed": self.allowed,
            "zone": self.zone,
            "reason": self.reason,
            "needs_confirm": self.needs_confirm,
            "undo_token": self.undo_token,
            "meta": self.meta,
        }


def check(
    tool: str,
    *,
    paths: Optional[list[Path]] = None,
    context: Optional[dict[str, Any]] = None,
    user_confirmed: bool = False,
) -> Decision:
    """Décide si un outil peut s'exécuter.

    Règle produit (Julien) : Trust=1 est activable, mais toute action
    hors zone verte exige TOUJOURS une confirmation utilisateur.
    user_confirmed=True signifie que l'UI a déjà obtenu le Oui explicite
    (et idéalement un jeton HMAC via confirm_tokens).
    """
    zone = zone_for(tool)
    _ = context

    # Vert : libre dans les deux modes
    if zone == "green":
        if paths:
            bad = [p for p in paths if not _is_writable(p)]
            if bad:
                return Decision(
                    False, "red",
                    f"chemin hors sandbox: {bad[0]}",
                    needs_confirm=True,
                    meta={"blocked_paths": [str(p) for p in bad]},
                )
        return Decision(True, "green", "lecture/écriture locale réversible")

    # Rouge / ambre / inconnu : confirmation OBLIGATOIRE (Trust=0 et Trust=1)
    if not user_confirmed:
        reason = (
            "Trust=1 supervisé — confirmation utilisateur requise"
            if _MODE == "trust1"
            else "Trust=0 — confirmation requise"
        )
        return Decision(False, zone, reason, needs_confirm=True)

    # Confirmé : liste rouge reste exécutable seulement avec confirm
    # (pas de distinction d'auto-run — l'humain a dit oui).
    if paths:
        bad = [p for p in paths if not _is_writable(p)]
        if bad:
            return Decision(
                False, "red",
                f"chemin hors sandbox: {bad[0]}",
                needs_confirm=True,
                meta={"blocked_paths": [str(p) for p in bad]},
            )

    if _MODE == "trust1":
        ok, why = _budget_ok()
        if not ok:
            return Decision(False, "red", why, needs_confirm=True)
        _record_action()
        _journal({"action": "allow_confirmed", "tool": tool, "zone": zone})
        undo = None
        if zone == "amber":
            undo = f"undo_{int(time.time() * 1000)}_{os.urandom(4).hex()}"
        return Decision(
            True, zone,
            "exécuté après confirmation utilisateur",
            undo_token=undo,
        )

    # Trust=0 + confirmé
    _journal({"action": "allow_confirmed", "tool": tool, "zone": zone})
    return Decision(True, zone, "exécuté après confirmation utilisateur")




def gate_tool(tool: str, kwargs: dict | None = None) -> dict | None:
    """Garde-fou pour call_tool / ToolRegistry.call.

    Retourne None si l'appel peut continuer, sinon un dict d'erreur normalisé.
    Flags reconnus (retirés de kwargs avant exécution outil) :
      - user_confirmed / confirmed (bool)
      - confirm_token (jeton HMAC issu de confirm_tokens)
    """
    kw = dict(kwargs or {})
    token = kw.pop("confirm_token", None)
    user_confirmed = bool(kw.pop("user_confirmed", False) or kw.pop("confirmed", False))

    if token and not user_confirmed:
        try:
            from core.confirm_tokens import verify_token
        except Exception:
            try:
                from confirm_tokens import verify_token  # type: ignore
            except Exception:
                verify_token = None  # type: ignore
        if verify_token is not None:
            try:
                user_confirmed = bool(
                    verify_token(str(token), tool, str(kw.get("resource_id", "") or ""))
                )
            except Exception:
                user_confirmed = False

    paths: list[Path] = []
    for key in ("path", "file_path", "dest", "destination", "output_dir", "target"):
        v = kw.get(key)
        if isinstance(v, (str, Path)):
            paths.append(Path(str(v)))

    decision = check(tool, paths=paths or None, user_confirmed=user_confirmed)
    if decision.allowed:
        return None

    return {
        "ok": False,
        "error": decision.reason,
        "code": "trust_blocked",
        "needs_confirm": decision.needs_confirm,
        "zone": decision.zone,
        "mode": mode(),
        "tool": tool,
        "meta": decision.meta,
    }



def status() -> dict[str, Any]:
    with _LOCK:
        now = time.time()
        per_min = sum(1 for t in _ACTION_LOG if now - t <= 60)
        per_hour = len(_ACTION_LOG)
    return {
        "module": "trust_mode.py",
        "mode": _MODE,
        "always_confirm_mutations": True,
        "env_suggests_trust1": _ENV_SUGGESTS_TRUST1,
        "budget": {
            "per_min": per_min,
            "max_per_min": _DEFAULT_BUDGET_PER_MIN,
            "per_hour": per_hour,
            "max_per_hour": _DEFAULT_BUDGET_PER_HOUR,
        },
        "sandbox_roots": [str(p) for p in _allowed_write_roots()],
        "journal": str(_journal_path()),
    }
