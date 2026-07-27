"""
memory_store.py - M6 : Memoire & apprentissage LOCAL (Gaia-Supervisor)

Stocke des souvenirs (faits, retours utilisateur, notes) dans un JSON local
sur D:\\Gaia, avec un index de mots-cles pour le rappel. La pertinence d'un
souvenir face a une requete est scoree par rag_judge.judge() (isolé, sans LLM).

100% offline. Aucune donnee externe. S'inspire de Projet-JARVIS (rag_judge,
feedback repondérise) mais sans dependance LLM.
"""
import os
import json
import time
from datetime import datetime

BASE_GAIA = r"D:\Gaia"
MEM_DIR = os.path.join(BASE_GAIA, "memory")
MEM_FILE = os.path.join(MEM_DIR, "memory.json")


def _load():
    if os.path.exists(MEM_FILE):
        try:
            with open(MEM_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


def _save(items):
    os.makedirs(MEM_DIR, exist_ok=True)
    tmp = MEM_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(tmp, MEM_FILE)


def _clear_for_test():
    """Vide le fichier de memoire (utilise par la verification ad-hoc)."""
    _save([])


def remember(text, category="note", weight=1.0, sujet=None):
    """Ajoute un souvenir. 'weight' monte avec les retours positifs (M6).
    'sujet' (optionnel) lie le souvenir a une identite (ex: 'Eliian') pour
    relier la connaissance a la memoire visuelle (pont memory <-> faces).
    Retourne l'entree creee."""
    text = (text or "").strip()
    if not text:
        return None
    item = {
        "id": int(time.time() * 1000),
        "text": text,
        "category": category,
        "weight": float(weight),
        "cree": datetime.now().isoformat(timespec="seconds"),
    }
    if sujet:
        item["sujet"] = str(sujet)
    items = _load()
    items.append(item)
    _save(items)
    return item


def recall(query, top_k=3):
    """Rappelle les 'top_k' souvenirs les plus pertinents pour 'query'.
    Score = rag_judge.judge(chunk=texte) * weight. Tri decroissant."""
    try:
        from rag_judge import judge
    except Exception:
        judge = None
    items = _load()
    scored = []
    for it in items:
        base = judge(it["text"]) if judge else 0.5
        score = base * max(0.1, it.get("weight", 1.0))
        scored.append((score, it))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [it for _, it in scored[:top_k]]


def reinforce(mem_id, delta=0.15):
    """Remonte le poids d'un souvenir (retour positif)._delta clamp a [0.1, 5.0]."""
    items = _load()
    for it in items:
        if it.get("id") == mem_id:
            it["weight"] = max(0.1, min(5.0, it.get("weight", 1.0) + delta))
            _save(items)
            return it
    return None


def memory_list():
    return _load()
