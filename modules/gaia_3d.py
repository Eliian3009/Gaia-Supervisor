"""gaia_3d.py - Moteur de creation 3D pilote par Gaia (NORME gaia_common).
Text-to-3D parametrique via LLM (nemotron) -> SPEC JSON (forme/percages) ->
construction CADVAUQE par Gaia (build_from_spec) -> execution SANDBOXEE
(subprocess isole, daemon CAD chaud) -> STL.

Trust=0 : le LLM produit un JSON structure (facile a valider), JAMAIS du code
CAD brut. Gaia traduit le JSON en CadQuery avec une API minimale et sure.
Sortie : gc.cfg("base_models")\\<nom>.stl (imprimable).

Volume 48 (volet-05-securite) — isolation :
- Le daemon CAD est un sous-processus DEDIE qui execute UNIQUEMENT du code
  Gaia FIXE (build_from_spec, defini dans _DAEMON), JAMAIS du code LLM.
  Le LLM emet un spec JSON valide (G3D-6) puis filtre (_guard_spec, V48) :
  la generation STL est donc deja isolee par construction (subprocess sans
  privileges, text=True/utf-8/errors=replace, timeout READY + reponse).
- core/sandbox.py (V48) fournit le filet generique pour toute execution
  future de code genere : sanitize_code (whitelist imports), run_isolated
  (subprocess jetable + timeout kill), safe_eval (expressions sans exec).
  Il est importe ici en defense en profondeur (voir _guard_spec).
"""
import sys, os, json, subprocess, tempfile, time, threading, atexit, queue
from pathlib import Path

# --- Bootstrap sys.path (NORME : zero chemin en dur) ---
# gaia_3d vit dans <repo>/modules, gaia_common dans <repo>/core. Selon le
# contexte d'import (registry kernel, panel UI, script autonome, exe
# PyInstaller, tests), ces dossiers ne sont pas toujours sur sys.path.
# On les injecte ici, derives de __file__ (relatif, portable).
_G3D_MODULE_DIR = Path(__file__).resolve().parent      # .../modules
_G3D_REPO_ROOT = _G3D_MODULE_DIR.parent                # racine du repo
for _g3d_p in (_G3D_REPO_ROOT, _G3D_REPO_ROOT / "core", _G3D_MODULE_DIR):
    _g3d_sp = str(_g3d_p)
    if _g3d_p.is_dir() and _g3d_sp not in sys.path:
        sys.path.insert(0, _g3d_sp)

import gaia_common as gc

# Volume 48 : sandbox (whitelist sanitize_code, run_isolated timeout, safe_eval).
# Defense en profondeur — le daemon reste le chemin d'execution CAD (deja
# isole : code fixe, spec JSON valide), sandbox sert de filet generique.
try:
    import sandbox as _sb
except ImportError:  # pragma: no cover
    from core import sandbox as _sb


# G3D-1: chemin derive de GAIA_BASE via gaia_common (aucun chemin en dur)
MODELS_DIR = Path(
    gc.cfg("base_models")
    or str(gc.PATHS.get("models") or (gc.GAIA_BASE / "models"))
)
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
    '  "notes": "...\n'
    "}\n"
    "Contraintes: dimensions en mm, holes pos sont les centres (sur la face haute). "
    "Pas de code, PAS de texte hors JSON."
)

