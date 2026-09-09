"""Lanceur ComfyUI pour Gaia-Opal.

Utilise le venv dédié ComfyUI (venv_torch210) pour éviter les conflits de DLL.
"""
import subprocess
import sys
import time
import os
import requests
from pathlib import Path

COMFYUI_DIR = Path("C:/Users/sangoku/ComfyUI")
VENV_PY = COMFYUI_DIR / "venv_torch210" / "Scripts" / "python.exe"
COMFYUI_URL = "http://127.0.0.1:8188"


def is_running():
    """Vérifie si ComfyUI est déjà en cours d'exécution."""
    try:
        r = requests.get(f"{COMFYUI_URL}/system_stats", timeout=2)
        return r.status_code == 200
    except:
        return False


def launch_comfyui():
    """Lance ComfyUI en arrière-plan."""
    if is_running():
        print("ComfyUI déjà en cours d'exécution.")
        return True
    
    print("Démarrage de ComfyUI...")
    
    # Lancer ComfyUI avec CREATE_NEW_PROCESS_GROUP pour éviter qu'il soit tué
    proc = subprocess.Popen(
        [str(VENV_PY), "main.py", "--listen", "0.0.0.0", "--port", "8188"],
        cwd=str(COMFYUI_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
    )
    
    print(f"ComfyUI lancé (PID: {proc.pid}). Attente du démarrage...")
    
    # Attendre que ComfyUI soit prêt (max 60 secondes)
    for i in range(60):
        time.sleep(1)
        if is_running():
            print("ComfyUI est prêt!")
            return True
        print(f"Attente... ({i+1}s)")
    
    print("Timeout - ComfyUI n'a pas démarré")
    return False


if __name__ == "__main__":
    launch_comfyui()
