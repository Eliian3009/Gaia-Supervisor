"""Métadonnées de version pour fichiers de données Gaia.

Permet de distinguer les fichiers produits par une version à l'autre via le bloc
`_gaia_meta` injecté dans les JSON persistés.

Usage :
    from core.version_meta import stamp_dict, write_json_versioned, read_json_versioned
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

META_KEY = "_gaia_meta"
DATA_KEY = "data"


def current_version() -> str:
    try:
        from core.gaia_common import GAIA_VERSION

        return GAIA_VERSION
    except Exception:
        return "unknown"


def meta_block(version: str | None = None) -> dict[str, Any]:
    return {
        "gaia_version": version or current_version(),
        "saved_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "format": "gaia-versioned-v1",
    }


def stamp_dict(data: dict[str, Any], version: str | None = None) -> dict[str, Any]:
    """Ajoute ou met à jour `_gaia_meta` sur un dict (copie superficielle)."""
    out = dict(data)
    out[META_KEY] = meta_block(version)
    return out


def wrap_payload(payload: Any, version: str | None = None) -> dict[str, Any]:
    """Enveloppe une charge utile (liste ou dict) avec métadonnées de version."""
    return {META_KEY: meta_block(version), DATA_KEY: payload}


def unwrap_payload(raw: Any) -> tuple[Any, dict[str, Any] | None]:
    """Retourne (payload, meta) — compatible ancien format sans enveloppe."""
    if isinstance(raw, dict) and META_KEY in raw:
        meta = raw.get(META_KEY) if isinstance(raw.get(META_KEY), dict) else None
        if DATA_KEY in raw:
            return raw[DATA_KEY], meta
        # dict métier avec meta embarquée
        payload = {k: v for k, v in raw.items() if k != META_KEY}
        return payload, meta
    return raw, None


def file_version(raw: Any) -> str | None:
    """Version enregistrée dans un JSON, ou None."""
    _, meta = unwrap_payload(raw)
    if meta:
        return str(meta.get("gaia_version") or "") or None
    if isinstance(raw, dict) and META_KEY in raw:
        m = raw[META_KEY]
        if isinstance(m, dict):
            return str(m.get("gaia_version") or "") or None
    return None


def read_json_versioned(path: Path | str) -> Any:
    p = Path(path)
    if not p.is_file():
        return None
    raw = json.loads(p.read_text(encoding="utf-8"))
    payload, _ = unwrap_payload(raw)
    return payload


def write_json_versioned(
    path: Path | str,
    payload: Any,
    *,
    version: str | None = None,
    wrap: bool = True,
) -> None:
    """Écrit un JSON avec métadonnées de version (enveloppe ou stamp dict)."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(payload, dict) and not wrap:
        body = stamp_dict(payload, version)
    elif wrap:
        body = wrap_payload(payload, version)
    else:
        body = wrap_payload(payload, version)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(body, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(p)
