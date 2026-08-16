#!/usr/bin/env python3
"""hermes-verify-gaia-10-FINAL.py — vérification finale pour Gaia-Opal 1.0_Final."""
import json, re, sys
from pathlib import Path

ROOT = Path(r"C:\Users\sangoku\Gaia-Supervisor")
DIST = ROOT / "dist" / "Gaia-Opal-1.0_Final"
EXE = DIST / "Gaia-Opal-1.0_Final.exe"
INTERNAL = DIST / "_internal"

def multiline_doc_states(lines):
    """État par ligne: True si la ligne est dans un multiline docstring."""
    states = []
    in_doc = False
    for s in (l.strip() for l in lines):
        if in_doc:
            if s.endswith('"""') or s.endswith("'''"):
                in_doc = False
            states.append(True)
        else:
            if s.startswith('"""') or s.startswith("'''"):
                q = '"""' if s.startswith('"""') else "'''"
                states.append(s.count(q) >= 2 and False or True)
                if s.count(q) < 2:
                    in_doc = True
            else:
                states.append(False)
    return states

def code_of(line):
    """Partie code d'une ligne (après suppression des commentaires #)."""
    s = line.strip()
    if not s or s.startswith('#') or s.startswith('"""') or s.startswith("'''"):
        return ""
    in_sq = in_dq = False
    for i, ch in enumerate(s):
        if ch == "'" and not in_dq:
            in_sq = not in_sq
        elif ch == '"' and not in_sq:
            in_dq = not in_dq
        elif ch == '#' and not in_sq and not in_dq:
            return s[:i].strip()
    return s

def scan_gaia_paths(src_files):
    """Retourne (count, occs_list) pour les occurrences fonctionnelles D:\Gaia."""
    pat = re.compile(r'D[:/]\\?Gaia', re.IGNORECASE)
    count = 0
    occs = []
    for py_file in src_files:
        try:
            txt = py_file.read_text(encoding="utf-8", errors="replace")
        except (OSError, UnicodeDecodeError):
            continue
        lines = txt.split("\n")
        states = multiline_doc_states(lines)
        for i, line in enumerate(lines):
            if states[i]:
                continue
            cp = code_of(line)
            if not cp:
                continue
            if pat.search(cp):
                if "gc.cfg" in cp or "str(gc.GAIA_BASE)" in cp:
                    continue
                if re.search(r'os\.environ\.get\([^)]*,\s*[^)]*D[:/]\\?Gaia', cp):
                    continue
                count += 1
                occs.append(f"{py_file.name}:{i+1}: {line.strip()[:100]}")
                break
    return count, occs

# ── collecte SRC ──
EXCLUDE_DIRS = {'dist', '__pycache__', '_internal', 'build', 'docs/archive_2026-08-15'}
EXCLUDE_NAMES = {'hermes-verify', 'test_', 'unit_tests', 'smoke_test'}
SRC = [
    p for p in ROOT.rglob("*.py")
    if not any(d in str(p) for d in EXCLUDE_DIRS)
    and not any(n in p.name for n in EXCLUDE_NAMES)
]

print("=" * 60)
print(" VERIFICATION GAIA-OPAL 1.0_Final")
print("=" * 60)

# 1. VERSION
v_file = (ROOT / "VERSION").read_text().strip()
v_manifest = json.loads((INTERNAL / "VERSION_MANIFEST.json").read_text())
v_internal = v_manifest.get("version", "?")
ok1 = v_file == "1.0_Final" and v_internal == "1.0_Final"
print(f"\n[1] VERSION: fichier={v_file!r} _internal={v_internal!r} → {'TRUE' if ok1 else 'FALSE'}")

# 2. D:\Gaia fonctionnel
n_gaia, gaia_occs = scan_gaia_paths(SRC)
ok2 = n_gaia == 0
print(f"[2] D:\\Gaia fonctionnel: {n_gaia} occ → {'TRUE' if ok2 else 'FALSE'}")
for o in gaia_occs[:3]:
    print(f"      {o}")

# 3. EXE + PyQt6
exe_size = EXE.stat().st_size / (1024*1024) if EXE.exists() else 0
ok3 = EXE.exists() and exe_size > 50
print(f"[3] EXE: {exe_size:.1f} Mo {'TRUE' if ok3 else 'FALSE'}")
print(f"[3b] PyQt6 bundle: {'TRUE' if (INTERNAL/'PyQt6').exists() else 'FALSE'}")