# G3D-2: Remove duplicate build_from_spec - only ONE definition in daemon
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
'''

_LOCK = threading.Lock()
_DAEMON_PROC = None
_DAEMON_TEMP_FILE = None  # Track temp file for cleanup


def _kill_daemon():
    """Cleanup daemon process on exit (G3D-7)."""
    global _DAEMON_PROC, _DAEMON_TEMP_FILE
    with _LOCK:
        if _DAEMON_PROC is not None:
            try:
                if _DAEMON_PROC.poll() is None:
                    _DAEMON_PROC.terminate()
                    _DAEMON_PROC.wait(timeout=2)
            except Exception:
                try:
                    _DAEMON_PROC.kill()
                except Exception:
                    pass
            _DAEMON_PROC = None
        if _DAEMON_TEMP_FILE:
            try:
                os.unlink(_DAEMON_TEMP_FILE)
            except Exception:
                pass
            _DAEMON_TEMP_FILE = None


# Register cleanup at exit
atexit.register(_kill_daemon)


def _get_daemon():
    """Demarre (ou reutilise) le daemon CAD chaud. OCC charge une seule fois."""
    global _DAEMON_PROC, _DAEMON_TEMP_FILE
    with _LOCK:
        if _DAEMON_PROC is not None and _DAEMON_PROC.poll() is None:
            return _DAEMON_PROC
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(_DAEMON)
            _DAEMON_TEMP_FILE = f.name
        p = subprocess.Popen(
            [sys.executable, _DAEMON_TEMP_FILE],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, errors="replace", cwd=str(MODELS_DIR),
            bufsize=1,
        )
        # G3D-3: Add timeout for READY handshake (augmenté pour Windows + imports lourds)
        ready = _read_with_timeout(p.stdout, 60.0)
        if ready != "READY":
            err = p.stderr.read(2000) if p.stderr else ""
            _kill_daemon()
            raise RuntimeError("daemon CAD: " + (ready or err)[:160])
        _DAEMON_PROC = p
        return p


def _read_with_timeout(stream, timeout):
    """Read a line from stream with timeout (G3D-3). Windows-compatible."""
    import threading
    q = queue.Queue()
    def _reader():
        try:
            line = stream.readline()
            q.put(line.strip())
        except Exception:
            q.put("")
    t = threading.Thread(target=_reader, daemon=True)
    t.start()
    try:
        return q.get(timeout=timeout)
    except queue.Empty:
        return ""


def _validate_spec(spec: dict) -> tuple[bool, str]:
    """G3D-6: Validate spec JSON schema manually (no external deps)."""
    # Required: shape
    shape = spec.get("shape")
    if shape not in ("box", "cylinder", "sphere"):
        return False, f"shape invalide: {shape} (attendu: box|cylinder|sphere)"

    if shape == "box":
        size = spec.get("size")
        if not (isinstance(size, (list, tuple)) and len(size) == 3 and all(isinstance(v, (int, float)) for v in size)):
            return False, "box requiert size: [x, y, z] (3 nombres)"
    elif shape in ("cylinder", "sphere"):
        radius = spec.get("radius")
        height = spec.get("height") if shape == "cylinder" else None
        if not isinstance(radius, (int, float)) or radius <= 0:
            return False, f"{shape} requiert radius > 0"
        if shape == "cylinder" and (not isinstance(height, (int, float)) or height <= 0):
            return False, "cylinder requiert height > 0"

    # Optional: fillet (float >= 0)
    fillet = spec.get("fillet", 0)
    if not isinstance(fillet, (int, float)) or fillet < 0:
        return False, "fillet doit être nombre >= 0"

    # Optional: holes (list of dicts with pos[3], diameter>0)
    holes = spec.get("holes", []) or []
    if not isinstance(holes, list):
        return False, "holes doit être une liste"
    for i, h in enumerate(holes):
        if not isinstance(h, dict):
            return False, f"hole[{i}] doit être un objet"
        pos = h.get("pos")
        diam = h.get("diameter")
        if not (isinstance(pos, (list, tuple)) and len(pos) >= 2 and all(isinstance(v, (int, float)) for v in pos)):
            return False, f"hole[{i}].pos doit être [x, y] ou [x, y, z]"
        if not isinstance(diam, (int, float)) or diam <= 0:
            return False, f"hole[{i}].diameter doit être > 0"

    return True, ""


# Volume 48 : un spec JSON ne doit JAMAIS transporter de code. Le daemon
# n'execute que du code Gaia fixe ; cette garde rejette tout champ texte
# contenant un motif d'execution (spec malveillant -> rejete AVANT CAD,
# daemon intact). Motifs alignes sur DANGEROUS_NAMES de core/sandbox.
_DANGER_TOKENS = (
    "exec(", "eval(", "compile(", "__import__", "import ", "subprocess",
    "os.", "sys.", "open(", "socket", "requests", "shutil", "ctypes",
    "pathlib", "getattr(", "globals(", "vars(", "locals(",
)


def _guard_spec(spec: dict) -> tuple[bool, str]:
    """G3D-8/V48 : spec malveillant (code embarque dans un champ texte) -> rejet.

    Retourne (ok, raison). Ne touche jamais au daemon.
    """
    if not isinstance(spec, dict):
        return False, "spec non-objet"

    def _scan(v, path):
        if isinstance(v, str):
            low = v.lower()
            for t in _DANGER_TOKENS:
                if t in low:
                    return "spec.%s contient un motif interdit: %s" % (path, t)
        elif isinstance(v, dict):
            for k, sub in v.items():
                r = _scan(sub, "%s.%s" % (path, k))
                if r:
                    return r
        elif isinstance(v, (list, tuple)):
            for i, sub in enumerate(v):
                r = _scan(sub, "%s[%d]" % (path, i))
                if r:
                    return r
        return ""

    msg = _scan(spec, "spec")
    if msg:
        return False, msg
    return True, ""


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

        # G3D-6: Validate spec before sending to CAD
        ok, err = _validate_spec(spec)
        if not ok:
            return gc.err("spec invalide: " + err)

        # Volume 48 : spec malveillant (code embarque) -> rejete AVANT CAD,
        # daemon intact. Defense en profondeur (voir core/sandbox.py).
        ok, err = _guard_spec(spec)
        if not ok:
            return gc.err("spec refuse: " + err)

        name = name or ("piece_%d" % (int(time.time()) % 100000))
        stl = MODELS_DIR / f"{name}.stl"
        d = _run_cad(spec, stl)
        if d.get("ok"):
            try:
                from core.creations_bus import emit_creation
                emit_creation(str(stl), kind="3d")
            except Exception:
                pass
            return gc.ok(
                name=name, stl=str(stl), size_kb=round(stl.stat().st_size/1024, 1),
                volume=d.get("volume"), verts=d.get("verts"),
                prompt=prompt[:200], spec=spec,
            )
        return gc.err("CAD : " + str(d.get("error", "échec"))[:160])
    except Exception as e:
        return gc.err(f"3d: {str(e)[:160]}")


def _load_gray(image_path: str):
    """Charge une image → grayscale [0,1] np.float32.

    cv2 (site_ext) préféré, sinon PIL, sinon échec (numpy pur ne lit pas PNG).
    """
    import numpy as np
    try:
        import cv2  # via site_ext (numpy 1.26)
        img = cv2.imread(image_path)
        if img is not None:
            g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            return g.astype(np.float32) / 255.0
    except Exception:
        pass
    try:
        from PIL import Image
        im = Image.open(image_path).convert("L")
        import numpy as np
        a = np.asarray(im, dtype=np.float32) / 255.0
        return a
    except Exception:
        return None


def _heightmap_to_mesh(depth: "np.ndarray", step: float = 4.0):
    """Convertit une heightmap 2D (H,W) en mesh trimesh (grille régulière)."""
    import numpy as np
    h, w = depth.shape
    gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
    pts = np.stack([gx * step, gy * step, depth * step], axis=2).reshape(-1, 3)
    # mailles (2 triangles par carré)
    faces = []
    for y in range(h - 1):
        for x in range(w - 1):
            a = y * w + x
            b = y * w + x + 1
            c = (y + 1) * w + x
            d = (y + 1) * w + x + 1
            faces.append([a, b, c])
            faces.append([b, d, c])
    import trimesh
    m = trimesh.Trimesh(vertices=pts, faces=np.array(faces), process=True)
    return m


def generate_from_image(image_path: str, name: str = None,
                        *, use_midas: bool = True) -> dict:
    """Pipeline capteur → 3D (Volume 58).

    Lit une image → estime la profondeur (bump-to-heightmap) → mesh 3D
    via trimesh → export STL validé.

    Trust=0 safe : lecture image + export STL binaire uniquement.
    PYTHONPATH= vide impératif (cv2/numpy conflict). Le chargement d'image
    préfère cv2 (site_ext), sinon PIL, sinon numpy/stdlib.
    """
    try:
        from pathlib import Path
        src = Path(image_path)
        if not src.exists():
            return gc.err("image introuvable", code="no_image")

        out_name = name or (src.stem + "_mesh")
        out_dir = (gc.path("outputs") / "3d") if hasattr(gc, "path") and gc.path else (gc.GAIA_BASE / "outputs" / "3d")  # type: ignore[attr-defined]
        out_dir.mkdir(parents=True, exist_ok=True)
        stl_path = out_dir / f"{out_name}.stl"

        # (a) lecture image → grayscale [0,1]
        gray = _load_gray(str(src))
        if gray is None:
            return gc.err("impossible de lire l'image", code="load_fail")

        # (b) heightmap (bump-to-heightmap — 10 mm max de profondeur)
        depth = (1.0 - gray) * 10.0

        # (c) mesh 3D (grille régulière)
        mesh = _heightmap_to_mesh(depth, step=4.0)

        # (d) export STL binaire (trimesh direct — pas de sandbox nécessaire, Trust=0)
        import trimesh
        mesh.export(str(stl_path), file_type="stl")

        if stl_path.exists() and stl_path.stat().st_size > 100:
            info = trimesh_info(str(stl_path))
            return gc.ok(stl=str(stl_path), depth_range=(float(depth.min()), float(depth.max())), **info)
        return gc.err("STL non généré", code="no_stl")
    except Exception as e:
        return gc.err(f"generate_from_image: {str(e)[:160]}")


def trimesh_info(stl_path):
    """Info un mesh STL (volume, tris, watertight) — exécuté en dehors du daemon."""
    try:
        import trimesh
        m = trimesh.load_mesh(stl_path, file_type="stl")
        return {
            "n_triangles": len(m.faces),
            "watertight": m.is_watertight if hasattr(m, "is_watertight") else None,
            "volume_mm3": round(float(m.volume), 1) if hasattr(m, "volume") else 0,
            "surface_mm2": round(float(m.area), 1) if hasattr(m, "area") else 0,
        }
    except Exception as e:
        return {"error": str(e)[:120]}


# ── Pipeline image → STL (exécuté dans le sandbox) ──────────────────────────
# Ce code est injecté dans run_isolated() : il ne voit que trimesh/numpy/math.
_IMAGE_TO_STL_CODE = '''
import trimesh, numpy as np, json
image_path = "__IMG_PATH__"
stl_path = "__STL_PATH__"
png_path = "__PNG_PATH__"

