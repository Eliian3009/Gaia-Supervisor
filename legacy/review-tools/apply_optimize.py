"""
apply_optimize.py - Applique les corrections d'optimisation Ultra (ping/reactivité)
depuis optimize_ping.log, UNE PAR UNE, avec .bak + vérification d'import.

Usage :
    python apply_optimize.py            # dry-run (montre ce qui serait appliqué)
    python apply_optimize.py --apply    # applique avec .bak + verify import
"""
import sys
import os
import json
import argparse
import subprocess
from pathlib import Path

try:
    from gaia_common.cfg import config
except Exception:
    config = None


def get_project_root() -> Path:
    """Retourne la racine du projet (répertoire contenant ce script)."""
    return Path(__file__).parent.resolve()


def get_pythonpath() -> str:
    """Construit le PYTHONPATH depuis la config ou valeurs par défaut sûres."""
    root = get_project_root()
    default_paths = [str(root), str(root / "core"), str(root / "modules"), str(root / "kernel")]
    if config and hasattr(config, "pythonpath") and config.pythonpath:
        # config.pythonpath peut être une liste ou une chaîne séparée par os.pathsep
        if isinstance(config.pythonpath, (list, tuple)):
            return os.pathsep.join(str(p) for p in config.pythonpath)
        return str(config.pythonpath)
    return os.pathsep.join(default_paths)


def sanitize_target(target: str, root: Path) -> Path | None:
    """
    Valide et résout le chemin cible dans la racine du projet.
    Retourne None si tentative de path traversal ou cible invalide.
    """
    try:
        target_path = (root / target).resolve()
        # Vérifie que le chemin résolu est bien sous la racine du projet
        target_path.relative_to(root)
        # Extension attendue : .py
        if target_path.suffix != ".py":
            return None
        return target_path
    except (ValueError, OSError):
        return None


def module_name_from_path(target_path: Path, root: Path) -> str:
    """Convertit un chemin fichier .py en nom de module importable."""
    rel = target_path.relative_to(root).with_suffix("")
    return ".".join(rel.parts)


def apply_one(target: str, fixed: str, root: Path, pythonpath: str) -> str:
    """
    Applique une correction unique avec backup et vérification d'import.
    Retourne : 'applied' | 'rolledback' | 'skipped' | 'error:<raison>'
    """
    target_path = sanitize_target(target, root)
    if target_path is None:
        return "error:invalid_target"

    try:
        original = target_path.read_text(encoding="utf-8") if target_path.exists() else ""
    except OSError as e:
        return f"error:read_failed:{e}"

    if not fixed or fixed == original:
        return "skipped"

    # Backup avec horodatage pour éviter l'écrasement
    import time
    bak_suffix = f".opt.bak.{int(time.time())}"
    bak_path = target_path.with_suffix(target_path.suffix + bak_suffix)

    try:
        bak_path.write_text(original, encoding="utf-8")
        target_path.write_text(fixed, encoding="utf-8")
    except OSError as e:
        return f"error:write_failed:{e}"

    # Vérification d'import du module
    mod = module_name_from_path(target_path, root)
    # Validation basique du nom de module (lettres, chiffres, underscore, point)
    if not all(c.isalnum() or c in "._" for c in mod):
        # Rollback immédiat
        try:
            target_path.write_text(original, encoding="utf-8")
            bak_path.unlink(missing_ok=True)
        except OSError:
            pass
        return "error:invalid_module_name"

    env = {**os.environ, "PYTHONPATH": pythonpath}
    try:
        result = subprocess.run(
            [sys.executable, "-c", f"import {mod}"],
            capture_output=True, encoding="utf-8", errors="replace",
            text=True,
            timeout=30,
            cwd=root,
            env=env,
        )
    except subprocess.TimeoutExpired:
        result = None

    if result and result.returncode == 0:
        return "applied"

    # ROLLBACK
    try:
        target_path.write_text(original, encoding="utf-8")
        bak_path.unlink(missing_ok=True)
    except OSError:
        pass
    return "rolledback"


def main() -> int:
    ap = argparse.ArgumentParser(description="Applique les optimisations Ultra depuis optimize_ping.log")
    ap.add_argument("--apply", action="store_true", help="Applique réellement les corrections (défaut: dry-run)")
    ap.add_argument("--log", type=Path, help="Chemin vers optimize_ping.log (défaut: <racine>/optimize_ping.log)")
    args = ap.parse_args()

    root = get_project_root()
    log_path = args.log if args.log else root / "optimize_ping.log"

    if not log_path.exists():
        print(f"Fichier log introuvable: {log_path}", file=sys.stderr)
        return 1

    try:
        data = json.loads(log_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        print(f"Erreur lecture log: {e}", file=sys.stderr)
        return 1

    pythonpath = get_pythonpath()
    results = {}

    for target, res in data.items():
        fixed = res.get("fixed_code", "")
        if not res.get("ok") or not fixed:
            results[target] = "skip (Ultra a échoué ou pas de code)"
            continue

        if args.apply:
            results[target] = apply_one(target, fixed, root, pythonpath)
        else:
            results[target] = f"DRY-RUN (fixed_len={len(fixed)})"

    print(json.dumps(results, indent=2, ensure_ascii=False))

    if not args.apply:
        print("[DRY-RUN] Rien appliqué. Relancez avec --apply.", file=sys.stderr)

    # Code de sortie non-nul si au moins un rollback ou erreur
    if args.apply:
        failed = any(v in ("rolledback",) or v.startswith("error:") for v in results.values())
        return 1 if failed else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())