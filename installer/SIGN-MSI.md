# Signature MSI Gaia-Opal (M3)

## Prérequis

- Certificat code signing (Authenticode) installé dans le magasin Windows
- Inno Setup 6 + `signtool` (Windows SDK)

## Build

```bat
pyinstaller build_opal.spec --noconfirm --clean
iscc installer\gaia_opal.iss
```

## Signature (après build)

```powershell
.\installer\sign-msi.ps1 -Path dist\installer\Gaia-Opal-Setup.exe
```

Variables optionnelles :

| Variable | Description |
|----------|-------------|
| `GAIA_SIGN_CERT` | Nom du certificat dans le magasin |
| `GAIA_SIGN_TS` | URL timestamp (ex. `http://timestamp.digicert.com`) |

Sans certificat : le script affiche les instructions et exit 0 (build non signé OK en dev).
