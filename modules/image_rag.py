"""image_rag.py - M19 : RAG images (indexation de photos via vision gemma4).

Indexe un dossier gc.cfg("base", r"D:\Gaia") : pour chaque image, demande a un modele de
vision (Ollama gemma4, 100% local) une description. La description est jugee
(rag_judge) puis stockee. La requete cherche les photos dont la description
matche la question (similarite mots-cles * qualite).

Si Ollama / gemma4 n'est pas disponible : degrade gracieusement (retourne une
erreur claire, n'indexe pas). Aucune donnee ne sort de la machine.

Dependances optionnelles : requests (vers Ollama local), fitz non requis ici.
"""
import os
import re
import json
import time
from datetime import datetime

import gaia_common as gc  # NORME: ollama_base depuis config unique

BASE_GAIA = gc.cfg("base", r"D:\Gaia")
PHOTOS_DIR = os.path.join(BASE_GAIA, "photos")
INDEX_FILE = os.path.join(BASE_GAIA, "memory", "image_rag_index.json")

OLLAMA_URL = f"{gc.cfg('ollama_base', 'http://127.0.0.1:11434')}/api/generate"  # NORME: respecte ollama_base
VISION_MODEL = "gemma4"   # modele de vision local (Ollama)


def _is_image(path):
    return path.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".webp"))


def _tokenize(text):
    return re.findall(r"\w+", (text or "").lower(), flags=re.UNICODE)


def _similarity(q_tokens, c_tokens):
    if not q_tokens or not c_tokens:
        return 0.0
    qs, cs = {}, {}
    for t in q_tokens:
        qs[t] = qs.get(t, 0) + 1
    for t in c_tokens:
        cs[t] = cs.get(t, 0) + 1
    inter = sum(min(qs[t], cs[t]) for t in set(qs) & set(cs))
    denom = sum(qs.values())
    return inter / denom if denom else 0.0


def _describe(image_path, model=VISION_MODEL):
    """Demande une description a Ollama vision (gemma4). Retourne le texte."""
    try:
        import requests
    except Exception:
        return None, "requests indisponible (pip install requests)"
    try:
        import base64
        with open(image_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        payload = {
            "model": model,
            "prompt": "Decris cette image en francais, concise (objets, lieux, personnes, "
                      "ambiance). Une dizaine de mots-cles utiles a une recherche.",
            "images": [b64],
            "stream": False,
        }
        r = requests.post(OLLAMA_URL, json=payload, timeout=120)
        r.raise_for_status()
        return r.json().get("response", ""), None
    except Exception as e:
        return None, str(e)


def index_photos(photos_dir=PHOTOS_DIR, model=VISION_MODEL):
    """Indexe toutes les images de 'photos_dir' via vision gemma4.
    Retourne le nb d'images indexees."""
    try:
        from rag_judge import judge
    except Exception:
        judge = None
    entries = []
    if not os.path.isdir(photos_dir):
        os.makedirs(photos_dir, exist_ok=True)
    for fn in sorted(os.listdir(photos_dir)):
        full = os.path.join(photos_dir, fn)
        if not _is_image(full):
            continue
        desc, err = _describe(full, model)
        if not desc:
            entries.append({"src": os.path.relpath(full, BASE_GAIA),
                            "desc": "", "error": err, "quality": 0.0,
                            "ts": datetime.now().isoformat(timespec="seconds")})
            continue
        q = judge(desc) if judge else 0.5
        entries.append({"src": os.path.relpath(full, BASE_GAIA),
                        "desc": desc, "quality": round(q, 4),
                        "ts": datetime.now().isoformat(timespec="seconds")})
    index = {"updated": datetime.now().isoformat(timespec="seconds"),
             "count": len(entries), "model": model, "entries": entries}
    os.makedirs(os.path.dirname(INDEX_FILE), exist_ok=True)
    tmp = INDEX_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    os.replace(tmp, INDEX_FILE)
    return len(entries)


def _load_index():
    if os.path.exists(INDEX_FILE):
        try:
            with open(INDEX_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"count": 0, "entries": []}


def query(q, top_k=5):
    """Requete les photos dont la description matche 'q'."""
    idx = _load_index()
    entries = idx.get("entries", [])
    q_tokens = _tokenize(q)
    scored = []
    for e in entries:
        if not e.get("desc"):
            continue
        sim = _similarity(q_tokens, _tokenize(e["desc"]))
        score = sim * e.get("quality", 0.5)
        if score > 0:
            scored.append((score, e))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{"src": e["src"], "desc": e.get("desc"), "quality": e.get("quality"),
             "score": round(s, 4)} for s, e in scored[:max(1, min(20, int(top_k)))]]


def index_info():
    idx = _load_index()
    return {"count": idx.get("count", 0), "updated": idx.get("updated"),
            "model": idx.get("model"), "file": INDEX_FILE,
            "photos_dir": PHOTOS_DIR}
