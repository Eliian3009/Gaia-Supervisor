"""code_review_supervisor.py - Supervision des corrections par Nemotron Ultra.

Lit le code source unifie du projet, demande a Nemotron Ultra (mode reflexion
tres haut) de relire + corriger chaque fichier, et genere un rapport de
supervision. L'apply des corrections est MANUEL (supervision = validation
humaine avant ecrasement du disque).

Usage :
  python modules/code_review_supervisor.py [--limit N] [--model nemotron-3-ultra:cloud]
Genere : REVIEW-REPORT.md
"""
import os
import sys
import argparse
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for d in (os.path.join(ROOT, "core"), os.path.join(ROOT, "modules"), os.path.join(ROOT, "kernel")):
    if d not in sys.path:
        sys.path.insert(0, d)

import gaia_common as gc
import code_reviewer as cr

# dossiers/journaux a ignorer (non pertinents pour la relecture source)
EXCLUDE_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv",
                "dist", "build", ".hermes", "state", "vault", "tests"}
EXCLUDE_FILES = {"code_reviewer.py", "code_review_supervisor.py"}


def scan_py(root):
    """Liste tous les .py du projet (hors excludes)."""
    out = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in EXCLUDE_DIRS]
        for f in fn:
            if f.endswith(".py") and f not in EXCLUDE_FILES:
                out.append(os.path.join(dp, f))
    return sorted(out)


def run_supervision(root, model, limit=None):
    files = scan_py(root)
    if limit:
        files = files[:limit]
    report = {
        "model": model,
        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "total": len(files),
        "reviewed": 0,
        "ok": 0,
        "failed": 0,
        "items": [],
    }
    for fp in files:
        rel = os.path.relpath(fp, root)
        print(f"[SUPERVISE] {rel} ...", flush=True)
        try:
            res = cr.review_file(fp, model=model)
        except Exception as e:
            res = {"ok": False, "error": f"exception: {e}"}
        item = {"path": rel, "ok": res.get("ok"), "summary": res.get("summary", ""),
                "error": res.get("error"), "attempt": res.get("attempt"),
                "fixed_code": res.get("fixed_code", "")}
        report["items"].append(item)
        report["reviewed"] += 1
        if res.get("ok"):
            report["ok"] += 1
            print(f"  -> OK ({len(res.get('fixed_code',''))} chars): {res.get('summary','')[:80]}")
        else:
            report["failed"] += 1
            print(f"  -> ECHEC: {res.get('error')}")
    return report


def write_report(report, path):
    lines = []
    lines.append("# RAPPORT DE SUPERVISION - Nemotron Ultra (mode reflexion haut)\n")
    lines.append(f"- **Modele** : `{report['model']}`")
    lines.append(f"- **Date** : {report['date']}")
    lines.append(f"- **Fichiers scannes** : {report['total']}")
    lines.append(f"- **Relus** : {report['reviewed']} | **OK** : {report['ok']} | **Echec** : {report['failed']}\n")
    lines.append("> Les corrections sont en **PENDING** (supervision). Aucun fichier ecrase "
                 "automatiquement. Valider chaque diff avant `apply_fixed_code`.\n")
    for it in report["items"]:
        lines.append(f"## {it['path']}")
        if it["ok"]:
            lines.append(f"- **Statut** : OK (attempt {it.get('attempt')})")
            lines.append(f"- **Resume Ultra** : {it['summary']}")
            lines.append("\n```python\n" + it["fixed_code"] + "\n```\n")
        else:
            lines.append(f"- **Statut** : ECHEC relecture")
            lines.append(f"- **Erreur** : {it['error']}")
            if it.get("summary"):
                lines.append(f"- **Analyse partielle** : {it['summary']}")
        lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"\n[RAPPORT] {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="nb fichiers max (test)")
    ap.add_argument("--model", default=cr.REVIEWER_MODEL, help="modele Ollama")
    ap.add_argument("--report", default=os.path.join(ROOT, "REVIEW-REPORT.md"))
    a = ap.parse_args()
    rep = run_supervision(ROOT, a.model, limit=a.limit)
    write_report(rep, a.report)
