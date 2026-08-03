"""gaia_3d.py - Moteur de creation 3D pilote par Gaia (NORME gaia_common).
Text-to-3D parametrique via LLM (nemotron) -> SPEC JSON (forme/percages) ->
construction CADVAUQE par Gaia (build_from_spec) -> execution SANDBOXEE
(subprocess isole, daemon CAD chaud) -> STL.

Trust=0 : le LLM produit un JSON structure (facile a valider), JAMAIS du code
CAD brut. Gaia traduit le JSON en CadQuery avec une API minimale et sure.
Sortie : GAIA_BASE/models/<nom>.stl (imprimable).
"""
import sys, os, json, subprocess, tempfile, time, threading
from pathlib import Path
import gaia_common as gc


def _models_dir() -> Path:
    base = Path(os.environ.get("GAIA_BASE") or gc.cfg("base") or getattr(gc, "GAIA_BASE", "."))
    d = base / "models"
    d.mkdir(parents=True, exist_ok=True)
    return d


MODELS_DIR = _models_dir()

# prompt strict : nemotron decrit la piece en JSON structure (PAS du code CAD)
_SYSTEM = (
    "Tu es un generateur de pieces 3D pour impression. "
    "Reponds UNIQUEMENT par un objet JSON (sans markdown). Schema: {\n"
    '  "shape": "box" | "cylinder" | "sphere",\n'
    '  "size": [x, y, z]           # pour box: largeur, profondeur, hauteur (mm)\n'
    '  "radius": R, "height": H    # pour cylinder/sphere\n'
    '  "holes": [{"pos": [x,y,z], "diameter": D}]   # percages traversants\n'
    '  "fillet": 0,                # arrondi des aretes (0 = aucun)\n'
    '  "notes": "..."\n'
    "}\n"
    "Contraintes: dimensions en mm, holes pos sont les centres (sur la face haute). "
    "Pas de code, PAS de texte hors JSON."
)

# daemon CAD : execute build_from_spec(json) et ecrit STL + diag
_DAEMON = r'''
import sys, json
import cadquery as cq
import trimesh, numpy as np
sys.stdout.write("READY\n"); sys.stdout.flush()

def build_from_spec(spec):
    """Construit un objet CadQuery a partir d'un spec JSON valide (API minimale)."""
    shape = spec.get("shape", "box")
    if shape == "box":
        x, y, z = spec.get("size", [40, 20, 10])
        r = cq.Workplane("XY").box(float(x), float(y), float(z))
    elif shape == "cylinder":
        r = cq.Workplane("XY").cylinder(float(spec.get("radius", 10)), float(spec.get("height", 20)))
    elif shape == "sphere":
        r = cq.Workplane("XY").sphere(float(spec.get("radius", 10)))
    else:
        raise ValueError("shape inconnu: %s" % shape)
    fl = float(spec.get("fillet", 0) or 0)
    if fl > 0:
        try: r = r.edges("|Z").fillet(fl)
        except Exception: pass
    for h in spec.get("holes", []) or []:
        d = float(h.get("diameter", 5))
        pos = h.get("pos", [0, 0, 0])
        z = float(pos[2]) if len(pos) > 2 else 0.0
        try:
            r = r.faces(">Z").workplane(offset=z).hole(d)
        except Exception:
            r = r.faces(">Z").hole(d)
    return r

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        job = json.loads(line)
        spec = json.loads(job["spec"])
        result = build_from_spec(spec)
        out = job["out"]
        cq.exporters.export(result, out)
        try:
            m = trimesh.load(out)
            diag = {"ok": True, "volume": float(m.volume), "verts": int(m.vertices.shape[0])}
        except Exception as e:
            diag = {"ok": True, "volume": -1, "note": str(e)[:80]}
        sys.stdout.write(json.dumps(diag) + "\n"); sys.stdout.flush()
    except Exception as e:
        sys.stdout.write(json.dumps({"ok": False, "error": str(e)[:160]}) + "\n"); sys.stdout.flush()

def build_from_spec(spec):
    """Construit un objet CadQuery a partir d'un spec JSON valide (API minimale)."""
    shape = spec.get("shape", "box")
    if shape == "box":
        x, y, z = spec.get("size", [40, 20, 10])
        r = cq.Workplane("XY").box(float(x), float(y), float(z))
    elif shape == "cylinder":
        r = cq.Workplane("XY").cylinder(float(spec.get("radius", 10)), float(spec.get("height", 20)))
    elif shape == "sphere":
        r = cq.Workplane("XY").sphere(float(spec.get("radius", 10)))
    else:
        raise ValueError("shape inconnu: %s" % shape)
    fl = float(spec.get("fillet", 0) or 0)
    if fl > 0:
        try: r = r.edges("|Z").fillet(fl)
        except Exception: pass
    for h in spec.get("holes", []) or []:
        d = float(h.get("diameter", 5))
        pos = h.get("pos", [0, 0, 0])
        z = float(pos[2]) if len(pos) > 2 else 0.0
        try:
            r = r.faces(">Z").workplane(offset=z).hole(d)
        except Exception:
            r = r.faces(">Z").hole(d)
    return r
'''

_LOCK = threading.Lock()
_DAEMON_PROC = None


