"""
Gaia-OS Router — dispatch NL vers skills/modules/apps.
Inspiré de NFhbar/agentic_os (/os dispatch + vocab table).
"""

import yaml
import json
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
VOCAB_PATH = HERE / "vocab.yaml"
STATE_DIR = PROJECT / "state"
EVENTS_DB = STATE_DIR / "events.db"


class Router:
    """Routeur d'intentions naturelles → skills/modules/apps."""

    # Préfixes de routage
    ROUTE_PREFIXES = {
        "app:native:": "apps/native/panels",
        "app:web:": "apps/web",
        "boot:": "boot",
        "os:": "os",
        "api:": None,  # endpoint direct
    }

    def __init__(self, vocab_path: str = None):
        self.vocab_path = Path(vocab_path or VOCAB_PATH)
        self.vocab = self._load_vocab()
        self._init_db()

    def _load_vocab(self) -> list[dict]:
        """Charge la table d'intentions depuis vocab.yaml."""
        if not self.vocab_path.exists():
            return []
        with open(self.vocab_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return data.get("vocabulary", [])

    def _init_db(self):
        """Initialise la base events.db si nécessaire."""
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(EVENTS_DB))
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                intent TEXT,
                route TEXT,
                confidence TEXT,
                status TEXT DEFAULT 'ok'
            )
        """)
        conn.commit()
        conn.close()

    def _log_event(self, intent: str, route: Optional[str], confidence: str, status: str = "ok"):
        """Log un event de dispatch dans events.db."""
        try:
            conn = sqlite3.connect(str(EVENTS_DB))
            conn.execute(
                "INSERT INTO events (ts, intent, route, confidence, status) VALUES (?, ?, ?, ?, ?)",
                (datetime.now().isoformat(), intent, route or "(miss)", confidence, status),
            )
            conn.commit()
            conn.close()
        except Exception:
            pass  # silent — le routeur ne doit jamais planter

    def dispatch(self, intent: str) -> dict:
        """
        Route une intention vers la meilleure skill/module.

        Retourne ::
            {"route": "boot:face", "confidence": "high", ...}
            ou {"route": None, "confidence": "miss", "candidates": [...]}
        """
        intent_lower = intent.lower().strip()

        # Match par priorité (plus spécifique = plus d'intents)
        sorted_vocab = sorted(self.vocab, key=lambda e: -len(e.get("intents", [])))

        for entry in sorted_vocab:
            for phrase in entry.get("intents", []):
                if phrase in intent_lower:
                    self._log_event(intent, entry["route"], entry.get("confidence", "low"))
                    return entry

        # Miss — logger et scanner les candidats
        candidates = self._find_candidates(intent_lower)
        self._log_event(intent, None, "miss", "miss")
        return {"route": None, "confidence": "miss", "intent": intent, "candidates": candidates}

    def _find_candidates(self, intent: str) -> list[str]:
        """Trouve des modules boot/ dont le nom match partiellement."""
        boot_dir = PROJECT / "boot"
        if not boot_dir.exists():
            return []
        # Mots-clés de l'intention vs noms de modules
        words = set(intent.split())
        candidates = []
        for d in boot_dir.iterdir():
            if d.is_dir() and d.name[0].isalpha():
                # Score simple : mots en commun
                name_parts = set(d.name.replace("-", "_").split("_"))
                if words & name_parts:
                    candidates.append(d.name)
        return candidates[:5]

    def resolve_route(self, route_spec: str) -> dict:
        """
        Résout un spec de route en chemin réel.

        Exemples ::
            "boot:face"          → {"type": "boot", "target": "face", "path": "boot/face/module.py"}
            "app:native:meteo"   → {"type": "app:native", "target": "meteo", ...}
            "os:audit"           → {"type": "os", "target": "audit", "path": "kernel/audit.py"}
        """
        for prefix, subdir in self.ROUTE_PREFIXES.items():
            if route_spec.startswith(prefix):
                target = route_spec[len(prefix):]
                result = {"type": prefix.rstrip(":"), "target": target}
                if subdir:
                    result["path"] = str(PROJECT / subdir / f"{target}.py")
                    if not Path(result["path"]).exists():
                        result["path"] = str(PROJECT / subdir / target / "module.py")
                return result
        return {"type": "unknown", "target": route_spec}

    def list_routes(self) -> list[dict]:
        """Liste toutes les routes disponibles."""
        return self.vocab

    def add_route(self, intents: list[str], route: str, confidence: str = "medium"):
        """Ajoute une entrée dans vocab.yaml."""
        entry = {"intents": intents, "route": route, "confidence": confidence}
        self.vocab.append(entry)
        self._save_vocab()

    def _save_vocab(self):
        with open(self.vocab_path, "w", encoding="utf-8") as f:
            yaml.dump({"vocabulary": self.vocab}, f, allow_unicode=True, default_flow_style=False)
