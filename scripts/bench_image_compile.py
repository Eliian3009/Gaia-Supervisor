"""bench_image_compile.py — Mesure le gain réel de torch.compile sur le pipe image.

Exécute le VRAI chemin de code (`gaia_dreams_image._get_pipe` -> `image_perf.apply_perf`),
pas une maquette. Une configuration par sous-processus : `torch.compile` et le pipe
sont mis en cache au niveau du process, on ne peut donc pas comparer deux modes
honnêtement dans le même interpréteur.

100 % offline : le modèle est résolu depuis le cache Hugging Face local si présent.

Usage :
    # matrice complète (défaut) : eager / auto / cudagraphs / eager-sans-slicing
    python scripts/bench_image_compile.py
    python scripts/bench_image_compile.py --steps 20 --runs 8

    # une seule configuration (utilisé en interne par la matrice)
    python scripts/bench_image_compile.py --single --compile auto --slicing auto

Sortie : tableau médianes + gain %, et JSON par configuration.
"""

import argparse
import glob
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for _p in (REPO, REPO / "core", REPO / "modules"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

DEFAULT_MODEL = "stabilityai/sd-turbo"

# (nom, GAIA_IMAGE_COMPILE, GAIA_IMAGE_SLICING)
MATRIX = [
    ("eager+slicing (historique)", "off", "on"),
    ("auto (nouveau defaut)", "auto", "auto"),
    ("compile=cudagraphs", "cudagraphs", "off"),
    ("eager sans slicing", "off", "off"),
]


def resolve_model(model_id: str) -> str:
    """Retourne un chemin de snapshot local si le modèle est en cache, sinon l'id."""
    hub = os.environ.get("HF_HOME") or os.path.expanduser("~/.cache/huggingface")
    hub = os.path.join(hub, "hub") if not hub.endswith("hub") else hub
    folder = "models--" + model_id.replace("/", "--")
    snaps = sorted(glob.glob(os.path.join(hub, folder, "snapshots", "*")))
    for s in snaps:
        if os.path.isfile(os.path.join(s, "model_index.json")):
            return s
    return model_id


def run_single(model: str, steps: int, runs: int, warmup: int) -> dict:
    """Charge le pipe via le vrai chemin Gaia et chronomètre `runs` générations."""
    import torch
    import gaia_dreams_image as gdi
    try:
        from modules.image_perf import status as perf_status
    except ImportError:
        from image_perf import status as perf_status

    resolved = resolve_model(model)
    t_load = time.time()
    pipe = gdi._get_pipe(resolved)
    t_load = time.time() - t_load
    try:
        pipe.set_progress_bar_config(disable=True)
    except Exception:
        pass

    def one(i):
        g = torch.Generator(device=gdi._device()).manual_seed(1000 + i)
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.time()
        with gdi._autocast():
            pipe(prompt="a glowing circuit tree, cinematic lighting",
                 num_inference_steps=steps, guidance_scale=0.0,
                 width=512, height=512, generator=g)
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        return time.time() - t0

    warm = [one(-1 - i) for i in range(warmup)]
    ts = [one(i) for i in range(runs)]
    return {
        "model": model, "steps": steps, "runs": [round(t, 4) for t in ts],
        "warmup": [round(t, 4) for t in warm],
        "median": round(statistics.median(ts), 4), "min": round(min(ts), 4),
        "load_s": round(t_load, 1), "perf": perf_status(),
    }


def child_env(compile_mode: str, slicing: str) -> dict:
    """Env du sous-processus : offline, chemins Gaia, PYTHONPATH propre."""
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)          # évite qu'un site-packages externe masque le venv
    env["PYTHONPATH"] = os.pathsep.join([str(REPO), str(REPO / "core"), str(REPO / "modules")])
    env["GAIA_IMAGE_COMPILE"] = compile_mode
    env["GAIA_IMAGE_SLICING"] = slicing
    env["TRANSFORMERS_OFFLINE"] = "1"
    return env


def main():
    ap = argparse.ArgumentParser(description="Bench torch.compile sur le pipe image Gaia")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--steps", type=int, default=1, help="num_inference_steps (1 = SD-Turbo)")
    ap.add_argument("--runs", type=int, default=6)
    ap.add_argument("--warmup", type=int, default=3)
    ap.add_argument("--single", action="store_true", help="mesure la config courante (env) seulement")
    ap.add_argument("--compile", default=None, help="off|auto|inductor|cudagraphs|max-autotune")
    ap.add_argument("--slicing", default=None, help="auto|on|off")
    args = ap.parse_args()

    if args.single:
        if args.compile:
            os.environ["GAIA_IMAGE_COMPILE"] = args.compile
        if args.slicing:
            os.environ["GAIA_IMAGE_SLICING"] = args.slicing
        res = run_single(args.model, args.steps, args.runs, args.warmup)
        print("BENCH_JSON " + json.dumps(res))
        return 0

    print("Bench torch.compile — pipe image Gaia (%s, steps=%d, runs=%d)"
          % (args.model, args.steps, args.runs))
    print("Resolution modele :", resolve_model(args.model))
    results = []
    for label, comp, slic in MATRIX:
        cmd = [sys.executable, str(Path(__file__).resolve()), "--single",
               "--model", args.model, "--steps", str(args.steps),
               "--runs", str(args.runs), "--warmup", str(args.warmup),
               "--compile", comp, "--slicing", slic]
        print("\n>>> %-30s (compile=%s slicing=%s)" % (label, comp, slic), flush=True)
        proc = subprocess.run(cmd, env=child_env(comp, slic), capture_output=True, text=True)
        line = next((l for l in proc.stdout.splitlines() if l.startswith("BENCH_JSON ")), None)
        if not line:
            tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-3:]
            print("    ECHEC :", " | ".join(tail))
            results.append((label, None))
            continue
        data = json.loads(line[len("BENCH_JSON "):])
        p = data.get("perf", {})
        print("    median=%.3fs min=%.3fs load=%.1fs compile=%s slicing=%s"
              % (data["median"], data["min"], data["load_s"],
                 (p.get("compile") or {}).get("backend"), (p.get("slicing") or {}).get("enabled")))
        print("    raison compile :", (p.get("compile") or {}).get("reason"))
        results.append((label, data))

    base = next((d["median"] for lbl, d in results if d and lbl.startswith("eager+slicing")), None)
    print("\n=== SYNTHESE (steps=%d, mediane sur %d runs) ===" % (args.steps, args.runs))
    for label, d in results:
        if not d:
            print("%-30s : ECHEC" % label)
            continue
        gain = "" if not base else "  gain=%+.1f%%" % (100 * (base - d["median"]) / base)
        print("%-30s : %.3fs%s" % (label, d["median"], gain))
    print("\nReference baseline = 'eager+slicing (historique)'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
