"""modules/image_generator.py — Génération d'images haute qualité via ComfyUI subprocess."""
from __future__ import annotations

import json
import logging
import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

COMFYUI_DIR = Path("C:/Users/sangoku/ComfyUI")
COMFYUI_VENV_PY = COMFYUI_DIR / "venv_torch210" / "Scripts" / "python.exe"
OUTPUT_DIR = Path("C:/Users/sangoku/Gaia-Supervisor/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class ImageGenerator:
    """Générateur d'images via ComfyUI."""

    def __init__(self):
        self._pipeline = None
        self._current_model = None
        self.last_error = ""

    def is_available(self) -> bool:
        return COMFYUI_VENV_PY.exists()

    def generate(
        self,
        prompt: str,
        negative_prompt: str = "",
        model_type: str = "sdxl",
        width: int = 1024,
        height: int = 1024,
        steps: int = 28,
        guidance_scale: float = 6.5,
        seed: Optional[int] = None,
        model_name: str | None = None,
        **kwargs,
    ) -> Optional[str]:
        self.last_error = ""
        if not self.is_available():
            self.last_error = f"ComfyUI Python non trouvé: {COMFYUI_VENV_PY}"
            logger.error(self.last_error)
            return None

        if seed is None:
            seed = int(time.time()) % 2**32

        selected_model = model_name or ""
        m_lower = selected_model.lower()
        if "flux" in m_lower:
            resolved_type = "flux"
        else:
            resolved_type = "sdxl"

        num_steps = max(int(steps), 25)

        script = f"""import sys
import os
import time
from pathlib import Path
import torch

sys.path.insert(0, r"{COMFYUI_DIR}")

try:
    from diffusers import (
        FluxPipeline,
        StableDiffusionXLPipeline,
        EulerAncestralDiscreteScheduler
    )

    ckpt_dir = Path(r"{COMFYUI_DIR}") / "models" / "checkpoints"
    chosen_file = r"{selected_model}"
    
    if chosen_file and (ckpt_dir / chosen_file).exists():
        model_path = ckpt_dir / chosen_file
    elif "{resolved_type}" == "flux":
        model_path = ckpt_dir / "flux1-dev-fp8.safetensors"
    else:
        all_xl = list(ckpt_dir.glob("*xl*.safetensors")) + list(ckpt_dir.glob("*XL*.safetensors"))
        model_path = all_xl[0] if all_xl else (ckpt_dir / "sd_xl_base_1.0.safetensors")

    if not model_path.exists():
        print("ERROR: Modèle introuvable: " + str(model_path))
        sys.exit(1)

    print("Chargement du modèle: " + str(model_path.name))
    if "{resolved_type}" == "flux":
        pipe = FluxPipeline.from_single_file(str(model_path), torch_dtype=torch.bfloat16)
    else:
        # Précision homogène float16 complète (supprime le conflit Half vs float)
        pipe = StableDiffusionXLPipeline.from_single_file(
            str(model_path),
            torch_dtype=torch.float16,
            use_safetensors=True
        )

        try:
            pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
        except Exception:
            pass

    # Optimisation VRAM
    try:
        pipe.enable_model_cpu_offload()
    except Exception:
        pipe.to("cuda")
        
    try:
        pipe.enable_vae_slicing()
    except Exception:
        pass

    print("Génération en cours ({num_steps} étapes)...")
    generator = torch.manual_seed({seed})
    
    gen_kwargs = {{
        "prompt": {repr(prompt)},
        "width": {width},
        "height": {height},
        "num_inference_steps": {num_steps},
        "guidance_scale": {guidance_scale},
        "generator": generator,
    }}
    if "{resolved_type}" != "flux":
        neg = {repr(negative_prompt)}
        if not neg or neg.strip() == '""':
            neg = "low quality, worst quality, blurry, distorted, deformed, watermark, bad anatomy, noise, grain, artifacts"
        gen_kwargs["negative_prompt"] = neg

    result = pipe(**gen_kwargs)
    image = result.images[0]

    out_dir = Path(r"{OUTPUT_DIR}")
    out_dir.mkdir(parents=True, exist_ok=True)
    filename = f"gaia_{int(time.time())}_{seed}.png"
    output_path = out_dir / filename
    image.save(str(output_path))
    print("OK:" + str(output_path))

except Exception as e:
    import traceback
    print("ERROR:" + str(e))
    traceback.print_exc()
    sys.exit(1)
"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
            f.write(script)
            script_path = f.name

        try:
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
                },
            )

            stdout_text = result.stdout or ""
            stderr_text = result.stderr or ""
            
            lines = [l.strip() for l in stdout_text.splitlines() if l.strip()]
            ok_lines = [l for l in lines if l.startswith("OK:")]
            err_lines = [l for l in lines if l.startswith("ERROR:")]

            if ok_lines:
                image_path = ok_lines[-1][3:].strip()
                logger.info(f"Image générée: {image_path}")
                return image_path
            elif err_lines:
                self.last_error = err_lines[-1][6:].strip()
                logger.error(f"Erreur: {self.last_error}")
                return None
            else:
                self.last_error = stderr_text.strip() or stdout_text.strip() or "Erreur inconnue dans ComfyUI"
                logger.error(f"Sortie inattendue: {self.last_error}")
                return None

        except subprocess.TimeoutExpired:
            self.last_error = "Timeout de génération (600s)"
            logger.error(self.last_error)
            return None
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Erreur: {e}")
            return None
        finally:
            if os.path.exists(script_path):
                try:
                    os.unlink(script_path)
                except Exception:
                    pass

    def get_available_models(self) -> dict:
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

image_generator = ImageGenerator()
