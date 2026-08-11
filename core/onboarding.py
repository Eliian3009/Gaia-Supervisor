"""core/onboarding.py — V189 : onboarding.

Premier lancement guidé : détecte si Gaia n'a pas encore de profil
utilisateur, propose un flux d'initialisation (langue, nom, rôle)
et crée le profil par défaut (V147) + utilisateur admin (V176) sans
jamais stocker de secret.

  - needs_onboarding() : True si aucun profil/admin n'existe
  - steps()            : liste des étapes du flux
  - complete(step_data): applique une étape (langue/nom/rôle)
  - finish()           : finalise (crée profil + admin, marque fait)
  - status()           : état d'onboarding

Sécurité Trust=0 : le mot de passe admin est hashé (V176) ; aucun
secret ne transite en clair ; l'onboarding peut être rejoué.
"""
from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any, Dict, List

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import read_json, write_json
except Exception:  # pragma: no cover
    read_json = write_json = None

_lock = threading.RLock()
_FLAG_FILE = "onboarding_done.json"
_STEPS = ["langue", "nom", "role"]


def _base() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env)
    try:
        if gc is not None:
            p = str(gc.cfg("base", "")) or os.getcwd()
        else:
            p = os.getcwd()
    except Exception:
        p = os.getcwd()
    return Path(p)


def _flag_path() -> Path:
    return _base() / "state" / _FLAG_FILE


def needs_onboarding() -> bool:
    # Source de vérité : le flag. S'il existe, l'onboarding est fait.
    # (Évite les faux positifs liés aux caches en mémoire des modules.)
    return not _flag_path().exists()


def steps() -> List[str]:
    return list(_STEPS)


def _load_progress() -> Dict[str, Any]:
    p = _base() / "state" / "onboarding_progress.json"
    if read_json:
        r = read_json(str(p))
        if isinstance(r, dict) and r.get("ok"):
            return r
    return {"ok": True, "data": {}}


def _save_progress(data: Dict[str, Any]) -> None:
    p = _base() / "state" / "onboarding_progress.json"
    if write_json:
        write_json(str(p), {"ok": True, "data": data})


def complete(step: str, value: Any) -> Dict[str, Any]:
    if step not in _STEPS:
        return {"ok": False, "error": f"étape inconnue: {step} (dispo: {_STEPS})"}
    prog = _load_progress().get("data", {})
    prog[step] = value
    _save_progress(prog)
    return {"ok": True, "step": step, "value": value, "progress": prog}


def finish(admin_password: str = "changeme") -> Dict[str, Any]:
    """Finalise : crée profil défaut + admin (hashé)."""
    prog = _load_progress().get("data", {})
    lang = str(prog.get("langue", "fr"))
    name = str(prog.get("nom", "utilisateur"))
    role = str(prog.get("role", "admin"))
    try:
        from core import user_profiles as up
        up.create_profile("default", {"lang": lang, "name": name, "onboarded": True})
    except Exception as exc:
        return {"ok": False, "error": f"profil: {exc}"}
    try:
        from core import multiuser as mu
        if not mu.get_user("admin").get("ok"):
            mu.add_user("admin", role, admin_password)  # hashé (V176)
        # si admin existe déjà (idempotent) : on ne touche pas au mdp
    except Exception as exc:
        return {"ok": False, "error": f"admin: {exc}"}
    # marque fait
    if write_json:
        write_json(str(_flag_path()), {"ok": True, "done": True})
    return {"ok": True, "user": "admin", "role": role, "lang": lang}


def reset() -> Dict[str, Any]:
    try:
        _flag_path().unlink(missing_ok=True)
    except Exception:
        pass
    try:
        (_base() / "state" / "onboarding_progress.json").unlink(missing_ok=True)
    except Exception:
        pass
    return {"ok": True}


def status() -> Dict[str, Any]:
    prog = _load_progress().get("data", {})
    remaining = [s for s in _STEPS if s not in prog]
    return {"module": "onboarding.py", "needed": needs_onboarding(),
            "steps": _STEPS, "done_steps": list(prog.keys()),
            "remaining": remaining}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False, default=str))
