"""
apply_review.py - Application SUPERVISEE des corrections Nemotron Ultra.

Usage :
    python apply_review.py --file apps/registry.py          # montre le diff (dry-run)
    python apply_review.py --file apps/registry.py --apply   # applique APRES validation

Norme : AUCUN apply automatique. Le script extrait le fixed_code propose par
Ultra depuis REVIEW-REPORT.md, affiche le diff, et n'ecrase que si --apply
(et encore : pense a valider le diff a l'ecran).
"""
import sys
import os
import re
import argparse
import difflib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parents[1] / "docs" / "archive" / "reviews" / "REVIEW-REPORT.md"


def extract_section(report: str, target: str) -> str | None:
    """Extrait la section du rapport (accepte '/' ou '\\' comme separateur)."""
    target_norm = target.replace("\\", "/")
    lines = report.splitlines()
    for i, l in enumerate(lines):
        if l.strip().startswith("## "):
            sec = l.strip()[3:].strip().replace("\\", "/")
            if sec == target_norm:
                start = i
                break
    else:
        return None
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("## ") and j > start:
            end = j
            break
    return "\n".join(lines[start:end])


def extract_fixed_code(section: str) -> str | None:
    """Recupere le bloc de code propose (dernier bloc python de la section)."""
    # Cherche les blocs ```python ... ``` (avec ou sans newline immediat)
    blocks = re.findall(r"```python\s*\n(.*?)```", section, re.DOTALL)
    if blocks:
        return blocks[-1].strip()
    # fallback : <<FIXED>>...