"""
core/logger.py — Logging unifié Gaia (Volume 8).

API :
    setup_logging(level=None)  -> configure le logger racine UNE seule fois :
        - fichier JSON à rotation : <logs>/gaia.log (RotatingFileHandler 10 Mo × 5)
        - console lisible (format texte, pas de JSON) pour le terminal
        - niveau via gc.cfg('log_level', 'INFO') (le paramètre level prime)
        Le niveau est ré-appliqué à chaque appel (configurable à chaud) ;
        les handlers ne sont attachés qu'une fois (idempotent).
        Tolérant : n'échoue JAMAIS le boot (try/except global).
    get_logger(name)           -> logging.getLogger("gaia.<name>")

Tous les loggers "gaia.*" propagent vers la racine : un seul fichier
JSON unifié + une seule sortie console. Les imports `logging` existants
restent valides (get_logger n'est qu'un wrapper de logging.getLogger).
"""
import json
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

try:
    from core.gaia_common import cfg as _cfg, path as _gc_path
except Exception:  # défensif : le boot ne doit jamais échouer pour un logger
    _cfg = None
    _gc_path = None

# ── Paramètres de rotation (roadmap Volume 8 : 10 Mo × 5 backups) ────────
MAX_BYTES = 10 * 1024 * 1024
BACKUP_COUNT = 5
CONSOLE_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

_handlers_attached = False


class JsonFormatter(logging.Formatter):
    """Formatteur structuré : un objet JSON par ligne.

    Champs : {ts, niveau, module, message} + contexte optionnel si
    l'appelant pose un attribut extra sur le record (contexte/source/event).
    """

    def format(self, record):
        entry = {
            "ts": self.formatTime(record, "%Y-%m-%d %H:%M:%S"),
            "niveau": record.levelname,
            "module": record.name,
            "message": record.getMessage(),
        }
        for extra in ("contexte", "source", "event"):
            try:
                if hasattr(record, extra):
                    entry[extra] = str(getattr(record, extra))
            except Exception:
                pass
        try:
            return json.dumps(entry, ensure_ascii=False)
        except Exception:
            return json.dumps({
                "ts": entry["ts"],
                "niveau": "ERROR",
                "module": record.name,
                "message": "<message non sérialisable>",
            }, ensure_ascii=False)


def _logs_dir() -> Path:
    """Dossier des logs : gc.path('logs') (GAIA_BASE), sinon repo/logs."""
    if _gc_path is not None:
        try:
            return Path(_gc_path("logs"))
        except Exception:
            pass
    return Path(__file__).resolve().parent.parent / "logs"


def _resolve_level(level) -> int:
    """Accepte 'INFO' / logging.INFO / None → niveau logging effectif."""
    if isinstance(level, int):
        return level
    return getattr(logging, str(level or "INFO").strip().upper(), logging.INFO)


def setup_logging(level=None):
    """Configure le logger racine : JSON rotatif + console lisible.

    - handlers attachés UNE seule fois (appel unique effectif) ;
    - niveau ré-appliqué à chaque appel → gc.cfg('log_level') pilote le
      niveau à chaud (défaut 'INFO' si absent) ;
    - tolérant : toute erreur est avalée (le log ne casse jamais le boot).
    """
    global _handlers_attached
    if level is None and _cfg is not None:
        try:
            level = _cfg("log_level", "INFO")
        except Exception:
            level = "INFO"
    try:
        root = logging.getLogger()
        root.setLevel(_resolve_level(level))
        if not _handlers_attached:
            logs_dir = _logs_dir()
            logs_dir.mkdir(parents=True, exist_ok=True)
            # 1) fichier JSON à rotation (10 Mo × 5, utf-8)
            fh = RotatingFileHandler(
                logs_dir / "gaia.log",
                maxBytes=MAX_BYTES,
                backupCount=BACKUP_COUNT,
                encoding="utf-8",
            )
            fh.setFormatter(JsonFormatter())
            root.addHandler(fh)
            # 2) console lisible (jamais de JSON sur le terminal)
            sh = logging.StreamHandler(sys.stderr)
            sh.setFormatter(logging.Formatter(CONSOLE_FORMAT))
            root.addHandler(sh)
            _handlers_attached = True
    except Exception:
        pass
    return None


def get_logger(name: str) -> logging.Logger:
    """Retourne un logger préfixé 'gaia.<name>' (racine unifiée).

    Compatibilité : un nom déjà préfixé 'gaia.' est laissé tel quel.
    """
    if name.startswith("gaia."):
        return logging.getLogger(name)
    return logging.getLogger(f"gaia.{name}")
