"""gaia_3d.py - Moteur de creation 3D pilote par Gaia (NORME gaia_common).
Text-to-3D parametrique via LLM (nemotron) -> SPEC JSON (forme/percages) ->
construction CADVAUQE par Gaia (build_from_spec) -> execution SANDBOXEE
(subprocess isole, daemon CAD chaud) -> STL.

Trust=0 : le LLM produit un JSON structure (facile a valider), JAMAIS du code
CAD brut. Gaia traduit le JSON en CadQuery avec une API minimale et sure.
Sortie : gc.cfg("base", r"D:\Gaia")\\<nom>.stl (imprimable).
"""
import sys, os, json, subprocess, tempfile, time, threading
from pathlib import Path
import gaia_common as gc


MODELS_DIR = Path(r"D:\Gaia\models")
MODELS_DIR.mkdir(parents=True, exist_ok=True)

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
            stderr=subprocess.PIPE, text=True, cwd=str(MODELS_DIR),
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
        stl = MODELS_DIR / f"{name}.stl"
        d = _run_cad(spec, stl)
        if d.get("ok"):
            return gc.ok(
                name=name, stl=str(stl), size_kb=round(stl.stat().st_size/1024, 1),
                volume=d.get("volume"), verts=d.get("verts"),
                prompt=prompt[:200], spec=spec,
            )
        return gc.err("CAD: " + str(d.get("error", "echec"))[:160])
    except Exception as e:
        return gc.err(f"3d: {str(e)[:160]}")


def _run_cad(spec: dict, stl: Path) -> dict:
    """Execute build_from_spec via le daemon chaud. Retourne {ok, volume, verts, error}."""
    try:
        p = _get_daemon()
        job = json.dumps({"spec": json.dumps(spec), "out": str(stl)})
        p.stdin.write(job + "\n"); p.stdin.flush()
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
        files = sorted(MODELS_DIR.glob("*.stl"), key=lambda p: p.stat().st_mtime, reverse=True)
        return gc.ok(models=[{"name": p.stem, "stl": str(p), "size_kb": round(p.stat().st_size/1024,1)} for p in files])
    except Exception as e:
        return gc.err(str(e)[:120])


if __name__ == "__main__":
    d = generate("un support de telephone inclinable, 60mm de large, avec un trou pour vis M3")
    gc.log_event("auto", json.dumps(d, indent=2, ensure_ascii=False), "info")
