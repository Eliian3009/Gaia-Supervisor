#!/usr/bin/env python3
"""Crée un ZIP propre du projet Gaia-Supervisor pour revue externe — version optimisée."""
import os, zipfile, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

PROJECT = Path('.').resolve()
OUT = PROJECT.parent / 'gaia_supervisor_review.zip'

EXCLUDE_DIRS = frozenset({
    '.venv', '.git', '_archive', 'rust_core/target', 'build',
    'dist', 'logs', '__pycache__', '.cursor', '.vscode',
    'ui_redesign_5types', 'presentation', 'presentations',
    'validation', 'superpowers', 'formation', 'tuto',
    'blueprints', 'export', 'output', 'mobile_backup',
    'rust_core/bridge_test.py',
})

EXCLUDE_EXTS = frozenset({
    '.pyc', '.pyo', '.so', '.dll', '.exe', '.o', '.a', '.lib',
    '.png', '.jpg', '.jpeg', '.gif', '.ico', '.webp', '.svg',
    '.ttf', '.otf', '.woff', '.woff2', '.mp3', '.wav', '.ogg',
    '.mp4', '.avi', '.mov', '.webm', '.pdf', '.docx', '.xlsx',
    '.zip', '.gz', '.tar', '.bz2', '.7z', '.rar',
    '.db', '.sqlite', '.sqlite3', '.hdf5', '.npz', '.pkl',
    '.bin', '.dat', '.edb', '.enc', '.key', '.pem', '.crt',
    '.meta', '.stl', '.obj', '.gltf', '.glb',
    '.ttf', '.eot',
})

EXCLUDE_FILES = frozenset({
    'sign_gaia_exe.py', 'generate_signing_cert.py',
    'export_agent_trace.py', 'export_ergonomie_pdf.py',
    'export_formation_pdf.py', 'export_presentation.py',
    'export_tuto_fonctionnement_pdf.py', 'export_ui_unifiee_pdf.py',
    'make_doc_captures.py', 'make_readable_pdfs.py',
    'make_plan_opal_pdf.py', 'make_presentation_pdf.py',
    'make_tuto_opal_pdf.py', 'render_previews.py',
    'scripts/generate_outils_pipes.py',
    'launch_comfyui.py',
})

MAX_FILE_SIZE = 500_000  # skip les fichiers Python > 500 Ko

def should_skip_dir(name: str) -> bool:
    if name in EXCLUDE_DIRS:
        return True
    if name == '.env':
        return True
    if name.startswith('.') and name not in {'.', '..', '.env.example'}:
        return True
    return False

def should_skip_file(fpath: Path) -> bool:
    name = fpath.name
    if name in EXCLUDE_FILES:
        return True
    if fpath.suffix in EXCLUDE_EXTS:
        return True
    if fpath.suffix == '.py' and fpath.stat().st_size > MAX_FILE_SIZE:
        return True
    return False

def walk_files() -> list:
    """Génère la liste des fichiers à inclure (en mémoire, rapide)."""
    files = []
    for root, dirs, filenames in os.walk(PROJECT, topdown=True):
        # Optimisation : filtrer les dirs in-place pour éviter de descendre
        dirs[:] = [d for d in dirs if not should_skip_dir(d)]
        root_path = Path(root)
        rel = root_path.relative_to(PROJECT)
        for fname in filenames:
            fpath = root_path / fname
            if should_skip_file(fpath):
                continue
            arcname = f'Gaia-Supervisor/{rel / fname}'
            files.append((fpath, arcname))
    return files

def write_file(zf: zipfile.ZipFile, fpath: Path, arcname: str) -> bool:
    """Écrit un fichier dans le ZIP."""
    try:
        zinfo = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
        zinfo.compress_type = zipfile.ZIP_DEFLATED
        with open(fpath, 'rb') as f:
            data = f.read()
            zinfo.file_size = len(data)
            zf.writestr(zinfo, data)
        return True
    except (OSError, PermissionError, zipfile.BadZipFile):
        return False

# Phase 1 : lister tous les fichiers (rapide)
print('📋 Listing des fichiers...')
files = walk_files()
print(f'   {len(files)} fichiers à inclure')

# Phase 2 : écrire dans le ZIP (en parallèle pour la lecture disque)
print(f'📦 Écriture du ZIP ({OUT})...')
count_ok = 0
count_skip = 0
total_size = 0

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zf:
    # Threads pour la lecture parallèle des fichiers
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {}
        for fpath, arcname in files:
            future = executor.submit(write_file, zf, fpath, arcname)
            futures[future] = (fpath, arcname)
        
        for future in as_completed(futures):
            fpath, arcname = futures[future]
            try:
                ok = future.result()
                if ok:
                    count_ok += 1
                    total_size += fpath.stat().st_size
                else:
                    count_skip += 1
                    print(f'   ⚠ Skippé : {arcname}')
            except Exception as e:
                count_skip += 1
                print(f'   ⚠ Erreur : {arcname} — {e}')

print(f'✅ ZIP créé : {OUT}')
print(f'   Inclus   : {count_ok} fichiers')
print(f'   Skippés  : {count_skip}')
print(f'   Taille   : {total_size / 1_000_000:.1f} Mo')
print(f'   Ratio    : {(1 - count_skip / max(len(files), 1)) * 100:.0f}%')
print()
if count_ok > 0:
    print('Structure (extraction) :')
    print(f'   📁 Gaia-Supervisor/')
    dirs_seen = set()
    for fpath, arcname in files[:50]:
        parts = arcname.replace('Gaia-Supervisor/', '').split('/')
        for i in range(len(parts) - 1):
            d = '/'.join(parts[:i+1])
            if d not in dirs_seen:
                dirs_seen.add(d)
                print(f'      📁 {d}/')
    print(f'   ... +{len(dirs_seen) - 50} autres répertoires')
