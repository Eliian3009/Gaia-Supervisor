"""Deploiement Gaia-Supervisor.exe -> D:\Gaia\bin + raccourci Startup.
A lancer APRES le build PyInstaller (Gaia-Supervisor.exe dans dist/).
Utilise la puissance locale : copie le .exe + met le raccourci demarrage a jour.
"""
import os, shutil, sys

SRC = r"C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor\dist\Gaia-Supervisor.exe"
DST_DIR = r"D:\Gaia\bin"
DST = os.path.join(DST_DIR, "Gaia-Supervisor.exe")
STARTUP = os.path.join(os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs\Startup\Gaia-Supervisor.lnk")
ICON = r"D:\Gaia\assets\gaia.ico"

def deploy():
    if not os.path.exists(SRC):
        print("ERREUR: .exe introuvable:", SRC); return False
    os.makedirs(DST_DIR, exist_ok=True)
    shutil.copy2(SRC, DST)
    print("copie ->", DST, os.path.getsize(DST), "bytes")
    # raccourci Startup -> pointe sur le .exe (PowerShell)
    ps = f'''
$ws = New-Object -ComObject WScript.Shell
$s = $ws.CreateShortcut("{STARTUP}")
$s.TargetPath = "{DST}"
$s.Arguments = ""
$s.WorkingDirectory = "{DST_DIR}"
$s.WindowStyle = 7
$s.IconLocation = "{ICON},0"
$s.Description = "Gaia-Supervisor (app de bureau)"
$s.Save()
Write-Host "raccourci mis a jour: {STARTUP}"
'''
    r = os.system(f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{ps}"')
    print("PowerShell rc=", r)
    return True

if __name__ == "__main__":
    deploy()
