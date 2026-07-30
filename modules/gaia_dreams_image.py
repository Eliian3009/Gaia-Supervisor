"""gaia_dreams_image.py - Illustre les reves de Gaia par une image generee (NORME gaia_common).
Prend le texte d'un reve -> modele diffusion local (diffusers, SD-Turbo) ->
image PNG dans gc.cfg("base", r"D:\Gaia")\\. 100% offline (Trust=0).

Dependance optionnelle: diffusers + torch (CPU). Si absents -> degrade en silence
(retourne None, l'UI affiche le texte seul). Pas de crash.
"""
import os, time, contextlib
from pathlib import Path
import gaia_common as gc


DREAMS_IMG_DIR = Path(r"D:\Gaia\memory\dreams")
DREAMS_IMG_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_MODEL = "runwayml/stable-diffusion-v1-5"
TURBO_MODEL = "stabilityai/sd-turbo"


def _load_pipe(model: str):
    from diffusers import StableDiffusionPipeline
    import torch
    pipe = StableDiffusionPipeline.from_pretrained(
        model, torch_dtype=torch.float32, safety_checker=None,
        requires_safety_checking=False,
    )
    pipe = pipe.to("cpu")
    pipe.enable_attention_slicing()
    return pipe


_PIPE = None
_PIPE_MODEL = None


def _get_pipe(model: str):
    global _PIPE, _PIPE_MODEL
    if _PIPE is not None and _PIPE_MODEL == model:
        return _PIPE
    _PIPE = _load_pipe(model)
    _PIPE_MODEL = model
    return _PIPE


def _autocast():
    try:
        import torch
        return torch.autocast("cpu") if hasattr(torch, "autocast") else contextlib.nullcontext()
    except Exception:
        return contextlib.nullcontext()


def illustrate(text: str, name: str = None, model: str = None, timeout: int = 120):
    """Genere une image illustrant le texte (reve). Retourne dict NORME."""
    try:
        from diffusers import StableDiffusionPipeline
    except Exception as e:
        return gc.err("diffusers indisponible: " + str(e)[:120])
    model = model or gc.cfg("dream_image_model", TURBO_MODEL)
    try:
        pipe = _get_pipe(model)
    except Exception as e:
        try:
            model = DEFAULT_MODEL
            pipe = _get_pipe(model)
        except Exception as e2:
            return gc.err("modele image: " + str(e2)[:120])
    prompt = ("oneiric surreal dream illustration, soft glow, ethereal, cinematic, "
              "highly detailed, " + (text or "")[:200])
    try:
        t0 = time.time()
        with _autocast():
            img = pipe(prompt, num_inference_steps=1 if "turbo" in model else 20,
                       guidance_scale=0.0 if "turbo" in model else 7.5).images[0]
        name = name or ("dream_%d" % int(time.time()))
        out = DREAMS_IMG_DIR / f"{name}.png"
        img.save(str(out))
        return gc.ok(img=str(out), size_kb=round(out.stat().st_size/1024, 1),
                    model=model, seconds=round(time.time()-t0, 1))
    except Exception as e:
        return gc.err("generation image: " + str(e)[:160])


def list_images():
    try:
        files = sorted(DREAMS_IMG_DIR.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
        return gc.ok(images=[{"name": p.stem, "path": str(p),
                               "size_kb": round(p.stat().st_size/1024, 1)} for p in files])
    except Exception as e:
        return gc.err(str(e)[:120])


if __name__ == "__main__":
    d = illustrate("Gaia flotte dans un ocean de donnees, des souvenirs scintillants comme des etoiles")
    gc.log_event("auto", d, "info")
