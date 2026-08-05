"""deepseek_review_batch.py - Lance la revue DeepSeek V4 Flash sur un lot de fichiers.

Lit REVIEW-BRIEF-DEEPSEEK.md (contexte) + soumet chaque fichier a modules/code_reviewer
(review_code -> DeepSeek via OpenRouter). Log progressif "N/total - % - statut".
NE TOUCHE JAMAIS AU DISQUE : ecrit les resultats dans deepseek_review_results.json
(pour presentation du diff a l'humain). Apply seulement apres validation.

Usage :
  python deepseek_review_batch.py              # lot P0+P1 du brief
  python deepseek_review_batch.py ui/main_window.py   # un fichier
  python deepseek_review_batch.py --apply      # (desactive) apply auto INTERDIT
"""
import sys
import os
import json
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "core"))
sys.path.insert(0, os.path.join(ROOT, "modules"))

# Lot par defaut (priorite P0->P1 du brief)
DEFAULT_FILES = [
    "ui/main_window.py",       # P1: brancher placeholders / cohérence thème
    "ui/activity_bar.py",      # P1: groupes déjà faits, re-valider
    "ui/sidebar.py",           # P1: _side_content peuplé ?
    "ui/preview.py",           # P1: brancher aperçu utile
    "ui/widgets/viewer3d.py",  # P0: re-valider cuir + projection
    "ui/panels/creator3d.py",  # P0: gaia_3d.generate() réel
    "modules/gaia_3d.py",      # P2: D:\Gaia\models -> gc.cfg("base")
    "gaia_opal.py",            # P2: fallback venv_py inutile
]


def _review(path: str) -> dict:
    try:
        import code_reviewer as cr
        return cr.review_code(path)
    except Exception as e:
        return {"ok": False, "error": f"import/exec: {e}"}


def main():
    args = sys.argv[1:]
    if args and args[0] != "--apply":
        files = args
    else:
        files = DEFAULT_FILES
    if "--apply" in args:
        print("[REFUS] --apply interdit. DeepSeek ne modifie pas le disque "
              "sans validation humaine. Relance sans --apply.")
        return

    print(f"[DeepSeek V4 Flash] Lot = {len(files)} fichiers")
    results = {}
    total = len(files)
    for i, rel in enumerate(files, 1):
        pct = int(i / total * 100)
        print(f"  [{i}/{total}] {pct}% — {rel} ...", end=" ", flush=True)
        abs_p = os.path.join(ROOT, rel)
        if not os.path.isfile(abs_p):
            print("ABSENT")
            results[rel] = {"ok": False, "error": "fichier introuvable"}
            continue
        t0 = time.time()
        res = _review(abs_p)
        dt = int(time.time() - t0)
        status = "OK" if res.get("ok") else f"ECHEC ({res.get('error','?')[:40]})"
        print(f"{status} ({dt}s)")
        results[rel] = res

    out = os.path.join(ROOT, "deepseek_review_results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n[DeepSeek] Resultats -> {out}")
    print("[DeepSeek] Diffs prets pour presentation. Apply seulement apres validation.")


if __name__ == "__main__":
    main()
