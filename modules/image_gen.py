"""image_gen.py - Generation d'images locale (diffusers, 100% offline, Trust=0).

Prompt libre -> Stable Diffusion (sd-turbo par defaut, rapide sur GPU) ->
PNG dans gc.cfg('base_memory')/generations. Reutilise le pipe cache de
gaia_dreams_image (pas de double chargement du modele).

Fonctions:
  generate(text, name=None, model=None, width=512, height=512, steps=None, guidance_scale=None, seed=-1, negative_prompt=None, output_dir=None) -> dict NORME gc.ok/gc.err
  list_images() -> dict {images: [{name, path, size_kb}]}
  set_custom_output_dir(dir) -> None

  lcm=True => LCM rapide (4-8 steps) via LCMScheduler (Latent Consistency),
  defaut SimianLuo/LCM_Dreamshaper_v7. Contrat: steps_FORCE entre 4 et 8.
"""

import time
import json
import sys
from pathlib import Path

import gaia_common as gc

# MIG-1: Use base_memory from config (DEFAULTS line 85) instead of hardcoded base
GEN_DIR = Path(gc.cfg("base_memory", r"D:\Gaia\memory")) / "generations"
GEN_DIR.mkdir(parents=True, exist_ok=True)

# ---- modeles dispo (tous utilises sur CUDA quand dispo) ----
# Chaque: {id, label, steps, guidance, [lcm]} . steps/guidance = valeurs par defaut auto.
# lcm=True => charge LCMScheduler (consistance latente) -> 4-8 steps, CFG ~8.
MODELS = [
    {"id":   "stabilityai/sd-turbo",               "label": "SD-Turbo (rapide, 1 step)",
     "steps": 1,  "guidance": 0.0, "desc": "Ultra-rapide, style vibrant"},
    {"id":   "runwayml/stable-diffusion-v1-5",     "label": "SD 1.5 (qualite, 20 steps)",
     "steps": 20, "guidance": 7.5, "desc": "Bon equilibre vitesse/qualite"},
    {"id":   "stabilityai/stable-diffusion-2-1",   "label": "SD 2.1 (detail, 25 steps)",
     "steps": 25, "guidance": 7.5, "desc": "Rendu plus precis/detaille"},
    {"id":   "SimianLuo/LCM_Dreamshaper_v7",       "label": "LCM Dreamshaper (rapide 4-8 steps)",
     "steps": 6,  "guidance": 8.0, "lcm": True, "desc": "LCM: consistance latente, 4-8 steps"},
]

# Modele LCM par defaut (rapide, 4-8 steps) utilise quand lcm=True
LCM_DEFAULT_MODEL = "SimianLuo/LCM_Dreamshaper_v7"
# Bornes du contrat LCM : toujours entre 4 et 8 etapes
LCM_STEPS_MIN, LCM_STEPS_MAX = 4, 8

