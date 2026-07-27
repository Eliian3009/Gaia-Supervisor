"""Deploiement Gaia-Supervisor.exe -> D:\Gaia\bin + raccourci Startup.
A lancer APRES le build PyInstaller (dossier dist/Gaia-Supervisor/).
Utilise la puissance locale : copie le .exe + libs exclues (cv2/numpy)
+ met le raccourci demarrage a jour.
"""
import os, shutil, sys, subprocess

HERE = r"C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor"
SRC_DIR = os.path.join(HERE, "dist", "Gaia-Supervisor")   # one-folder build
DST_DIR = r"D:\Gaia\bin"
BINLIB = os.path.join(DST_DIR, "lib")
VENV = r"D:\Gaia\.venv\Lib\site-packages"
STARTUP = os.path.join(os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs\Startup\Gaia-Supervisor.lnk")
ICON = r"D:\Gaia\assets\gaia.ico"

def _copy_dir(src, dst):
    if not os.path.exists(src):
        print("  (skip) source manquante:", src); return
    os.makedirs(dst, exist_ok=True)
    for item in os.listdir(src):
        s = os.path.join(src, item); d = os.path.join(dst, item)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)
        else:
            shutil.copy2(s, d)

def deploy():
    if not os.path.isdir(SRC_DIR):
        print("ERREUR: dossier build introuvable:", SRC_DIR); return False
    os.makedirs(DST_DIR, exist_ok=True)
    # 1) copie du dossier build (one-folder) -> D:\Gaia\bin
    for item in os.listdir(SRC_DIR):
        s = os.path.join(SRC_DIR, item); d = os.path.join(DST_DIR, item)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)
        else:
            shutil.copy2(s, d)
    print("copie build ->", DST_DIR)
    # 2) libs exclues du bundle one-folder -> D:\Gaia\bin\lib
    #    (uniquement cv2 ; numpy est deja present via le venv/bundle)
    os.makedirs(BINLIB, exist_ok=True)
    for mod in ["cv2"]:
        _copy_dir(os.path.join(VENV, mod), os.path.join(BINLIB, mod))
    print("libs exclues copiees ->", BINLIB)
    # 3) raccourci Startup -> pointe sur le .exe
    exe = os.path.join(DST_DIR, "Gaia-Supervisor.exe")
    ps = f'''
$ws = New-Object -ComObject WScript.Shell
$s = $ws.CreateShortcut("{STARTUP}")
$s.TargetPath = "{exe}"
$s.Arguments = ""
$s.WorkingDirectory = "{DST_DIR}"
$s.WindowStyle = 7
$s.IconLocation = "{ICON},0"
$s.Description = "Gaia-Supervisor (app de bureau)"
$s.Save()
Write-Host "raccourci mis a jour: {STARTUP}"
'''
    rc = subprocess.run(f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{ps}"',
                        shell=True).returncode
    print("PowerShell rc=", rc)
    return True

if __name__ == "__main__":
    deploy()
