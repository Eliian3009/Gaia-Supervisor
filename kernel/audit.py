"""
Gaia-OS Gaialyzer — Validateur structurel LLM-free.
Inspiré de validate.sh + meta-audit (LazyIsEfficient + NFhbar/agentic_os).

Invariants vérifiés :
- frontmatter : présence champs requis
- names : name == nom du dossier (kebab-case ou snake_case Gaia natif) ;
  skills imbriqués : name == «{parent}-{feuille}» (ex. pentest-lab/nmap → pentest-nmap)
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
from typing import Optional, Dict, List, Set, Tuple, Any

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent

# Identifiant skill : kebab-case Agent Skills OU snake_case Gaia natif
# (runbook_rag, code_review — distinct de engineering/code-review).
NAME_ID_RE = re.compile(r'^[a-z0-9]+(?:[-_][a-z0-9]+)*$')
# Conservé pour lecteurs / tests historiques
KEBAB_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
# Wikilinks [[target]] — capture le contenu sans les crochets
WIKILINK_RE = re.compile(r'\[\[([^\]]+)\]\]')
# Markdown links [label](target) — capture label et target
MDLINK_RE = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
# Word boundary pattern pour tombstones (évite les faux positifs partiels)
TOMBSTONE_WORD_RE = r'\b({})\b'


def _load_config() -> Dict[str, Any]:
    """Charge la config unique depuis gaia_common.cfg (YAML/JSON/INI simple)."""
    cfg_path = PROJECT / "gaia_common.cfg"
    if not cfg_path.exists():
        return {}
    try:
        import yaml
        with open(cfg_path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception:
        # Fallback minimal si pas de yaml : key=value simple, pas de nesting
        data: Dict[str, Any] = {}
        for line in cfg_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                data[k.strip()] = v.strip().strip('"').strip("'")
        return data


CONFIG = _load_config()
TOMBSTONES: List[str] = CONFIG.get("audit", {}).get("tombstones", [
    "old_vision_module", "deprecated_face_module",
])
REQUIRED_FILES: List[str] = CONFIG.get("audit", {}).get("required_files", [
    "kernel/router.py",
    "kernel/vocab.yaml",
    "kernel/audit.py",
    "kernel/__init__.py",
    "bootstrap.py",
])
VAULT_WIKI: str = CONFIG.get("paths", {}).get("vault_wiki", "vault/wiki")


class Gaialyzer:
    """Auditeur structurel Gaia-OS."""

    def __init__(self, root: Optional[str] = None):
        self.root = Path(root or PROJECT).resolve()
        self.failures: List[Tuple[str, str, str]] = []
        self.warnings: List[Tuple[str, str, str]] = []
        self._md_files: Optional[List[Path]] = None
        self._py_files: Optional[List[Path]] = None
        self._vocab_data: Optional[Dict[str, Any]] = None

    # ── Helpers ──────────────────────────────────────────────

    def _fail(self, tag: str, path: str, reason: str) -> None:
        self.failures.append((tag, path, reason))

    def _warn(self, tag: str, path: str, reason: str) -> None:
        self.warnings.append((tag, path, reason))

    def _read_frontmatter(self, path: Path) -> Optional[Dict[str, str]]:
        """Extract YAML-like frontmatter between first '---' markers."""
        if not path.exists():
            return None
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---"):
            return None
        parts = text.split("---", 2)  # max 3 parties: avant, fm, après
        if len(parts) < 3:
            return None
        fm: Dict[str, str] = {}
        for line in parts[1].strip().split("\n"):
            line = line.strip()
            if ":" in line:
                key, _, val = line.partition(":")
                fm[key.strip()] = val.strip().strip('"').strip("'")
        return fm

    def _scan_files(self) -> None:
        """Scan unique des fichiers .md et .py pour éviter les rglob répétés."""
        if self._md_files is None:
            self._md_files = list(self.root.rglob("*.md"))
        if self._py_files is None:
            self._py_files = list(self.root.rglob("*.py"))

    def _resolve_md_target(self, from_file: Path, ref: str) -> Optional[Path]:
        """
        Résout une référence markdown/wikilink vers un fichier .md existant.
        Gère les refs avec ou sans extension .md, relatifs ou absolus.
        """
        # Normalise: retire .md final s'il y en a un (on le remettra)
        ref_clean = ref[:-3] if ref.lower().endswith(".md") else ref

        # 1. Relatif au fichier source
        target = (from_file.parent / ref_clean).with_suffix(".md")
        if target.exists():
            return target

        # 2. Relatif à la racine du projet
        target = (self.root / ref_clean).with_suffix(".md")
        if target.exists():
            return target

        # 3. Dans vault/wiki/
        target = self.root / VAULT_WIKI / f"{ref_clean}.md"
        if target.exists():
            return target

        return None

    def _load_vocab(self) -> Optional[Dict[str, Any]]:
        """Charge et cache vocab.yaml une seule fois."""
        if self._vocab_data is not None:
            return self._vocab_data
        vocab_path = self.root / "kernel" / "vocab.yaml"
        if not vocab_path.exists():
            return None
        try:
            import yaml
            with open(vocab_path, encoding="utf-8") as fp:
                self._vocab_data = yaml.safe_load(fp) or {}
        except ImportError:
            self._warn("vocab-load", str(vocab_path), "PyYAML non installé")
            return None
        except Exception as e:
            self._warn("vocab-load", str(vocab_path), f"impossible de parser vocab.yaml: {e}")
            return None
        return self._vocab_data

    # ── Checks ───────────────────────────────────────────────

    def check_frontmatter(self) -> None:
        """Vérifie les champs requis dans les SKILL.md / modules."""
        required_keys = {"name", "description"}
        for f in self.root.rglob("SKILL.md"):
            fm = self._read_frontmatter(f)
            if fm is None:
                self._fail("frontmatter", str(f.relative_to(self.root)), "pas de frontmatter valide")
                continue
            for key in required_keys:
                if not fm.get(key):
                    self._fail("frontmatter", str(f.relative_to(self.root)), f"clé manquante ou vide: {key}")

    @staticmethod
    def _nested_skill_name_ok(name: str, parent_dir: str, skill_md: Path) -> bool:
        """ pentest-lab/nmap → name pentest-nmap (table du SKILL parent). """
        grand = skill_md.parent.parent.name
        if not grand or grand in (".",):
            return False
        prefix = grand[: -len("-lab")] if grand.endswith("-lab") else grand
        return name == f"{prefix}-{parent_dir}"

    def check_names(self) -> None:
        """Vérifie name == dossier parent (kebab ou snake), ou nom produit imbriqué."""
        for f in self.root.rglob("SKILL.md"):
            fm = self._read_frontmatter(f)
            if not fm:
                continue
            name = fm.get("name", "")
            parent_dir = f.parent.name
            rel = str(f.relative_to(self.root))
            if name and not NAME_ID_RE.match(name):
                self._fail("names", rel, f"name '{name}' n'est pas kebab-case ni snake_case")
            if name and name != parent_dir and not self._nested_skill_name_ok(name, parent_dir, f):
                self._fail("names", rel, f"name '{name}' != dossier parent '{parent_dir}'")

    def check_dangling_refs(self) -> None:
        """Vérifie les liens [[wikilink]] et [label](file.md)."""
        self._scan_files()
        for f in self._md_files:
            try:
                text = f.read_text(encoding="utf-8")
            except Exception as e:
                self._warn("dangling-ref", str(f.relative_to(self.root)), f"lecture impossible: {e}")
                continue

            rel_path = str(f.relative_to(self.root))

            # [[wikilinks]]
            for match in WIKILINK_RE.finditer(text):
                ref = match.group(1).strip()
                if not self._resolve_md_target(f, ref):
                    self._warn("dangling-ref", rel_path, f"wikilink [[{ref}]] ne résout pas")

            # [label](file.md) — liens markdown standards
            for match in MDLINK_RE.finditer(text):
                label, target = match.groups()
                target = target.strip()
                # Ignore les URLs externes et ancres
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                # Résout le chemin cible
                resolved = self._resolve_md_target(f, target)
                if not resolved:
                    self._warn("dangling-ref", rel_path, f"lien markdown [{label}]({target}) ne résout pas")

    def check_vocab_duplicates(self) -> None:
        """Vérifie pas de doublon dans la table d'intentions (global + par entrée)."""
        data = self._load_vocab()
        if not data:
            return

        vocab_path = str((self.root / "kernel" / "vocab.yaml").relative_to(self.root))
        all_phrases: List[str] = []
        seen_global: Set[str] = set()

        for idx, entry in enumerate(data.get("vocabulary", [])):
            intents = entry.get("intents", [])
            seen_local: Set[str] = set()
            for phrase in intents:
                # Doublon dans la même entrée
                if phrase in seen_local:
                    self._fail("vocab-dup", vocab_path, f"entrée #{idx}: phrase en double dans intents: '{phrase}'")
                seen_local.add(phrase)

                # Doublon global
                if phrase in seen_global:
                    self._fail("vocab-dup", vocab_path, f"phrase en double globalement: '{phrase}'")
                seen_global.add(phrase)
                all_phrases.append(phrase)

    def check_vocab_uncovered(self) -> None:
        """Vérifie que chaque module boot/ a une entrée vocab (route='boot:<name>')."""
        data = self._load_vocab()
        boot_dir = self.root / "boot"
        if not data or not boot_dir.exists():
            return

        vocab_path = str((self.root / "kernel" / "vocab.yaml").relative_to(self.root))

        # Collecte les routes boot:* du vocab
        covered: Set[str] = set()
        for entry in data.get("vocabulary", []):
            route = entry.get("route", "")
            if route.startswith("boot:"):
                covered.add(route[5:])  # retire "boot:"

        # Parcourt boot/ : dossiers (modules) + fichiers .py (scripts) hors __init__.py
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
                self._warn("vocab-uncovered", str(entry.relative_to(self.root)),
                           f"module boot/{mod_name} sans entrée vocab (route='boot:{mod_name}')")

    def check_ship_manifest(self) -> None:
        """Vérifie que les fichiers attendus sont présents (structure minimale)."""
        for path in REQUIRED_FILES:
            full = self.root / path
            if not full.exists():
                self._fail("ship-manifest", path, "fichier requis manquant")

    def check_tombstones(self) -> None:
        """Vérifie aucune référence aux modules purgés (word boundaries)."""
        if not TOMBSTONES:
            return

        # Pattern avec word boundaries pour éviter les faux positifs partiels
        pattern = TOMBSTONE_WORD_RE.format('|'.join(re.escape(t) for t in TOMBSTONES))
        tombstone_re = re.compile(pattern)

        self._scan_files()
        audit_path = (self.root / "kernel" / "audit.py").resolve()

        for f in self._py_files:
            if f.resolve() == audit_path:
                continue  # skip self
            try:
                text = f.read_text(encoding="utf-8")
            except Exception as e:
                self._warn("tombstone", str(f.relative_to(self.root)), f"lecture impossible: {e}")
                continue

            for match in tombstone_re.finditer(text):
                self._fail("tombstone", str(f.relative_to(self.root)),
                           f"référence au module purgé '{match.group(0)}'")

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


def main() -> None:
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