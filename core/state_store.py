"""
core/state_store.py — Persistance d'état fiable (Volume 7).

Normalise state/ :
- Écriture ATOMIQUE : contenu écrit dans <fichier>.tmp puis os.replace
  (rename) → le fichier final est soit l'ancien contenu intact, soit le
  nouveau complet. JAMAIS de fichier corrompu si crash pendant l'écriture.
- Lecture TOLÉRANTE : read_json retourne `default` si fichier absent, JSON
  invalide ou structure inattendue. Ne lève JAMAIS.
- VERSIONNAGE de schéma : champ "version" écrit par write_json, migrations
  optionnelles appliquées au load (dict {version_source: fn(dict) -> dict}).
- CHECKPOINT : snapshot horodaté <base>.checkpoint-<ts><suffix> + pruning.

Utilisé par kernel/node.py (state/nodes.json) et kernel/transport.py
(state/transport_outbox.json) — sans casser leur API.

NORME : aucun chemin en dur — les appelants fournissent leurs chemins
(dérivés de GAIA_BASE via gc.path) ; ce module reste générique.

Signé : co-architecte (assistant) + utilisateur. Projet Gaia-Supervisor.
"""

from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

try:
    import gaia_common as _gc
except Exception:  # pragma: no cover — module testable seul
    _gc = None

# Version courante du schéma d'état. Toute évolution de format incrémente
# ce numéro et ajoute une migration correspondante dans read_json(migrations=).
SCHEMA_VERSION = 1

_logger = logging.getLogger("gaia.state_store")

Migration = Callable[[dict], dict]


def _warn(msg: str):
    """Avertissement tolérant : gc.log_event si dispo, sinon logging.

    Ne lève JAMAIS (la lecture ne doit jamais casser sur un souci de log).
    """
    try:
        if _gc is not None and hasattr(_gc, "log_event"):
            _gc.log_event("state_store", msg, kind="warn")
            return
    except Exception:
        pass
    try:
        _logger.warning(msg)
    except Exception:
        pass


def _tmp_path(path: Path) -> Path:
    return path.with_name(path.name + ".tmp")


def write_json(path, data: dict, *, version: Optional[int] = None,
               indent: int = 1) -> Path:
    """Écriture ATOMIQUE d'un état JSON.

    - data (dict) est écrit dans <path>.tmp puis déplacé par os.replace :
      si le processus meurt entre l'écriture du .tmp et le rename, le
      fichier final garde son ancien contenu intact.
    - le champ "version" est ajouté automatiquement s'il est absent
      (SCHEMA_VERSION, ou `version` si fourni — un "version" déjà présent
      dans data fait foi).
    - crée les répertoires parents si besoin.

    Retourne le chemin écrit. Ne lève que sur erreur système réelle
    (disque plein, permissions) — les appelants l'attrapent eux-mêmes.
    """
    path = Path(path)
    if not isinstance(data, dict):
        raise TypeError("write_json attend un dict (payload d'état)")
    payload = dict(data)
    payload.setdefault("version", SCHEMA_VERSION if version is None else version)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = _tmp_path(path)
    tmp.write_text(
        json.dumps(payload, ensure_ascii=False, indent=indent),
        encoding="utf-8",
    )
    os.replace(tmp, path)
    return path


def read_json(path, default=None, *,
              migrations: Optional[Dict[int, Migration]] = None) -> Any:
    """Lecture TOLÉRANTE d'un état JSON.

    - fichier absent / illisible / JSON invalide / non-dict → `default`
      (avec avertissement loggé), jamais d'exception.
    - versionnage : si le fichier porte une "version" plus ancienne que
      SCHEMA_VERSION et qu'une migration existe pour cette version dans
      `migrations` ({version_source: fn}), elle est appliquée au load.
      La migration reçoit le dict brut et retourne le dict migré (elle
      doit bumper "version", sinon le module le fait à sa place).
      Migration en échec → avertissement + `default` (état non fiable).
      Version sans migration dispo → avertissement + lecture telle quelle
      (tolérant, pas de perte). Version plus récente que le code →
      avertissement + lecture quand même.
    """
    path = Path(path)
    if not path.exists():
        return default
    try:
        raw = path.read_text(encoding="utf-8")
    except Exception as e:
        _warn(f"{path}: lecture impossible ({type(e).__name__}: {e}) — fallback default")
        return default
    try:
        data = json.loads(raw)
    except Exception as e:
        _warn(f"{path}: JSON corrompu ({type(e).__name__}) — fallback default")
        return default
    if not isinstance(data, dict):
        _warn(f"{path}: n'est pas un objet JSON ({type(data).__name__}) — fallback default")
        return default

    try:
        v = data.get("version")
        cur = int(v) if v is not None else 1
    except (TypeError, ValueError):
        cur = 1
    while cur < SCHEMA_VERSION:
        fn = (migrations or {}).get(cur)
        if fn is None:
            _warn(f"{path}: schéma v{cur} < v{SCHEMA_VERSION} sans migration — lecture telle quelle")
            break
        try:
            new_data = fn(data)
            data = new_data if isinstance(new_data, dict) else data
        except Exception as e:
            _warn(f"{path}: migration v{cur} en échec ({type(e).__name__}: {e}) — fallback default")
            return default
        try:
            nxt = int(data.get("version", cur + 1))
        except (TypeError, ValueError):
            nxt = cur + 1
        if nxt <= cur:
            data["version"] = cur + 1  # migration sans bump explicite
        cur = int(data.get("version"))
    if cur > SCHEMA_VERSION:
        _warn(f"{path}: schéma v{cur} plus récent que le code (v{SCHEMA_VERSION}) — lecture quand même")
    return data


def checkpoint(path, data: Optional[dict] = None, *, keep: int = 5) -> List[Path]:
    """Snapshot horodaté de reprise : <base>.checkpoint-<ts><suffix>.

    - data donné : écrit le snapshot (atomique) avec ce contenu ;
    - data None : copie le fichier d'état courant s'il existe (sinon no-op) ;
    - keep : nombre de snapshots conservés (les plus vieux sont supprimés).

    Retourne la liste des snapshots présents après pruning (triée).
    """
    path = Path(path)
    ts = time.strftime("%Y%m%d-%H%M%S")
    snap = path.with_name(f"{path.stem}.checkpoint-{ts}{path.suffix}")
    n = 1
    while snap.exists():  # deux checkpoints dans la même seconde
        n += 1
        snap = path.with_name(f"{path.stem}.checkpoint-{ts}-{n}{path.suffix}")
    if data is not None:
        write_json(snap, data)
    elif path.exists():
        try:
            write_json(snap, read_json(path, default={}))
        except Exception as e:
            _warn(f"{path}: checkpoint en échec ({type(e).__name__}: {e})")
    snaps = sorted(path.parent.glob(f"{path.stem}.checkpoint-*{path.suffix}"))
    for old in (snaps[:-keep] if keep > 0 else snaps):
        try:
            old.unlink()
        except OSError:
            pass
    return snaps
