# Entrypoints Gaia (PC local) — UI native uniquement
#
# UI native (seul chemin supporté):
#   Lancer-GaiaOpal-Avec-Ollama.bat
#   → Ensure-Ollama.ps1 puis os.py native → gaia_opal.py
#
# Équivalent:
#   python os.py native
#   python os.py          # = native (plus de serveur web)
#
# Serveur web :8001 RETIRÉ
#   supervisor.py / gaia_app.py / Lancer-Supervisor.bat
#   → refusent ou redirigent vers Opal
#   Escape (dev only): GAIA_ALLOW_WEB=1
#
# MCP (optionnel, séparé):
#   python -m modules.mcp_server   # port 8765 (mcp_port), PAS 8001
#
# Règles imports:
#   1. `import bootstrap` en premier (sys.path: repo, core/, modules/)
#   2. Ne JAMAIS ajouter `kernel/` au PYTHONPATH (ombre kernel/kernel.py)
#   3. apps/base.py::_ensure_kernel_package() retire kernel/ du path
#   4. Un seul boot kernel: via os.py native
#
# Interdits:
#   - Lancer supervisor.py / :8001 en usage normal
#   - PYTHONPATH contenant .../kernel
#   - Imports flat `import kernel` depuis un cwd qui ajoute kernel/ au path
