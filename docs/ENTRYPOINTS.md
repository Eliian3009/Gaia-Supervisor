# Entrypoints Gaia (PC local) — un seul chemin de boot recommandé
#
# UI native (préféré):
#   Lancer-GaiaOpal-Avec-Ollama.bat
#   → Ensure-Ollama.ps1 puis os.py native → gaia_opal.py
#
# Règles imports:
#   1. `import bootstrap` en premier (sys.path: repo, core/, modules/)
#   2. Ne JAMAIS ajouter `kernel/` au PYTHONPATH (ombre kernel/kernel.py)
#   3. apps/base.py::_ensure_kernel_package() retire kernel/ du path
#   4. Un seul boot kernel: via os.py native (pas double boot_os + gaia_opal)
#
# Interdits:
#   - Lancer gaia_opal.py ET supervisor.py en parallèle sans besoin
#   - PYTHONPATH contenant .../kernel
#   - Imports flat `import kernel` depuis un cwd qui ajoute kernel/ au path