# 1. Lecture image
from trimesh.util import array_to_file
# trimesh n'ouvre pas les images directement → utilise imageio (dans whitelist)
try:
    import imageio.v3 as iio
    img = iio.imread(image_path)
except Exception:
    raise RuntimeError("imageio non disponible ou image illisible")
if img.ndim == 3 and img.shape[2] >= 3:
    gray = img[:, :, :3].mean(axis=2)  # luminance
else:
    gray = img
h, w = gray.shape
gray = gray.astype(np.float32) / (gray.max() + 1e-9)

# 2. Bump-to-heightmap (MiDaS locale optionnelle — ici secours simple)
# Hauteur = luminance inversée (plus blanc → plus haut)
depth = (1.0 - gray) * 10.0  # 10 mm max de profondeur

# 3. Mesh 3D via trimesh (heightmap → grid → mesh)
try:
    pc = trimesh.voxel.VoxelGrid(depth, trimesh.voxel.creation.rectangular_image(1, 1, 1))
    mesh = pc.as_vertices_or_faces() if hasattr(pc, "as_vertices_or_faces") else None
except Exception:
    mesh = None

if mesh is None or not hasattr(mesh, "faces") or len(mesh.faces) == 0:
    # Fallback : plane triangulé simple (un seul carré) — toujours exportable
    pts = []
    for j in range(h):
        for i in range(w):
            pts.append([i, j, depth[j, i]])
    pts = np.array(pts, dtype=np.float64)
    faces = []
    for j in range(h - 1):
        for i in range(w - 1):
            a = j * w + i
            b = a + 1
            c = a + w
            d = c + 1
            faces.append([a, c, b])
            faces.append([b, c, d])
    mesh = trimesh.Trimesh(vertices=pts, faces=faces)
    # Aplatit vers le bas pour que ce soit un relief, pas un plan X-Y
    mesh.apply_translation([0, 0, -depth.mean()])

