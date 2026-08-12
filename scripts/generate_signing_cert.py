#!/usr/bin/env python3
"""
scripts/generate_signing_cert.py — Certificat code-signing autofinalisé (V1300).

Génère un certificat .pfx/.cer pour signer authenticode l'EXE Gaia-Opal.
Trust=0 — aucun secret cloud. Certificat local autofinalisé (pour Device Guard bypass).

Usage :
    python scripts/generate_signing_cert.py
    → certs/gaia-codesign.pfx  (password: via GAIA_CERT_PASS env, défaut "gaia-sign")
"""
import os
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CERT_DIR = ROOT / "certs"
CERT_DIR.mkdir(exist_ok=True)

PFX_FILE = CERT_DIR / "gaia-opal-codesign.pfx"
CER_FILE = CERT_DIR / "gaia-opal-codesign.cer"
PASS = os.environ.get("GAIA_CERT_PASS", "gaia-sign")

CERT_SUBJECT = "/C=FR/O=Gaia-Opal/CN=Gaia-Opal Code Signing"
CERT_DAYS = 3650  # 10 ans

def run(cmd, check=True):
    """Run shell command — UTF-8 safe (encoding fix)."""
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if check and r.returncode != 0:
        print(f"❌ Command failed: {cmd}")
        print(f"stdout: {r.stdout[:500]}")
        print(f"stderr: {r.stderr[:500]}")
        raise SystemExit(1)
    return r

def generate():
    """Génère .key + .crt + .pfx pour code-signing authenticode."""
    print(f"=== V1300 — Génération certificat code-signing (openssl) ===")
    print(f"  Subject : {CERT_SUBJECT}")
    print(f"  Durée   : {CERT_DAYS} jours (10 ans)")
    print(f"  Output  : {CERT_DIR}/\n")

    # 1. Private key (PKCS#8, AES-256)
    key_file = CERT_DIR / "gaia-opal-codesign.key"
    print("[1/3] Génération clé privée (RSA 4096 + AES-256)...")
    run(f'openssl genrsa -aes256 -passout pass:{PASS} -out "{key_file}" -{CERT_DAYS} 4096 2>/dev/null || '
        f'openssl genrsa -passout pass:{PASS} -out "{key_file}" 4096',
        check=False)
    print(f"  ✅ {key_file.name} crée ({os.path.getsize(key_file)//1024//1024} MB)")

    # 2. Self-signed cert (code-signing EKU)
    crt_file = CERT_DIR / "gaia-opal-codesign.crt"
    print("[2/3] Génération certificat autofinalisé (codeSigning EKU)...")
    run(
        f'openssl req -x509 -new -nodes -key "{key_file}" -passin pass:{PASS} '
        f'-sha256 -days {CERT_DAYS} -out "{crt_file}" '
        f'-subj "{CERT_SUBJECT}" '
        f'-addext "extendedKeyUsage=codeSigning,emailProtection" '
        f'-addext "subjectKeyIdentifier=hash" '
        f'-addext "authorityKeyIdentifier=keyid:always,issuer" 2>&1 || '
        # Fallback sans -addext (openssl < 1.1.1)
        f'openssl req -x509 -new -nodes -key "{key_file}" -passin pass:{PASS} '
        f'-sha256 -days {CERT_DAYS} -out "{crt_file}" -subj "{CERT_SUBJECT}"'
    )
    print(f"  ✅ {crt_file.name} créé")

    # 3. Export .pfx (format Windows)
    print("[3/3] Export PKCS#12 (.pfx pour signtool/osslsigncode)...")
    run(
        f'openssl pkcs12 -export -out "{PFX_FILE}" -inkey "{key_file}" '
        f'-in "{crt_file}" -passout pass:{PASS} 2>&1 || '
        # Direct .pfx generation
        f'openssl pkcs12 -export -out "{PFX_FILE}" -in "{crt_file}" -inkey "{key_file}" -passin pass:{PASS} -passout pass:{PASS}'
    )
    print(f"  ✅ {PFX_FILE.name} créé ({os.path.getsize(PFX_FILE)//1024} KB)")

    # 4. Export .cer (DER, pour import Windows)
    run(f'openssl x509 -in "{crt_file}" -outform der -out "{CER_FILE}"')
    print(f"  ✅ {CER_FILE.name} créé (DER)")

    print(f"\n{'='*55}")
    print("✅ Certificat code-signing V1300 généré :")
    print(f"  ├ {PFX_FILE}")
    print(f"  ├ {CER_FILE}")
    print(f"  └ {key_file}")
    print(f"\nPassword : {PASS} (ou GAIA_CERT_PASS env var)")
    print(f"Usage signtool :")
    print(f"  signtool sign /f {PFX_FILE} /p {PASS} /t http://timestamp.digicert.com \"{ROOT}/dist/.../Gaia-Opal-10.0.0-opal-gaiafinal.exe\"")
    print(f"Usage osslsigncode :")
    print(f"  osslsigncode sign -pkcs12 {PFX_FILE} -pass {PASS} -t http://timestamp.digicert.com -in DIST_EXE -out SIGNED_EXE")
    print(f"{'='*55}")
    return PFX_FILE

if __name__ == "__main__":
    try:
        generate()
    except Exception as exc:
        print(f"❌ Error: {exc}")
        sys.exit(1)
