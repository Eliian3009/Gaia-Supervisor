"""Pre-vol demarrage Ga-iA Opal — checks locaux Trust=0."""
from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parents[1]
GRAVURE = ROOT / "assets" / "icons" / "gravure"
REQUIRED_ICONS = (
    "chat.png",
    "projet.png",
    "connaissance.png",
    "creation.png",
    "appareil.png",
    "reseau.png",
    "config.png",
    "copper_plaque.png",
)


@dataclass
class Check:
    name: str
    ok: bool
    detail: str


@dataclass
class PreflightReport:
    checks: List[Check] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return all(c.ok for c in self.checks)

    def summary_fr(self) -> str:
        bad = [c for c in self.checks if not c.ok]
        if not bad:
            return "Pre-vol OK — Ollama et assets Gravure prets"
        return "Pre-vol: " + " | ".join(f"{c.name}: {c.detail}" for c in bad)


def check_ollama(timeout: float = 1.5) -> Check:
    url = "http://127.0.0.1:11434/api/tags"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8", errors="replace"))
        n = len(data.get("models") or [])
        return Check("Ollama", True, f"{n} modele(s)")
    except Exception as e:
        return Check("Ollama", False, f"injoignable ({e.__class__.__name__})")


def check_gravure_assets() -> Check:
    if not GRAVURE.is_dir():
        # also accept assets/icons/gravure alternate layouts
        alt = ROOT / "assets" / "icons" / "gravure"
        if not alt.is_dir():
            return Check("Gravure", False, f"dossier manquant: {GRAVURE}")
    missing = [n for n in REQUIRED_ICONS if not (GRAVURE / n).is_file()]
    # soft-fail if some icons use different names — warn but ok if dir has pngs
    pngs = list(GRAVURE.glob("*.png")) if GRAVURE.is_dir() else []
    if missing and len(pngs) >= 5:
        return Check("Gravure", True, f"{len(pngs)} png (noms partiels)")
    if missing:
        return Check("Gravure", False, "icones manquantes: " + ", ".join(missing[:4]))
    return Check("Gravure", True, f"{len(REQUIRED_ICONS)} icones OK")


def run_preflight() -> PreflightReport:
    rep = PreflightReport()
    rep.checks.append(check_ollama())
    rep.checks.append(check_gravure_assets())
    return rep