DEFAULT_MODEL = MODELS[0]["id"]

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
    output_dir: str = None,
    init_image: str = None,      # img2img : chemin de l'image source a modifier
    strength: float = 0.6,       # img2img : 0.0=reproduit la source, 1.0=regenere
    preset: str = None,          # preset de style (image_quality.PRESETS)
    enrich: bool = True,         # enrichit le prompt via LLM local (offline-safe)
    lcm: bool = False,           # LCM rapide (4-8 steps) via LCMScheduler
):
    """Genere une image depuis un prompt libre. Supporte txt2img ET img2img.

    Args:
        text: Prompt principal
        name: Nom du fichier (sans extension)
        model: Modele HF parmi MODELS (ex: "stabilityai/sd-turbo")
        width,height: Resolution (multiples de 64 recommandes)
        steps: Nombre d'etapes (None = auto selon le modele)
        guidance_scale: Guidance (None = auto selon le modele)
        seed: Seed (-1 = aleatoire)
        negative_prompt: Prompt negatif
        output_dir: Dossier de sortie personnalise
        init_image: [img2img] chemin d'une image a modifier (ou base64 data:)
        strength: [img2img] intensite de la modification (0.0-1.0)
    """
    if not text or not text.strip():
        return gc.err("prompt vide")
    try:
        from diffusers import StableDiffusionPipeline, StableDiffusionImg2ImgPipeline
    except Exception as e:
        # EXE gelé (PyInstaller one-folder) : diffusers non bundle -> delegue au
        # venv Python complet via subprocess (image_gen_cli.py, pense pour ca).
        # Fallback transparent : meme signature de retour (gc.ok/gc.err).
        return _generate_via_cli(
            text=text, name=name, model=model, width=width, height=height,
            steps=steps, guidance_scale=guidance_scale, seed=seed,
            negative_prompt=negative_prompt, output_dir=output_dir,
            init_image=init_image, strength=strength, preset=preset,
            enrich=enrich, lcm=lcm,
        )

    # Resoudre le modele demandé (id ou label) -> recuperer ses defaults
    # LCM : si lcm=True et aucun modele explicite, bascule sur le modele LCM par defaut
    if lcm and not model:
        model = LCM_DEFAULT_MODEL
    model = (model or DEFAULT_MODEL)
    mdef = next((m for m in MODELS if m["id"] == model
                 or m["label"] == model), None)
    if mdef is None:
        # autoriser un nom de modele libre
        mdef = {"id": model, "steps": 20, "guidance": 7.5}
    model = mdef["id"]

    # LCM detecte (flag explicite OU modele LCM connu dans la table)
    is_lcm = bool(lcm) or (mdef.get("lcm") is True) or ("lcm" in model.lower())

    try:
        import gaia_dreams_image as gdi
        # img2img => pipe img2img ; sinon pipe txt2img (tous sur CUDA)
        pipe = gdi._get_img2img_pipe(model) if init_image else gdi._get_pipe(model)
        # LCM : remplacer le scheduler par LCMScheduler (consistance latente)
        # -> permet 4-8 steps au lieu de 20-50. Idempotent sur le pipe cache.
        if is_lcm:
            try:
                from diffusers import LCMScheduler
                pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
            except Exception:
                pass
    except Exception as e:
        return gc.err("modele image: " + str(e)[:120])

    # ---- QUALITE : preset de style (steps/guidance + suffixe prompt) ----
    preset_steps, preset_guid = None, None
    if preset:
        try:
            from modules.image_quality import PRESETS, apply_preset
            p = PRESETS.get(preset)
            if p:
                preset_steps, preset_guid = apply_preset(preset, steps, guidance_scale)
                text = f"{text}, {p['suffix']}"
        except Exception:
            pass

    # ---- QUALITE : enrichissement de prompt via LLM local (offline-safe) ----
    if enrich:
        try:
            from modules.image_quality import enrich_prompt
            enriched = enrich_prompt(text)
            if enriched:
                text = enriched
        except Exception:
            pass

    prompt = (text or "").strip()[:400]
    # negative prompt : fourni OU neg par defaut (anti-defauts A1111/Forge)
    if negative_prompt:
        neg_prompt = negative_prompt.strip()[:400]
    else:
        try:
            from modules.image_quality import NEG_DEFAULT
            neg_prompt = NEG_DEFAULT
        except Exception:
            neg_prompt = None

    # Determine output directory
    out_dir = Path(output_dir) if output_dir else _get_output_dir()
    out_dir.mkdir(parents=True, exist_ok=True)

    # Handle seed
    if seed is None or seed < 0:
        import random
        seed = random.randint(0, 2147483647)

    # Generator reproducible
    import torch
    generator = torch.Generator(device=_device()).manual_seed(seed)

    actual_steps = steps if steps is not None else (preset_steps if preset_steps else mdef["steps"])
    actual_guidance = guidance_scale if guidance_scale is not None else (preset_guid if preset_guid else mdef["guidance"])
    is_turbo = "turbo" in model.lower()
    if is_turbo:
        actual_steps = actual_steps or 1
        actual_guidance = actual_guidance if guidance_scale is not None else 0.0
    # LCM : contrat 4-8 steps, CFG ~8. Force les bornes meme si l'utilisateur
    # passe steps/guidance hors contrat (LCM n'est pas stable au-dela).
    if is_lcm:
        if steps is not None:
            actual_steps = max(LCM_STEPS_MIN, min(LCM_STEPS_MAX, steps))
        else:
            actual_steps = max(LCM_STEPS_MIN, min(LCM_STEPS_MAX, mdef["steps"]))
        actual_guidance = 8.0 if guidance_scale is None else guidance_scale
    # IMG2IMG : diffusers avance de `round(steps*strength)` timesteps. Il ne faut
    # jamais tomber a 0 (sinon "reshape tensor of 0 elements"). Force un plancher.
    if init_image:
        min_for_strength = max(4, int(1.0 / max(strength, 0.1)))
        if actual_steps < min_for_strength:
            actual_steps = min_for_strength  # steps releves silencieusement

    try:
        t0 = time.time()
        with _autocast():
            if init_image:
                # ---------- IMG2IMG ----------
                from PIL import Image
                from io import BytesIO
                import base64
                if init_image.startswith("data:"):
                    b64 = init_image.split(",")[1]
                    pil = Image.open(BytesIO(base64.b64decode(b64))).convert("RGB")
                else:
                    pil = Image.open(init_image).convert("RGB")
                # redimensionner a la resolution demandee (mult de 64)
                pil = _fit_image(pil, width, height)
                kwargs = {
                    "prompt": prompt, "image": pil, "strength": strength,
                    "num_inference_steps": actual_steps, "guidance_scale": actual_guidance,
                    "generator": generator,
                }
                if neg_prompt:
                    kwargs["negative_prompt"] = neg_prompt
                img = pipe(**kwargs).images[0]
            else:
                # ---------- TXT2IMG ----------
                kwargs = {
                    "prompt": prompt, "num_inference_steps": actual_steps,
                    "guidance_scale": actual_guidance, "generator": generator,
                    "width": width, "height": height,
                }
                if neg_prompt:
                    kwargs["negative_prompt"] = neg_prompt
                img = pipe(**kwargs).images[0]

        name = name or (f"gen_{int(time.time())}")
        out = out_dir / f"{name}.png"
        img.save(str(out))
        # Annonce la création au panneau Live Créations (UI), gracieux si indisponible
        try:
            from core.creations_bus import emit_creation
            emit_creation(str(out), kind="image")
        except Exception:
            pass
        return gc.ok(
            img=str(out),
            size_kb=round(out.stat().st_size / 1024, 1),
            model=model, seconds=round(time.time() - t0, 1),
            seed=seed, width=width, height=height,
            steps=actual_steps, guidance_scale=actual_guidance,
            img2img=bool(init_image), strength=strength if init_image else None,
        )
    except Exception as e:
        return gc.err("generation image: " + str(e)[:160])


