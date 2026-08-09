"""modules/files.py — Backend pur de l'explorateur de fichiers Gaia-Opal.

API testable (sans PyQt) utilisée par apps/files/panel.py :
  - gaia_vault_shortcuts() -> liste de {name, path} (raccourcis Gaia-Vault)
  - delete(rel_path)       -> bool (suppression relative a gc.cfg('base'))

Norme Gaia : aucun chemin en dur, source unique = gaia_common.
"""
from pathlib import Path

import gaia_common as gc


def gaia_vault_shortcuts():
    """Raccourcis vers les dossiers Gaia-Vault (résolus via config, pas en dur)."""
    base = Path(gc.cfg("base", r"D:\Gaia"))
    shortcuts = [
        ("📦 Vault", base),
        ("🧠 Memory", base / "memory"),
        ("📊 Models", base / "models"),
        ("📁 Repos", base / "repos"),
        ("📝 Docs", base / "docs"),
        ("📜 Logs", base / "logs"),
        ("🗓 Agenda", base / "agenda"),
        ("⚙️ Config", base / "config"),
    ]
    out = []
    for name, p in shortcuts:
        out.append({"name": name, "path": str(p)})
    return out


def delete(rel_path: str) -> bool:
    """Supprime un fichier/dossier (relatif a gc.cfg('base')). Retourne le succès."""
    try:
        base = Path(gc.cfg("base", r"D:\Gaia"))
        target = (base / rel_path).resolve()
        # Garde-fou : ne jamais sortir de la racine Gaia
        if base not in target.parents and target != base:
            return False
        if target.is_dir():
            import shutil
            shutil.rmtree(target)
        else:
            target.unlink()
        return True
    except Exception:
        return False
