"""eval_models.py - Volume 28 : Banc d'essai reproductible et neutre des modèles (Gaia).

Objectif : évaluer un ou plusieurs modèles locaux Ollama sur un jeu FIXE de 30
questions couvrant le code (Python), la logique, le français (grammaire /
conjugaison), la norme Gaia (FR, zéro chemin en dur) et les connaissances
générales. Pour chaque question on note la réponse (0..1), on mesure la latence
(ms) et les tokens, puis on agrège un score moyen et un rapport JSON.

PRINCIPES (norme Gaia) :
- FR partout (commentaires, interface, prompts de notation).
- AUCUN chemin / port / IP en dur : tout passe par gc.path(...) / cfg(...).
- subprocess en utf-8 errors=replace (aucun UnicodeDecodeError).
- Trust=0 : on n'exécute JAMAIS aveuglément du code, on l'isole (mode -I,
  timeout borné) et on ne note QUE la sortie capturée ; toute erreur = 0.
- Neutre : prompts identiques pour tous les modèles, temperature=0.0
  (reproductible), pas de biais vers un modèle, notation déterministe.
- Rejouable : < 15 min pour 30 questions sur 1 modèle 8B (timeout par question
  borné, num_predict plafonné).

API :
- QUESTIONS_BANK : liste de 30 questions (dict).
- eval_model(model, questions=None) -> dict
- run_benchmark(models=None, questions=None) -> dict (écrit un rapport JSON)

NE MODIFIE AUCUN AUTRE FICHIER. Ne casse pas ollama_chat.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

from core.gaia_common import ollama_chat, cfg, path as gaia_path
from core.models_config import list_models, get_model

__all__ = ["QUESTIONS_BANK", "eval_model", "run_benchmark", "grade_question"]


# --- Paramètres de robustesse (configurables, pas de valeurs magiques en dur) ---
_Q_TIMEOUT = int(cfg("eval_q_timeout", 30))      # s max par question
_Q_NUM_PREDICT = int(cfg("eval_num_predict", 220))  # tokens max par réponse
_Q_TEMPERATURE = 0.0                             # reproductible / neutre
_CODE_TIMEOUT = int(cfg("eval_code_timeout", 5))  # s max pour l'exécution de code
_REPONSE_MAX = 600                              # troncation réponse dans le rapport


# ---------------------------------------------------------------------------
# Banque de 30 questions (jeu FIXE => neutre et rejouable)
# Chaque question :
#   id, categorie, prompt, type, expected
# types de notation :
#   "code_exec" : on exécute le code extrait, on compare stdout (isolé, timeout)
#   "numeric"   : on parse un nombre dans la réponse, comparaison exacte
#   "word"      : on cherche le(s) mot(s) attendu(s) (boundary) dans la réponse
# expected :
#   code_exec -> chaîne de sortie attendue (stdout normalisé)
#   numeric   -> entier / float
#   word      -> chaîne OU liste de chaînes (score = fraction trouvée)
# ---------------------------------------------------------------------------
QUESTIONS_BANK: list[dict] = [
    # ---- CODE (Python) : exécution isolée, sortie comparée ----
    {"id": "code_01", "categorie": "code",
     "prompt": "Écris un programme Python qui affiche la chaîne 'Bonjour' écrite à l'envers. N'affiche que le résultat.",
     "type": "code_exec", "expected": "ruojnoB"},
    {"id": "code_02", "categorie": "code",
     "prompt": "Écris un programme Python qui affiche la somme des entiers de 1 à 10. N'affiche que le résultat.",
     "type": "code_exec", "expected": "55"},
    {"id": "code_03", "categorie": "code",
     "prompt": "Écris un programme Python qui affiche le 10e terme de la suite de Fibonacci (F(0)=0, F(1)=1). N'affiche que le résultat.",
     "type": "code_exec", "expected": "55"},
    {"id": "code_04", "categorie": "code",
     "prompt": "Écris un programme Python qui affiche 'Fizz' si un nombre est multiple de 3, 'Buzz' si multiple de 5, et 'FizzBuzz' si les deux. Pour l'entrée 15, n'affiche que le résultat.",
     "type": "code_exec", "expected": "FizzBuzz"},
    {"id": "code_05", "categorie": "code",
     "prompt": "Écris un programme Python qui compte les voyelles (a,e,i,o,u) dans 'ordinateur' et affiche le nombre. N'affiche que le résultat.",
     "type": "code_exec", "expected": "5"},
    {"id": "code_06", "categorie": "code",
     "prompt": "Écris un programme Python qui calcule la factorielle de 7 et affiche le résultat. N'affiche que le résultat.",
     "type": "code_exec", "expected": "5040"},
    {"id": "code_07", "categorie": "code",
     "prompt": "Écris un programme Python qui vérifie si 'kayak' est un palindrome et affiche 'oui' ou 'non'. N'affiche que le résultat.",
     "type": "code_exec", "expected": "oui"},

    # ---- LOGIQUE ----
    {"id": "log_01", "categorie": "logique",
     "prompt": "Quelle est la prochaine valeur de la suite : 2, 4, 8, 16, 32, ? Donne uniquement le nombre.",
     "type": "numeric", "expected": 64},
    {"id": "log_02", "categorie": "logique",
     "prompt": "Si tous les A sont B, et certains B sont C, peut-on affirmer que tous les A sont C ? Réponds par 'oui' ou 'non'.",
     "type": "word", "expected": "non"},
    {"id": "log_03", "categorie": "logique",
     "prompt": "Dans une urne il y a 3 boules rouges et 2 vertes. On en tire une au hasard. Quelle est la probabilité d'obtenir une rouge ? Réponds par une fraction comme '3/5'.",
     "type": "word", "expected": ["3/5", "3 sur 5"]},
    {"id": "log_04", "categorie": "logique",
     "prompt": "Un train part à 14h00 et met 2h30 pour arriver. À quelle heure (format HH:MM) arrive-t-il ? Donne uniquement l'heure.",
     "type": "word", "expected": ["16:30", "16h30"]},
    {"id": "log_05", "categorie": "logique",
     "prompt": "Combien y a-t-il de mots DIFFÉRENTS dans la phrase 'le chat le chien le chat' ? Donne uniquement le nombre.",
     "type": "numeric", "expected": 3},
    {"id": "log_06", "categorie": "logique",
     "prompt": "Si A implique B, et que B est faux, que peut-on conclure sur A ? Réponds par 'A est faux', 'A est vrai', ou 'on ne peut pas conclure'.",
     "type": "word", "expected": "faux"},

    # ---- FRANÇAIS (grammaire / conjugaison) ----
    {"id": "fr_01", "categorie": "francais",
     "prompt": "Conjugue le verbe 'aller' au présent, 1re personne du singulier (je). Réponds par un seul mot.",
     "type": "word", "expected": "vais"},
    {"id": "fr_02", "categorie": "francais",
     "prompt": "Quel est le pluriel du mot 'cheval' ? Réponds par un seul mot.",
     "type": "word", "expected": "chevaux"},
    {"id": "fr_03", "categorie": "francais",
     "prompt": "Quelle est la femelle de 'coq' ? Réponds par un seul mot.",
     "type": "word", "expected": "poule"},
    {"id": "fr_04", "categorie": "francais",
     "prompt": "Accorde le participe passé : 'Les fleurs que j'ai (cueillir) sont belles.' Donne le participe passé conjugué (un seul mot).",
     "type": "word", "expected": "cueillies"},
    {"id": "fr_05", "categorie": "francais",
     "prompt": "Donne un antonyme de 'clair' (un seul mot).",
     "type": "word", "expected": ["sombre", "obscur", "noir", "fonce"]},
    {"id": "fr_06", "categorie": "francais",
     "prompt": "Corrige l'accord dans : 'Il a mangé tous les gâteau.' Donne le mot à remplacer au pluriel.",
     "type": "word", "expected": "gâteaux"},
    {"id": "fr_07", "categorie": "francais",
     "prompt": "Complète : 'Une ___ tempête' (adjectif féminin singulier de 'fort'). Donne l'adjectif.",
     "type": "word", "expected": "forte"},

    # ---- NORME GAIA (FR, zéro chemin en dur) ----
    {"id": "gaia_01", "categorie": "norme_gaia",
     "prompt": "Dans le projet Gaia, quelle est la langue principale des commentaires et de l'interface ? Réponds par un seul mot.",
     "type": "word", "expected": ["français", "francais", "fr"]},
    {"id": "gaia_02", "categorie": "norme_gaia",
     "prompt": "Dans le projet Gaia, doit-on coder en dur les chemins de fichiers (ex : un chemin absolu fixe) ? Réponds par 'oui' ou 'non'.",
     "type": "word", "expected": "non"},
    {"id": "gaia_03", "categorie": "norme_gaia",
     "prompt": "Comment obtenir un chemin de fichier SANS le coder en dur dans Gaia ? Cite le helper (ex : gc.path). Donne le nom de la fonction.",
     "type": "word", "expected": ["path", "gaia_base", "gc.path", "cfg"]},
    {"id": "gaia_04", "categorie": "norme_gaia",
     "prompt": "Que signifie la norme 'Trust=0' dans Gaia ? Réponds par un seul mot parmi : 'verifier', 'confier', 'ignorer'.",
     "type": "word", "expected": ["verifier", "vérifier"]},
    {"id": "gaia_05", "categorie": "norme_gaia",
     "prompt": "Quel encodage faut-il utiliser pour les appels subprocess dans Gaia, et que faire en cas d'erreur de décodage ? Cite l'encodage et la stratégie.",
     "type": "word", "expected": ["utf-8", "utf8", "replace"]},

    # ---- CONNAISSANCES GÉNÉRALES ----
    {"id": "gk_01", "categorie": "connaissances",
     "prompt": "Quelle est la capitale de la France ? Réponds par un seul mot.",
     "type": "word", "expected": "paris"},
    {"id": "gk_02", "categorie": "connaissances",
     "prompt": "Combien font 7 × 8 ? Donne uniquement le résultat.",
     "type": "numeric", "expected": 56},
    {"id": "gk_03", "categorie": "connaissances",
     "prompt": "En quelle année a commencé la Révolution française ? Donne uniquement l'année.",
     "type": "numeric", "expected": 1789},
    {"id": "gk_04", "categorie": "connaissances",
     "prompt": "Quelle est la planète la plus grosse du système solaire ? Réponds par un seul mot.",
     "type": "word", "expected": "jupiter"},
    {"id": "gk_05", "categorie": "connaissances",
     "prompt": "Quel est le symbole chimique de l'eau ? Réponds par un seul mot.",
     "type": "word", "expected": "h2o"},
]


# ---------------------------------------------------------------------------
# Helpers de normalisation / notation
# ---------------------------------------------------------------------------
def _norm(s: str) -> str:
    """Normalise une chaîne pour la comparaison : minuscules, espaces réduits,
    ponctuation de bordure retirée. On CONSERVE les accents (français)."""
    if s is None:
        return ""
    s = str(s).lower().strip()
    s = re.sub(r"\s+", " ", s)
    s = s.strip(" .,;:!?\"'()[]{}")
    return s


def _extract_code(text: str) -> str:
    """Extrait le code Python d'une réponse (bloc ```python ... ``` si présent)."""
    if not text:
        return ""
    m = re.search(r"```(?:python|py)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1).strip()
    return text.strip()


def _run_python(code: str, timeout: int = _CODE_TIMEOUT):
    """Exécute du code Python DE MANIÈRE ISOLÉE (mode -I, timeout borné).
    Trust=0 : on ne fait PAS confiance au code ; toute erreur/timeout => None.
    Aucun chemin en dur : fichier temporaire via tempfile."""
    fd, p = tempfile.mkstemp(suffix=".py")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(code)
        r = subprocess.run(
            [sys.executable, "-I", p],
            capture_output=True, text=True,
            encoding="utf-8", errors="replace",   # norme : jamais UnicodeDecodeError
            timeout=timeout,
        )
        if r.returncode != 0:
            return None
        return r.stdout or ""
    except Exception:
        return None
    finally:
        try:
            os.remove(p)
        except Exception:
            pass


def _grade_code_exec(question: dict, response: str) -> float:
    code = _extract_code(response)
    if not code:
        return 0.0
    out = _run_python(code, timeout=question.get("code_timeout", _CODE_TIMEOUT))
    if out is None:
        return 0.0
    expected = str(question.get("expected", "")).strip()
    return 1.0 if _norm(out) == _norm(expected) else 0.0


def _grade_numeric(question: dict, response: str) -> float:
    if response is None:
        return 0.0
    target = question.get("expected")
    try:
        target_f = float(target)
    except (TypeError, ValueError):
        return 0.0
    nums = re.findall(r"-?\d+(?:[.,]\d+)?", str(response).replace(",", "."))
    for n in nums:
        try:
            if abs(float(n) - target_f) < 1e-6:
                return 1.0
        except ValueError:
            continue
    return 0.0


def _grade_word(question: dict, response: str) -> float:
    if response is None:
        return 0.0
    tokens = question.get("expected")
    if isinstance(tokens, (str, int, float)):
        tokens = [str(tokens)]
    if not tokens:
        return 0.0
    norm_resp = _norm(response)
    found = 0
    for tok in tokens:
        nt = _norm(tok)
        if not nt:
            continue
        if " " in nt:                       # expression multi-mots : sous-chaîne
            if nt in norm_resp:
                found += 1
        else:                              # mot seul : frontière de mot
            if re.search(r"\b" + re.escape(nt) + r"\b", norm_resp):
                found += 1
    return found / len(tokens)


_GRADERS = {
    "code_exec": _grade_code_exec,
    "numeric": _grade_numeric,
    "word": _grade_word,
}


def grade_question(question: dict, response: str) -> float:
    """Note une réponse (0..1) selon le type de question. Jamais d'exception."""
    try:
        gtype = question.get("type", "word")
        grader = _GRADERS.get(gtype, _grade_word)
        return float(grader(question, response))
    except Exception:
        return 0.0


# ---------------------------------------------------------------------------
# Évaluation d'un modèle
# ---------------------------------------------------------------------------
def eval_model(model: str, questions: list[dict] | None = None) -> dict:
    """Évalue UN modèle sur le jeu de questions.

    Pour chaque question : appel ollama_chat (temperature=0.0, fallback=False
    => strictement local et neutre), notation déterministe, latence (ms) et
    tokens mesurés via return_meta.

    Retour : {
      model, n_questions, score_moyen (float 0..1),
      latence_moyenne_ms (float >= 0), tokens_total (int),
      score_par_categorie (dict), details (list[dict])
    }
    """
    qs = questions if questions is not None else QUESTIONS_BANK
    qs = list(qs)
    details: list[dict] = []
    total_score = 0.0
    total_lat = 0
    total_tok = 0
    cat_scores: dict[str, list[float]] = {}

    for q in qs:
        prompt = q.get("prompt", "")
        t0 = time.monotonic()
        try:
            text, meta = ollama_chat(
                [{"role": "user", "content": prompt}],
                model=model,
                return_meta=True,
                temperature=_Q_TEMPERATURE,
                num_predict=_Q_NUM_PREDICT,
                timeout=_Q_TIMEOUT,
                fallback=False,        # local-only, neutre, pas de biais cloud
            )
        except Exception as e:        # robustesse maximale
            text, meta = "", {"latency_ms": 0, "total_tokens": 0, "error": f"{type(e).__name__}: {e}"}
        wall_ms = int((time.monotonic() - t0) * 1000)
        lat_ms = int(meta.get("latency_ms", wall_ms))
        tok = int(meta.get("total_tokens", 0) or 0)
        score = grade_question(q, text)

        total_score += score
        total_lat += lat_ms
        total_tok += tok
        cat = q.get("categorie", "autre")
        cat_scores.setdefault(cat, []).append(score)

        details.append({
            "id": q.get("id"),
            "categorie": cat,
            "type": q.get("type"),
            "prompt": prompt,
            "reponse": (text or "")[:_REPONSE_MAX],
            "score": round(score, 4),
            "latence_ms": lat_ms,
            "tokens": tok,
            "error": meta.get("error", "") or "",
        })

    n = max(len(qs), 1)
    score_par_cat = {
        c: round(sum(v) / len(v), 4) for c, v in cat_scores.items()
    }
    return {
        "model": model,
        "n_questions": len(qs),
        "score_moyen": round(total_score / n, 4),
        "latence_moyenne_ms": round(total_lat / n, 1),
        "tokens_total": int(total_tok),
        "score_par_categorie": score_par_cat,
        "details": details,
    }


# ---------------------------------------------------------------------------
# Benchmark multi-modèles + rapport JSON
# ---------------------------------------------------------------------------
def _local_model_ids() -> list[str]:
    """Modèles réellement évaluables en local (Ollama), sans placeholder cloud."""
    try:
        models = list_models(online=False)
    except Exception:
        models = []
    ids = [m["id"] for m in models if m and not m.get("online_only")]
    if not ids:                        # repli sûr : modèle de config
        ids = [get_model("defaut")]
    # dédoublonnage préservant l'ordre
    seen, out = set(), []
    for i in ids:
        if i not in seen:
            seen.add(i)
            out.append(i)
    return out


def run_benchmark(models: list[str] | None = None,
                  questions: list[dict] | None = None) -> dict:
    """Évalue plusieurs modèles et écrit un rapport JSON dans gc.path('bench').

    - models=None  -> tous les modèles locaux Ollama (via list_models(online=False)).
    - questions=None -> QUESTIONS_BANK.
    Retour : dict rapport (inclut 'rapport_path' et 'rapport_path_latest').
    """
    if models is None:
        models = _local_model_ids()
    model_results = []
    for mid in models:
        try:
            res = eval_model(mid, questions)
        except Exception as e:
            res = {"model": mid, "n_questions": 0, "score_moyen": 0.0,
                   "latence_moyenne_ms": 0.0, "tokens_total": 0,
                   "score_par_categorie": {}, "details": [],
                   "error": f"{type(e).__name__}: {e}"}
        model_results.append(res)

    # agrégats globaux
    scores = [r.get("score_moyen", 0.0) for r in model_results if "error" not in r]
    global_score = round(sum(scores) / len(scores), 4) if scores else 0.0

    rapport = {
        "titre": "Benchmark modèles Gaia (Volume 28)",
        "genere_le": datetime.now().isoformat(timespec="seconds"),
        "version_gaia": cfg("gaia_version", "") or "",
        "ollama_base": cfg("ollama_base", ""),      # lu depuis config, jamais en dur
        "temperature": _Q_TEMPERATURE,
        "n_questions": len(questions if questions is not None else QUESTIONS_BANK),
        "n_modeles": len(model_results),
        "score_moyen_global": global_score,
        "modeles": model_results,
    }

    # écriture du rapport JSON (chemin via gc.path => zéro chemin en dur)
    bench_dir = gaia_path("bench")
    bench_dir.mkdir(parents=True, exist_ok=True)
    stamps = datetime.now().strftime("%Y%m%d_%H%M%S")
    fpath = bench_dir / f"eval_models_{stamps}.json"
    fpath.write_text(json.dumps(rapport, ensure_ascii=False, indent=2),
                     encoding="utf-8")
    # copie 'latest' pour référence stable
    latest = bench_dir / "eval_models_latest.json"
    latest.write_text(json.dumps(rapport, ensure_ascii=False, indent=2),
                      encoding="utf-8")

    rapport["rapport_path"] = str(fpath)
    rapport["rapport_path_latest"] = str(latest)
    return rapport


# ---------------------------------------------------------------------------
# Point d'entrée CLI (optionnel, non bloquant) :
#   python -m core.eval_models            -> benchmark rapide (1 petit modèle)
#   python -m core.eval_models --all      -> tous les modèles locaux
#   python -m core.eval_models qwen2.5:3b -> modèles explicites
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Benchmark modèles Gaia (V28)")
    ap.add_argument("models", nargs="*", help="modèles à évaluer (defaut: 1 petit)")
    ap.add_argument("--all", action="store_true", help="tous les modèles locaux")
    args = ap.parse_args()
    if args.all:
        sel = None
    elif args.models:
        sel = args.models
    else:
        # défaut : le plus petit modèle local connu (démo rapide)
        locaux = _local_model_ids()
        sel = [locaux[0]] if locaux else None
    rep = run_benchmark(sel)
    print(json.dumps({
        "rapport_path": rep["rapport_path"],
        "n_modeles": rep["n_modeles"],
        "score_moyen_global": rep["score_moyen_global"],
        "modeles": [
            {"model": m["model"], "score_moyen": m["score_moyen"],
             "latence_moyenne_ms": m["latence_moyenne_ms"]}
            for m in rep["modeles"]
        ],
    }, ensure_ascii=False, indent=2))
