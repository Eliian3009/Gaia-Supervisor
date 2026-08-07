"""image_perf.py — Accélération du pipe image (torch.compile + politique VRAM).

Norme Gaia : offline-safe, Trust=0, jamais bloquant. Si torch/CUDA/backend
manquent, on retombe silencieusement sur le mode eager (aucun crash).

Deux leviers, tous deux MESURÉS (voir `docs/BENCH-TORCH-COMPILE.md`) :

  1. torch.compile sur l'UNet (le composant qui domine le temps de diffusion).
     Le backend n'est JAMAIS choisi à l'aveugle : on le SONDE réellement
     (compilation + exécution d'un mini-réseau) avant de l'appliquer au pipe.
     - `inductor` : le seul backend qui accélère réellement, mais il exige
       Triton (absent des installs Windows torch<2.7) -> sondé, pas supposé.
     - `cudagraphs` : disponible partout, mais MESURÉ PLUS LENT sur le pipe SD
       (-5 % à 1 step, -21 % à 20 steps sur RTX 4070 Ti). Donc jamais activé
       en mode `auto` : uniquement si l'utilisateur le force explicitement.

  2. Attention slicing : économise la VRAM mais coûte ~13 % de vitesse. Sur une
     carte ≥ 8 Gio (4070 Ti = 12 Gio) en 512x512, c'est inutile -> désactivé en
     mode `auto`, conservé sur les petites cartes / CPU.

Configuration (env prioritaire, sinon gaia.json via gaia_common) :
    GAIA_IMAGE_COMPILE / cfg("image_compile") : auto | off | inductor | cudagraphs | max-autotune
    GAIA_IMAGE_SLICING / cfg("image_slicing") : auto | on | off

Usage (déjà câblé dans gaia_dreams_image._load_pipe) :
    from modules.image_perf import apply_perf
    info = apply_perf(pipe)   # -> {"compile": {...}, "slicing": {...}}
    from modules.image_perf import status
    status()                  # -> dernier état appliqué (pour l'UI / le bench)
"""

import os

try:
    import gaia_common as gc
except Exception:  # pragma: no cover - gaia_common toujours présent en prod
    gc = None

# Seuil VRAM au-delà duquel l'attention slicing ne sert plus (Gio)
VRAM_NO_SLICING_GIB = 8.0

# Backends jugés bénéfiques en mode "auto" (mesure à l'appui)
AUTO_BACKENDS = ("inductor",)

# Backends acceptés si forcés explicitement par l'utilisateur
KNOWN_BACKENDS = ("inductor", "cudagraphs", "max-autotune")

_PROBE_CACHE = {}
_LAST_STATUS = {"compile": {"active": False, "reason": "pipe non chargé"},
                "slicing": {"enabled": None, "reason": "pipe non chargé"}}


def _cfg(key, default):
    """Lit env GAIA_<KEY> puis gaia.json, sinon default. Jamais bloquant."""
    val = os.environ.get("GAIA_" + key.upper())
    if val:
        return val.strip().lower()
    if gc is not None:
        try:
            v = gc.cfg(key.lower())
            if v:
                return str(v).strip().lower()
        except Exception:
            pass
    return default


def _device():
    try:
        import torch
        return "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        return "cpu"


def _vram_gib():
    """VRAM totale du GPU 0 en Gio, 0.0 si indisponible."""
    try:
        import torch
        if not torch.cuda.is_available():
            return 0.0
        return torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
    except Exception:
        return 0.0


def probe_backend(backend: str) -> tuple:
    """Sonde RÉELLEMENT un backend torch.compile (compile + exécute un mini-réseau).

    Retourne (ok: bool, detail: str). Résultat mis en cache par backend :
    la sonde ne coûte qu'une fois par process.
    """
    if backend in _PROBE_CACHE:
        return _PROBE_CACHE[backend]
    try:
        import torch
    except Exception as e:
        res = (False, "torch indisponible: %s" % str(e)[:80])
        _PROBE_CACHE[backend] = res
        return res
    if _device() != "cuda":
        res = (False, "pas de GPU CUDA (compile sans intérêt sur CPU)")
        _PROBE_CACHE[backend] = res
        return res
    try:
        net = torch.nn.Sequential(
            torch.nn.Conv2d(4, 16, 3, padding=1),
            torch.nn.SiLU(),
            torch.nn.Conv2d(16, 4, 3, padding=1),
        ).cuda().half()
        x = torch.randn(1, 4, 32, 32, device="cuda", dtype=torch.float16)
        try:
            torch._dynamo.reset()
        except Exception:
            pass
        kwargs = {"mode": "max-autotune"} if backend == "max-autotune" else {"backend": backend}
        compiled = torch.compile(net, **kwargs)
        out = compiled(x)          # la compilation est paresseuse : il FAUT exécuter
        torch.cuda.synchronize()
        ok = tuple(out.shape) == (1, 4, 32, 32)
        res = (ok, "sonde OK" if ok else "sortie inattendue")
    except Exception as e:
        res = (False, "%s: %s" % (type(e).__name__, str(e)[:120]))
    finally:
        try:
            torch._dynamo.reset()
        except Exception:
            pass
    _PROBE_CACHE[backend] = res
    return res


