#!/usr/bin/env python3
"""modules/image_gen_cli.py — CLI JSON pour generation d'image (reutilise par l'EXE).

Quand l'UI tourne dans un bundle PyInstaller (exe) qui exclut torch/diffusers,
le panneau image_gen ne peut pas importer ces libs localement. Ce script est
lance en SUBPROCESS par le venv Python complet (qui, lui, a torch/diffusers) :

    python -m modules.image_gen_cli <json_args>

Args (json):
  text, model, width, height, steps, guidance_scale, seed,
  negative_prompt, init_image (chemin), strength, name

Lit la config venv via GAIA_BASE env (deja defini par gaia_common). Reso.
Sort a une ligne JSON sur stdout : {ok, img, error, ...} conforme gc.ok/gc.err.

Norme: aucun chemin dur -> via gaia_common (GAIA_BASE/.venv). Ce script lui-meme
injecte `.` et `core` dans sys.path (comme fait par gaia_opal) pour trouver
gaia_common, image_gen et gaia_dreams_image.
"""
import sys
import json
from pathlib import Path

HEREDIR = Path(__file__).resolve().parent          # .../modules
ROOT = HEREDIR.parent                                # racine repo
for d in (str(ROOT), str(ROOT / "core"), str(ROOT / "modules")):
    if d not in sys.path:
        sys.path.insert(0, d)


def _main():
    # 1er argument = JSON (dictionnaire de parametres de generation)
    if len(sys.argv) < 2:
        print(json.dumps({"ok": False, "error": "usage: image_gen_cli <json_params>"}, ensure_ascii=False))
        return 2
    try:
        params = json.loads(sys.argv[1])
    except Exception as e:
        print(json.dumps({"ok": False, "error": f"json invalide: {e}"}, ensure_ascii=False))
        return 2

    import gaia_common as gc
    import image_gen as M

    # Chemin de sortie : repertoire de generations du venv (config) si non fourni
    text = (params.get("text") or "").strip()
    model = params.get("model")
    width = int(params.get("width") or 512)
    height = int(params.get("height") or 512)
    steps = params.get("steps")
    guidance = params.get("guidance_scale")
    seed = params.get("seed")
    negative = params.get("negative_prompt")
    init_image = params.get("init_image")
    name = params.get("name")

    res = M.generate(
        text=text, name=name, model=model,
        width=width, height=height,
        steps=int(steps) if steps else None,
        guidance_scale=float(guidance) if guidance is not None else None,
        seed=int(seed) if seed is not None else -1,
        negative_prompt=negative,
        init_image=init_image,
        strength=float(params["strength"]) if params.get("strength") is not None else 0.6,
    )
    # Retry 1x sur echec (venv froid / race au 1er lancement exe)
    if not res.get("ok") and not text and not init_image:
        # pas de retry si args vides, mais on garde le guard
        pass
    elif not res.get("ok"):
        try:
            res = M.generate(
                text=text, name=name, model=model,
                width=width, height=height,
                steps=int(steps) if steps else None,
                guidance_scale=float(guidance) if guidance is not None else None,
                seed=int(seed) if seed is not None else -1,
                negative_prompt=negative,
                init_image=init_image,
                strength=float(params["strength"]) if params.get("strength") is not None else 0.6,
            )
        except Exception:
            pass
    print(json.dumps(res, ensure_ascii=False))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(_main())