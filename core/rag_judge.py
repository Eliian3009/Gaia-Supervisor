"""
rag_judge.py - Juge isolé de qualité de chunk RAG (Gaia).

Inspiré de Projet-JARVIS (MIT), 100% offline, SANS LLM. Attribue un score
0.0-1.0 à un chunk de texte selon trois critères heuristiques :
  - longueur : ni trop court, ni trop long (fenêtre utile) ;
  - présence de mots-clés informatifs (densité de tokens significatifs) ;
  - diversité lexicale (ratio mots uniques / mots totaux).

AMÉLIORATIONS (2026-08-02) :
  - split_by_markers() : découpe un document en chunks via MARKERS
    (frontmatter `---`, titres `#`, séparateurs `---`, paragraphes vides),
    avec fallback par fenêtre de tokens si aucun marker structurant.
  - judge(chunk, meta=None) : le scoring tient compte des MÉTADONNÉES du
    chunk (source / domain / type) pour un bonus de cohérence contextuelle.

Déterministe, sans réseau, sans modèle. Sert de garde-fou avant indexation.
"""
import re
from typing import Optional

# ── Markers de découpe ──────────────────────────────────────────
# Priorité : frontmatter YAML (--- ... ---), puis titres Markdown (#),
# puis lignes de séparation (---/***), puis paragraphes vides.
_FRONTMATTER_RE = re.compile(r"^---\n.*?\n---\n", re.DOTALL | re.MULTILINE)
_TITLE_RE = re.compile(r"^\s{0,3}#{1,6}\s", re.MULTILINE)
_SEP_RE = re.compile(r"^\s*(?:---+|\*\*\*+|___+)\s*$", re.MULTILINE)
_PARAGRAPH_RE = re.compile(r"\n\s*\n")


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


def split_by_markers(text: str, max_tokens: int = 300):
    """Découpe `text` en chunks via MARKERS structurels.

    Stratégie (déterministe, offline) :
      1. On retire un éventuel frontmatter `--- ... ---` (il devient une
         métadonnée, pas un chunk).
      2. On scanne les frontières dans l'ordre : titres `#`, séparateurs
         `---`/`***`, paragraphes vides.
      3. Si aucun marker trouvé OU un segment dépasse `max_tokens`, on
         retombe sur une fenêtre glissante par tokens.

    Retourne une liste de dicts :
      {"text": str, "meta": {"source_section": str|None, "title": str|None}}
    """
    if not text or not text.strip():
        return []

    # 1) frontmatter
    meta = {}
    fm_match = _FRONTMATTER_RE.match(text)
    if fm_match:
        for line in fm_match.group(0).splitlines()[1:-1]:
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[fm_match.end():]

    # 2) frontières par markers (titres > séparateurs > paragraphes)
    boundaries = []
    for m in _TITLE_RE.finditer(text):
        boundaries.append(m.start())
    for m in _SEP_RE.finditer(text):
        boundaries.append(m.start())
    for m in _PARAGRAPH_RE.finditer(text):
        boundaries.append(m.start())
    boundaries = sorted(set(boundaries))

    chunks = []
    if boundaries:
        prev = 0
        last_title = None
        for b in boundaries + [len(text)]:
            seg = text[prev:b].strip()
            prev = b
            if not seg:
                continue
            # capture le titre si le segment commence par '#'
            title = None
            tm = _TITLE_RE.match(seg)
            if tm:
                title = seg.splitlines()[0].lstrip("# ").strip()[:80]
                last_title = title
            # si le segment est trop long, on le fenêtre
            toks = _tokens(seg)
            if len(toks) > max_tokens:
                for sub in _window(seg, max_tokens):
                    chunks.append({"text": sub, "meta": {**meta, "title": last_title}})
            else:
                chunks.append({"text": seg, "meta": {**meta, "title": last_title}})
    else:
        # 3) fallback fenêtre glissante
        for sub in _window(text, max_tokens):
            chunks.append({"text": sub, "meta": {**meta}})

    return [c for c in chunks if c["text"].strip()]


def _window(text: str, max_tokens: int):
    """Fenêtre glissante par tokens (sans couper les mots)."""
    toks = _tokens(text)
    if len(toks) <= max_tokens:
        yield text.strip()
        return
    words = text.split()
    cur = []
    n = 0
    for w in words:
        cur.append(w)
        n += len(_tokens(w))
        if n >= max_tokens:
            yield " ".join(cur).strip()
            cur = []
            n = 0
    if cur:
        yield " ".join(cur).strip()


def judge(chunk: str, meta: Optional[dict] = None) -> float:
    """Retourne un score de qualité 0.0-1.0 pour `chunk` (sans LLM).

    Combinaison pondérée : longueur 0.4, mots-clés 0.3, diversité 0.3.
    Si `meta` est fourni (dict avec 'source'/'domain'/'type'), un petit
    bonus de cohérence contextuelle est ajouté (max +0.1) : un chunk
    porteur de métadonnées explicites est considéré plus indexable.
    """
    if not chunk or not chunk.strip():
        return 0.0
    toks = _tokens(chunk)
    length = _length_score(len(toks))
    keyword = _keyword_score(toks)
    diversity = _diversity_score(toks)
    score = 0.4 * length + 0.3 * keyword + 0.3 * diversity

    if meta:
        # bonus si le chunk porte une source/domaine identifiable
        ctx = sum(1 for k in ("source", "domain", "type", "title") if meta.get(k))
        score += min(0.1, 0.03 * ctx)

    return round(max(0.0, min(1.0, score)), 4)