def compile_pipe(pipe) -> dict:
    """Applique torch.compile à l'UNet du pipe selon la politique configurée.

    Retourne {"active": bool, "backend": str|None, "reason": str}.
    Ne lève jamais : en cas d'échec le pipe reste utilisable en eager.
    """
    mode = _cfg("image_compile", "auto")
    if mode in ("off", "0", "false", "no"):
        return {"active": False, "backend": None, "reason": "désactivé (image_compile=off)"}

    if mode == "auto":
        candidates = AUTO_BACKENDS
    elif mode in KNOWN_BACKENDS:
        candidates = (mode,)
    else:
        return {"active": False, "backend": None,
                "reason": "backend inconnu: %s (attendu: %s)" % (mode, "|".join(("auto", "off") + KNOWN_BACKENDS))}

    unet = getattr(pipe, "unet", None)
    if unet is None:
        return {"active": False, "backend": None, "reason": "pipe sans UNet"}

    tried = []
    for backend in candidates:
        ok, detail = probe_backend(backend)
        if not ok:
            tried.append("%s (%s)" % (backend, detail))
            continue
        try:
            import torch
            kwargs = {"mode": "max-autotune"} if backend == "max-autotune" else {"backend": backend}
            pipe.unet = torch.compile(unet, **kwargs)
            return {"active": True, "backend": backend,
                    "reason": "compilé (1re génération plus lente : warmup)"}
        except Exception as e:
            tried.append("%s (%s: %s)" % (backend, type(e).__name__, str(e)[:80]))

    reason = "aucun backend utilisable: " + "; ".join(tried) if tried else "aucun backend candidat"
    if mode == "auto":
        reason += " — cudagraphs volontairement exclu de auto (mesuré plus lent, cf docs/BENCH-TORCH-COMPILE.md)"
    return {"active": False, "backend": None, "reason": reason}


def apply_slicing(pipe) -> dict:
    """Active/désactive l'attention slicing selon la VRAM disponible.

    Retourne {"enabled": bool|None, "reason": str}. Ne lève jamais.
    """
    pref = _cfg("image_slicing", "auto")
    vram = _vram_gib()
    if pref in ("on", "1", "true", "yes"):
        want, why = True, "forcé (image_slicing=on)"
    elif pref in ("off", "0", "false", "no"):
        want, why = False, "forcé (image_slicing=off)"
    else:
        want = vram < VRAM_NO_SLICING_GIB
        why = ("VRAM %.1f Gio < %.0f Gio -> slicing conservé" % (vram, VRAM_NO_SLICING_GIB)) if want \
            else ("VRAM %.1f Gio >= %.0f Gio -> slicing inutile (~13%% plus rapide)" % (vram, VRAM_NO_SLICING_GIB))
    try:
        if want:
            pipe.enable_attention_slicing()
        else:
            pipe.disable_attention_slicing()
        return {"enabled": want, "reason": why}
    except Exception as e:
        return {"enabled": None, "reason": "non applicable: %s" % str(e)[:80]}


def _store(info: dict) -> None:
    """Mémorise l'état appliqué.

    Le module peut être importé sous deux noms (`modules.image_perf` depuis
    l'app, `image_perf` quand `modules/` est directement dans sys.path) : ce
    sont alors DEUX objets module distincts, avec chacun son `_LAST_STATUS`.
    On partage donc l'état via l'instance unique de `gaia_common` pour que
    `status()` renvoie la même chose quel que soit le chemin d'import.
    """
    global _LAST_STATUS
    _LAST_STATUS = info
    if gc is not None:
        try:
            setattr(gc, "_GAIA_IMAGE_PERF", info)
        except Exception:
            pass


def apply_perf(pipe) -> dict:
    """Applique tous les leviers de perf au pipe. Point d'entrée unique."""
    info = {
        "device": _device(),
        "vram_gib": round(_vram_gib(), 1),
        "slicing": apply_slicing(pipe),
        "compile": compile_pipe(pipe),
    }
    _store(info)
    if gc is not None:
        try:
            gc.log_event("image_perf",
                         "compile=%s slicing=%s (%s)" % (info["compile"].get("backend"),
                                                         info["slicing"].get("enabled"),
                                                         info["compile"].get("reason")),
                         "info")
        except Exception:
            pass
    return info


def status() -> dict:
    """Dernier état d'accélération appliqué (pour l'UI et le bench)."""
    if gc is not None:
        shared = getattr(gc, "_GAIA_IMAGE_PERF", None)
        if isinstance(shared, dict):
            return dict(shared)
    return dict(_LAST_STATUS)


if __name__ == "__main__":
    print("device      :", _device())
    print("VRAM (Gio)  :", round(_vram_gib(), 1))
    print("image_compile:", _cfg("image_compile", "auto"), "| image_slicing:", _cfg("image_slicing", "auto"))
    for b in KNOWN_BACKENDS:
        print("  sonde %-12s -> %s" % (b, probe_backend(b)))
