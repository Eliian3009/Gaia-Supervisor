"""
Gaia-OS Scaffolder — Auto-création de modules/apps/skills depuis templates.
Inspiré de meta-add-skill de NFhbar/agentic_os.
"""

import os
import sys
import re
import subprocess
from pathlib import Path
from datetime import datetime
from string import Template

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
TEMPLATES_DIR = PROJECT / "templates"
BOOT_DIR = PROJECT / "boot"
APPS_DIR = PROJECT / "apps"

KEBAB_RE = re.compile(r'^[a-z][a-z0-9-]*$')


class Scaffolder:
    """Crée modules, apps, skills depuis des templates."""

    # Mapping primitive → template dir
    PRIMITIVES = {
        "module": "module",
        "boot": "module",       # alias
        "app-web": "app-web",
        "app-native": "app-native",
        "skill": "skill",
    }

    def __init__(self):
        self.last_created = []

    def scaffold(self, primitive: str, name: str, description: str = "",
                 domain: str = "gaia") -> dict:
        """Crée une nouvelle entité depuis un template.

        Returns:
            dict avec les fichiers créés et les actions d'enregistrement.
        """
        name = name.strip().lower()

        # 1. Validation
        if primitive not in self.PRIMITIVES:
            return {"error": f"Primitive inconnue: {primitive}. "
                             f"Choix: {', '.join(self.PRIMITIVES)}"}
        if not KEBAB_RE.match(name):
            return {"error": f"Nom invalide: '{name}'. Doit être kebab-case."}

        template_dir = TEMPLATES_DIR / self.PRIMITIVES[primitive]
        if not template_dir.exists():
            return {"error": f"Template {template_dir} introuvable"}

        # 2. Déterminer la cible
        target_dir, file_name = self._resolve_target(primitive, name)
        if target_dir.exists():
            return {"error": f"'{target_dir}' existe déjà"}

        # 3. Copier depuis template
        files_created = self._render_template(template_dir, target_dir, {
            "name": name,
            "description": description or f"Module {name} Gaia-OS",
            "domain": domain,
            "display_name": name.replace("-", " ").title(),
            "year": str(datetime.now().year),
        })

        # 4. Enregistrement
        registrations = self._register(primitive, name)

        # 5. Audit post-scaffold
        try:
            subprocess.run(
                [sys.executable, str(HERE / "audit.py"), "--section", "frontmatter"],
                capture_output=True, encoding="utf-8", errors="replace", timeout=10,
            )
        except Exception:
            pass

        self.last_created.append({"primitive": primitive, "name": name})

        return {
            "files": files_created,
            "registrations": registrations,
            "target": str(target_dir),
        }

    def _resolve_target(self, primitive: str, name: str) -> tuple[Path, str]:
        if primitive in ("module", "boot"):
            target = BOOT_DIR / name
            return target, "__init__.py"
        elif primitive == "app-native":
            target = APPS_DIR / "native" / "panels"
            return target, f"{name}.py"
        elif primitive == "app-web":
            target = APPS_DIR / "web" / name
            return target, "routes.py"
        elif primitive == "skill":
            # Toujours skills/ à la racine projet (format Agent Skills).
            parent = PROJECT / "skills"
            parent.mkdir(parents=True, exist_ok=True)
            return parent / name, "SKILL.md"
        return PROJECT / name, "__init__.py"

    def _render_template(self, template_dir: Path, target_dir: Path,
                         vars: dict) -> list[str]:
        files = []
        for tmpl_file in template_dir.rglob("*.tmpl"):
            rel = tmpl_file.relative_to(template_dir)
            # Substituer le nom dans le chemin
            target_name = str(rel).replace(".tmpl", "").replace("{{name}}", vars["name"])
            target_path = target_dir / target_name

            target_path.parent.mkdir(parents=True, exist_ok=True)
            content = tmpl_file.read_text(encoding="utf-8")

            # Template substitution simple
            for key, val in vars.items():
                content = content.replace(f"{{{{ {key} }}}}", val)
                content = content.replace(f"{{{{{key}}}}}", val)

            target_path.write_text(content, encoding="utf-8")
            files.append(str(target_path))

        return files

    def _register(self, primitive: str, name: str) -> list[str]:
        """Enregistre l'entité dans vocab.yaml et autres registres."""
        actions = []

        # Ajouter dans vocab.yaml
        if primitive in ("module", "boot"):
            route = f"boot:{name}"
        elif primitive.startswith("app-"):
            route = f"app:{primitive[4:]}:{name}"
        elif primitive == "skill":
            route = f"os:skill:{name}"
        else:
            route = name

        vocab_path = HERE / "vocab.yaml"
        if vocab_path.exists():
            try:
                import yaml
                with open(vocab_path, encoding="utf-8") as f:
                    data = yaml.safe_load(f) or {"vocabulary": []}
                entry = {"intents": [name], "route": route, "confidence": "medium"}
                data.setdefault("vocabulary", []).append(entry)
                with open(vocab_path, "w", encoding="utf-8") as f:
                    yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
                actions.append(f"vocab: {name} → {route}")
            except Exception as e:
                actions.append(f"vocab ERROR: {e}")

        return actions

    def get_last(self) -> list[dict]:
        return self.last_created
