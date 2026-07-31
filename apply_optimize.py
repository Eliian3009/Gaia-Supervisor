"""
apply_optimize.py - Applique les corrections d'optimisation Ultra (ping/reactivite)
depuis optimize_ping.log, UNE PAR UNE, avec .bak + verification d'import.

Usage :
    python apply_optimize.py            # dry-run (montre ce qui serait applique)
    python apply_optimize.py --apply    # applique avec .bak + verify import
"""
import sys, os, json, argparse
from pathlib import Path

HERE = Path(".").resolve()
LOG = HERE / "optimize_ping.log"


def apply_one(target: str, fixed: str) -> str:
    """Retourne 'applied' | 'rolledback' | 'skipped'."""
    fp = HERE / target
    act = fp.read_text(encoding="utf-8") if fp.exists() else ""
    if not fixed or fixed == act:
        return "skipped"
    bak = fp.with_suffix(fp.suffix + ".opt.bak")
    bak.write_text(act, encoding="utf-8")
    fp.write_text(fixed, encoding="utf-8")
    # verify import du module
    mod = target[:-3].replace("/", ".")
    r = subprocess.run([sys.executable, "-c", f"import {mod}"],
                       capture_output=True, text=True, timeout=40, cwd=HERE,
                       env={**os.environ, "PYTHONPATH": ".;./core;./modules;./kernel"})
    if r.returncode == 0:
        return "applied"
    # ROLLBACK
    fp.write_text(act, encoding="utf-8")
    bak.unlink(missing_ok=True)
    return "rolledback"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    if not LOG.exists():
        print("optimize_ping.log absent"); sys.exit(1)
    data = json.loads(LOG.read_text(encoding="utf-8"))
    results = {}
    for target, res in data.items():
        fixed = res.get("fixed_code", "")
        if not res.get("ok") or not fixed:
            results[target] = "skip (Ultra a echoue)"
            continue
        if args.apply:
            results[target] = apply_one(target, fixed)
        else:
            results[target] = "DRY-RUN (fixed_len=%d)" % len(fixed)
    print(json.dumps(results, indent=2, ensure_ascii=False))
    if not args.apply:
        print("[DRY-RUN] Rien applique. Relance avec --apply.")


if __name__ == "__main__":
    import subprocess
    main()
