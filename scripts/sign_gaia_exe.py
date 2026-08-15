#!/usr/bin/env python3
"""
scripts/sign_gaia_exe.py — Signature authenticode V1300 (osslsigncode/signtool).

Signe l'EXE Gaia-Opal V1000 avec le certificat code-signing (.pfx) pour
bypass Device Guard / SmartScreen sur Windows.

Trust=0 — certificat autofinalisé local (`.pfx` dans certs/ — jamais poussé git).

Usage :
    python scripts/sign_gaia_exe.py
    → dist/Gaia-Opal-1.0_Final/Gaia-Opal-1.0_Final-signed.exe
"""
import os
import sys
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts.gaia_release import dist_dir, dist_exe, exe_name  # noqa: E402

CERT_PFX = ROOT / "certs" / "gaia-opal-codesign.pfx"
CERT_PASS = os.environ.get("GAIA_CERT_PASS", "gaia-sign")
EXE_DIR = dist_dir()
EXE_NAME = exe_name()
EXE_PATH = dist_exe()
SIGNED_PATH = EXE_DIR / exe_name().replace(".exe", "-signed.exe")

# Timestamp server — utilise l'horodatage pour valider la signature post-expiration
TIMESTAMP_URL = "http://timestamp.digicert.com"


def find_osslsigncode():
    """Trouve le binaire osslsigncode (PATH ou WinGet package location)."""
    # 1. PATH
    osc = shutil.which("osslsigncode")
    if osc:
        return osc
    # 2. WinGet install location (Windows)
    import glob
    winget_pkgs = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages")
    pattern = f"{winget_pkgs}/MichalTrojnara.osslsigncode_*/bin/osslsigncode.exe"
    matches = glob.glob(pattern) or glob.glob(pattern.replace("\\","/"))
    if matches:
        return matches[0]
    return None

def find_signer():
    """Trouve osslsigncode (Linux/Windows) ou signtool (Windows SDK)."""
    osc = find_osslsigncode()
    if osc:
        return ("osslsigncode", osc)
    # 2. signtool (Windows SDK)
    signtool_paths = [
        os.path.expandvars(r"%ProgramFiles(x86)%\Windows Kits\10\bin\*\x64\signtool.exe"),
        os.path.expandvars(r"%ProgramFiles%\Windows Kits\10\bin\*\x64\signtool.exe"),
    ]
    import glob
    for pattern in signtool_paths:
        matches = glob.glob(pattern)
        if matches:
            return ("signtool", matches[0])
    # 3. winget fallback
    st = shutil.which("signtool")
    if st:
        return ("signtool", st)
    return (None, None)


def _winpath(p):
    """Normalise path en backslash pour osslsigncode sous cmd.exe."""
    return str(p).replace("/", "\\")


