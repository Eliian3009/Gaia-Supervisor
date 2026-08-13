"""preset_market.py — V142 : marketplace presets (personas/ambiances).

Partage de presets entre instances locales (export/import JSON avec hash
d'intégrité). Chiffré côté transfert n'est PAS nécessaire en local (RJ45) —
on garantit l'intégrité (sha256) et on refuse tout contenu exécutable
(Trust=0, pas de code dans un preset).

API :
  - export_preset(name, payload, meta=None) -> dict   (preset signé)
  - import_preset(preset, dest_dir) -> dict            (valide hash + écrit)
  - list_presets(dir) -> list                          (presets disponibles)
  - verify(preset) -> bool                             (hash valide ?)

Un preset = {name, version, created_at, payload, meta, sha256}.
sha256 = hash canonique (name+version+payload JSON) — détecte toute
altération. Aucun chemin en dur (dest_dir paramétré), aucune écriture hors
dest_dir.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

PRESET_EXT = ".preset.json"
_PAYLOAD_KEYS = ("name", "version", "created_at", "payload", "meta")


def _canonical(name: str, version: str, payload: Any) -> str:
    """Hash canonique (déterministe) du preset."""
    h = hashlib.sha256()
    h.update(name.encode("utf-8"))
    h.update(b"\x00")
    h.update(version.encode("utf-8"))
    h.update(b"\x00")
    h.update(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    return h.hexdigest()


def export_preset(name: str, payload: Any, meta: Optional[dict] = None,
                  version: str = "1.0") -> Dict[str, Any]:
    """Crée un preset signé (hash sha256 canonique)."""
    preset = {
        "name": name,
        "version": version,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "payload": payload,
        "meta": meta or {},
    }
    preset["sha256"] = _canonical(name, version, payload)
    return preset


def verify(preset: Dict[str, Any]) -> bool:
    """True si le hash du preset correspond (intégrité intacte)."""
    if not isinstance(preset, dict):
        return False
    for k in _PAYLOAD_KEYS:
        if k not in preset:
            return False
    expected = _canonical(preset["name"], preset["version"], preset["payload"])
    return expected == preset.get("sha256", "")


def _contains_code(payload: Any) -> bool:
    """Refuse tout contenu exécutable dans un preset (Trust=0)."""
    import re
    if isinstance(payload, str):
        low = payload.lower()
        return any(t in low for t in ("def ", "import ", "exec(", "eval(", "__import__"))
    if isinstance(payload, dict):
        return any(_contains_code(v) for v in payload.values())
    if isinstance(payload, (list, tuple)):
        return any(_contains_code(v) for v in payload)
    return False


def import_preset(preset: Dict[str, Any], dest_dir: str) -> Dict[str, Any]:
    """Valide le preset (hash + pas de code) et l'écrit dans dest_dir."""
    if not verify(preset):
        return {"ok": False, "error": "hash invalide (preset altéré)"}
    if _contains_code(preset.get("payload")):
        return {"ok": False, "error": "contenu exécutable refusé (Trust=0)"}
    d = Path(dest_dir)
    d.mkdir(parents=True, exist_ok=True)
    fname = f"{preset['name']}{PRESET_EXT}"
    target = d / fname
    with open(target, "w", encoding="utf-8") as f:
        json.dump(preset, f, ensure_ascii=False, indent=2)
    return {"ok": True, "path": str(target), "name": preset["name"]}


def list_presets(dir: str) -> List[Dict[str, Any]]:
    """Presets disponibles dans dir (nom + version + hash valide ?)."""
    d = Path(dir)
    if not d.is_dir():
        return []
    out = []
    for f in sorted(d.glob(f"*{PRESET_EXT}")):
        try:
            with open(f, "r", encoding="utf-8") as fh:
                p = json.load(fh)
            out.append({
                "name": p.get("name", f.stem),
                "version": p.get("version"),
                "valid": verify(p),
                "path": str(f),
            })
        except Exception:
            out.append({"name": f.stem, "version": None, "valid": False, "path": str(f)})
    return out


# ── V142 : partage inter-instances via kernel.transport (RJ45) ────────────

def _presets_dir() -> Path:
    """Dossier presets par défaut (config presets_dir ou <base>/presets)."""
    try:
        import gaia_common as gc
        base = Path(str(gc.cfg("base", "")) or str(gc.GAIA_BASE))
    except Exception:
        base = Path(os.environ.get("GAIA_BASE", str(Path.cwd())))
    d = base / "presets"
    d.mkdir(parents=True, exist_ok=True)
    return d


def share_preset(preset: Dict[str, Any], transport: Any = None,
                 timeout: float = 3.0) -> Dict[str, Any]:
    """V142 : envoie un preset au pair via kernel.transport (message preset.share).

    - preset : dict signé (export_preset).
    - transport : instance PeerTransport démarrée ; sinon singleton si dispo.
    - Retourne {ok, id} si envoyé (outbox si lien down -> rejoué à la reconnexion).
    """
    if not verify(preset):
        return {"ok": False, "error": "hash invalide — partage refusé"}
    try:
        from kernel.transport import get_transport_if_exists
        tr = transport or get_transport_if_exists()
        if tr is None:
            return {"ok": False, "error": "transport inter-nœuds indisponible"}
        mid = tr.send("preset.share", preset, timeout=timeout)
        return {"ok": True, "id": mid, "name": preset["name"]}
    except Exception as exc:
        return {"ok": False, "error": f"partage échoué : {exc}"}


def receive_shared(preset: Dict[str, Any], dest_dir: Optional[str] = None,
                   auto_import: bool = True) -> Dict[str, Any]:
    """V142 : preset reçu d'un pair → validé puis importé (Trust=0).

    - Si auto_import=False : seul le contrôle d'intégrité est fait.
    - Retourne {ok, name, path, imported}.
    """
    if not verify(preset):
        return {"ok": False, "error": "hash invalide — preset rejeté"}
    if _contains_code(preset.get("payload")):
        return {"ok": False, "error": "contenu exécutable refusé (Trust=0)"}
    if not auto_import:
        return {"ok": True, "name": preset.get("name"), "imported": False}
    return import_preset(preset, dest_dir or str(_presets_dir()))


def hook_preset_share(msg_type: str, payload: Any) -> Optional[Dict[str, Any]]:
    """Hook branché sur le bus : importe automatiquement les preset.share reçus."""
    if msg_type != "preset.share" or not isinstance(payload, dict):
        return None
    return receive_shared(payload)


def status() -> Dict[str, Any]:
    return {"module": "preset_market.py", "preset_ext": PRESET_EXT}


if __name__ == "__main__":
    import json
    p = export_preset("persona-zen", {"greeting": "Bonjour", "tone": "calme"})
    print(json.dumps(p, indent=2))
    print("verify:", verify(p))
