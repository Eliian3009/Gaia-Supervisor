"""gaia_dreams_image.py - Illustre les reves de Gaia par une image generee (NORME gaia_common).
Prend le texte d'un reve -> modele diffusion local (diffusers, SD-Turbo) ->
image PNG dans gc.cfg("base")/memory/dreams. 100% offline (Trust=0).

3 modeles dispo (tous executes sur CUDA cores quand dispo):
  - SD-Turbo (rapide, 1 step)
  - SD 1.5 (qualite, 20 steps)
  - SD 2.1 (detail, 25 steps)
Fournit aussi un pipe IMG2IMG (modifier une image existante).
"""
import os, time, contextlib
from pathlib import Path
import gaia_common as gc


# Chemin des reves RESOLU via gaia_common (aucun chemin en dur, norme Gaia).
# Fallback D:\Gaia si gc.cfg("base") est indefini.
def _dreams_dir() -> Path:
    # Racine Gaia = parent de "memory" (base_memory pointe deja sur D:\Gaia\memory).
    # On remonte d'un niveau pour eviter le doublon memory/memory.
    base_mem = gc.cfg("base_memory")          # ex: D:\Gaia\memory
    base = gc.cfg("base") or os.environ.get("GAIA_BASE") or gc.cfg("gaia_base")
    if base:
        root = Path(base)
    elif base_mem:
        root = Path(base_mem).parent          # D:\Gaia (pas D:\Gaia\memory)
    else:
        root = Path(gc.cfg("base", r"D:\Gaia"))
    d = root / "memory" / "dreams"
    d.mkdir(parents=True, exist_ok=True)
    return d

# ---- 3 modeles dispo (tous sur CUDA cores) ----
MODELS = [
    {"id": "stabilityai/sd-turbo",            "label": "SD-Turbo (rapide, 1 step)",
     "steps": 1,  "guidance": 0.0},
    {"id": "runwayml/stable-diffusion-v1-5",  "label": "SD 1.5 (qualite, 20 steps)",
     "steps": 20, "guidance": 7.5},
    {"id": "stabilityai/stable-diffusion-2-1","label": "SD 2.1 (detail, 25 steps)",
     "steps": 25, "guidance": 7.5},
]
DEFAULT_MODEL_ID = MODELS[0]["id"]
DEFAULT_MODEL = "runwayml/stable-diffusion-v1-5"
TURBO_MODEL = "stabilityai/sd-turbo"


def _device():
    """cuda si dispo (RTX 4070 Ti), sinon cpu. Cached."""
    global _DEV
    if _DEV is not None:
        return _DEV
    import torch
    _DEV = "cuda" if torch.cuda.is_available() else "cpu"
    return _DEV
_DEV = None


def _load_pipe(model: str):
    from diffusers import StableDiffusionPipeline
    import torch
    dtype = torch.float16 if _device() == "cuda" else torch.float32
    pipe = StableDiffusionPipeline.from_pretrained(
        model, torch_dtype=dtype, safety_checker=None,
        requires_safety_checking=False,
    )
    pipe = pipe.to(_device())
    # Acceleration : torch.compile (UNet) + politique attention slicing selon VRAM.
    # Source unique = modules/image_perf.py. 100% gracieux : si indisponible on
    # retombe sur l'ancien comportement (slicing ON, mode eager).
    try:
        try:
            from modules.image_perf import apply_perf
        except ImportError:
            from image_perf import apply_perf
        apply_perf(pipe)
    except Exception:
        try:
            pipe.enable_attention_slicing()
        except Exception:
            pass
    return pipe


_PIPE = None
_PIPE_MODEL = None


def _get_pipe(model: str):
    """Retourne (ou charge) le pipe txt2img pour un modele. Source unique."""

    global _PIPE, _PIPE_MODEL
    if _PIPE is not None and _PIPE_MODEL == model:
        return _PIPE
    _PIPE = _load_pipe(model)
    _PIPE_MODEL = model
    return _PIPE


def _get_img2img_pipe(model: str):
    """Reutilise le pipe txt2img charge et le converti en StableDiffusionImg2ImgPipeline
    (meme vae/unet/text_encoder -> pas de double chargement memoire)."""
    from diffusers import StableDiffusionImg2ImgPipeline
    base = _get_pipe(model)
    dev = _device()
    # from_pipe : convertit le StableDiffusionPipeline en Img2Img sans recharger.
    pipe = StableDiffusionImg2ImgPipeline.from_pipe(base)
    pipe = pipe.to(dev)
    # PAS d'attention_slicing ici : combine avec turbo/img2img peut casser le reshape tensor
    return pipe


def _autocast():
    try:
        import torch
        if _device() == "cuda":
            return torch.autocast("cuda")
        return contextlib.nullcontext()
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
        out = _dreams_dir() / f"{name}.png"
        img.save(str(out))
        try:
            from core.creations_bus import emit_creation
            emit_creation(str(out), kind="image")
        except Exception:
            pass
        return gc.ok(img=str(out), size_kb=round(out.stat().st_size/1024, 1),
                    model=model, seconds=round(time.time()-t0, 1))
    except Exception as e:
        return gc.err("generation image: " + str(e)[:160])


def list_images():
    try:
        files = sorted(_dreams_dir().glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
        return gc.ok(images=[{"name": p.stem, "path": str(p),
                               "size_kb": round(p.stat().st_size/1024, 1)} for p in files])
    except Exception as e:
        return gc.err(str(e)[:120])


if __name__ == "__main__":
    d = illustrate("Gaia flotte dans un ocean de donnees, des souvenirs scintillants comme des eales")
    gc.log_event("auto", d, "info")