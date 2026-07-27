"""
skills.py - Injection de règles/skills locaux dans un contexte (Gaia).

Inspiré de Projet-JARVIS (MIT), 100% offline. Charge des fichiers de règles
(.md / .txt) depuis un dossier `skills/` et permet de les injecter dans un
contexte texte. Aucune dépendance réseau ; tout est lu sur disque local.

  - load_skills(dir) -> str : concatène toutes les règles trouvées.
  - apply_skill(name, ctx) -> str : préfixe `ctx` avec le contenu d'un skill.
"""
import os
import glob


_EXTENSIONS = (".md", ".txt")


def _skill_files(directory: str):
    """Liste triée des fichiers de skills (.md/.txt) d'un dossier."""
    if not directory or not os.path.isdir(directory):
        return []
    files = []
    for ext in _EXTENSIONS:
        files.extend(glob.glob(os.path.join(directory, "*" + ext)))
    return sorted(files)


def load_skills(directory: str) -> str:
    """Charge et concatène toutes les règles du dossier `directory`.

    Chaque skill est préfixé par son nom en en-tête, pour traçabilité.
    Retourne une chaîne vide si le dossier n'existe pas ou est vide.
    """
    parts = []
    for path in _skill_files(directory):
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            with open(path, encoding="utf-8") as f:
                content = f.read().strip()
        except OSError:
            continue
        if content:
            parts.append(f"# SKILL: {name}\n{content}")
    return "\n\n".join(parts)


def apply_skill(name: str, ctx: str, directory: str = "skills") -> str:
    """Injecte le skill `name` (fichier .md/.txt) en tête de `ctx`.

    Cherche `name.md` puis `name.txt` dans `directory`. Si introuvable,
    retourne `ctx` inchangé (dégradation gracieuse).
    """
    for ext in _EXTENSIONS:
        candidate = os.path.join(directory, name + ext)
        if os.path.isfile(candidate):
            try:
                with open(candidate, encoding="utf-8") as f:
                    rule = f.read().strip()
            except OSError:
                return ctx
            if rule:
                return f"{rule}\n\n{ctx}"
            return ctx
    return ctx
