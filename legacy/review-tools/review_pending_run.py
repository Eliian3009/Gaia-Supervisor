"""
review_pending_run.py - Relecture/correction CIBLEE des fichiers PENDING
de la revue precedente (review_full_report.md), par Nemotron Ultra (cloud).

- Lit pending_files_clean.txt (un fichier .py par ligne, chemin relatif).
- Pour chaque fichier : review_file(Ultra) -> bloc <<FIXED>> si correction.
- Journal d'avancement progressif (N/total, %, statut) dans review_pending.log.
- A la fin : Ultra liste ses recommandations (nouvelles apps / optimisations).
- NE PAS appliquer automatiquement : produit review_pending_report.md (supervision).

Usage: PYTHONPATH=".;./core;./modules;./kernel" python review_pending_run.py
"""
import os, sys, json, time
from pathlib import Path
from datetime import datetime

# Forcer stdout/stderr en UTF-8 (evite crash sur output Nemotron non-ASCII sous Windows cp1252)
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for d in (".", "core", "modules", "kernel"):
    p = HERE / d
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import core.gaia_common as gc
from modules.code_reviewer import review_file

ULTRA = "nemotron-3-ultra:cloud"

def load_pending():
    lst = HERE / "pending_files_clean.txt"
    out = []
    for line in lst.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and (HERE / line).exists():
            out.append(HERE / line)
    return sorted(out)

def already_done():
    """Fichiers deja traites (lignes PROG/ERR dans review_pending.log)."""
    logp = HERE / "review_pending.log"
    done = set()
    if logp.exists():
        import re
        for ln in logp.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r"\[.*?\] \[.*?\] (.+?) -> (PROG|ERR|FIN|OK|FIXED|PENDING)", ln)
            if m:
                done.add(m.group(1).replace("\\", "/"))
    return done

def main():
    files = load_pending()
    done = already_done()
    files = [f for f in files if f.relative_to(HERE).as_posix() not in done]
    total = len(files)
    if total == 0:
        print("Tous les fichiers PENDING sont deja traites.")
        return
    log_path = HERE / "review_pending.log"
    report = HERE / "review_pending_report.md"
    ok = 0
    fixes = 0
    results = []

    def log(level, line):
        ts = datetime.now().strftime("%H:%M:%S")
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"[{ts}] {line}\n")
                f.flush()
        except Exception:
            pass

    log("DEBUT", f"relecture CIBLEE PENDING — {total} fichiers — modele {ULTRA}")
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
            log("PROG", f"[{i}/{total} | {pct}%] {rel} -> {status}")
        except Exception as e:
            results.append({"file": str(rel), "status": "ERR", "error": str(e)[:120]})
            log("ERR", f"[{i}/{total} | {pct}%] {rel} -> ERR {e}")
        time.sleep(1)

    log("FIN", f"{ok}/{total} traites, {fixes} corrections proposees")

    # Recommandations globales (Ultra liste nouvelles apps / optimisations)
    rec_prompt = (
        "Tu es l'architecte du projet Gaia-Supervisor (assistant IA local, offline-first, "
        "2 noeuds RJ45). Based on the review of the PENDING files (modules/*, kernel/*, UI), "
        "list CONCRETE recommendations:\n"
        "1. Nouvelles applications (apps/) a ajouter (avec une phrase de justification chacune)\n"
        "2. Optimisations de performance / architecture plus optimales\n"
        "3. Alternatives technologiques plus pertinentes\n"
        "Reponds en markdown structure, concis, en francais."
    )
    try:
        from modules.code_reviewer import _chat
        raw = _chat([{"role": "user", "content": rec_prompt}],
                    model=ULTRA, num_ctx=8192, timeout=240, num_predict=2000, temperature=0.3)
        recommendations = raw or "(Ultra n'a pas repondu pour les recommandations)"
    except Exception as e:
        recommendations = f"(erreur reco: {e})"

    with open(report, "w", encoding="utf-8") as f:
        f.write(f"# REVIEW PENDING REPORT — {datetime.now().isoformat()}\n\n")
        f.write(f"**Modele**: {ULTRA}  |  **Fichiers**: {total}  |  **Corrections proposees**: {fixes}\n\n")
        f.write("## Fichiers relus (PENDING de la revue precedente)\n\n")
        for r in results:
            f.write(f"- `{r['file']}` — {r['status']}\n")
            if r.get("summary"):
                f.write(f"  - {r['summary']}\n")
        f.write("\n## Recommandations (Ultra)\n\n")
        f.write(recommendations + "\n")

    with open(HERE / "review_pending_fixes.json", "w", encoding="utf-8") as f:
        json.dump([r for r in results if r.get("status") == "FIXED"], f, indent=2, ensure_ascii=False)

    print(f"Termine: {ok}/{total} traites, {fixes} corrections, rapport -> {report}")

if __name__ == "__main__":
    main()
