"""image_quality.py — Couche qualité pour la génération d'images (Trust=0, offline-safe).

Centralise les techniques d'amélioration de la QUALITE issues des inspirations
GitHub/Hugging Face (A1111, Forge, Fooocus, LCM) :

  1. ENRICHISSEMENT DE PROMPT via le LLM local (huihui-4:8b sur Ollama) :
     un prompt court ("un chat") devient un prompt riche et détaillé
     (style, lumière, optique, mood, composition) -> rendu nettement meilleur.
     Fallback offline : le prompt brut est conservé si Ollama indisponible.

  2. NEGATIVE PROMPT PAR DEFAUT : anti-défauts (doigts, déformations, flou,
     watermark, textes parasite) — standard A1111/Forge.

  3. PRESETS DE STYLES (Fooocus-like) : chaque preset = suffixe de prompt
     + réglages steps/guidance optimaux pour un rendu cohérent et pro.

  4. SEED LOCK / VARIANTE : helper pour régénérer une variante (même prompt,
     seed différent) ou figer un seed (reproductibilité, A1111).

Le module est 100% gracieux : aucune dépendance bloquante. Si le LLM ou Ollama
n'est pas joignable, on retombe sur le prompt brut + neg défaut.

Usage depuis image_gen.generate() :
    from modules.image_quality import enrich_prompt, to_prompt
"""

import os
import re

# ---------- 1) NEGATIVE PROMPT PAR DEFAUT (inspiré A1111/Forge) ----------
NEG_DEFAULT = (
    "extra digits, fewer digits, missing fingers, too many fingers, mutated hands, "
    "bad anatomy, deformed, disfigured, croppa, lowres, blurry, out of focus, "
    "oversaturated, washed out, jpeg artifacts, watermark, signature, text, "
    "typographic, ugly, duplicate, morbid, mutilated, poorly drawn, worst quality, "
    "low quality, normal quality, film grain, chromatic aberration"
)

# ---------- 2) PRESETS DE STYLES (inspiré Fooocus / Midjourney-like) ----------
# Chaque preset : suffixe ajouté au prompt + steps/guidance recommandés.
PRESETS = {
    "cinema": {
        "label": "Cinéma",
        "suffix": "cinematic film still, dramatic lighting, shallow depth of field, "
                  "35mm lens, anamorphic, film grain, color graded, volumetric light, "
                  "hyperdetailed, photorealistic",
        "steps": 28, "guidance": 8.5,
    },
    "photo": {
        "label": "Photo",
        "suffix": "professional photography, natural lighting, sharp focus, "
                  "high resolution, dslr, 85mm, bokeh, true to life, crisp details",
        "steps": 25, "guidance": 7.5,
    },
    "oneirique": {
        "label": "Onirique",
        "suffix": "oneiric surreal dream illustration, soft glow, ethereal, "
                  "floating particles, pastel haze, magical realism, intricate, "
                  "otherworldly atmosphere",
        "steps": 30, "guidance": 7.0,
    },
    "esquisse": {
        "label": "Esquisse",
        "suffix": "concept art sketch, pencil and ink, loose strokes, hand-drawn, "
                  "expressive linework, minimal color, artstation trending",
        "steps": 20, "guidance": 9.0,
    },
    "render3d": {
        "label": "3D Render",
        "suffix": "octane render, unreal engine 5, subsurface scattering, "
                  "ray tracing, studio lighting, physically based rendering, "
                  "8k, high fidelity, smooth surfaces",
        "steps": 30, "guidance": 6.5,
    },
}


def apply_preset(preset: str, steps=None, guidance=None):
    """Retourne (steps, guidance) effectifs selon le preset demandé.

    Args:
        preset: clé de PRESETS (ou None)
        steps, guidance: valeurs explicites (prioritaires si fournies)
    Returns:
        (steps, guidance) int/float
    """
    p = PRESETS.get(preset) if preset else None
    out_steps = steps if steps is not None else (p["steps"] if p else 25)
    out_guid = guidance if guidance is not None else (p["guidance"] if p else 7.5)
    return out_steps, out_guid


# ---------- 3) ENRICHISSEMENT DE PROMPT (LLM local Ollama) ----------
# Prompt système pour le LLM : réécrire en prompt diffusion riche (anglais,
# termes compatibles SD). On reste bref pour ne pas saturer le contexte.
_SYSTEM = (
    "You are an expert Stable Diffusion prompt engineer. Rewrite the user's short "
    "idea into a single rich, detailed English prompt (max 70 words) for an image "
    "diffusion model. Add: subject details, environment, lighting, camera/lens, "
    "mood, style, and quality boosters (sharp, 8k, highly detailed). No explanations, "
    "no quotes, output only the prompt."
)