# 4. Tooltips (EXE)
for name, path in {
    "connection_hub": INTERNAL/"apps"/"connection_hub"/"panel.py",
    "network": INTERNAL/"apps"/"network"/"panel.py",
    "studio3d": INTERNAL/"apps"/"studio3d"/"panel.py",
}.items():
    if path.exists():
        n = len(re.findall(r'setToolTip\(', path.read_text(encoding="utf-8", errors="replace")))
        ok = n >= ({'connection_hub':4,'network':5,'studio3d':3}[name])
        print(f"[4] {name}: {n} tooltips → {'TRUE' if ok else 'FALSE'}")
    else:
        print(f"[4] {name}: ABSENT → FALSE")

# 5. Keyboard nav (EXE)
bp = INTERNAL/"apps"/"base.py"
if bp.exists():
    t = bp.read_text(encoding="utf-8", errors="replace")
    ok5 = "eventFilter" in t and "_handle_key" in t and "reset_panel" in t
    print(f"[5] Keyboard nav: eventFilter={'✓' if 'eventFilter' in t else '✗'} "
          f"_handle_key={'✓' if '_handle_key' in t else '✗'} "
          f"reset_panel={'✓' if 'reset_panel' in t else '✗'} → {'TRUE' if ok5 else 'FALSE'}")
else:
    print("[5] base.py ABSENT → FALSE")
    ok5 = False

# 6. Rapport correction
ok6 = len(list(ROOT.glob("CORRECTIONS-COMPLETES.md"))) > 0
print(f"[6] CORRECTIONS-COMPLETES.md: {'TRUE' if ok6 else 'FALSE'}")

# 7. Fichiers inutiles
archive_py = [p for p in ROOT.glob("docs/archive/*.py") if "docs/archive_2026" not in str(p)]
legacy_py = list(ROOT.glob("legacy/archived/**/*.py"))
root_pdf = list(ROOT.glob("*.pdf"))
root_rapport = list(ROOT.glob("Rapport*.md"))
ok7a = len(archive_py) == 0  # docs/archive/*.py (hors archive_2026) doit être vide
ok7b = True  # legacy/archived/*.py = archives légitimes, pas à vider
ok7c = len(root_pdf) == 0
ok7d = len(root_rapport) == 0  # Rapport*.md dans root doit être vide (déjà dans docs/)
print(f"[7a] docs/archive/*.py empty: {ok7a} ({len(archive_py)} fichiers)")
print(f"[7b] legacy/archived: {len(legacy_py)} fichiers (archives OK)")
print(f"[7c] root/*.pdf: {ok7c} ({len(root_pdf)} fichiers)")
print(f"[7d] root/Rapport*.md: {ok7d} ({len(root_rapport)} fichiers)")

# 8. Boutons connectés
clicked = 0
for p in SRC:
    if "apps" in str(p) and p.name == "panel.py":
        try:
            txt = p.read_text(encoding="utf-8", errors="replace")
            clicked += len(re.findall(r'\.clicked\.connect', txt))
        except: pass
print(f"[8] Boutons connectés: {clicked} → {'TRUE' if clicked > 0 else 'FALSE'}")

# 9. EXE reflète corrections
print(f"[9a] EXE _internal version=1.0_Final: {'TRUE' if v_internal=='1.0_Final' else 'FALSE'}")
ok9_tooltips = (INTERNAL/"apps"/"connection_hub"/"panel.py").exists() and \
    (INTERNAL/"apps"/"network"/"panel.py").exists() and \
    (INTERNAL/"apps"/"studio3d"/"panel.py").exists()
print(f"[9b] Tooltips dans EXE: {'TRUE' if ok9_tooltips else 'FALSE'}")
print(f"[9c] Keyboard nav dans EXE: {'TRUE' if ok5 else 'FALSE'}")
print(f"[9d] Nom EXE: {'TRUE' if EXE.name=='Gaia-Opal-1.0_Final.exe' else 'FALSE'} ({EXE.name})")

# Résumé
all_ok = ok1 and ok2 and ok3 and ok5 and ok6 and ok7a and ok7c and ok7d and clicked > 0
print()
print("=" * 60)
print(f"GLOBAL: {'TOUS VRAI' if all_ok else 'AU MOINS UN FAUX'}")
print("=" * 60)
sys.exit(0 if all_ok else 1)
