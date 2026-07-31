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
from typing import Optional

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent

KEBAB_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
WIKILINK_RE = re.compile(r'\[\[([^\]]+)\]\]')
MDLINK_RE = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')


def _load_config() -> dict:
    """Charge la config unique depuis gaia_common.cfg (YAML/JSON/INI simple)."""
    cfg_path = PROJECT / "gaia_common.cfg"
    if not cfg_path.exists():
        return {}
    try:
        import yaml
        with open(cfg_path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception:
        # Fallback minimal si pas de yaml
        data = {}
        for line in cfg_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                data[k.strip()] = v.strip().strip('"').strip("'")
        return data


CONFIG = _load_config()
TOMBSTONES = CONFIG.get("audit", {}).get("tombstones", [
    "old_vision_module", "deprecated_face_module",
])
REQUIRED_FILES = CONFIG.get("audit", {}).get("required_files", [
    "kernel/router.py",
    "kernel/vocab.yaml",
    "kernel/audit.py",
    "kernel/__init__.py",
    "bootstrap.py",
])
VAULT_WIKI = CONFIG.get("paths", {}).get("vault_wiki", "vault/wiki")


class Gaialyzer:
    """Auditeur structurel Gaia-OS."""

    def __init__(self, root: Optional[str] = None):
        self.root = Path(root or PROJECT)
        self.failures = []
        self.warnings = []
        self._md_files: list[Path] = []
        self._py_files: list[Path] = []

    # ── Helpers ──────────────────────────────────────────────

    def _fail(self, tag: str, path: str, reason: str):
        self.failures.append((tag, path, reason))

    def _warn(self, tag: str, path: str, reason: str):
        self.warnings.append((tag, path, reason))

    def _read_frontmatter(self, path: Path) -> Optional[dict]:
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

    def _scan_files(self):
        """Scan unique des fichiers .md et .py pour éviter les rglob répétés."""
        if not self._md_files:
            self._md_files = list(self.root.rglob("*.md"))
        if not self._py_files:
            self._py_files = list(self.root.rglob("*.py"))

    def _resolve_md_target(self, from_file: Path, ref: str) -> Optional[Path]:
        """Résout une référence markdown/wikilink vers un fichier .md existant."""
        # 1. Relatif au fichier source
        target = (from_file.parent / ref).with_suffix(".md")
        if target.exists():
            return target
        # 2. Relatif à la racine du projet
        target = (self.root / ref).with_suffix(".md")
        if target.exists():
            return target
        # 3. Dans vault/wiki/
        target = self.root / VAULT_WIKI / f"{ref}.md"
        if target.exists():
            return target
        return None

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
        self._scan_files()
        for f in self._md_files:
            text = f.read_text(encoding="utf-8")
            # [[wikilinks]]
            for match in WIKILINK_RE.finditer(text):
                ref = match.group(1).strip()
                if not self._resolve_md_target(f, ref):
                    self._warn("dangling-ref", str(f), f"wikilink [[{ref}]] ne résout pas")
            # [label](file.md) — liens markdown standards
            for match in MDLINK_RE.finditer(text):
                label, target = match.groups()
                target = target.strip()
                # Ignore les URLs externes
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                # Résout le chemin cible
                resolved = self._resolve_md_target(f, target)
                if not resolved:
                    self._warn("dangling-ref", str(f), f"lien markdown [{label}]({target}) ne résout pas")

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
        except ImportError:
            self._warn("vocab-dup", str(vocab_path), "PyYAML non installé, check ignoré")
        except Exception as e:
            self._warn("vocab-dup", str(vocab_path), f"impossible de parser vocab.yaml: {e}")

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
            # Parcourt boot/ : dossiers (modules) + fichiers .py (scripts)
            for entry in boot_dir.iterdir():
                if entry.name.startswith(".") or entry.name == "__pycache__":
                    continue
                if entry.is_dir():
                    mod_name = entry.name
                elif entry.is_file() and entry.suffix == ".py" and entry.name != "__init__.py":
                    mod_name = entry.stem
                else:
                    continue
                if mod_name not in covered:
                    self._warn("vocab-uncovered", str(entry),
                               f"module boot/{mod_name} sans entrée vocab (route='boot:{mod_name}')")
        except ImportError:
            self._warn("vocab-uncovered", str(vocab_path), "PyYAML non installé, check ignoré")
        except Exception as e:
            self._warn("vocab-uncovered", str(vocab_path), f"erreur lecture vocab: {e}")

    def check_ship_manifest(self):
        """Vérifie que les fichiers attendus sont présents (structure minimale)."""
        for path in REQUIRED_FILES:
            if not (self.root / path).exists():
                self._fail("ship-manifest", path, "fichier requis manquant")

    def check_tombstones(self):
        """Vérifie aucune référence aux modules purgés."""
        audit_path = str(self.root / "kernel" / "audit.py")
        if not TOMBSTONES:
            return
        tombstone_pattern = '|'.join(re.escape(t) for t in TOMBSTONES)
        self._scan_files()
        for f in self._py_files:
            if str(f.resolve()) == audit_path:
                continue  # skip self
            text = f.read_text(encoding="utf-8")
            for match in re.finditer(tombstone_pattern, text):
                self._fail("tombstone", str(f), f"référence au module purgé '{match.group(0)}'")

    # ── Runner ───────────────────────────────────────────────

    def run(self, section: Optional[str] = None) -> bool:
        """
        Run l'audit. Retourne True si clean, False si erreur.

        ``section`` peut être 'frontmatter', 'names', 'dangling', 'vocab-dup',
        'vocab-uncovered', 'manifest', 'tombstones', ou None (tout).
        """
        checks = [
            ("frontmatter", self.check_frontmatter),
            ("names", self.check_names),
            ("dangling", self.check_dangling_refs),
            ("vocab-dup", self.check_vocab_duplicates),
            ("vocab-uncovered", self.check_vocab_uncovered),
            ("manifest", self.check_ship_manifest),
            ("tombstones", self.check_tombstones),
        ]

        for name, fn in checks:
            if section and name != section:
                continue
            try:
                fn()
            except Exception as e:
                self._fail("error", name, f"exception dans check {name}: {e}")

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