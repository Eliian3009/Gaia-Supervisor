"""modules/comfyui_client.py — Client ComfyUI pour génération d'images.

Gère la communication avec le serveur ComfyUI (port 8188).
Permet de soumettre des prompts et de récupérer les images générées.
"""
from __future__ import annotations

import json
import logging
import os
import tempfile
import time
import uuid
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

COMFYUI_URL = "http://127.0.0.1:8188"


class ComfyUIClient:
    """Client pour communiquer avec ComfyUI."""
    
    def __init__(self, url: str = COMFYUI_URL):
        self.url = url
        self.client_id = str(uuid.uuid4())
    
    def is_online(self) -> bool:
        """Vérifie si ComfyUI est en ligne."""
        try:
            import requests
            response = requests.get(f"{self.url}/system_stats", timeout=3)
            return response.status_code == 200
        except Exception:
            return False
    
    def get_models(self) -> dict:
        """Récupère la liste des modèles disponibles."""
        try:
            import requests
            response = requests.get(f"{self.url}/object_info", timeout=10)
            if response.status_code == 200:
                data = response.json()
                models = {"checkpoints": [], "vae": [], "lora": [], "upscale": []}
                
                # Checkpoints
                if "CheckpointLoaderSimple" in data:
                    info = data["CheckpointLoaderSimple"]
                    if "input" in info and "required" in info["input"]:
                        ckpt_list = info["input"]["required"].get("ckpt_name", [[]])
                        if ckpt_list and len(ckpt_list) > 0:
                            models["checkpoints"] = ckpt_list[0] if isinstance(ckpt_list[0], list) else []
                
                # VAE
                if "VAELoader" in data:
                    info = data["VAELoader"]
                    if "input" in info and "required" in info["input"]:
                        vae_list = info["input"]["required"].get("vae_name", [[]])
                        if vae_list and len(vae_list) > 0:
                            models["vae"] = vae_list[0] if isinstance(vae_list[0], list) else []
                
                # LoRA
                if "LoraLoader" in data:
                    info = data["LoraLoader"]
                    if "input" in info and "required" in info["input"]:
                        lora_list = info["input"]["required"].get("lora_name", [[]])
                        if lora_list and len(lora_list) > 0:
                            models["lora"] = lora_list[0] if isinstance(lora_list[0], list) else []
                
                return models
        except Exception as e:
            logger.error(f"Erreur get_models: {e}")
        
        return {"checkpoints": [], "vae": [], "lora": [], "upscale": []}
    
    def generate_image(
        self,
        prompt: str,
        negative_prompt: str = "",
        model: str = "sd_xl_base_1.0.safetensors",
        width: int = 1024,
        height: int = 1024,
        steps: int = 20,
        cfg: float = 7.0,
        sampler: str = "euler",
        scheduler: str = "normal",
        seed: Optional[int] = None,
    ) -> Optional[str]:
        """Génère une image via ComfyUI et retourne le chemin local."""
        if not self.is_online():
            return None
        
        try:
            import requests
            
            if seed is None:
                seed = int(time.time()) % 2**32
            
            # Workflow SDXL simple
            workflow = {
                "3": {
                    "class_type": "KSampler",
                    "inputs": {
                        "seed": seed,
                        "steps": steps,
                        "cfg": cfg,
                        "sampler_name": sampler,
                        "scheduler": scheduler,
                        "denoise": 1,
                        "model": ["4", 0],
                        "positive": ["6", 0],
                        "negative": ["7", 0],
                        "latent_image": ["5", 0]
                    }
                },
                "4": {
                    "class_type": "CheckpointLoaderSimple",
                    "inputs": {"ckpt_name": model}
                },
                "5": {
                    "class_type": "EmptyLatentImage",
                    "inputs": {"batch_size": 1, "height": height, "width": width}
                },
                "6": {
                    "class_type": "CLIPTextEncode",
                    "inputs": {
                        "clip": ["4", 1],
                        "text": prompt
                    }
                },
                "7": {
                    "class_type": "CLIPTextEncode",
                    "inputs": {
                        "clip": ["4", 1],
                        "text": negative_prompt or "bad quality, blurry, low resolution"
                    }
                },
                "8": {
                    "class_type": "VAEDecode",
                    "inputs": {
                        "samples": ["3", 0],
                        "vae": ["4", 2]
                    }
                },
                "9": {
                    "class_type": "SaveImage",
                    "inputs": {
                        "filename_prefix": "gaia_opal",
                        "images": ["8", 0]
                    }
                }
            }
            
            # Soumettre le workflow
            response = requests.post(
                f"{self.url}/prompt",
                json={"prompt": workflow, "client_id": self.client_id},
                timeout=10
            )
            
            if response.status_code != 200:
                logger.error(f"Erreur soumission: {response.status_code}")
                return None
            
            result = response.json()
            prompt_id = result.get("prompt_id")
            
            if not prompt_id:
                return None
            
            # Attendre la fin de la génération (max 5 min)
            output_dir = Path("C:/Users/sangoku/ComfyUI/output")
            start_time = time.time()
            while time.time() - start_time < 300:
                import requests as req2
                resp = req2.get(f"{self.url}/history/{prompt_id}", timeout=5)
                if resp.status_code == 200:
                    history = resp.json()
                    if prompt_id in history and "outputs" in history[prompt_id]:
                        outputs = history[prompt_id]["outputs"]
                        if "9" in outputs:
                            images = outputs["9"].get("images", [])
                            if images:
                                img_data = images[0]
                                img_name = img_data.get("filename", f"gaia_{int(time.time())}.png")
                                img_subfolder = img_data.get("subfolder", "")
                                
                                src = output_dir / img_subfolder / img_name if img_subfolder else output_dir / img_name
                                if src.exists():
                                    # Copier vers le dossier Gaia
                                    dest = Path("C:/Users/sangoku/Gaia-Supervisor/output") / img_name
                                    dest.parent.mkdir(exist_ok=True)
                                    import shutil
                                    shutil.copy2(src, dest)
                                    return str(dest)
                time.sleep(2)
            
            return None
            
        except Exception as e:
            logger.error(f"Erreur generate_image: {e}")
            return None
    
    def get_system_stats(self) -> dict:
        """Récupère les stats système de ComfyUI."""
        try:
            import requests
            response = requests.get(f"{self.url}/system_stats", timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return {}


# Instance globale
comfyui_client = ComfyUIClient()