def _fit_image(pil_img, width, height):
    """Redimensionne l'image source en conservant le ratio, au plus pres de width x height."""
    from PIL import Image
    w, h = pil_img.size
    ratio = min(width / w, height / h)
    nw = int(round(w * ratio / 8) * 8)
    nh = int(round(h * ratio / 8) * 8)
    nw = max(64, min(1024, nw))
    nh = max(64, min(1024, nh))
    return pil_img.resize((nw, nh), Image.LANCZOS)


def _venv_python() -> str:
    """Resout l'executable Python du venv complet (a torch/diffusers).

    Norme: aucun chemin dur -> via gaia_common (GAIA_BASE/.venv). Fallback sur
    sys.executable courant si introuvable.
    """
    try:
        import gaia_common as gc
        base = gc.cfg("GAIA_BASE", None) or str(Path(__file__).resolve().parent.parent)
        cand = Path(base) / ".venv" / "Scripts" / "python.exe"
        if cand.exists():
            return str(cand)
        cand2 = Path(base) / "venv" / "Scripts" / "python.exe"
        if cand2.exists():
            return str(cand2)
    except Exception:
        pass
    return sys.executable


def _generate_via_cli(**params):
    """Fallback EXE gelé: delegue la generation au venv Python complet (subprocess).

    Lance `python -m modules.image_gen_cli <json>` et renvoie son JSON
    (gc.ok/gc.err). Permet a l'EXE (sans diffusers) de generer quand meme.
    """
    import subprocess
    from pathlib import Path as _P
    cli = _P(__file__).resolve().parent / "image_gen_cli.py"
    py = _venv_python()
    payload = {k: v for k, v in params.items() if v is not None}
    try:
        proc = subprocess.run(
            [py, "-m", "modules.image_gen_cli", json.dumps(payload, ensure_ascii=False)],
            capture_output=True, text=True,
            cwd=str(_P(__file__).resolve().parent.parent),
            timeout=600,
        )
    except Exception as e:
        return gc.err("delegation image_gen_cli: " + str(e)[:160])
    if proc.returncode != 0 and not proc.stdout.strip():
        return gc.err("image_gen_cli exit %d: %s" % (proc.returncode, proc.stderr[:300]))
    try:
        return json.loads(proc.stdout.strip().splitlines()[-1])
    except Exception:
        return gc.err("reponse image_gen_cli illisible: " + proc.stdout[:200])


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