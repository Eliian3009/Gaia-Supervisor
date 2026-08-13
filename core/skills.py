"""
skills.py - Skills Gaia (format Agent Skills / SKILL.md) + legacy flat.

100% offline Trust=0. Compatible anthropics/skills :
  skills/<name>/SKILL.md  (YAML frontmatter name + description + corps)

Rétro-compat : skills/*.md et skills/*.txt (fichiers plats).

API :
  - list_skills() / get_skill(name) / match_skills(query)
  - load_skill_body(name) / apply_skill(name, ctx)
  - load_skills(dir)  (legacy concat)
  - info() / status()  (contrat gaia_common)
"""
from __future__ import annotations

import glob
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    try:
        from core import gaia_common as gc
    except Exception:
        gc = None

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_SKILLS_DIRS = [
    ROOT / "skills",
    ROOT / ".claude" / "skills",
]

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)
_KEBAB_RE = re.compile(r"^[a-z][a-z0-9-]*$")


@dataclass
class Skill:
    """Une skill Agent Skills (ou legacy plate)."""
    name: str
    description: str
    body: str = ""
    path: str = ""
    format: str = "skill.md"  # skill.md | legacy
    metadata: dict = field(default_factory=dict)
    references: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "format": self.format,
            "path": self.path,
            "metadata": self.metadata,
            "references": self.references,
            "body_chars": len(self.body),
        }


def _ok(**data: Any) -> dict:
    if gc is not None and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(message: Any, code: str | None = None) -> dict:
    if gc is not None and hasattr(gc, "err"):
        return gc.err(message, code=code)
    return {"ok": False, "error": str(message)[:160], **({"code": code} if code else {})}


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    """Parse YAML-lite frontmatter (clés simples) sans dépendance PyYAML."""
    m = _FRONTMATTER_RE.match(text.strip() + ("\n" if not text.endswith("\n") else ""))
    if not m:
        # Also try without forcing trailing newline on original
        m = _FRONTMATTER_RE.match(text.lstrip())
    if not m:
        return {}, text
    fm_raw, body = m.group(1), m.group(2)
    fm: dict[str, Any] = {}
    for line in fm_raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, _, val = line.partition(":")
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key:
            fm[key] = val
    return fm, body.strip()


def _skills_roots(directory: str | Path | None = None) -> list[Path]:
    if directory:
        return [Path(directory)]
    roots = []
    for d in DEFAULT_SKILLS_DIRS:
        if d.is_dir():
            roots.append(d)
    if not roots:
        # défaut projet même si vide
        roots.append(ROOT / "skills")
    return roots


def _read_skill_md(path: Path) -> Optional[Skill]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    fm, body = _parse_frontmatter(text)
    name = (fm.get("name") or path.parent.name).strip()
    description = (fm.get("description") or "").strip()
    if not description:
        # Première ligne non vide du body
        for line in body.splitlines():
            if line.strip():
                description = line.strip()[:200]
                break
    if not description:
        description = f"Skill {name}"
    refs = []
    for sub in ("references", "scripts", "assets"):
        d = path.parent / sub
        if d.is_dir():
            refs.extend(str(p.relative_to(path.parent)) for p in sorted(d.rglob("*")) if p.is_file())
    meta = {k: v for k, v in fm.items() if k not in ("name", "description")}
    return Skill(
        name=name,
        description=description,
        body=body,
        path=str(path),
        format="skill.md",
        metadata=meta,
        references=refs,
    )


def _read_legacy(path: Path) -> Optional[Skill]:
    try:
        text = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    if not text:
        return None
    name = path.stem
    first = next((ln.strip() for ln in text.splitlines() if ln.strip()), f"Skill {name}")
    return Skill(
        name=name,
        description=first[:200],
        body=text,
        path=str(path),
        format="legacy",
    )


_REGISTRY_PATH = ROOT / "config" / "skills.json"


def _cfg(key: str, default: Any = None) -> Any:
    if gc is not None and hasattr(gc, "cfg"):
        return gc.cfg(key, default)
    return default


def load_registry_config() -> dict:
    """Charge config/skills.json (registre Gaia natif)."""
    path = Path(str(_cfg("skills_registry_path", str(_REGISTRY_PATH))))
    if not path.is_file():
        path = _REGISTRY_PATH
    if not path.is_file():
        return {}
    try:
        import json
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}




def registry_status() -> dict:
    """État registre Gaia (skills natifs uniquement)."""
    merged = discover_skills()
    return _ok(
        registry_path=str(_REGISTRY_PATH),
        merged_count=len(merged),
    )