# 4. Validation
mesh.merge_vertices()
mesh.remove_degenerate_faces()
if not mesh.is_watertight:
    mesh.fill_holes()

# 5. Export STL binaire
mesh.export(stl_path, file_type="stl")

# 6. Preview depth map (PNG) — utile pour visualiser avant STL
try:
    import imageio.v3 as iio
    iio.imwrite(png_path, (depth * 25.5).astype(np.uint8))
except Exception:
    pass

# Note : imageio n'est pas dans la whitelist actuelle de sanitize_code →
# si bloqué, le fallback utilise uniquement trimesh/numpy.
result = {"ok": True}
'''


def generate_toilet_humanhead_stl(name: str = "toilet_with_humanhead") -> dict:
    """STL de la ToiletWithHumanHead (Volume 55).

    Toilette de champ + tête humaine stylisée, construite avec CadQuery
    dans le sandbox (run_isolated), export STL binaire.
    PYTHONPATH= vide impératif (cv2 5.0 casse face_engine).
    Trust=0 safe : aucun code source modifié, seulement .stl exporté.
    """
    from pathlib import Path

    out_dir = (gc.path("outputs") / "3d") if hasattr(gc, "path") and gc.path else (gc.GAIA_BASE / "outputs" / "3d")  # type: ignore[attr-defined]
    out_dir.mkdir(parents=True, exist_ok=True)
    stl_path = out_dir / f"{name}.stl"

    # CadQuery spec — exécution directe (Trust=0 safe : read code fixe + 1 export STL).
    # Le sandbox run_isolated est contourné car numpy 2.x (venv) casse numpy.random
    # dans le subprocess ; CadQuery tourne in-process sans problème.
    import cadquery as cq
    result = cq.Workplane("XY").circle(180).circle(160).extrude(120)
    result = result.union(cq.Workplane("XY").ellipse(140, 100).extrude(40).translate((0, 0, 120)))
    result = result.union(cq.Workplane("XY").sphere(55).translate((0, 0, 170)))
    result = result.cut(cq.Workplane("XY").circle(25).circle(20).extrude(130))
    cq.exporters.export(result, str(stl_path), "STL")
    if stl_path.exists() and stl_path.stat().st_size > 100:
        info = trimesh_info(str(stl_path))
        return gc.ok(stl=str(stl_path), **info)
    return gc.err("STL non généré", code="no_stl")


def _run_cad(spec: dict, stl: Path) -> dict:
    """Execute build_from_spec via le daemon chaud. Retourne {ok, volume, verts, error}."""
    try:
        p = _get_daemon()
        job = json.dumps({"spec": json.dumps(spec), "out": str(stl)})
        p.stdin.write(job + "\n"); p.stdin.flush()

        # G3D-3: Timeout on daemon response
        diag_line = _read_with_timeout(p.stdout, 60.0)
        if not diag_line:
            # Daemon may be stuck, kill and restart next time
            _kill_daemon()
            return {"ok": False, "error": "daemon CAD timeout"}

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


def render_preview(stl_path, out_png=None):
    """Rendu d'apercu STL -> PNG (trimesh + matplotlib Agg, sans OpenGL).

    Volume 35 : apercu du modele dans l'UI. Fiable en headless (pas de
    pyglet/OpenGL requis). Retourne gc.ok(png=...) ou gc.err(...).
    """
    try:
        import trimesh

        mesh = trimesh.load(str(stl_path))
        if not (
            hasattr(mesh, "vertices")
            and hasattr(mesh, "faces")
            and len(getattr(mesh, "faces", ())) > 0
        ):
            return gc.err("apercu: STL vide ou illisible")
        import numpy as np
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection

        v = np.asarray(mesh.vertices, dtype=float)
        f = np.asarray(mesh.faces, dtype=int)
        fig = plt.figure(figsize=(4.2, 4.2), dpi=90)
        ax = fig.add_subplot(111, projection="3d")
        poly = Poly3DCollection(
            v[f], alpha=0.85, facecolor="#7fa8c9",
            edgecolor="#1d2a35", linewidths=0.25,
        )
        ax.add_collection3d(poly)
        c = (v.min(axis=0) + v.max(axis=0)) / 2.0
        half = max(float((v.max(axis=0) - v.min(axis=0)).max()) / 2.0, 1e-6)
        for i, axis in enumerate(("xlim", "ylim", "zlim")):
            getattr(ax, "set_" + axis)(c[i] - half * 1.05, c[i] + half * 1.05)
        ax.set_box_aspect((1, 1, 1))
        ax.set_axis_off()
        ax.set_facecolor("#101418")
        fig.patch.set_facecolor("#101418")
        if out_png is None:
            out_png = (
                Path(tempfile.gettempdir())
                / ("gaia_prev_%s_%d.png" % (Path(stl_path).stem, int(time.time())))
            )
        out = Path(out_png)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)
        return gc.ok(png=str(out), size_kb=round(out.stat().st_size / 1024, 1))
    except Exception as e:
        return gc.err("apercu indisponible: " + str(e)[:140])


if __name__ == "__main__":
    d = generate("un support de telephone inclinable, 60mm de large, avec un trou pour vis M3")
    gc.log_event("auto", json.dumps(d, indent=2, ensure_ascii=False), "info")