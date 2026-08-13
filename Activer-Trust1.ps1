# Activer Trust=1 (Autopilot autonome) pour Gaia-Opal
# PowerShell 5.1 natif — à lancer depuis le dossier du repo Gaia-Supervisor.
# Effet: Gaia peut muter (orca_spawn / openship_deploy) via la boucle agent_loop
#        SANS re-confirm a chaque coup. Tout le reste (mail, UI, suppression)
#        reste Trust=0. Kill-switch: $env:GAIA_AUTOPILOT="0" coupe tout.

$ErrorActionPreference = "Stop"

# --- Racine du repo (ajuste si besoin) ---
$GaiaRoot = "C:\Users\sangoku\Documents\Ga-ia-Zro"
Set-Location $GaiaRoot

# --- Vars d'environnement (Trust=1 = Autopilot ON) ---
# GAIA_AUTOPILOT=0 est le kill-switch -> on le retire/force a 1
$env:GAIA_AUTOPILOT = "1"

# --- Lancement Autopilot autonome (ordre requis) ---
python - <<'PY'
import sys, os
sys.path.insert(0, ".")
os.environ["GAIA_AUTOPILOT"] = "1"
try:
    from core import autopilot as ap
    # enable + policy autonomous
    r = ap.enable(interval_sec=15.0)
    print("enable ->", r.get("ok"), r.get("policy"), "enabled=", r.get("enabled"))
    # verifier allow_mutation sur les 2 outils autorises
    for t in ("orca_spawn", "openship_deploy"):
        print(f"allow_mutation({t}) =", ap.allow_mutation(t))
    # statut final
    st = ap.status()
    print("STATUS:", {k: st.get(k) for k in ("enabled","policy","caller_context","env_kill","effective_enabled")})
except Exception as e:
    print("ERR", type(e).__name__, e)
PY

Write-Host "`nTrust=1 (Autopilot autonome) active. Kill-switch: `$env:GAIA_AUTOPILOT='0' pour couper." -ForegroundColor Green