def enrich_prompt(text: str, model: str = "huihui_ai/huihui-4:8b", timeout: int = 25):
    """Enrichit un prompt court via le LLM local (Ollama). Gracieux.

    Args:
        text: prompt utilisateur (fr ou en)
        model: nom du modele Ollama (defaut huihui-4:8b)
        timeout: secondes max d'attente
    Returns:
        str — prompt enrichi (ou text brut si LLM indisponible)
    """
    text = (text or "").strip()
    if not text:
        return text
    try:
        import requests
        host = _ollama_host()
        payload = {
            "model": model,
            "prompt": text,
            "system": _SYSTEM,
            "stream": False,
            "options": {"temperature": 0.7, "num_predict": 120},
        }
        r = requests.post(f"{host}/api/generate", json=payload, timeout=timeout)
        if r.status_code == 200:
            data = r.json()
            out = (data.get("response") or "").strip()
            out = _clean(out)
            # Si le LLM a rendu vide ou trop court, on garde le brut
            if len(out) >= 8:
                return out
        return text
    except Exception:
        # Offline / Ollama down : on garde le prompt brut (aucune regression)
        return text


def _ollama_host() -> str:
    """Résout l'hôte Ollama depuis l'env (norme Gaia), defaut 127.0.0.1:11434."""
    raw = os.environ.get("OLLAMA_HOST", "127.0.0.1:11434")
    raw = raw.replace("http://", "").replace("https://", "")
    if ":" not in raw:
        raw = f"{raw}:11434"
    host, port = raw.split(":", 1)
    if host in ("0.0.0.0",):
        host = "127.0.0.1"
    return f"http://{host}:{port}"


def _clean(s: str) -> str:
    """Nettoie la sortie LLM (enlève quotes, préfixes, retours)."""
    s = s.strip().strip('"').strip("'").strip()
    s = re.sub(r"^(prompt\s*[:\-]\s*)", "", s, flags=re.I)
    s = re.sub(r"\s+", " ", s)
    return s[:400]


# ---------- 4) SEED LOCK / VARIANTE (inspiré A1111) ----------
def variante_seed(seed: int, delta: int = None):
    """Retourne un nouveau seed pour une variante (même prompt, seed différent).

    Args:
        seed: seed de base
        delta: offset (None = aleatoire)
    Returns:
        int — nouveau seed
    """
    import random
    if delta is not None:
        return (seed + delta) % 2147483647
    return random.randint(0, 2147483647)


# ---------- FINALISATEUR : assemble prompt + neg + params (backend qualité) ----------
def to_prompt(text: str, preset: str = None, enrich: bool = True,
              neg: str = None, seed: int = None):
    """Assemble le prompt final (positif + neg) consommé par image_gen.generate().

    Enrichit le prompt via le LLM local (gracieux — fallback brut si Ollama
    indisponible), ajoute le suffixe du preset de style, et renvoie le tout avec
    le negative prompt et les réglages steps/guidance. 100% offline-safe : aucune
    dépendance bloquante, aucune exception n'echec a l'appelant.

    Args:
        text: prompt utilisateur (fr ou en)
        preset: clé de PRESETS (cinema/photo/oneirique/esquisse/render3D) ou None
        enrich: si True, enrichit via enrich_prompt (gracieux)
        neg: negative prompt (defaut NEG_DEFAULT)
        seed: seed optionnel figé pour reproductibilite A1111
    Returns:
        dict {prompt, negative_prompt, steps, guidance, seed}
    """
    try:
        base = enrich_prompt(text) if enrich else (text or "")
    except Exception:
        base = text or ""
    suffix = PRESETS.get(preset, {}).get("suffix", "") if preset else ""
    positive = ", ".join(p for p in (base, suffix) if p)
    steps, guidance = apply_preset(preset)
    return {
        "prompt": positive,
        "negative_prompt": neg or NEG_DEFAULT,
        "steps": steps,
        "guidance": guidance,
        "seed": seed,
    }


if __name__ == "__main__":
    import sys
    t = sys.argv[1] if len(sys.argv) > 1 else "un chat sur une chaise"
    print("BRUT   :", t)
    print("ENRICHI :", enrich_prompt(t))
    print("NEG     :", NEG_DEFAULT[:60], "...")
    print("PRESETS :", list(PRESETS.keys()))
