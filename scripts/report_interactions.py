"""scripts/report_interactions.py - Rapport comportements boot + interactions.

Lit logs/interactions.log (ecrit par core/interaction_observer) et produit
un rapport lisible : comportements observes, anomalies, et corrections
proposees. Execute apres avoir lance l'exe un moment (interactions reelles).

Usage: python scripts/report_interactions.py
"""
from __future__ import annotations
import json, os, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "logs", "interactions.log")


def load() -> list[dict]:
    out = []
    path = sys.argv[1] if len(sys.argv) > 1 else LOG
    if not os.path.isfile(path):
        return out
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # format: "YYYY-MM-DD HH:MM:SS,mmm LEVEL JSON"
            parts = line.split(" ", 2)
            if len(parts) < 3:
                continue
            # parts[2] = "LEVEL JSON" -> retirer le niveau (tout avant le 1er espace)
            tail = parts[2].split(" ", 1)
            js = tail[1] if len(tail) > 1 else tail[0]
            # fallback: premier caractere '{'
            if not js.strip().startswith("{"):
                idx = line.find("{")
                js = line[idx:] if idx >= 0 else js
            try:
                rec = json.loads(js)
            except Exception:
                continue
            out.append(rec)
    return out


def main() -> int:
    recs = load()
    if not recs:
        print("Aucun evenement enregistre. Lance l'exe et interagis un peu,\n"
              "puis relance ce script.")
        return 0

    counts = Counter(r.get("kind") for r in recs)
    print("=" * 64)
    print("RAPPORT COMPORTEMENTS — boot + interactions")
    print("=" * 64)
    print(f"Total evenements : {len(recs)}")
    print("\nPar type :")
    for k, v in counts.most_common():
        print(f"  - {k:14s} : {v}")

    # Boot stages
    boots = [r for r in recs if r.get("kind") == "boot"]
    if boots:
        print("\nEtapes de boot :")
        for b in boots:
            ok = b.get("ok", True)
            print(f"  - {b.get('stage'):20s} {'OK' if ok else 'ECHEC'} {b.get('detail','')}")

    # Panel switches
    switches = [r for r in recs if r.get("kind") == "panel_switch"]
    if switches:
        print("\nSwitches de panneau (lents >=100ms marques) :")
        slow = [s for s in switches if s.get("ms", 0) >= 100]
        for s in switches[-12:]:
            mark = " [LENT]" if s.get("ms", 0) >= 100 else ""
            print(f"  - {s.get('app_id'):14s} {s.get('ms',0):6.1f}ms{mark}")
        if slow:
            print(f"  => {len(slow)} switch(s) lent(s) detecte(s) (>=100ms)")

    # Nav sub-tabs
    navs = [r for r in recs if r.get("kind") == "nav_sub_tab"]
    if navs:
        print("\nClics navigation 2 niveaux :")
        for n in navs:
            print(f"  - {n.get('main_tab'):10s} > {n.get('sub_label'):10s} "
                  f"-> {n.get('app_id')} ({n.get('detail')})")

    # Tool calls
    tools = [r for r in recs if r.get("kind") == "tool_call"]
    if tools:
        print("\nAppels outils :")
        ok_t = sum(1 for t in tools if t.get("ok"))
        print(f"  - {len(tools)} appels, {ok_t} OK, {len(tools)-ok_t} ECHEC")
        for t in tools:
            if not t.get("ok"):
                print(f"    ECHEC {t.get('tool')}: {t.get('error')}")

    # Defects
    defects = [r for r in recs if r.get("kind") == "defect"]
    if defects:
        print("\nDEFECTS observes :")
        for d in defects:
            print(f"  - [{d.get('context')}] {d.get('exc_type')}: {d.get('error')}")

    # --- Corrections proposees ---
    print("\n" + "=" * 64)
    print("CORRECTIONS PROPOSEES")
    print("=" * 64)
    props = []
    if defects:
        props.append("Corriger les modules en defect (voir ci-dessus) et ajouter des "
                     "fallbacks resistants + log_defect systématique.")
    if slow:
        props.append(f"Optimiser les switches lents (>=100ms) : pre-build des panneaux "
                     f"les plus consultes, ou lazy-load allégé.")
    if not navs:
        props.append("Verifier que la nav 2 niveaux emet bien sub_tab_selected "
                     "(hooks nav_sub_tab cables dans expert_shell).")
    if not tools:
        props.append("Aucun appel outil capture : verifier le hook tool_call dans "
                     "BaseAppPanel.call_tool.")
    if not props:
        props.append("Aucune anomalies majeure detectee sur cette session — "
                     "comportements nominaux.")
    for i, p in enumerate(props, 1):
        print(f"  {i}. {p}")

    print("\nLog source :", LOG)
    return 0


if __name__ == "__main__":
    sys.exit(main())
