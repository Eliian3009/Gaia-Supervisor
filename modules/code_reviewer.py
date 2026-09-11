"""code_reviewer.py - Correcteur de code par Nemotron Ultra / Nemotron v3 (relecture + optimisation).

Relit un fichier source du projet, demande au modele de corriger les bugs et
d'optimiser, renvoie le code corrige + explications.
Modele configurable via GAIA_BASE/config/gaia.json ("reviewer_model", defaut
nemotron-3-ultra:cloud). Supporte aussi un endpoint OpenAI-compatible externe
(portail Hermes / nemotron v3) via "reviewer_base" + "reviewer_model".

Le correcteur ne touche JAMAIS au disque : il renvoie le nouveau code, c'est
l'appelant (ou l'utilisateur) qui decide d'appliquer le patch.
"""
import os
import sys
import re
import json

# bootstrap : injecte core/ + modules/ + kernel/ dans sys.path
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for d in (os.path.join(ROOT, "core"), os.path.join(ROOT, "modules"), os.path.join(ROOT, "kernel")):
    if d not in sys.path:
        sys.path.insert(0, d)

import gaia_common as gc
from kernel.tool import tool

REVIEWER_MODEL_DEFAULT = "nemotron-3-ultra:cloud"
REVIEWER_MODEL = gc.cfg("reviewer_model", REVIEWER_MODEL_DEFAULT)
# endpoint optionnel (portail Hermes / nemotron v3) : si vide -> Ollama local/cloud
REVIEWER_BASE = gc.cfg("reviewer_base", "")

SYSTEM_PROMPT = """Tu es un reviewer de code senior, expert Python. On te donne un fichier source.
Ta mission : relire, corriger les bugs, et optimiser SANS casser l'API publique.

MODE REFLEXION TRES HAUT :
- Avant de repondre, analyse le code profondement (corrections de bugs, optimisations,
  securite, lisibilite, conformite a la norme du projet : aucun chemin/IP/port en dur,
  source unique de config via gaia_common.cfg, 100% local/offline).
- Sois tres critique et precis. Cite les lignes problematiques.

IMPORTANT - format de reponse OBLIGATOIRE :
1. D'abord un court resume en texte libre (2-4 lignes) de ce que tu changes.
2. Puis le code COMPLET corrige entre les balises exactes :

<<FIXED>>
<le fichier python entier corrige, tel quel, pas un diff>
<<END>>

Contraintes :
- Remets le fichier ENTIER dans <<FIXED>>...<<END>> (imports + docstrings + style conserves).
- Ne reinvente pas l'architecture : corrige et optimise point par point.
- Si le code est deja correct, remets-le integalement dans <<FIXED>> et dis-le dans le resume.
- N'ajoute AUCUN texte apres <<END>>."""


def _chat(messages, model, num_ctx, timeout, num_predict=None, temperature=0.2):
    """Appel Ollama (local/cloud) ou endpoint OpenAI-compatible externe.
    temperature basse (0.2) = mode reflexion : moins de variabilite, plus de coherence."""
    if REVIEWER_BASE:
        return gc.ollama_chat(messages, model=model, ollama_base=REVIEWER_BASE,
                              num_ctx=num_ctx, timeout=timeout, num_predict=num_predict,
                              temperature=temperature)
    return gc.ollama_chat(messages, model=model, num_ctx=num_ctx, timeout=timeout,
                          num_predict=num_predict, temperature=temperature)


def _extract_fixed(raw: str):
    """Recupere le bloc <<FIXED>>...<<END>> ou un bloc ```python``` de secours."""
    m = re.search(r"<<FIXED>>\s*(.*?)\s*<<END>>", raw, re.DOTALL)
    if m:
        return m.group(1).strip()
    m = re.search(r"```python\s*(.*?)\s*```", raw, re.DOTALL)
    if m:
        return m.group(1).strip()
    return None


