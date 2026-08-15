#!/usr/bin/env python3
"""ui_audit.py — Audit des boutons, tooltips et labels dans les panneaux Gaia-Opal."""
import os, re
from pathlib import Path
from collections import defaultdict

ROOT = Path("C:\\Users\\sangoku\\Gaia-Supervisor")
panel_files = sorted(ROOT.glob("apps/*/panel.py"))
clicked = []; tooltips = []; textset = []; signals = []

for pf in panel_files:
    if pf.name in ("base.py", "registry.py", "__init__.py"): continue
    cnt = pf.read_text(encoding="utf-8")
    app = pf.parent.name
    for i, line in enumerate(cnt.split("\n"), 1):
        if ".clicked.connect" in line: clicked.append((app, pf.name, i, line.strip()[:120]))
        if "setToolTip(" in line: tooltips.append((app, pf.name, i, line.strip()[:120]))
        if ".setText(" in line and "setToolTip" not in line: textset.append((app, pf.name, i, line.strip()[:120]))
        if "emit(" in line and any(s in line for s in ["open_app", "preview", "status", "chat", "request"]): 
            signals.append((app, pf.name, i, line.strip()[:120]))

print(f"\n{'='*60}")
print(f"RÉSULTAT AUDIT UI — Gaia-Opal v1.0_Final")
print(f"{'='*60}")
print(f"  Connexions .clicked.connect: {len(clicked)}")
print(f"  setToolip définis: {len(tooltips)}")
print(f"  .setText (labels dynamiques): {len(textset)}")
print(f"  Signaux emit(): {len(signals)}")
print(f"  Fichiers panel.py analysés: {len(panel_files)}")

print(f"\n{'─'*60}")
print(f"BOUTONS PAR APPLICATION")
print(f"{'─'*60}")
by_app = defaultdict(list)
for a,pf,li,l in clicked: by_app[a].append(l)
for a in sorted(by_app):
    print(f"  📁 {a}/panel.py: {len(by_app[a])} boutons connectés")

apps_conn = set(a for a,_,_,_ in clicked)
apps_tt = set(a for a,_,_,_ in tooltips)
no_tt = apps_conn - apps_tt

print(f"\n{'─'*60}")
print(f"COUVERTURE TOOLTIPS")
print(f"{'─'*60}")
for a in sorted(apps_conn):
    tt_count = len([t for t,_,_,_ in tooltips if t == a])
    btn_count = len([c for c,_,_,_ in clicked if c == a])
    status = "✅" if a in apps_tt else "⚠️"
    print(f"  {status} {a}: {btn_count} boutons, {tt_count} tooltips")

print(f"\n{'─'*60}")
print(f"APPáS SANS TOOLTIPS")
print(f"{'─'*60}")
if no_tt:
    for a in sorted(no_tt):
        btn_count = len([c for c,_,_,_ in clicked if c == a])
        print(f"  ⚠️  {a}: {btn_count} boutons sans tooltip")
else:
    print(f"  ✅ Tous les panneaux connectés ont au moins un tooltip")

print(f"\n{'─'*60}")
print(f"SIGNAUX ÉMIS (communication entre panneaux)")
print(f"{'─'*60}")
for a, pf, li, line in signals:
    print(f"  📤 {a}: {line[:100]}")

print(f"\n{'─'*60}")
print(f"LABELS DYNAMIQUES (.setText)")
print(f"{'─'*60}")
for a, pf, li, line in textset:
    print(f"  📝 {a}/panel.py:{li}: {line[:100]}")

print(f"\n{'='*60}")
print(f"RÉSUMÉ EXÉCUTIF")
print(f"{'='*60}")
print(f"  ✅ {len(clicked)} boutons connectés sur {len(apps_conn)} applications")
print(f"  {'✅' if not no_tt else '⚠️'} Couverture tooltips: {len(tooltips)}/{len(clicked)} ({100*len(tooltips)//max(len(clicked),1)}%)")
print(f"  📤 {len(signals)} signaux émis pour navigation inter-panneaux")
print(f"  📝 {len(textset)} labels dynamiques mis à jour via .setText()")
if no_tt:
    print(f"\n  🔧 À corriger: {len(no_tt)} applications sans tooltip")
    for a in sorted(no_tt):
        print(f"     → {a}/panel.py: ajouter setToolTip sur les boutons")