def discover_skills(directory: str | Path | None = None) -> list[Skill]:
    """Découvre skills Agent Skills (SKILL.md) + fichiers plats legacy."""
    found: dict[str, Skill] = {}
    for root in _skills_roots(directory):
        if not root.exists():
            continue
        # Format Agent Skills : skills/<name>/SKILL.md (+ nested engineering/)
        for skill_md in sorted(root.rglob("SKILL.md")):
            skill = _read_skill_md(skill_md)
            if skill:
                found[skill.name] = skill
        # Legacy : skills/*.md|*.txt (pas SKILL.md à la racine d'un sous-dossier)
        for ext in (".md", ".txt"):
            for path in sorted(root.glob(f"*{ext}")):
                if path.name.upper() == "SKILL.MD":
                    continue
                if path.name.upper() in ("README.MD", "README.TXT", "LICENSE", "LICENSE.MD"):
                    continue
                skill = _read_legacy(path)
                if skill and skill.name not in found:
                    found[skill.name] = skill
    return sorted(found.values(), key=lambda s: s.name)


def list_skills(directory: str | Path | None = None) -> dict:
    """Liste les skills disponibles (métadonnées seulement)."""
    skills = discover_skills(directory)
    return _ok(
        count=len(skills),
        skills=[s.to_dict() for s in skills],
        dirs=[str(d) for d in _skills_roots(directory)],
    )


def get_skill(name: str, directory: str | Path | None = None) -> dict:
    """Charge une skill complète (body inclus)."""
    name = (name or "").strip().lower()
    for skill in discover_skills(directory):
        if skill.name == name:
            d = skill.to_dict()
            d["body"] = skill.body
            return _ok(**d)
    return _err(f"skill '{name}' introuvable", code="skill_not_found")


def match_skills(query: str, directory: str | Path | None = None, limit: int = 5) -> dict:
    """Match par mots-clés dans name/description (déclenchement type Agent Skills)."""
    q = (query or "").strip().lower()
    if not q:
        return list_skills(directory)
    scored = []
    for skill in discover_skills(directory):
        blob = f"{skill.name} {skill.description}".lower()
        score = 0
        for token in re.findall(r"[a-z0-9\-]+", q):
            if token in blob:
                score += 2 if token in skill.name else 1
        if score:
            scored.append((score, skill))
    scored.sort(key=lambda x: (-x[0], x[1].name))
    hits = [s.to_dict() | {"score": sc} for sc, s in scored[: max(1, int(limit))]]
    return _ok(query=query, hits=hits, count=len(hits))


def load_skill_body(name: str, directory: str | Path | None = None) -> str:
    """Retourne le corps markdown d'une skill ('' si absente)."""
    res = get_skill(name, directory)
    if not res.get("ok"):
        return ""
    return res.get("body") or ""


def apply_skill(name: str, ctx: str, directory: str = "skills") -> str:
    """Injecte le skill `name` en tête de `ctx` (SKILL.md ou legacy)."""
    # Resolve relative to project if needed
    root = Path(directory)
    if not root.is_absolute():
        cand = ROOT / directory
        directory = str(cand if cand.exists() else root)
    body = load_skill_body(name, directory)
    if not body:
        # legacy fallback flat file
        for ext in (".md", ".txt"):
            candidate = os.path.join(directory, name + ext)
            if os.path.isfile(candidate):
                try:
                    with open(candidate, encoding="utf-8") as f:
                        body = f.read().strip()
                except OSError:
                    return ctx
                break
    if body:
        return f"{body}\n\n{ctx}"
    return ctx


def _skill_files(directory: str):
    """Liste triée des fichiers de skills plats (.md/.txt) d'un dossier."""
    if not directory or not os.path.isdir(directory):
        return []
    files = []
    for ext in (".md", ".txt"):
        files.extend(glob.glob(os.path.join(directory, "*" + ext)))
    return sorted(files)


def load_skills(directory: str) -> str:
    """Charge et concatène règles (legacy plats + corps SKILL.md)."""
    parts = []
    # Agent Skills folders
    root = Path(directory) if directory else ROOT / "skills"
    if root.is_dir():
        for skill in discover_skills(root):
            parts.append(f"# SKILL: {skill.name}\n{skill.description}\n\n{skill.body}".strip())
    # Also flat files not already covered
    for path in _skill_files(directory):
        name = os.path.splitext(os.path.basename(path))[0]
        if any(p.startswith(f"# SKILL: {name}") for p in parts):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                content = f.read().strip()
        except OSError:
            continue
        if content:
            parts.append(f"# SKILL: {name}\n{content}")
    return "\n\n".join(parts)


def info() -> dict:
    """Métadonnées module skills (injection / ToolRegistry)."""
    return _ok(
        module="skills",
        offline=True,
        format="agent-skills+legacy",
        description="Skills locaux SKILL.md (Anthropic-compatible) + .md/.txt legacy",
    )


def status() -> dict:
    """État du catalogue skills."""
    res = list_skills()
    reg = registry_status()
    return _ok(
        count=res.get("count", 0),
        dirs=res.get("dirs", []),
        names=[s["name"] for s in res.get("skills", [])],
        registry=reg,
    )


def validate_skill_name(name: str) -> dict:
    """Vérifie kebab-case (spec Agent Skills)."""
    name = (name or "").strip()
    if _KEBAB_RE.match(name):
        return _ok(name=name, valid=True)
    return _err(f"name '{name}' invalide (kebab-case requis)", code="invalid_skill_name")
