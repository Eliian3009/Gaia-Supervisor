"""Gaia-Opal v10 — Point d'entrée unifié.

Ce fichier est le point d'entrée principal pour lancer Gaia-Opal.
Il importe tous les modules et démarre l'application.
"""
import os
import sys
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("gaia_opal.log", encoding="utf-8"),
    ],
)

logger = logging.getLogger(__name__)


def check_dependencies():
    """Vérifie les dépendances requises."""
    required = {
        "PyQt6": "PyQt6",
        "requests": "requests",
        "cv2": "opencv-python",
        "numpy": "numpy",
    }
    
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
        except ImportError:
            missing.append(package)
    
    if missing:
        logger.error(f"Dépendances manquantes: {', '.join(missing)}")
        logger.error(f"Installez-les avec: pip install {' '.join(missing)}")
        return False
    
    return True


def check_ollama():
    """Vérifie si Ollama est en cours d'exécution."""
    import requests
    try:
        response = requests.get("http://127.0.0.1:11434/api/tags", timeout=3)
        return response.status_code == 200
    except:
        return False


def main():
    """Point d'entrée principal."""
    logger.info("Démarrage de Gaia-Opal v10")
    
    # Vérifications
    if not check_dependencies():
        sys.exit(1)
    
    if not check_ollama():
        logger.warning("Ollama n'est pas en cours d'exécution. Certaines fonctionnalités seront limitées.")
    
    # Importer et lancer l'interface
    try:
        from gaia_opal_v93 import main as launch_app
        launch_app()
    except ImportError as e:
        logger.error(f"Erreur d'import: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Erreur lors du lancement: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
