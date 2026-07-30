"""
Gaia-OS Vault — Pipeline connaissance à 3 étages.
raw/ → wiki/ → output/, avec manifest inversé.
Inspiré du vault de NFhbar/agentic_os.
"""

import re
import json
from pathlib import Path
from datetime import datetime
from typing import Optional

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
VAULT_DIR = PROJECT / "vault"

# Archetypes supportés
ARCHETYPES = {"entity", "decision", "runbook", "reference", "note", "change"}

WIKILINK_RE = re.compile(r'\[\[([^\]]+)\]\]')


class Vault:
    """Gestionnaire du pipeline connaissance Gaia-OS."""

    def __init__(self, vault_root: str = None):
        self.root = Path(vault_root or VAULT_DIR)
        self.raw_dir = self.root / "raw"
        self.wiki_dir = self.root / "wiki"
        self.output_dir = self.root / "output"
        self.index_dir = self.root / ".index"
        self._ensure_dirs()

    def _ensure_dirs(self):
        for d in [self.raw_dir, self.wiki_dir, self.output_dir, self.index_dir]:
            d.mkdir(parents=True, exist_ok=True)

    # ── Curating (raw → wiki) ────────────────────────────────

    def curate(self, raw_name: str, wiki_name: str, archetype: str = "note",
               domain: str = "general", frontmatter: dict = None) -> Path:
        """Déplace un fichier raw/ vers wiki/ avec frontmatter."""
        src = self.raw_dir / raw_name
        if not src.exists():
            raise FileNotFoundError(f"raw/{raw_name} introuvable")

        if archetype not in ARCHETYPES:
            raise ValueError(f"Type inconnu: {archetype}. "
                             f"Choix: {', '.join(sorted(ARCHETYPES))}")

        domain_dir = self.wiki_dir / domain
        domain_dir.mkdir(parents=True, exist_ok=True)
        dst = domain_dir / f"{wiki_name}.md"

        # Lire le contenu brut
        content = src.read_text(encoding="utf-8")

        # Construire le frontmatter
        fm = {
            "type": archetype,
            "title": wiki_name.replace("-", " ").title(),
            "created": datetime.now().isoformat(),
            "domain": domain,
        }
        if frontmatter:
            fm.update(frontmatter)

        # Format markdown avec frontmatter
        fm_lines = ["---"]
        for k, v in fm.items():
            fm_lines.append(f"{k}: {v}")
        fm_lines.append("---")

        dst.write_text("\n".join(fm_lines) + "\n\n" + content, encoding="utf-8")
        return dst

    # ── Manifest (index inversé) ─────────────────────────────

    def build_manifest(self) -> dict:
        """Reconstruit l'index des entrées wiki + leurs backlinks."""
        manifest = {}
        for f in sorted(self.wiki_dir.rglob("*.md")):
            content = f.read_text(encoding="utf-8")
            rel = f.relative_to(self.wiki_dir)
            manifest[f.stem] = {
                "path": str(rel),
                "wikilinks": WIKILINK_RE.findall(content),
                "type": self._extract_frontmatter_key(content, "type") or "unknown",
                "domain": self._extract_frontmatter_key(content, "domain") or "general",
            }

        # Calculer les backlinks (inverse)
        backlinks = {}
        for name, entry in manifest.items():
            for link in entry["wikilinks"]:
                backlinks.setdefault(link, []).append(name)

        for name in manifest:
            manifest[name]["backlinks"] = backlinks.get(name, [])

        # Sauvegarder l'index
        index_path = self.index_dir / "manifest.json"
        index_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return manifest

    def _extract_frontmatter_key(self, content: str, key: str) -> Optional[str]:
        """Extrait une clé du frontmatter YAML."""
        if not content.startswith("---"):
            return None
        parts = content.split("---", 2)
        if len(parts) < 3:
            return None
        for line in parts[1].strip().split("\n"):
            if line.strip().startswith(f"{key}:"):
                return line.strip().split(":", 1)[1].strip()
        return None

    # ── Search ───────────────────────────────────────────────

    def search(self, query: str, max_results: int = 10) -> list[dict]:
        """Recherche simple dans les entrées wiki (filename + contenu)."""
        results = []
        for f in self.wiki_dir.rglob("*.md"):
            content = f.read_text(encoding="utf-8")
            if query.lower() in content.lower():
                results.append({
                    "path": str(f.relative_to(self.wiki_dir)),
                    "score": content.lower().count(query.lower()),
                })
        results.sort(key=lambda x: -x["score"])
        return results[:max_results]

    # ── Stats ────────────────────────────────────────────────

    def stats(self) -> dict:
        """Statistiques du vault."""
        raw_count = len(list(self.raw_dir.glob("*.md")))
        wiki_count = len(list(self.wiki_dir.rglob("*.md")))
        output_count = len(list(self.output_dir.glob("*.md")))

        types = {}
        for f in self.wiki_dir.rglob("*.md"):
            t = self._extract_frontmatter_key(f.read_text(encoding="utf-8"), "type") or "unknown"
            types[t] = types.get(t, 0) + 1

        return {
            "raw": raw_count,
            "wiki": wiki_count,
            "output": output_count,
            "types": types,
        }
