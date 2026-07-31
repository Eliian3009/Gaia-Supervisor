"""
review_full_run.py - Relecture/correction COMPLETE du projet par Nemotron Ultra (cloud).

- Parcourt tous les .py du projet (hors .git, .venv, build, dist, __pycache__).
- Pour chaque fichier : review_file(Ultra) -> bloc <<FIXED>> si correction.
- Journal d'avancement progressif (N/total, %, statut) dans review_full.log (OBLIGATOIRE).
- A la fin : Ultra liste ses recommandations (nouvelles apps / optimisations / alternatives).
- NE PAS appliquer automatiquement : on produit review_full_report.md (supervision).

Usage: PYTHONPATH=".;./core;./modules;./kernel" python review_full_run.py
"""
import os, sys, json, time, subprocess
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for d in (".", "core", "modules", "kernel"):
    p = HERE / d
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import core.gaia_common as gc
from modules.code_reviewer import review_file

ULTRA = "nemotron-3-ultra:cloud"
EXCLUDE = {".git", ".venv", "build", "dist", "__pycache__", ".worktrees", "docs-archive"}

def collect_py():
    out = []
    for root, dirs, files in os.walk(HERE):
        dirs[:] = [d for d in dirs if d not in EXCLUDE]
        for f in files:
            if f.endswith(".py"):
                out.append(Path(root) / f)
    return sorted(out)

def main():
    files = collect_py()
    total = len(files)
    log_path = HERE / "review_full.log"
    report = HERE / "review_full_report.md"
    ok = 0
    fixes = 0
    results = []

    def log(line):
        ts = datetime.now().strftime("%H:%M:%S")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {line}\n")

    log(f"DEBUT relecture complete — {total} fichiers — modele {ULTRA}")
    for i, fp in enumerate(files, 1):
        rel = fp.relative_to(HERE)
        pct = int(i / total * 100)
        try:
            r = review_file(str(fp), model=ULTRA, max_lines=400)
            status = "OK" if r.get("ok") else "PENDING"
            if r.get("ok") and r.get("fixed_code"):
                fixes += 1
                status = "FIXED"
            results.append({"file": str(rel), "status": status,
                            "summary": r.get("summary", "")[:200],
                            "fixed_code": r.get("fixed_code", "")})
            ok += 1
            log(f"[{i}/{total} | {pct}%] {rel} -> {status}")
        except Exception as e:
            results.append({"file": str(rel), "status": "ERR", "error": str(e)[:120]})
            log(f"[{i}/{total} | {pct}%] {rel} -> ERR {e}")
        # petite pause pour ne pas saturer le quota
        time.sleep(1)

    log(f"FIN — {ok}/{total} traites, {fixes} corrections proposees")

    # Recommandations globales (Ultra liste nouvelles apps / optimisations)
    rec_prompt = (
        "Tu es l'architecte du projet Gaia-Supervisor (assistant IA local, offline-first, "
        "2 noeuds RJ45). Based on the FULL review of the codebase, list CONCRETE recommendations:\n"
        "1. Nouvelles applications (apps/) a ajouter (avec une phrase de justification chacune)\n"
        "2. Optimisations de performance / architecture plus optimales\n"
        "3. Alternatives technologiques plus pertinentes\n"
        "Reponds en markdown structure, concis, en francais."
    )
    try:
        rec = review_file.__self__ if hasattr(review_file, "__self__") else None
        # appel direct _chat pour la synthese
        from modules.code_reviewer import _chat
        raw = _chat([{"role": "user", "content": rec_prompt}],
                    model=ULTRA, num_ctx=8192, timeout=240, num_predict=2000, temperature=0.3)
        recommendations = raw or "(Ultra n'a pas repondu pour les recommandations)"
    except Exception as e:
        recommendations = f"(erreur reco: {e})"

    # Ecriture rapport
    with open(report, "w", encoding="utf-8") as f:
        f.write(f"# REVIEW FULL REPORT — {datetime.now().isoformat()}\n\n")
        f.write(f"**Modele**: {ULTRA}  |  **Fichiers**: {total}  |  **Corrections proposees**: {fixes}\n\n")
        f.write("## Fichiers relus\n\n")
        for r in results:
            f.write(f"- `{r['file']}` — {r['status']}\n")
            if r.get("summary"):
                f.write(f"  - {r['summary']}\n")
        f.write("\n## Recommandations (Ultra)\n\n")
        f.write(recommendations + "\n")

    # Aussi extrait les fixed_code dans un fichier apply-ready
    with open(HERE / "review_full_fixes.json", "w", encoding="utf-8") as f:
        json.dump([r for r in results if r.get("status") == "FIXED"], f, indent=2, ensure_ascii=False)

    print(f"Termine: {ok}/{total} traites, {fixes} corrections, rapport -> {report}")

if __name__ == "__main__":
    main()
