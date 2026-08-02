"""image_gen.py - Generation d'images locale (diffusers, 100% offline, Trust=0).

Prompt libre -> Stable Diffusion (sd-turbo par defaut, rapide sur GPU) ->
PNG dans gc.cfg('base_memory')/generations. Reutilise le pipe cache de
gaia_dreams_image (pas de double chargement du modele).

Fonctions:
  generate(text, name=None, model=None, width=512, height=512, steps=None, guidance_scale=None, seed=-1, negative_prompt=None, output_dir=None) -> dict NORME gc.ok/gc.err
  list_images() -> dict {images: [{name, path, size_kb}]}
  set_custom_output_dir(dir) -> None
"""

import time
from pathlib import Path

import gaia_common as gc

# MIG-1: Use base_memory from config (DEFAULTS line 85) instead of hardcoded base
GEN_DIR = Path(gc.cfg("base_memory", r"D:\Gaia\memory")) / "generations"
GEN_DIR.mkdir(parents=True, exist_ok=True)

# Modele rapide (GPU) ; fallback géré par gaia_dreams_image._get_pipe
DEFAULT_MODEL = "stabilityai/sd-turbo"

# Cache device detection (MIG-3)
_DEVICE_CACHE = None


def _device():
    """cuda si dispo (RTX 4070 Ti), sinon cpu. Cached."""
    global _DEVICE_CACHE
    if _DEVICE_CACHE is not None:
        return _DEVICE_CACHE
    try:
        import torch
        _DEVICE_CACHE = "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        _DEVICE_CACHE = "cpu"
    return _DEVICE_CACHE


# MIG-2: Delegate 100% to gaia_dreams_image._get_pipe (which has its own fallback)
# REMOVED local _load_pipe / _get_pipe fallback - single source of truth


# Cache autocast context (MIG-6)
_AUTOCONTEXT_CACHE = None


def _autocast():
    """Return cached autocast context for current device."""
    global _AUTOCONTEXT_CACHE
    if _AUTOCONTEXT_CACHE is not None:
        return _AUTOCONTEXT_CACHE
    import contextlib
    try:
        import torch
        if _device() == "cuda":
            _AUTOCONTEXT_CACHE = torch.autocast("cuda")
        else:
            _AUTOCONTEXT_CACHE = contextlib.nullcontext()
    except Exception:
        _AUTOCONTEXT_CACHE = contextlib.nullcontext()
    return _AUTOCONTEXT_CACHE


# Custom output directory (set via UI)
_CUSTOM_OUTPUT_DIR = None


def set_custom_output_dir(dir_path: str):
    """Définit un dossier de sortie personnalisé pour les images générées."""
    global _CUSTOM_OUTPUT_DIR
    if dir_path:
        _CUSTOM_OUTPUT_DIR = Path(dir_path)
        _CUSTOM_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    else:
        _CUSTOM_OUTPUT_DIR = None


def _get_output_dir() -> Path:
    """Retourne le dossier de sortie (custom ou défaut)."""
    if _CUSTOM_OUTPUT_DIR is not None:
        return _CUSTOM_OUTPUT_DIR
    return GEN_DIR


def _get_pipe(model: str):
    """Délègue à gaia_dreams_image._get_pipe (source unique)."""
    import gaia_dreams_image as gdi
    return gdi._get_pipe(model)


def generate(
    text: str,
    name: str = None,
    model: str = None,
    width: int = 512,
    height: int = 512,
    steps: int = None,
    guidance_scale: float = None,
    seed: int = -1,
    negative_prompt: str = None,
    output_dir: str = None
):
    """Genere une image depuis un prompt libre. Retourne dict NORME.
    
    Args:
        text: Prompt principal
        name: Nom du fichier (sans extension)
        model: Modèle HF (ex: "stabilityai/sd-turbo", "runwayml/stable-diffusion-v1-5")
        width: Largeur (multiples de 64 recommandés)
        height: Hauteur (multiples de 64 recommandés)
        steps: Nombre d'étapes (None = auto: 1 pour turbo, 20 pour SD 1.5)
        guidance_scale: Guidance scale (None = auto: 0 pour turbo, 7.5 pour SD 1.5)
        seed: Seed (-1 = aléatoire)
        negative_prompt: Prompt négatif
        output_dir: Dossier de sortie personnalisé
    """
    if not text or not text.strip():
        return gc.err("prompt vide")
    try:
        from diffusers import StableDiffusionPipeline  # verifie dispo
    except Exception as e:
        return gc.err("diffusers indisponible: " + str(e)[:120])
    
    model = model or gc.cfg("image_model", DEFAULT_MODEL)
    try:
        # MIG-2: Single delegation to gaia_dreams_image._get_pipe (handles fallback internally)
        import gaia_dreams_image as gdi
        pipe = gdi._get_pipe(model)
    except Exception as e:
        return gc.err("modele image: " + str(e)[:120])
    
    prompt = (text or "").strip()[:300]
    neg_prompt = (negative_prompt or "").strip()[:300] if negative_prompt else None
    
    # Determine output directory
    if output_dir:
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
    else:
        out_dir = _get_output_dir()
    
    # Handle seed
    if seed is None or seed < 0:
        import random
        seed = random.randint(0, 2147483647)
    
    # Set generator for reproducibility
    import torch
    generator = torch.Generator(device=_device()).manual_seed(seed)
    
    try:
        t0 = time.time()
        with _autocast():
            # Auto-determine steps and guidance if not provided
            is_turbo = "turbo" in model.lower()
            actual_steps = steps if steps is not None else (1 if "turbo" in model.lower() else 20)
            actual_guidance = guidance_scale if guidance_scale is not None else (0.0 if "turbo" in model.lower() else 7.5)
            
            # Build kwargs for pipe
            pipe_kwargs = {
                "prompt": prompt,
                "num_inference_steps": actual_steps,
                "guidance_scale": actual_guidance,
                "generator": generator,
                "width": width,
                "height": height,
            }
            if neg_prompt:
                pipe_kwargs["negative_prompt"] = neg_prompt
            
            img = pipe(**pipe_kwargs).images[0]
        
        name = name or (f"gen_{int(time.time())}")
        out = out_dir / f"{name}.png"
        img.save(str(out))
        return gc.ok(
            img=str(out), 
            size_kb=round(out.stat().st_size / 1024, 1),
            model=model, 
            seconds=round(time.time() - t0, 1),
            seed=seed,
            width=width,
            height=height,
            steps=actual_steps,
            guidance_scale=actual_guidance
        )
    except Exception as e:
        return gc.err("generation image: " + str(e)[:160])


def list_images():
    """Liste les images generees (plus recentes d'abord)."""
    try:
        files = sorted(_get_output_dir().glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
        return gc.ok(images=[{"name": p.stem, "path": str(p),
                              "size_kb": round(p.stat().st_size / 1024, 1)} for p in files])
    except Exception as e:
        return gc.err(str(e)[:120])


if __name__ == "__main__":
    import sys
    prompt = sys.argv[1] if len(sys.argv) > 1 else "a glowing circuit board shaped like a tree"
    print(generate(prompt))