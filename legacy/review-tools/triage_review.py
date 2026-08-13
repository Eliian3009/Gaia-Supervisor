"""triage_review.py - Triage des FIXED de Nemotron (P0/P1) + preparation des diffs.

Usage (apres fin de review_full_run.py) :
    python triage_review.py

Lit review_full_fixes.json (genere par review_full_run.py), classe chaque correction :
  P0 = stabilite / structure de fonctionnement (crash, import fragile, try/except, thread, API cassee)
  P1 = norme (chemin/IP/port en dur -> config) / style secondaire
Puis ecrit :
  - triage_report.md            (liste classee + resume par fichier)
  - apply_p0_ready.json         (P0 seulement, apply-ready)
  - apply_p1_ready.json         (P1 seulement, apply-ready)
NE FAIT AUCUN APPLY (supervision : l'humain valide).
"""
import json
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent

P0_KEYWORDS = ["crash", "exception", "traceback", "indexerror", "keyerror", "import",
               "importerror", "modulenotfound", "try", "except", "thread", "psutil",
               "cv2", "sounddevice", "qtimer", "qpainter", "boucle", "infinite",
               "none", "noneType", "attributeerror", "typeerror", "structure",
               "entry", "boot", "noyau", "kernel", "api publique", "stabilite"]
P1_KEYWORDS = ["chemin", "dur", "hardcod", "127.0.0.1", "10.0.0", "8001", "port",
               "ip", "norme", "config", "gaia_common", "style", "pep8", "nommage",
               "cosmet", "duplicat", "unused", "non utilise"]


def classify(text):
    t = (text or "").lower()
    p0 = sum(1 for k in P0_KEYWORDS if k in t)
    p1 = sum(1 for k in P1_KEYWORDS if k in t)
    if p0 >= p1 and p0 > 0:
        return "P0"
    return "P1"


def main():
    fixes = json.loads((HERE / "review_full_fixes.json").read_text(encoding="utf-8"))
    out_p0, out_p1 = [], []
    report_lines = [f"# TRIAGE REVIEW — {datetime.now().isoformat()}\n",
                    f"**Total FIXED**: {len(fixes)}\n"]
    for r in fixes:
        f = r["file"]
        summary = r.get("summary", "")
        prio = classify(summary + " " + f)
        entry = {"file": f, "summary": summary, "fixed_code": r.get("fixed_code", "")}
        if prio == "P0":
            out_p0.append(entry)
        else:
            out_p1.append(entry)
        report_lines.append(f"\n## [{prio}] `{f}`\n{summary}\n")

    (HERE / "triage_report.md").write_text("\n".join(report_lines), encoding="utf-8")
    (HERE / "apply_p0_ready.json").write_text(json.dumps(out_p0, indent=2, ensure_ascii=False), encoding="utf-8")
    (HERE / "apply_p1_ready.json").write_text(json.dumps(out_p1, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Triage termine : {len(fixes)} FIXED")
    print(f"  P0 (stabilite/structure) : {len(out_p0)}")
    print(f"  P1 (norme/style)          : {len(out_p1)}")
    print("Rapport -> triage_report.md | apply_p0_ready.json | apply_p1_ready.json")
    print("AUCUN apply effectue (supervision humaine requise).")


if __name__ == "__main__":
    main()
