"""
skills.py - Injection de règles/skills locaux dans un contexte (Gaia).

Inspiré de Projet-JARVIS (MIT), 100% offline. Charge des fichiers de règles
(.md / .txt) depuis un dossier `skills/` et permet de les injecter dans un
contexte texte. Aucune dépendance réseau ; tout est lu sur disque local.

  - load_skills(dir) -> str : concatène toutes les règles trouvées.
  - apply_skill(name, ctx) -> str : préfixe `ctx` avec le contenu d'un skill.
"""
import logging
import re
from functools import lru_cache
from pathlib import Path
from typing import List, Optional

try:
    from gaia_common.cfg import get_config
except Exception:  # pragma: no cover - config optionnelle
    get_config = None

_LOGGER = logging.getLogger(__name__)

_EXTENSIONS = (".md", ".txt")
# Noms de skills autorisés : alphanumérique, underscore, tiret (pas de . / \\)
_SKILL_NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def _get_skills_dir() -> Path:
    """Résout le répertoire des skills depuis la config centrale (gaia_common.cfg).

    Fallback : dossier `skills/` à la racine du projet (parent de `core/`).
    """
    if get_config:
        try:
            cfg = get_config()
            # Clés supportées : skills_dir, skills.directory
            raw = cfg.get("skills_dir") or cfg.get("skills.directory")
            if raw:
                return Path(raw).expanduser().resolve()
        except Exception as exc:  # pragma: no cover - défensif
            _LOGGER.debug("Config skills_dir indisponible: %s", exc)
    # Fallback projet : <repo_root>/skills
    return (Path(__file__).parent.parent / "skills").resolve()


def _skill_files(directory: Path) -> List[Path]:
    """Liste triée des fichiers de skills (.md/.txt) d'un dossier."""
    if not directory or not directory.is_dir():
        return []
    files: List[Path] = []
    for ext in _EXTENSIONS:
        files.extend(directory.glob(f"*{ext}"))
    return sorted(files)


def _validate_skill_name(name: str) -> bool:
    """Valide qu'un nom de skill est sûr (pas de path traversal)."""
    return bool(_SKILL_NAME_RE.match(name))


@lru_cache(maxsize=64)
def _read_skill_file(path_str: str) -> Optional[str]:
    """Lit et met en cache le contenu d'un fichier skill (clé = chemin résolu)."""
    try:
        content = Path(path_str).read_text(encoding="utf-8").strip()
        return content if content else None
    except OSError as exc:
        _LOGGER.warning("Impossible de lire le skill %s: %s", path_str, exc)
        return None


def load_skills(directory: Optional[str] = None) -> str:
    """Charge et concatène toutes les règles du dossier `directory`.

    Chaque skill est préfixé par son nom en en-tête, pour traçabilité.
    Retourne une chaîne vide si le dossier n'existe pas ou est vide.
    """
    dir_path = Path(directory).resolve() if directory else _get_skills_dir()
    parts: List[str] = []
    for path in _skill_files(dir_path):
        name = path.stem
        content = _read_skill_file(str(path.resolve()))
        if content:
            parts.append(f"# SKILL: {name}\n{content}")
    return "\n\n".join(parts)


def apply_skill(name: str, ctx: str, directory: Optional[str] = None) -> str:
    """Injecte le skill `name` (fichier .md/.txt) en tête de `ctx`.

    Cherche `name.md` puis `name.txt` dans `directory` (ou config par défaut).
    Si introuvable, invalide ou erreur lecture, retourne `ctx` inchangé
    (dégradation gracieuse).
    """
    if not _validate_skill_name(name):
        _LOGGER.warning("Nom de skill invalide (caractères non autorisés): %r", name)
        return ctx

    dir_path = Path(directory).resolve() if directory else _get_skills_dir()
    dir_resolved = dir_path.resolve()

    for ext in _EXTENSIONS:
        candidate = (dir_path / f"{name}{ext}").resolve()
        # Défense en profondeur : le fichier résolu doit rester dans le dossier skills
        try:
            if not candidate.is_relative_to(dir_resolved):
                _LOGGER.warning("Tentative de path traversal détectée: %s", candidate)
                return ctx
        except Exception:
            return ctx

        if candidate.is_file():
            content = _read_skill_file(str(candidate))
            if content:
                return f"{content}\n\n{ctx}"
            return ctx
    return ctx