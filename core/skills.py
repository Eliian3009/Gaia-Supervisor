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
    """Charge config/skills.json (registre Gaia + pont Jarvis portable)."""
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


def jarvis_skills_enabled() -> bool:
    reg = load_registry_config()
    jp = reg.get("jarvis_portable") or {}
    if jp.get("enabled") is False:
        return False
    return bool(_cfg("jarvis_skills_enabled", jp.get("enabled", False)))


def _jarvis_paths() -> tuple[Optional[Path], Optional[Path]]:
    """Retourne (skills_json, skills_dir) Jarvis portable."""
    reg = load_registry_config()
    jp = reg.get("jarvis_portable") or {}
    json_path = Path(str(_cfg("jarvis_skills_json", jp.get("skills_json", "")) or ""))
    dir_path = Path(str(_cfg("jarvis_skills_dir", jp.get("skills_dir", "")) or ""))
    if not json_path.is_file():
        json_path = None  # type: ignore[assignment]
    if not dir_path.is_dir():
        # Déduire skills_dir depuis skills_json (../skills)
        if json_path:
            guess = json_path.parent.parent / "skills"
            dir_path = guess if guess.is_dir() else None  # type: ignore[assignment]
        else:
            dir_path = None  # type: ignore[assignment]
    return json_path, dir_path


def _load_jarvis_registry_file(path: Path) -> dict:
    try:
        import json
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _parse_jarvis_registry(data: dict) -> tuple[list[str], dict[str, str]]:
    """Extrait noms activés + overrides path depuis skills.json Jarvis."""
    enabled: list[str] = []
    paths: dict[str, str] = {}
    if not data:
        return enabled, paths

    skills_block = data.get("skills")
    if isinstance(skills_block, dict):
        for name, on in skills_block.items():
            if name.startswith("_"):
                continue
            if on is True or str(on).lower() == "true":
                enabled.append(str(name))
            elif isinstance(on, dict) and on.get("enabled", True):
                enabled.append(str(name))
                if on.get("path"):
                    paths[str(name)] = str(on["path"])
        return enabled, paths

    if isinstance(skills_block, list):
        for item in skills_block:
            if isinstance(item, str):
                enabled.append(item)
            elif isinstance(item, dict):
                name = item.get("name") or item.get("id")
                if not name:
                    continue
                if item.get("enabled", True):
                    enabled.append(str(name))
                    if item.get("path"):
                        paths[str(name)] = str(item["path"])
        return enabled, paths

    if isinstance(data.get("enabled"), list):
        enabled.extend(str(x) for x in data["enabled"])

    for entry in data.get("entries") or []:
        if isinstance(entry, str):
            p = entry
            name = Path(p).name
            paths[name] = p
            enabled.append(name)
        elif isinstance(entry, dict) and entry.get("path"):
            p = str(entry["path"])
            name = Path(p).name
            paths[name] = p
            enabled.append(name)

    return enabled, paths


def _skill_from_jarvis_name(
    name: str,
    base_dir: Path,
    *,
    path_override: Optional[str] = None,
) -> Optional[Skill]:
    """Résout une skill Jarvis portable (SKILL.md, legacy .md, ou stub Python)."""
    candidates: list[Path] = []
    if path_override:
        candidates.append(Path(path_override))
    candidates.extend([
        base_dir / name / "SKILL.md",
        base_dir / name / "skill.md",
        base_dir / f"{name}.md",
        base_dir / name / f"{name}.md",
        base_dir / name / "README.md",
    ])
    for p in candidates:
        if p.is_file():
            skill = _read_skill_md(p) if p.name.upper() == "SKILL.MD" else _read_legacy(p)
            if skill:
                skill.metadata = dict(skill.metadata or {})
                skill.metadata["source"] = "jarvis-portable"
                skill.format = "jarvis-portable"
                return skill

    py_dir = base_dir / name
    py_file = base_dir / f"{name}.py"
    if py_dir.is_dir() or py_file.is_file():
        loc = str(py_dir if py_dir.is_dir() else py_file)
        return Skill(
            name=name,
            description=f"Skill Jarvis portable « {name} » (module Python)",
            body=(
                f"# {name}\n\n"
                "Skill importée depuis Jarvis portable (`lib/config/skills.json`).\n"
                "Exécution via supervisor Jarvis ou pont Gaia à venir."
            ),
            path=loc,
            format="jarvis-portable",
            metadata={"source": "jarvis-portable"},
        )
    return None


def discover_jarvis_skills() -> list[Skill]:
    """Découvre skills activées dans Jarvis portable (offline, opt-in)."""
    if not jarvis_skills_enabled():
        return []
    json_path, skills_dir = _jarvis_paths()
    if not json_path:
        return []
    base_dir = skills_dir or json_path.parent.parent / "skills"
    if not base_dir.is_dir():
        return []
    data = _load_jarvis_registry_file(json_path)
    names, path_overrides = _parse_jarvis_registry(data)
    found: list[Skill] = []
    for name in names:
        skill = _skill_from_jarvis_name(name, base_dir, path_override=path_overrides.get(name))
        if skill:
            found.append(skill)
    return found


def registry_status() -> dict:
    """État registre Gaia + pont Jarvis portable."""
    reg = load_registry_config()
    json_path, skills_dir = _jarvis_paths()
    jarvis_names: list[str] = []
    jarvis_error = ""
    if jarvis_skills_enabled():
        if json_path:
            names, _ = _parse_jarvis_registry(_load_jarvis_registry_file(json_path))
            jarvis_names = names
        else:
            jarvis_error = "skills.json Jarvis introuvable"
    jarvis_loaded = discover_jarvis_skills()
    merged = discover_skills()
    return _ok(
        registry_path=str(_REGISTRY_PATH),
        jarvis_enabled=jarvis_skills_enabled(),
        jarvis_skills_json=str(json_path) if json_path else str(_cfg("jarvis_skills_json", "")),
        jarvis_skills_dir=str(skills_dir) if skills_dir else str(_cfg("jarvis_skills_dir", "")),
        jarvis_registry_count=len(jarvis_names),
        jarvis_loaded_count=len(jarvis_loaded),
        jarvis_registry_names=jarvis_names[:50],
        jarvis_error=jarvis_error or None,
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
    # Jarvis portable (local, opt-in) — ne remplace pas les skills Gaia locales
    for skill in discover_jarvis_skills():
        if skill.name not in found:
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
        jarvis=reg,
    )


def validate_skill_name(name: str) -> dict:
    """Vérifie kebab-case (spec Agent Skills)."""
    name = (name or "").strip()
    if _KEBAB_RE.match(name):
        return _ok(name=name, valid=True)
    return _err(f"name '{name}' invalide (kebab-case requis)", code="invalid_skill_name")
