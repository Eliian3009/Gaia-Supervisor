"""modules/image_generator.py — Génération d'images via ComfyUI subprocess.

Lance un processus Python séparé avec le venv ComfyUI pour générer des images.
"""
from __future__ import annotations

import json
import logging
import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Optional

try:
    import gaia_common as gc
except ImportError:
    from core import gaia_common as gc

logger = logging.getLogger(__name__)

# ComfyUI reste optionnel (chemin Windows historique) ; l'import ne doit pas
# échouer si le dépôt / le venv ComfyUI est absent (Linux, CI, machine neuve).
COMFYUI_DIR = Path(os.environ.get("GAIA_COMFYUI_DIR", r"C:/Users/sangoku/ComfyUI"))
_WIN_VENV = COMFYUI_DIR / "venv_torch210" / "Scripts" / "python.exe"
_POSIX_VENV = COMFYUI_DIR / "venv" / "bin" / "python"
COMFYUI_VENV_PY = _WIN_VENV if _WIN_VENV.exists() else _POSIX_VENV
OUTPUT_DIR = Path(gc.cfg("base")) / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class ImageGenerator:
    """Générateur d'images via ComfyUI."""
    
    def __init__(self):
        self._pipeline = None
        self._current_model = None
    
    def is_available(self) -> bool:
        """Vérifie si ComfyUI est installé."""
        return COMFYUI_VENV_PY.exists()
    
    def generate(
        self,
        prompt: str,
        negative_prompt: str = "",
        model_type: str = "flux",
        width: int = 1024,
        height: int = 1024,
        steps: int = 20,
        guidance_scale: float = 3.5,
        seed: Optional[int] = None,
    ) -> Optional[str]:
        """Génère une image via un script externe utilisant le venv ComfyUI."""
        if not self.is_available():
            logger.error("ComfyUI non disponible")
            return None
        
        if seed is None:
            seed = int(time.time()) % 2**32
        
        # Créer un script temporaire pour la génération
        script = f"""
import sys
import json
import os
import time
import torch

# S'assurer qu'on utilise le bon venv
sys.path.insert(0, r"{COMFYUI_DIR}")

try:
    from diffusers import FluxPipeline, StableDiffusionXLPipeline
    from pathlib import Path
    
    # Déterminer le modèle
    if "{model_type}" == "flux":
        model_path = r"{COMFYUI_DIR}/models/checkpoints/flux1-dev-fp8.safetensors"
    else:
        model_path = r"{COMFYUI_DIR}/models/checkpoints/sd_xl_base_1.0.safetensors"
    
    if not Path(model_path).exists():
        print("ERROR: Modèle non trouvé: " + model_path)
        sys.exit(1)
    
    # Charger le pipeline
    print("Chargement du modèle...")
    if "{model_type}" == "flux":
        pipe = FluxPipeline.from_single_file(model_path, torch_dtype=torch.bfloat16)
    else:
        pipe = StableDiffusionXLPipeline.from_single_file(model_path, torch_dtype=torch.float16)
    
    # Optimisations
    pipe.enable_model_cpu_offload()
    pipe.enable_vae_slicing()
    
    # Générer
    print("Génération en cours...")
    generator = torch.manual_seed({seed})
    result = pipe(
        prompt={repr(prompt)},
        negative_prompt={repr(negative_prompt)},
        width={width},
        height={height},
        num_inference_steps={steps},
        guidance_scale={guidance_scale},
        generator=generator,
    )
    
    image = result.images[0]
    
    # Sauvegarder
    filename = f"gaia_{int(time.time())}_{seed}.png"
    output_path = r"{OUTPUT_DIR}" / filename
    image.save(str(output_path))
    print("OK:" + str(output_path))
    
except Exception as e:
    print("ERROR:" + str(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)
"""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
            f.write(script)
            script_path = f.name
        
        try:
            # Exécuter le script avec le venv ComfyUI
            result = subprocess.run(
                [str(COMFYUI_VENV_PY), script_path],
                capture_output=True,
                text=True,
                timeout=600,
                cwd=str(COMFYUI_DIR),
                env={
                    **os.environ,
                    "PYTHONPATH": str(COMFYUI_DIR),
                    "PATH": str(COMFYUI_DIR / "venv_torch210" / "Scripts") + os.pathsep + os.environ.get("PATH", ""),
                }
            )
            
            # Traiter la sortie
            output = result.stdout.strip()
            if output.startswith("OK:"):
                image_path = output[3:]
                logger.info(f"Image générée: {image_path}")
                return image_path
            elif output.startswith("ERROR:"):
                logger.error(f"Erreur: {output[6:]}")
                return None
            else:
                logger.error(f"Sortie inattendue: {output}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error("Timeout génération")
            return None
        except Exception as e:
            logger.error(f"Erreur: {e}")
            return None
        finally:
            os.unlink(script_path)
    
    def get_available_models(self) -> dict:
        """Liste les modèles disponibles."""
        models = {"flux": [], "sdxl": [], "other": []}
        
        ckpt_dir = COMFYUI_DIR / "models" / "checkpoints"
        if ckpt_dir.exists():
            for f in ckpt_dir.glob("*.safetensors"):
                name = f.name.lower()
                if "flux" in name:
                    models["flux"].append(f.name)
                elif "xl" in name:
                    models["sdxl"].append(f.name)
                else:
                    models["other"].append(f.name)
        
        return models


# Instance globale
image_generator = ImageGenerator()