def _get_daemon():
    """Demarre (ou reutilise) le daemon CAD chaud. OCC charge une seule fois."""
    global _DAEMON_PROC
    with _LOCK:
        if _DAEMON_PROC is not None and _DAEMON_PROC.poll() is None:
            return _DAEMON_PROC
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(_DAEMON)
            wp = f.name
        p = subprocess.Popen(
            [sys.executable, wp],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, cwd=str(_models_dir()),
            bufsize=1,
        )
        ready = p.stdout.readline().strip()
        if ready != "READY":
            err = p.stderr.read(2000)
            raise RuntimeError("daemon CAD: " + (ready or err)[:160])
        _DAEMON_PROC = p
        try: os.unlink(wp)
        except Exception: pass
        return p


def _extract_json(text: str) -> dict:
    """Recupere un dict JSON depuis la reponse LLM (tolere du texte autour)."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"): text = text[4:]
    # cherche le 1er { ... dernier }
    a, b = text.find("{"), text.rfind("}")
    if a >= 0 and b > a:
        text = text[a:b+1]
    return json.loads(text)


def object_status() -> dict:
    """État deps pour génération d'objets STL (sans lancer le daemon)."""
    info = {
        "ok": True,
        "cadquery": False,
        "trimesh": False,
        "ollama": False,
        "models_dir": str(_models_dir()),
    }
    try:
        import cadquery  # noqa: F401

        info["cadquery"] = True
    except Exception as e:
        info["ok"] = False
        info["error_cadquery"] = str(e)[:100]
    try:
        import trimesh  # noqa: F401

        info["trimesh"] = True
    except Exception as e:
        info["ok"] = False
        info["error_trimesh"] = str(e)[:100]
    try:
        import urllib.request

        base = gc.cfg("ollama_base", "http://127.0.0.1:11434").rstrip("/")
        urllib.request.urlopen(f"{base}/api/tags", timeout=1.5)
        info["ollama"] = True
    except Exception:
        info["ollama"] = False
    return info


def generate_from_spec(spec: dict, name: str = None):
    """Génère un STL depuis un spec JSON (sans LLM) — pour benches / Trust=0."""
    if not isinstance(spec, dict) or "shape" not in spec:
        return gc.err("spec invalide (shape requis)", code="bad_spec")
    name = name or ("piece_%d" % (int(time.time()) % 100000))
    stl = _models_dir() / f"{name}.stl"
    t0 = time.time()
    try:
        d = _run_cad(spec, stl)
    except Exception as e:
        return gc.err(("CAD: " + str(e))[:160], code="cad_fail")
    if d.get("ok"):
        return gc.ok(
            name=name,
            stl=str(stl),
            size_kb=round(stl.stat().st_size / 1024, 1) if stl.exists() else 0,
            volume=d.get("volume"),
            verts=d.get("verts"),
            spec=spec,
            seconds=round(time.time() - t0, 2),
            path="spec",
        )
    return gc.err("CAD: " + str(d.get("error", "echec"))[:160], code="cad_fail")


def generate(prompt: str, name: str = None, model: str = None):
    """Genere une piece 3D a partir d'un prompt texte. Retourne dict NORME."""
    try:
        messages = [
            {"role": "system", "content": _SYSTEM},
            {"role": "user", "content": prompt},
        ]
        raw = gc.ollama_chat(messages, model=model or gc.cfg("chat_model"), timeout=180)
        try:
            spec = _extract_json(raw)
        except Exception as e:
            return gc.err("spec JSON invalide: " + str(e)[:120])
        name = name or ("piece_%d" % (int(time.time()) % 100000))
        stl = _models_dir() / f"{name}.stl"
        d = _run_cad(spec, stl)
        if d.get("ok"):
            return gc.ok(
                name=name,
                stl=str(stl),
                size_kb=round(stl.stat().st_size / 1024, 1),
                volume=d.get("volume"),
                verts=d.get("verts"),
                prompt=prompt[:200],
                spec=spec,
                path="llm",
            )
        return gc.err("CAD: " + str(d.get("error", "echec"))[:160])
    except Exception as e:
        return gc.err(f"3d: {str(e)[:160]}")


def _run_cad(spec: dict, stl: Path) -> dict:
    """Execute build_from_spec via le daemon chaud. Retourne {ok, volume, verts, error}."""
    try:
        p = _get_daemon()
        job = json.dumps({"spec": json.dumps(spec), "out": str(stl)})
        p.stdin.write(job + "\n")
        p.stdin.flush()
        diag_line = p.stdout.readline().strip()
        if not diag_line:
            return {"ok": False, "error": "daemon CAD ferme"}
        diag = json.loads(diag_line)
        if not diag.get("ok") or not stl.exists() or stl.stat().st_size < 100:
            return {"ok": False, "error": diag.get("error", "STL non genere")}
        return diag
    except Exception as e:
        return {"ok": False, "error": str(e)[:160]}


def list_models():
    try:
        files = sorted(_models_dir().glob("*.stl"), key=lambda p: p.stat().st_mtime, reverse=True)
        return gc.ok(
            models=[
                {"name": p.stem, "stl": str(p), "size_kb": round(p.stat().st_size / 1024, 1)}
                for p in files
            ]
        )
    except Exception as e:
        return gc.err(str(e)[:120])


if __name__ == "__main__":
    print(object_status())
    d = generate_from_spec(
        {"shape": "box", "size": [40, 20, 10], "holes": [], "fillet": 0},
        name="bench_box",
    )
    gc.log_event("auto", json.dumps(d, indent=2, ensure_ascii=False), "info")
