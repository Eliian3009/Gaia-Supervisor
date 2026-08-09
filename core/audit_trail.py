"""
core/audit_trail.py — Volume 49 : journal d'audit applicatif à intégrité vérifiable.

Objectif (docs/roadmap/volet-05-securite.md, Volume 49) : savoir qui a fait
quoi, quand. Chaque événement sensible est tracé dans un journal JSON Lines
horodaté, avec un hash d'intégrité (détection de falsification) :

    <logs>/audit.jsonl   (chemin via gc.path('logs'), zéro chemin en dur)
    {"ts": "...", "event": "...", "actor": "...", "details": "...", "hash": "sha256"}

API :
    log_sensitive(event, actor, details="") -> dict
        écrit une entrée {ts, event, actor, details, hash} en append et la
        retourne. hash = sha256(ts+event+actor+details) — toute modification
        ultérieure de l'entrée fait diverger le hash.

    verify_trail() -> dict
        relit audit.jsonl, recalcule chaque hash : {"ok", "checked",
        "tampered": [lignes 1-based], "errors": [lignes illisibles]}.
        ok=False dès qu'une entrée a été modifiée (falsification détectée).

    retention_report(days=30) -> list
        signale les entrées plus vieilles que `days` jours (pour archivage).
        NE SUPPRIME RIEN : l'archivage exige une confirmation humaine.

    alert_critical(event, actor, details="") -> bool
        trace l'événement critique dans la piste PUIS déclenche une
        notification ntfy (modules/gaia_notify si dispo, sinon warning log).

Normes :
- zéro chemin en dur : tout passe par gc.path('logs') (GAIA_BASE) ;
- Trust=0 : lecture/écriture du seul fichier d'audit, aucune action
  destructrice, aucun admin requis ;
- utf-8 partout (écriture et relecture).

Usage :
    python -m core.audit_trail            # vérifie l'intégrité + rétention
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent   # core/
ROOT = HERE.parent                       # racine du repo

# --- chemins : injonction des racines pour exécution standalone ---
for _d in (str(ROOT), str(HERE), str(ROOT / "modules")):
    if _d not in sys.path:
        sys.path.insert(0, _d)

from core import gaia_common as gc  # noqa: E402 — après injection sys.path

try:  # noqa: E402
    from core.logger import get_logger
except Exception:  # défensif : le journal ne casse jamais l'import
    import logging

    def get_logger(name: str):
        return logging.getLogger("gaia." + name)

log = get_logger("audit_trail")

# --- notification ntfy (optionnelle : Trust=0, dégradation silencieuse) ---
try:  # noqa: E402
    import gaia_notify as _notify_mod
    _notify = _notify_mod.notify
except Exception:
    _notify = None

TS_FMT = "%Y-%m-%d %H:%M:%S"
RETENTION_DAYS = 30  # rétention minimale (roadmap Volume 49)


def _trail_file() -> Path:
    """Fichier du journal d'audit — TOUJOURS via gc.path('logs')."""
    try:
        return Path(gc.path("logs")) / "audit.jsonl"
    except Exception:
        # repli relatif (jamais de chemin absolu en dur)
        return ROOT / "logs" / "audit.jsonl"


def _canon(details) -> str:
    """Canonicalise `details` : str tel quel, sinon JSON stable (tri des clés)."""
    if isinstance(details, str):
        return details
    return json.dumps(details, ensure_ascii=False, sort_keys=True, default=str)


def _sha(ts: str, event: str, actor: str, details: str) -> str:
    """Hash d'intégrité : sha256(ts+event+actor+details)."""
    payload = f"{ts}{event}{actor}{details}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def log_sensitive(event: str, actor: str, details="") -> dict:
    """Trace un événement sensible dans audit.jsonl (append, utf-8).

    Retourne l'entrée écrite {ts, event, actor, details, hash}.
    """
    ts = datetime.now().strftime(TS_FMT)
    details = _canon(details)
    entry = {
        "ts": ts,
        "event": event,
        "actor": actor,
        "details": details,
        "hash": _sha(ts, event, actor, details),
    }
    path = _trail_file()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as exc:  # Trust=0 : on signale, on ne cache pas
        log.error("audit: ecriture impossible (%s) : %s", path, exc)
        raise
    return entry


def verify_trail() -> dict:
    """Vérifie l'intégrité du journal : recalcule chaque hash.

    Retourne {"ok", "checked", "tampered", "errors"} où tampered/errors
    sont des numéros de ligne (1-based) — ok=False si falsification ou
    ligne illisible.
    """
    path = _trail_file()
    result = {"ok": True, "checked": 0, "tampered": [], "errors": []}
    if not path.exists():
        result["note"] = "aucune entree (fichier absent)"
        return result
    with open(path, "r", encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, start=1):
            raw = raw.strip()
            if not raw:
                continue
            result["checked"] += 1
            try:
                entry = json.loads(raw)
                recomputed = _sha(
                    entry["ts"], entry["event"], entry["actor"], entry["details"]
                )
                if recomputed != entry.get("hash"):
                    result["tampered"].append(lineno)
            except Exception:
                result["errors"].append(lineno)  # ligne illisible = suspecte
    if result["tampered"] or result["errors"]:
        result["ok"] = False
        log.warning("audit: integrite compromise -> tampered=%s errors=%s",
                    result["tampered"], result["errors"])
    return result


def retention_report(days: int = RETENTION_DAYS) -> list:
    """Signale les entrées plus vieilles que `days` jours (archivage).

    NE SUPPRIME RIEN : l'archivage (chiffré) exige une confirmation humaine.
    Retourne [{"line", "ts", "event", "actor"}, ...] trié par ancienneté.
    """
    cutoff = datetime.now() - timedelta(days=days)
    old: list[dict] = []
    path = _trail_file()
    if not path.exists():
        return old
    with open(path, "r", encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, start=1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                entry = json.loads(raw)
                ts = datetime.strptime(entry.get("ts", ""), TS_FMT)
                if ts < cutoff:
                    old.append({
                        "line": lineno,
                        "ts": entry["ts"],
                        "event": entry.get("event"),
                        "actor": entry.get("actor"),
                    })
            except Exception:
                pass  # ligne illisible : déjà signalée par verify_trail()
    return old


def alert_critical(event: str, actor: str, details="") -> bool:
    """Trace l'événement critique PUIS notifie via ntfy (si disponible).

    Retourne True si la notification a été envoyée ; False si ntfy est
    indisponible (hors-réseau) — dans ce cas un warning est loggé et
    l'entrée reste dans la piste d'audit (trace d'abord, notifie ensuite).
    """
    entry = log_sensitive(event, actor, details or "alerte critique (audit)")
    if _notify is None:
        log.warning("ALERTE CRITIQUE (ntfy absent) : %s / %s", event, actor)
        return False
    try:
        sent = _notify("Audit critique", f"{event} - {actor}",
                       priority="max", tags="warning")
        if sent:
            log.warning("alerte critique notifiee (ntfy) : %s / %s", event, actor)
        else:
            log.warning("ntfy indisponible (hors-reseau ?) : %s / %s", event, actor)
        return bool(sent)
    except Exception as exc:
        log.warning("ntfy en erreur pour %s / %s : %s", event, actor, exc)
        return False


if __name__ == "__main__":
    res = verify_trail()
    print(json.dumps(res, ensure_ascii=False, indent=2))
    old = retention_report()
    print(f"Entrees a archiver (plus de {RETENTION_DAYS} jours) : {len(old)}")
    sys.exit(0 if res["ok"] else 1)
