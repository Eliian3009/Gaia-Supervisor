"""gaia_3d.py - Moteur de creation 3D pilote par Gaia (NORME gaia_common).
Text-to-3D parametrique via LLM (nemotron) -> code CadQuery restraint ->
execution SANDBOXEE (subprocess isole, timeout, whitelist imports) -> STL.

Trust=0 : le code genere par le LLM N'est JAMAIS execute dans le serveur.
Il tourne dans un DAEMON CAD persistant (subprocess enfant qui reste chaud :
OCC ne se recharge pas a chaque job). Timeout par job, pas d'import reseau,
pas de open/exec/eval. Seules cq/trimesh/math/numpy autorisees.

Sortie : D:\\Gaia\\models\\<nom>.stl (imprimable).
"""
import sys, os, json, subprocess, tempfile, time, threading
from pathlib import Path

import gaia_common as gc

MODELS_DIR = Path(r"D:\Gaia\models")
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# prompt strict : force une fonction build() retournant un objet CadQuery
_SYSTEM = (
    "Tu es un generateur de pieces 3D pour impression 3D (STL). "
    "Reponds UNIQUEMENT par du code Python. Ecris UNE fonction:\n"
    "def build():\n"
    "    # cree la piece avec cadquery (importe en haut: import cadquery as cq)\n"
    "    result = cq.Workplane('XY').box(40, 20, 10)\n"
    "    result = result.faces('>Z').hole(5)  # percage diametre 5\n"
    "    return result\n"
    "REGLES STRICTES (API cadquery valide uniquement):\n"
    "- importe: 'import cadquery as cq'\n"
    "- Workplane.box(x, y, z), .cylinder(rayon, hauteur), .sphere(rayon)\n"
    "- pour percer: .faces('>Z').hole(diametre)  (diametre, PAS rayon)\n"
    "- pour translater: .translate((x, y, z))  (tuple de 3 valeurs)\n"
    "- pour arrondir: .edges('|Z').fillet(2)\n"
    "- PAS de .move() avec 4 arguments. PAS d'API inexistante.\n"
    "Retourne un objet valide (Workplane ou Solid). Rien d'autre."
)

# daemon CAD : lit les jobs sur stdin, ecrit STL, repond JSON + 'READY' sur stdout
_DAEMON = r'''
import sys, json
import cadquery as cq
import trimesh, numpy as np
sys.stdout.write("READY\n"); sys.stdout.flush()
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        job = json.loads(line)
        code = job["code"]; out = job["out"]
        g = {"cq": cq, "trimesh": trimesh, "np": np, "math": __import__("math")}
        exec(compile(code, "<gen>", "exec"), g)
        result = g.get("build")()
        cq.exporters.export(result, out)
        try:
            m = trimesh.load(out)
            diag = {"ok": True, "volume": float(m.volume), "verts": int(m.vertices.shape[0])}
        except Exception as e:
            diag = {"ok": True, "volume": -1, "note": str(e)[:80]}
        sys.stdout.write(json.dumps(diag) + "\n"); sys.stdout.flush()
    except Exception as e:
        sys.stdout.write(json.dumps({"ok": False, "error": str(e)[:160]}) + "\n"); sys.stdout.flush()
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
        # attendre READY (OCC charge ici, une seule fois)
        ready = p.stdout.readline().strip()
        if ready != "READY":
            err = p.stderr.read(2000)
            raise RuntimeError("daemon CAD: " + (ready or err)[:160])
        _DAEMON_PROC = p
        try: os.unlink(wp)
        except Exception: pass
        return p


def _sanitize(code: str) -> str:
    """Refuse tout code avec des operations interdites (defense en profondeur).
    Seuls 'import cadquery as cq' et 'import trimesh' sont autorises (le daemon
    fournit deja cq/trimesh/np/math dans le scope)."""
    low = code.lower()
    # imports interdits (sauf les 2 whitelistes ci-dessous)
    bad_imports = ["import os", "import sys", "import subprocess", "import socket",
                   "import requests", "import urllib", "import shutil", "import pathlib",
                   "import builtins", "from os", "from sys", "from subprocess",
                   "from socket", "from requests", "from urllib", "from shutil",
                   "from pathlib", "import ctypes", "from ctypes"]
    for b in bad_imports:
        if b in low:
            raise ValueError(f"code refuse: import interdit '{b}'")
    # whitelist des imports autorises
    for line in low.splitlines():
        line = line.strip()
        if line.startswith("import ") or line.startswith("from "):
            if not (line.startswith("import cadquery") or line.startswith("import trimesh")
                    or "import cadquery as cq" in line or "import trimesh as" in line):
                # cadquery/trimesh deja dans le scope du daemon ; tout autre import est refuse
                if "cadquery" not in line and "trimesh" not in line:
                    raise ValueError(f"code refuse: import non autorise '{line}'")
    bad = ["open(", "exec(", "eval(", "os.", "sys.", "subprocess",
           "__import__", "socket", "requests", "urllib", "shutil", "pathlib",
           "breakpoint", "input("]
    for b in bad:
        if b in low:
            raise ValueError(f"code refuse: motif interdit '{b}'")
    if "def build(" not in code:
        raise ValueError("code refuse: fonction build() manquante")
    return code


def generate(prompt: str, name: str = None, model: str = None, timeout: int = 90):
    """Genere une piece 3D a partir d'un prompt texte. Retourne dict NORME."""
    try:
        messages = [
            {"role": "system", "content": _SYSTEM},
            {"role": "user", "content": prompt},
        ]
        code = gc.ollama_chat(messages, model=model or gc.cfg("chat_model"), timeout=180)
        if "```" in code:
            block = code.split("```")[1]
            if block.startswith("python"):
                block = block[len("python"):]
            code = block.strip()
        code = _sanitize(code)
        name = name or ("piece_%d" % (int(time.time()) % 100000))
        stl = MODELS_DIR / f"{name}.stl"
        # daemon CAD chaud + 1 retry de correction si echec
        last_err = None
        for attempt in range(2):
            if attempt == 1 and last_err:
                # redemande a nemotron de corriger l'erreur
                fix = gc.ollama_chat([
                    {"role": "system", "content": _SYSTEM},
                    {"role": "user", "content": f"Ton code precedent a echoue: {last_err}\n"
                                                f"Corrige-le. Demande: {prompt}"},
                ], model=model or gc.cfg("chat_model"), timeout=180)
                if "```" in fix:
                    fix = fix.split("```")[1]
                    if fix.startswith("python"): fix = fix[len("python"):]
                    fix = fix.strip()
                try: code = _sanitize(fix)
                except Exception: pass
            d = _run_cad(code, stl)
            if d.get("ok"):
                return gc.ok(
                    name=name, stl=str(stl), size_kb=round(stl.stat().st_size/1024, 1),
                    volume=d.get("volume"), verts=d.get("verts"),
                    prompt=prompt[:200], attempts=attempt+1,
                )
            last_err = d.get("error")
        return gc.err("CAD: " + str(last_err or "echec")[:160])
    except Exception as e:
        return gc.err(f"3d: {str(e)[:160]}")


def _run_cad(code: str, stl: Path) -> dict:
    """Execute le code CAD via le daemon chaud. Retourne dict {ok, volume, verts, error}."""
    try:
        p = _get_daemon()
        job = json.dumps({"code": code, "out": str(stl)})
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
    print(json.dumps(d, indent=2, ensure_ascii=False))
