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


def _tokens(text: str):
    """Découpe le texte en tokens alphanumériques minuscules."""
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)


def _length_score(n_tokens: int) -> float:
    """Score de longueur : optimal entre ~20 et ~300 tokens."""
    if n_tokens <= 0:
        return 0.0
    if n_tokens < 20:
        return n_tokens / 20.0
    if n_tokens <= 300:
        return 1.0
    # décroissance douce au-delà de 300
    return max(0.3, 300.0 / n_tokens)


def _keyword_score(tokens) -> float:
    """Densité de tokens 'informatifs' (>=4 caractères, non purement numériques)."""
    if not tokens:
        return 0.0
    informative = [t for t in tokens if len(t) >= 4 and not t.isdigit()]
    return min(1.0, len(informative) / len(tokens) / 0.6)


def _diversity_score(tokens) -> float:
    """Ratio de diversité lexicale (mots uniques / total)."""
    if not tokens:
        return 0.0
    return len(set(tokens)) / len(tokens)


def judge(chunk: str) -> float:
    """Retourne un score de qualité 0.0-1.0 pour `chunk` (sans LLM).

    Combinaison pondérée : longueur 0.4, mots-clés 0.3, diversité 0.3.
    """
    if not chunk or not chunk.strip():
        return 0.0
    toks = _tokens(chunk)
    length = _length_score(len(toks))
    keyword = _keyword_score(toks)
    diversity = _diversity_score(toks)
    score = 0.4 * length + 0.3 * keyword + 0.3 * diversity
    return round(max(0.0, min(1.0, score)), 4)