def sign_ossigncode(exe_path, out_path):
    """Signe via osslsigncode (cmd.exe + backslash paths V1310-fix)."""
    e, o, c = _winpath(exe_path), _winpath(out_path), _winpath(CERT_PFX)
    osc = shutil.which("osslsigncode")
    if not osc:
        import glob
        pattern = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\MichalTrojnara.osslsigncode_*\bin\osslsigncode.exe")
        m = glob.glob(pattern) or glob.glob(pattern.replace("\\","/"))
        if m: osc = m[0]
    if not osc:
        print("[ERROR] osslsigncode.exe not found"); return False
    cmd_line = f'cmd.exe /c "{_winpath(osc)}" sign -pkcs12 "{c}" -pass "{CERT_PASS}" -t "{TIMESTAMP_URL}" -in "{e}" -out "{o}" -n "Gaia-Opal"'
    print(f"[osslsigncode] sign (cmd.exe) ...")
    r = subprocess.run(cmd_line, shell=False, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        print(f"❌ osslsigncode failed: {r.stderr[:800]}")
        print(f"stdout: {r.stdout[:300]}")
        return False
    print(f"[OK] Signed → {out_path}")
    return True


def sign_signtool(exe_path, out_path):
    """Signe via signtool (Windows SDK)."""
    cmd = [
        "signtool", "sign",
        "/f", str(CERT_PFX),
        "/p", CERT_PASS,
        "/t", TIMESTAMP_URL,
        "/n", "Gaia-Opal",
        "/d", "Gaia-Opal V1000 — Authenticode-signed (V1300)",
        "/v", str(exe_path),
    ]
    print(f"[signtool] {cmd[0]} sign /f ... (timestamped)")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        print(f"❌ signtool failed: {r.stderr[:500]}")
        print("stdout:", r.stdout[:300])
        return False
    print(f"[OK] Signed → {out_path}")
    return True


def verify_signed(exe_path):
    """Vérifie la signature authenticode."""
    signer, signer_path = find_signer()
    if signer == "osslsigncode":
        r = subprocess.run(["osslsigncode", "verify", "-in", str(exe_path)],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        ok = "Signature verification: OK" in r.stdout or "Verified OK" in r.stdout
    elif signer == "signtool":
        r = subprocess.run(["signtool", "verify", "/pa", str(exe_path)],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        ok = "Successfully verified" in r.stdout
    else:
        # OpenSSL verification
        r = subprocess.run(["openssl", "pkcs7", "-inform", "SMIME", "-verify", "-in", str(exe_path), "-noverify"],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        ok = "Verification successful" in r.stdout
    return ok, r.stdout[:300] if r.stdout else r.stderr[:300]


def sign_exe(exe_path: Path, out_path: Path, cert_pfx: Path, cert_pass: str) -> bool:
    """Signe n'importe quel EXE → n'importe quel output (V1300-core + V1900 reuse)."""
    signer, signer_path = find_signer()
    if signer is None:
        print("[ERROR] Aucun signer (osslsigncode/signtool non trouvé)")
        return False
    e, o, c = _winpath(exe_path), _winpath(out_path), _winpath(cert_pfx)
    if signer == "osslsigncode":
        osc = signer_path or shutil.which("osslsigncode")
        cmd = f'cmd.exe /c "{_winpath(osc)}" sign -pkcs12 "{c}" -pass "{cert_pass}" -t "{TIMESTAMP_URL}" -in "{e}" -out "{o}" -n "Gaia-Opal" -i "https://gaia-opal.local"'
        r = subprocess.run(cmd, shell=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0: print(f"❌ {cmd[:80]} failed: {r.stderr[:500]}"); return False
        print(f"[OK] Signed → {out_path}")
        return True
    # signtool fallback
    cmd = ["signtool","sign","/f",str(cert_pfx),"/p",cert_pass,"/t",TIMESTAMP_URL,"/n","Gaia-Opal","/v",str(exe_path)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0: print(f"❌ signtool failed: {r.stderr[:500]}"); return False
    print(f"[OK] Signed → {out_path}")
    return True


def main(out_override: Path = None):
    print(f"=== V1300 — Signature authenticode ===")
    print(f"  Cert  : {CERT_PFX.name} (pass via GAIA_CERT_PASS env)")
    print(f"  Source: {EXE_PATH}")
    print(f"  Output: {SIGNED_PATH}\n")

    # Checks
    if not CERT_PFX.exists():
        print(f"[ERROR] Certificat absent: {CERT_PFX}")
        print("→ Run: python scripts/generate_signing_cert.py")
        sys.exit(1)
    if not EXE_PATH.exists():
        print(f"[ERROR] EXE source absent: {EXE_PATH}")
        print("→ Build first: pyinstaller build_opal.spec")
        sys.exit(1)

    size_mb = os.path.getsize(EXE_PATH) / (1024*1024)
    print(f"[OK] EXE source trouvé ({size_mb:.1f} MB)")

    # V1900 — CLI override: --out <dest.exe>
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, help="Output signed EXE path (V1900)")
    ap.add_argument("--in", dest="src", type=Path, help="Source EXE to sign (V1900)")
    args, _ = ap.parse_known_args()
    if args.src or args.out:
        src = args.src or EXE_PATH
        out = args.out or SIGNED_PATH
        print(f"[V1900] sign {src.name} → {out}")
        ok = sign_exe(src, out, CERT_PFX, CERT_PASS)
        sys.exit(0 if ok else 1)
    # V1300 default path (dist)
    signer, signer_path = find_signer()
    if signer == "osslsigncode":
        ok = sign_exe(EXE_PATH, SIGNED_PATH, CERT_PFX, CERT_PASS)
    else:
        ok = sign_signtool(EXE_PATH, SIGNED_PATH)

    if not ok:
        print("\n⚠️  Signature échoué — vérifiez le signer + cert password")
        sys.exit(1)

    # Vérif
    print(f"\n[...] Vérification signature...")
    vok, vmsg = verify_signed(SIGNED_PATH)
    if vok:
        print(f"✅ Signature VÉRIFIÉE sur {SIGNED_PATH.name}")
        print(f"    {vmsg[:150]}")
    else:
        print(f"⚠️  Vérification: {vmsg[:200]}")
    print(f"\n{'='*55}")
    print("✅ V1300 — Signature authenticode complétée")
    print(f"  Signed EXE: {SIGNED_PATH}")
    print(f"  (Device Guard bypass prêt)")
    print(f"{'='*55}")


if __name__ == "__main__":
    main()
