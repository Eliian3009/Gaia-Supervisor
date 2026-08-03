"""gaia_dreams_image.py - Illustre les reves de Gaia par une image generee (NORME gaia_common).
Prend le texte d'un reve -> modele diffusion local (diffusers, SD-Turbo) ->
image PNG sous GAIA_BASE/memory/dreams. 100% offline (Trust=0).

Prefer CUDA si torch.cuda.is_available() (RTX), sinon CPU.
Dependance optionnelle: diffusers + torch. Si absents -> degrade (err).
"""
from __future__ import annotations

import contextlib
import os
import time
from pathlib import Path

import gaia_common as gc

DEFAULT_MODEL = "runwayml/stable-diffusion-v1-5"
TURBO_MODEL = "stabilityai/sd-turbo"


def _dreams_dir() -> Path:
    base = Path(os.environ.get("GAIA_BASE") or gc.cfg("base") or getattr(gc, "GAIA_BASE", "."))
    d = base / "memory" / "dreams"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _device_and_dtype():
    """Retourne (device, dtype, label) — CUDA preferé."""
    import torch

    if torch.cuda.is_available():
        return "cuda", torch.float16, f"cuda:{torch.cuda.get_device_name(0)}"
    return "cpu", torch.float32, "cpu"


def cuda_status() -> dict:
    """État CUDA / deps pour génération d'images (sans charger le modèle)."""
    info = {
        "ok": True,
        "torch": False,
        "diffusers": False,
        "cuda": False,
        "device": "none",
        "gpu_name": None,
        "model_default": gc.cfg("dream_image_model", TURBO_MODEL),
    }
    try:
        import torch

        info["torch"] = True
        info["torch_version"] = getattr(torch, "__version__", "?")
        info["cuda"] = bool(torch.cuda.is_available())
        if info["cuda"]:
            info["gpu_name"] = torch.cuda.get_device_name(0)
            info["device"] = f"cuda:{info['gpu_name']}"
            info["vram_gb"] = round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 1)
        else:
            info["device"] = "cpu"
    except Exception as e:
        info["ok"] = False
        info["error_torch"] = str(e)[:120]
    try:
        import diffusers  # noqa: F401

        info["diffusers"] = True
        info["diffusers_version"] = getattr(diffusers, "__version__", "?")
    except Exception as e:
        info["ok"] = False
        info["error_diffusers"] = str(e)[:120]
        info["diffusers"] = False
    return info


def _load_pipe(model: str):
    from diffusers import StableDiffusionPipeline
    import torch

    device, dtype, label = _device_and_dtype()
    pipe = StableDiffusionPipeline.from_pretrained(
        model,
        torch_dtype=dtype,
        safety_checker=None,
        requires_safety_checking=False,
    )
    pipe = pipe.to(device)
    if device == "cpu":
        pipe.enable_attention_slicing()
    pipe._gaia_device_label = label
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


def _autocast(device: str):
    try:
        import torch

        if device.startswith("cuda") and hasattr(torch, "autocast"):
            return torch.autocast("cuda")
        if device == "cpu" and hasattr(torch, "autocast"):
            return torch.autocast("cpu")
    except Exception:
        pass
    return contextlib.nullcontext()


def illustrate(text: str, name: str = None, model: str = None, timeout: int = 120):
    """Genere une image illustrant le texte (reve). Retourne dict NORME."""
    try:
        from diffusers import StableDiffusionPipeline  # noqa: F401
        import torch  # noqa: F401
    except Exception as e:
        return gc.err("diffusers/torch indisponible: " + str(e)[:120], code="image_deps_missing")
    model = model or gc.cfg("dream_image_model", TURBO_MODEL)
    try:
        pipe = _get_pipe(model)
    except Exception as e:
        try:
            model = DEFAULT_MODEL
            pipe = _get_pipe(model)
        except Exception as e2:
            return gc.err("modele image: " + str(e2)[:120], code="image_model_fail")
    prompt = (
        "oneiric surreal dream illustration, soft glow, ethereal, cinematic, "
        "highly detailed, " + (text or "")[:200]
    )
    device_label = getattr(pipe, "_gaia_device_label", "unknown")
    try:
        t0 = time.time()
        with _autocast(device_label):
            img = pipe(
                prompt,
                num_inference_steps=1 if "turbo" in model else 20,
                guidance_scale=0.0 if "turbo" in model else 7.5,
            ).images[0]
        name = name or ("dream_%d" % int(time.time()))
        out = _dreams_dir() / f"{name}.png"
        img.save(str(out))
        return gc.ok(
            img=str(out),
            size_kb=round(out.stat().st_size / 1024, 1),
            model=model,
            device=device_label,
            seconds=round(time.time() - t0, 1),
        )
    except Exception as e:
        return gc.err("generation image: " + str(e)[:160], code="image_gen_fail")


def list_images():
    try:
        files = sorted(_dreams_dir().glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
        return gc.ok(
            images=[
                {"name": p.stem, "path": str(p), "size_kb": round(p.stat().st_size / 1024, 1)}
                for p in files
            ]
        )
    except Exception as e:
        return gc.err(str(e)[:120])


if __name__ == "__main__":
    print(cuda_status())
    d = illustrate("Gaia flotte dans un ocean de donnees, des souvenirs scintillants comme des etoiles")
    gc.log_event("auto", d, "info")
