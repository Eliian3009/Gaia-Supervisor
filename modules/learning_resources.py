"""learning_resources.py - Catalogue de cours CS en video (Developer-Y/cs-video-courses).

Expose le catalogue local (data/cs_courses_index.json) comme outil Gaia :
recherche de cours gratuits par domaine ou mot-cle. Source unique = le JSON
(gene via le README du repo, jamais de donnees en dur dans le code).

Outil : find_course(topic) -> liste de cours video gratuits (MIT/Harvard/Stanford/...).
"""
import os
import json
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX_PATH = os.path.join(ROOT, "data", "cs_courses_index.json")

# Cache leger (charge une fois)
_INDEX = None


def _load_index():
    global _INDEX
    if _INDEX is None:
        try:
            with open(INDEX_PATH, "r", encoding="utf-8") as f:
                _INDEX = json.load(f)
        except Exception:
            _INDEX = {"domains": [], "index": {}}
    return _INDEX


def _search(topic: str, limit: int = 8):
    """Recherche cours par domaine exact puis par mot-cle dans titres/domaines."""
    idx = _load_index()
    topic_l = topic.lower().strip()
    results = []
    index = idx.get("index", {})
    domains = idx.get("domains", [])

    # 1) domaine qui contient le topic
    matched_domains = [d for d in domains if topic_l in d.lower()]
    # 2) sinon, tous les cours dont le titre ou domaine matche le topic
    for dom, courses in index.items():
        for c in courses:
            hay = (c["title"] + " " + dom).lower()
            if topic_l in hay or any(w in hay for w in topic_l.split()):
                results.append({"domain": dom, "title": c["title"], "url": c["url"]})
        if len(results) >= limit * 4:
            break

    # priorise les domaines qui matchent le topic
    if matched_domains:
        prio = [r for r in results if r["domain"] in matched_domains]
        rest = [r for r in results if r["domain"] not in matched_domains]
        results = prio + rest

    return results[:limit]


from kernel.tool import tool


@tool(category="learning")
def find_course(topic: str, limit: int = 8) -> dict:
    """Trouve des cours CS en video gratuits (MIT/Harvard/Stanford/Berkeley/CMU...).

    Recherche dans le catalogue local (1814 cours, 26 domaines). Priorise le
    domaine correspondant au topic, puis le mot-cle dans les titres.

    Args:
        topic: Sujet ou domaine (ex: "machine learning", "security",
               "operating systems", "deep learning", "rust").
        limit: Nombre max de resultats (defaut 8).

    Returns:
        dict: {"ok": bool, "topic": str, "count": int, "courses": [
            {"domain", "title", "url"}]}
    """
    if not topic or not topic.strip():
        return {"ok": False, "error": "topic vide", "courses": []}
    courses = _search(topic, int(limit))
    return {
        "ok": True,
        "topic": topic,
        "count": len(courses),
        "source": "Developer-Y/cs-video-courses",
        "courses": courses,
    }


@tool(category="learning")
def list_course_domains() -> dict:
    """Liste les 26 domaines disponibles dans le catalogue de cours video CS."""
    idx = _load_index()
    return {"ok": True, "domains": idx.get("domains", []),
            "total_courses": sum(len(v) for v in idx.get("index", {}).values())}


VOLUMES_PATH = os.path.join(ROOT, "data", "course_volumes.json")
_VOLUME_META = {
    "1": {"titre": "Fondations CS", "duree": "2-3 sem",
          "but": "Penser en algorithme, manipuler les structures de base",
          "exercice": "re-implementer 5 structures de donnees (liste, pile, file, arbre, hash) en Python from scratch, sans aide"},
    "2": {"titre": "Systems & Architecture", "duree": "3-4 sem",
          "but": "Comprendre ce qui tourne sous le capot (memoire, process, ISA)",
          "exercice": "lire un dump memoire / expliquer le boot d'un noyau (interrupts, MMU, scheduling) de tete"},
    "3": {"titre": "ML / AI / DL", "duree": "4-6 sem",
          "but": "Maitriser les modeles que Gaia utilise (DeepSeek, Nemotron, Ollama)",
          "exercice": "fine-tuner un petit modele local (Ollama) + expliquer un transformer (self-attention, positional encoding) de tete"},
    "4": {"titre": "Securite & Reseau", "duree": "2-3 sem",
          "but": "Securiser le lien Puissance<->Mini-PC, comprendre ports/IP (norme Gaia)",
          "exercice": "auditer le lien RJ45 Puissance<->Mini-PC (ports ouverts, flux) + durcir Ollama (Trust=0, bind 10.0.0.x) et l'expliquer"},
    "5": {"titre": "Ingenierie & Outils", "duree": "continu",
          "but": "Structurer Gaia proprement (norme: aucun chemin en dur, gaia_common source unique)",
          "exercice": "produire une PR Gaia qui respecte la norme (aucun chemin/IP/port en dur) SANS rappel"},
}


@tool(category="learning")
def get_volume(volume: str = "3") -> dict:
    """Retourne une feuille de route d'apprentissage (volume 1-5) avec cours reel.

    Les volumes structurent le catalogue 1814 cours en paliers acheables :
    1=Fondations CS, 2=Systems&Architecture, 3=ML/AI/DL, 4=Securite&Reseau,
    5=Ingenierie&Outils. Chaque volume liste des cours video gratuits reels
    (MIT/Harvard/Stanford/CMU...) extraits du catalogue.

    Args:
        volume: Numero du volume ("1" a "5"). Defaut "3" (ML/AI/DL, coeur Gaia).

    Returns:
        dict: {"ok": bool, "volume": str, "titre", "duree", "but", "fin", "courses": [...]}
    """
    v = str(volume).strip()
    if v not in _VOLUME_META:
        return {"ok": False, "error": f"volume {v} inconnu (1-5)",
                "volumes_dispo": list(_VOLUME_META.keys())}
    meta = _VOLUME_META[v]
    courses = []
    try:
        with open(VOLUMES_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        courses = data.get(v, [])
    except Exception:
        courses = []
    return {
        "ok": True,
        "volume": v,
        "titre": meta["titre"],
        "duree": meta["duree"],
        "but": meta["but"],
        "exercice": meta.get("exercice", meta.get("fin", "")),
        "source": "Developer-Y/cs-video-courses",
        "courses": courses,
    }