def review_file(path: str, model: str = None, max_lines: int = 2000, extra_prompt: str = None) -> dict:
    """Relit et corrige un fichier source via le modele configure (mode reflexion haut).

    Args:
        path: chemin du fichier
        model: modele optionnel (defaut REVIEWER_MODEL)
        max_lines: limite de lignes (securite)
        extra_prompt: instruction complementaire ciblee (ex: "optimise pour ping optimal")

    Retourne {"ok": bool, "summary", "fixed_code", "model", "attempt", "error"}.
    """
    model = model or REVIEWER_MODEL
    if not os.path.isfile(path):
        return {"ok": False, "error": f"fichier introuvable: {path}"}
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            src = f.read()
    except Exception as e:
        return {"ok": False, "error": f"lecture impossible: {e}"}

    if len(src.splitlines()) > max_lines:
        return {"ok": False, "error": f"fichier trop grand (> {max_lines} lignes), tronque avant."}

    rel = os.path.relpath(path, ROOT)
    user_content = f"Fichier: {rel}\n\n```python\n{src}\n```"
    if extra_prompt:
        user_content += f"\n\nINSTRUCTION COMPLEMENTAIRE (prioritaire) :\n{extra_prompt}"
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
    num_ctx = max(4096, min(32768, len(src) // 2 + 2048))
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {
            "ok": False,
            "error": "revue indisponible (GAIA_TEST_MODE)",
            "model": model or REVIEWER_MODEL,
        }
    # retry avec backoff (Ultra repond parfois sans <<FIXED>>, ou rate-limit 429)
    last = None
    import time as _time
    for attempt in range(1, 5):
        raw = _chat(messages, model=model, num_ctx=num_ctx, timeout=240,
                    num_predict=4000, temperature=0.2)
        if not raw:
            # rate-limit / indisponible : backoff exponentiel avant retry
            wait = 2 ** attempt * 5  # 10s, 20s, 40s, 80s
            last = {"ok": False, "error": "reponse vide (modele indisponible / rate-limit ?)",
                    "model": model, "retry_in": wait}
            _time.sleep(wait)
            continue
        summary = raw.split("<<FIXED>>")[0].strip()
        summary = re.sub(r"```.*", "", summary, flags=re.DOTALL).strip()[:600]
        fixed = _extract_fixed(raw)
        if fixed and re.search(r"^\s*(def |class |import |from |#|@|\"\"\")", fixed, re.MULTILINE):
            return {"ok": True, "summary": summary, "fixed_code": fixed, "model": model,
                    "attempt": attempt}
        last = {"ok": False, "error": "bloc <<FIXED>> introuvable / non-python",
                "model": model, "summary": summary, "attempt": attempt}
    return last


@tool(category="code")
def review_code(path: str, model: str = None) -> dict:
    """Relit et corrige un fichier source du projet via le correcteur configure.

    Utilise le modele 'reviewer_model' (defaut deepseek/deepseek-v4-flash:free via
    OpenRouter, configure dans gaia.json) pour relire, corriger les bugs et optimiser.
    Retourne {summary, fixed_code}.

    Args:
        path: Chemin relatif ou absolu vers un fichier .py du projet (securise au projet).
        model: Modele optionnel (ex: nemotron-3-ultra:cloud). Si absent, defaut.

    Returns:
        dict: {"ok": bool, "summary": str, "fixed_code": str, "model": str, "error": str}
    """
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    abs_path = os.path.abspath(path)
    if not abs_path.startswith(root):
        cand = os.path.join(root, path)
        if os.path.isfile(cand):
            abs_path = cand
        else:
            return {"ok": False, "error": "chemin hors projet interdit"}
    return review_file(abs_path, model=model)


def apply_fixed_code(path: str, fixed_code: str) -> dict:
    """Applique le code corrige sur disque (ecriture directe).
    ATTENTION : ecrase le fichier. A utiliser seulement apres validation humaine.
    """
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(fixed_code)
        return {"ok": True, "path": path}
    except Exception as e:
        return {"ok": False, "error": str(e)}


if __name__ == "__main__":
    import sys as _sys
    if len(_sys.argv) > 1:
        res = review_file(_sys.argv[1])
        print(json.dumps(res, indent=2, ensure_ascii=False)[:2000])
    else:
        print("usage: code_reviewer.py <fichier.py>")
