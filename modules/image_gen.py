"""image_gen.py - Generation d'images locale (diffusers, 100% offline, Trust=0).

Prompt libre -> Stable Diffusion (sd-turbo par defaut, rapide sur GPU) ->
PNG dans gc.cfg('base')/memory/generations. Reutilise le pipe cache de
gaia_dreams_image (pas de double chargement du modele).

Fonctions:
  generate(text, name=None, model=None) -> dict NORME gc.ok/gc.err
  list_images() -> dict {images: [{name, path, size_kb}]}
"""
import os
import time
from pathlib import Path

import gaia_common as gc

GEN_DIR = Path(gc.cfg("base", r"D:\Gaia")) / "memory" / "generations"
GEN_DIR.mkdir(parents=True, exist_ok=True)

# Modele rapide (GPU) ; fallback modele standard si turbo indisponible
DEFAULT_MODEL = "stabilityai/sd-turbo"
FALLBACK_MODEL = "runwayml/stable-diffusion-v1-5"


def _device():
    """cuda si dispo (RTX 4070 Ti), sinon cpu."""
    try:
        import torch
        return "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        return "cpu"


def _get_pipe(model: str):
    """Charge le pipeline (reutilise le cache de gaia_dreams_image)."""
    try:
        import gaia_dreams_image as gdi
        return gdi._get_pipe(model)
    except Exception:
        from diffusers import StableDiffusionPipeline
        import torch
        pipe = StableDiffusionPipeline.from_pretrained(
            model, torch_dtype=torch.float32, safety_checker=None,
            requires_safety_checking=False,
        )
        pipe = pipe.to(_device())
        if _device() == "cpu":
            pipe.enable_attention_slicing()
        return pipe


def _autocast():
    import contextlib
    try:
        import torch
        if _device() == "cuda":
            return torch.autocast("cuda")
        return contextlib.nullcontext()
    except Exception:
        return contextlib.nullcontext()


def generate(text: str, name: str = None, model: str = None):
    """Genere une image depuis un prompt libre. Retourne dict NORME."""
    if not text or not text.strip():
        return gc.err("prompt vide")
    try:
        from diffusers import StableDiffusionPipeline  # verifie dispo
    except Exception as e:
        return gc.err("diffusers indisponible: " + str(e)[:120])
    model = model or gc.cfg("image_model", DEFAULT_MODEL)
    try:
        pipe = _get_pipe(model)
    except Exception as e:
        try:
            model = FALLBACK_MODEL
            pipe = _get_pipe(model)
        except Exception as e2:
            return gc.err("modele image: " + str(e2)[:120])
    prompt = (text or "").strip()[:300]
    try:
        t0 = time.time()
        with _autocast():
            steps = 1 if "turbo" in model else 20
            gs = 0.0 if "turbo" in model else 7.5
            img = pipe(prompt, num_inference_steps=steps, guidance_scale=gs).images[0]
        name = name or ("gen_%d" % int(time.time()))
        out = GEN_DIR / f"{name}.png"
        img.save(str(out))
        return gc.ok(img=str(out), size_kb=round(out.stat().st_size / 1024, 1),
                    model=model, seconds=round(time.time() - t0, 1))
    except Exception as e:
        return gc.err("generation image: " + str(e)[:160])


def list_images():
    """Liste les images generees (plus recentes d'abord)."""
    try:
        files = sorted(GEN_DIR.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
        return gc.ok(images=[{"name": p.stem, "path": str(p),
                              "size_kb": round(p.stat().st_size / 1024, 1)} for p in files])
    except Exception as e:
        return gc.err(str(e)[:120])


if __name__ == "__main__":
    import sys
    prompt = sys.argv[1] if len(sys.argv) > 1 else "a glowing circuit board shaped like a tree"
    print(generate(prompt))
