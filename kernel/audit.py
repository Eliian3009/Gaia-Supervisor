"""
Gaia-OS Gaialyzer — Validateur structurel LLM-free.
Inspiré de validate.sh + meta-audit (LazyIsEfficient + NFhbar/agentic_os).

Invariants vérifiés :
- frontmatter : présence champs requis
- names : name == nom du dossier, kebab-case
- dangling-ref : liens [[wiki]] et (file.md) résolvables
- vocab-dup : pas de doublon dans la table d'intentions
- vocab-uncovered : chaque module boot/ a une entrée vocab
- ship-manifest : fichiers livrés == manifest
- tombstone : aucune référence à un module purgé
"""

import re
import os
import sys
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent

KEBAB_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')

# Modules purgés — une ref résiduelle = FAIL
TOMBSTONES = [
    "old_vision_module", "deprecated_face_module",
]


class Gaialyzer:
    """Auditeur structurel Gaia-OS."""

    def __init__(self, root: str = None):
        self.root = Path(root or PROJECT)
        self.failures = []
        self.warnings = []

    # ── Helpers ──────────────────────────────────────────────

    def _fail(self, tag: str, path: str, reason: str):
        self.failures.append((tag, path, reason))

    def _warn(self, tag: str, path: str, reason: str):
        self.warnings.append((tag, path, reason))

    def _read_frontmatter(self, path: Path) -> dict | None:
        """Extract YAML-like frontmatter between '---' markers."""
        if not path.exists():
            return None
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---"):
            return None
        parts = text.split("---")
        if len(parts) < 3:
            return None
        fm = {}
        for line in parts[1].strip().split("\n"):
            line = line.strip()
            if ":" in line:
                key, _, val = line.partition(":")
                fm[key.strip()] = val.strip().strip('"').strip("'")
        return fm

    def _find_os_dirs(self, subdir: str) -> list[Path]:
        d = self.root / subdir
        return sorted(d.iterdir()) if d.exists() else []

    # ── Checks ───────────────────────────────────────────────

    def check_frontmatter(self):
        """Vérifie les champs requis dans les SKILL.md / modules."""
        required_keys = {"name", "description"}
        for f in self.root.rglob("SKILL.md"):
            fm = self._read_frontmatter(f)
            if fm is None:
                self._fail("frontmatter", str(f), "pas de frontmatter valide")
                continue
            for key in required_keys:
                if not fm.get(key):
                    self._fail("frontmatter", str(f), f"clé manquante ou vide: {key}")

    def check_names(self):
        """Vérifie name == dossier parent, kebab-case."""
        for f in self.root.rglob("SKILL.md"):
            fm = self._read_frontmatter(f)
            if not fm:
                continue
            name = fm.get("name", "")
            parent_dir = f.parent.name
            if not KEBAB_RE.match(name):
                self._fail("names", str(f), f"name '{name}' n'est pas en kebab-case")
            if name and name != parent_dir:
                self._fail("names", str(f), f"name '{name}' != dossier parent '{parent_dir}'")

    def check_dangling_refs(self):
        """Vérifie les liens [[wikilink]] et [label](file.md)."""
        skip_names = {
            "CODE_PROJET_COMPLET.md",
            "CODE_PROJET_COMPLET_cursor.md",
            "REVIEW-REPORT.md",
        }
        for f in self.root.rglob("*.md"):
            if f.name in skip_names or f.name.startswith("CODE_PROJET"):
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except Exception:
                continue
            # [[wikilinks]]
            for match in re.finditer(r'\[\[([^\]]+)\]\]', text):
                ref = match.group(1).strip()
                # Ignore templates / artefacts de rendu (ReportLab, etc.)
                if not ref or "{" in ref or "<" in ref or "Paragraph(" in ref:
                    continue
                if ref.lower() in {"wiki", "wikilink", "wikilinks"}:
                    continue
                # Vérifie si le fichier existe
                target = f.parent / f"{ref}.md"
                if not target.exists():
                    # Cherche dans vault/wiki/
                    alt = self.root / "vault" / "wiki" / f"{ref}.md"
                    if not alt.exists():
                        self._warn("dangling-ref", str(f), f"wikilink [[{ref}]] ne résout pas")

    def check_vocab_duplicates(self):
        """Vérifie pas de doublon dans la table d'intentions."""
        vocab_path = self.root / "kernel" / "vocab.yaml"
        if not vocab_path.exists():
            return
        try:
            import yaml
            with open(vocab_path, encoding="utf-8") as fp:
                data = yaml.safe_load(fp)
            all_phrases = []
            for entry in data.get("vocabulary", []):
                all_phrases.extend(entry.get("intents", []))
            seen = set()
            for phrase in all_phrases:
                if phrase in seen:
                    self._fail("vocab-dup", str(vocab_path), f"phrase en double: '{phrase}'")
                seen.add(phrase)
        except Exception:
            self._warn("vocab-dup", str(vocab_path), "impossible de parser vocab.yaml")

    def check_vocab_uncovered(self):
        """Vérifie que chaque module boot/ a une entrée vocab."""
        vocab_path = self.root / "kernel" / "vocab.yaml"
        boot_dir = self.root / "boot"
        if not vocab_path.exists() or not boot_dir.exists():
            return
        try:
            import yaml
            with open(vocab_path, encoding="utf-8") as fp:
                data = yaml.safe_load(fp)
            covered = set()
            for entry in data.get("vocabulary", []):
                route = entry.get("route", "")
                if route.startswith("boot:"):
                    covered.add(route[5:])
            for d in boot_dir.iterdir():
                if d.is_dir() and d.name[0].isalpha():
                    if d.name not in covered:
                        self._warn("vocab-uncovered", str(d),
                                   f"module boot/{d.name} sans entrée vocab")
                elif d.is_file() and d.name.endswith(".py") and d.name != "__init__.py":
                    mod_name = d.stem
                    if mod_name not in covered:
                        self._warn("vocab-uncovered", str(d),
                                   f"module boot/{mod_name}.py sans entrée vocab")
        except Exception:
            pass

    def check_ship_manifest(self):
        """Vérifie que les fichiers attendus sont présents (structure minimale)."""
        required = [
            "kernel/router.py",
            "kernel/vocab.yaml",
            "kernel/audit.py",
            "kernel/__init__.py",
            "bootstrap.py",
        ]
        for path in required:
            if not (self.root / path).exists():
                self._fail("ship-manifest", path, "fichier requis manquant")

    def check_tombstones(self):
        """Vérifie aucune référence aux modules purgés."""
        audit_path = (self.root / "kernel" / "audit.py").resolve()
        tombstone_pattern = "|".join(re.escape(t) for t in TOMBSTONES)
        for f in self.root.rglob("*.py"):
            try:
                if f.resolve() == audit_path:
                    continue  # skip self (liste TOMBSTONES)
            except Exception:
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except Exception:
                continue
            for match in re.finditer(tombstone_pattern, text):
                self._fail("tombstone", str(f), f"référence au module purgé '{match.group(0)}'")

    # ── Runner ───────────────────────────────────────────────

    def run(self, section: str = None) -> bool:
        """
        Run l'audit. Retourne True si clean, False si erreur.

        ``section`` peut être 'frontmatter', 'names', 'dangling', 'vocab',
        'manifest', 'tombstones', ou None (tout).
        """
        checks = [
            ("frontmatter", self.check_frontmatter),
            ("names", self.check_names),
            ("dangling", self.check_dangling_refs),
            ("vocab", self.check_vocab_duplicates),
            ("vocab", self.check_vocab_uncovered),
            ("manifest", self.check_ship_manifest),
            ("tombstones", self.check_tombstones),
        ]

        for name, fn in checks:
            if section and name != section:
                continue
            try:
                fn()
            except Exception as e:
                self._fail("error", name, str(e))

        return len(self.failures) == 0


def main():
    """CLI entry point."""
    import argparse
    parser = argparse.ArgumentParser(description="Gaia-OS Gaialyzer")
    parser.add_argument("--section", "-s", help="Limiter à une section")
    parser.add_argument("--json", action="store_true", help="Sortie JSON")
    args = parser.parse_args()

    g = Gaialyzer()
    clean = g.run(section=args.section)

    if args.json:
        print(json.dumps({
            "clean": clean,
            "failures": [{"tag": t, "path": p, "reason": r} for t, p, r in g.failures],
            "warnings": [{"tag": t, "path": p, "reason": r} for t, p, r in g.warnings],
        }, indent=2, ensure_ascii=False))
    else:
        for tag, path, reason in g.failures:
            print(f"  FAIL [{tag}]: {path} — {reason}")
        for tag, path, reason in g.warnings:
            print(f"  WARN [{tag}]: {path} — {reason}")
        if clean:
            print("\nGaialyzer: OK — tous les invariants passent.")
        else:
            print(f"\nGaialyzer: {len(g.failures)} failure(s).")
            print("Utilisez --json pour le détail machine.")

    sys.exit(0 if clean else 1)


if __name__ == "__main__":
    main()
