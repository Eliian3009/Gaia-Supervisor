from pathlib import Path
import re
t = Path("gaia_opal.py").read_text(encoding="utf-8", errors="replace")
out = []
out.append(f"lines={len(t.splitlines())} chars={len(t)}")
# window title
for m in re.finditer(r"setWindowTitle\(([^)]+)\)", t):
    out.append(f"title: {m.group(1)}")
# SCREENSHOTS dict in capture script
cs = Path("scripts/capture_screenshots.py")
if cs.exists():
    out.append("--- capture map ---")
    out.append(cs.read_text(encoding="utf-8", errors="replace")[:2500])
# Find navigation labels near Accueil / tiles
for pat in ["Accueil", "Chat", "Projet", "Création", "Creation", "Appareil", "Connaissance", "Réseau", "Reseau", "Configuration", "Danger", "Vision", "Voix", "Providers", "Documents", "DeepTutor", "Reconnaissance"]:
    n = t.count(pat)
    if n:
        out.append(f"mention {pat}: {n}")
# Tile / hub definitions: lines with subtitle patterns around gravure icons
for i, line in enumerate(t.splitlines(), 1):
    if "_gicon(" in line or "gravure" in line.lower() and "png" in line:
        out.append(f"{i}: {line.strip()[:140]}")
    if re.search(r"TileCard\(|HubTile\(|NavTile\(|addTile\(", line):
        out.append(f"{i}: {line.strip()[:140]}")
# page_by_label assignments
for i, line in enumerate(t.splitlines(), 1):
    if "page_by_label" in line or "center_stack.add" in line:
        out.append(f"{i}: {line.strip()[:160]}")
Path("_tour.txt").write_text("\n".join(out), encoding="utf-8")
print("wrote", len(out))
