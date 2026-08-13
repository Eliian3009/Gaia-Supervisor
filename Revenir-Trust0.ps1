# Revenir en Trust=0 (coupe TOUT mutatif) pour Gaia-Opal
# PowerShell 5.1 natif. Desactive Autopilot + pose le kill-switch GAIA_AUTOPILOT=0.
# Aucune action reseau/mail/deploy sans confirmation humaine apres ce script.

$ErrorActionPreference = "Stop"
$GaiaRoot = "C:\Users\sangoku\Documents\Ga-ia-Zro"
Set-Location $GaiaRoot

# Kill-switch global: meme si Autopilot etait ON, plus rien ne mute
$env:GAIA_AUTOPILOT = "0"

python - <<'PY'
import sys, os
sys.path.insert(0, ".")
os.environ["GAIA_AUTOPILOT"] = "0"
try:
    from core import autopilot as ap
    ap.kill_switch(on=True)   # coupe immediatement
    ap.disable()              # Trust=0 interactif reprend completement
    st = ap.status()
    print("STATUS:", {k: st.get(k) for k in ("enabled","policy","kill_switch","env_kill","effective_enabled")})
    print("allow_mutation(orca_spawn) =", ap.allow_mutation("orca_spawn"))
except Exception as e:
    print("ERR", type(e).__name__, e)
PY

Write-Host "`nTrust=0 restaure (kill-switch actif). Plus aucune mutation sans confirmation." -ForegroundColor Cyan
