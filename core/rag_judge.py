"""
rag_judge.py - Juge isolé de qualité de chunk RAG (Gaia).

Inspiré de Projet-JARVIS (MIT), 100% offline, SANS LLM. Attribue un score
0.0-1.0 à un chunk de texte selon trois critères heuristiques :
  - longueur : ni trop court, ni trop long (fenêtre utile) ;
  - présence de mots-clés informatifs (densité de tokens significatifs) ;
  - diversité lexicale (ratio mots uniques / mots totaux).

Déterministe, sans réseau, sans modèle. Sert de garde-fou avant indexation.
"""
import re
from typing import List, Set

try:
    from gaia_common.cfg import config as _cfg
except Exception:  # pragma: no cover - fallback si config absente
    _cfg = None


def _get(key: str, default):
    """Lit une valeur dans gaia_common.cfg avec fallback."""
    if _cfg is not None and hasattr(_cfg, "get"):
        return _cfg.get(key, default)
    return default


# --- Configuration centralisée (surchargeable via gaia_common.cfg) ---
_MIN_TOKENS: int = _get("rag_judge.min_tokens", 20)
_MAX_TOKENS_OPT: int = _get("rag_judge.opt_max_tokens", 300)
_MIN_LENGTH_SCORE: float = _get("rag_judge.min_length_score", 0.3)
_KEYWORD_MIN_LEN: int = _get("rag_judge.keyword_min_len", 4)
_KEYWORD_TARGET_RATIO: float = _get("rag_judge.keyword_target_ratio", 0.6)
_W_LENGTH: float = _get("rag_judge.w_length", 0.4)
_W_KEYWORD: float = _get("rag_judge.w_keyword", 0.3)
_W_DIVERSITY: float = _get("rag_judge.w_diversity", 0.3)
_SCORE_PRECISION: int = _get("rag_judge.score_precision", 4)

# Normalisation des poids (somme = 1.0) pour préserver la sémantique relative
_W_SUM = _W_LENGTH + _W_KEYWORD + _W_DIVERSITY
if _W_SUM <= 0.0:  # configuration invalide → poids égaux
    _W_LENGTH = _W_KEYWORD = _W_DIVERSITY = 1.0 / 3.0
else:
    _W_LENGTH /= _W_SUM
    _W_KEYWORD /= _W_SUM
    _W_DIVERSITY /= _W_SUM

# Regex : tokens alphanumériques (lettres/chiffres), exclut underscore, Unicode-aware
_TOKEN_RE = re.compile(r"[^\W_]+", flags=re.UNICODE)
# Détection nombre (entier, décimal, signé, notation scientifique basique)
_NUMBER_RE = re.compile(r"^[-+]?\d+(\.\d+)?([eE][-+]?\d+)?$")


def _tokens(text: str) -> List[str]:
    """Découpe le texte en tokens alphanumériques minuscules (sans underscore)."""
    return _TOKEN_RE.findall(text.lower())


def _is_number(token: str) -> bool:
    """Vérifie si le token est une représentation numérique."""
    return bool(_NUMBER_RE.match(token))


def _length_score(n_tokens: int) -> float:
    """Score de longueur : optimal entre MIN_TOKENS et MAX_TOKENS_OPT."""
    if n_tokens <= 0:
        return 0.0
    if n_tokens < _MIN_TOKENS:
        # protection division par zéro (config invalide)
        return n_tokens / float(_MIN_TOKENS) if _MIN_TOKENS > 0 else 0.0
    if n_tokens <= _MAX_TOKENS_OPT:
        return 1.0
    # décroissance douce au-delà de MAX_TOKENS_OPT, plancher à MIN_LENGTH_SCORE
    return max(_MIN_LENGTH_SCORE, float(_MAX_TOKENS_OPT) / n_tokens)


def _keyword_score(tokens: List[str]) -> float:
    """Densité de tokens 'informatifs' (longueur >= seuil, non numériques)."""
    if not tokens:
        return 0.0
    informative = [t for t in tokens if len(t) >= _KEYWORD_MIN_LEN and not _is_number(t)]
    ratio = len(informative) / len(tokens)
    # Normalisation : 1.0 quand ratio atteint KEYWORD_TARGET_RATIO
    if _KEYWORD_TARGET_RATIO <= 0.0:
        return 1.0 if ratio > 0.0 else 0.0
    return min(1.0, ratio / _KEYWORD_TARGET_RATIO)


def _diversity_score(tokens: List[str]) -> float:
    """Ratio de diversité lexicale (mots uniques / total)."""
    if not tokens:
        return 0.0
    unique: Set[str] = set(tokens)
    return len(unique) / len(tokens)


def judge(chunk: str) -> float:
    """Retourne un score de qualité 0.0-1.0 pour `chunk` (sans LLM).

    Combinaison pondérée : longueur, mots-clés, diversité (poids configurables, normalisés).
    """
    if not chunk or not chunk.strip():
        return 0.0
    toks = _tokens(chunk)
    length = _length_score(len(toks))
    keyword = _keyword_score(toks)
    diversity = _diversity_score(toks)
    score = _W_LENGTH * length + _W_KEYWORD * keyword + _W_DIVERSITY * diversity
    # Clamp + arrondi (précision configurable)
    clamped = max(0.0, min(1.0, score))
    return round(clamped, _SCORE_PRECISION)