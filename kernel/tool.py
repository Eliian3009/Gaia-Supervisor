"""
kernel/tool.py — Registre d'outils unifié pour Gaia-OS.
Tout ce que Ga-ia peut utiliser : modules/, kernel/*, skills/.
Norme CONVENTIONS.md : retour ok/err.
"""

import sys
import json
import inspect
import importlib
import logging
from pathlib import Path
from typing import Any, Callable, Optional
from dataclasses import dataclass, field

from .config import get as cfg

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent


@dataclass
class Tool:
    """Un outil utilisable par Ga-ia.

    Champs :
        name        — identifiant unique (snake_case)
        description — phrase courte expliquant ce que fait l'outil
        fn          — la fonction/appelable
        category    — domaine (vision, audio, 3d, code, archive, etc.)
        source      — d'où vient l'outil ("module:nom", "kernel:nom", "skill:nom")
        params      — dict {nom: {type, description, required}}
        returns     — description du type de retour (P1 metadata)
        examples    — liste d'exemples d'appel [{kwargs, result}]
        tags        — tags explicites multi-domaines (P1 multi-tags)
        deprecated  — booléen (outil à ne plus utiliser)
    """
    name: str
    description: str
    fn: Callable
    category: str = "general"
    source: str = "unknown"
    params: dict = field(default_factory=dict)
    returns: str = ""
    examples: list = field(default_factory=list)
    tags: list = field(default_factory=list)
    deprecated: bool = False
    sandboxed: bool = False
    sandbox_timeout: int = 30

    def call(self, **kwargs) -> dict:
        """Exécute l'outil. Retourne dict norme CONVENTIONS.md.

        P2 #10 (observabilité) : log structuré (nom, args_hash, durée, succès/échec).
        P2 #11 (sandbox) : si self.sandboxed, exécute dans un subprocess isolé
        (timeout + capture) pour les outils sensibles (delete/flash_firmware/pentest).
        """
        import time, hashlib, logging
        _log = logging.getLogger("gaia.tool.call")
        args_repr = json.dumps(kwargs, default=str, ensure_ascii=False)
        args_hash = hashlib.sha256(args_repr.encode("utf-8")).hexdigest()[:12]
        t0 = time.perf_counter()
        try:
            if getattr(self, "sandboxed", False):
                result = self._call_sandboxed(kwargs)
            else:
                result = self.fn(**kwargs)
            dt = (time.perf_counter() - t0) * 1000
            # Si déjà normé (ok/err), on passe
            if isinstance(result, dict) and "ok" in result:
                ok = result.get("ok", True)
                _log.info("TOOL_CALL name=%s args=%s dt_ms=%.1f ok=%s",
                          self.name, args_hash, dt, ok)
                return result
            _log.info("TOOL_CALL name=%s args=%s dt_ms=%.1f ok=True",
                      self.name, args_hash, dt)
            return {"ok": True, "result": result}
        except Exception as e:
            dt = (time.perf_counter() - t0) * 1000
            _log.warning("TOOL_CALL name=%s args=%s dt_ms=%.1f ok=False err=%s",
                         self.name, args_hash, dt, type(e).__name__)
            return {"ok": False, "error": str(e)}

    def _call_sandboxed(self, kwargs: dict) -> dict:
        """Exécute l'outil dans un subprocess isolé (timeout, capture).

        Sécurité P2 #11 : limite blast-radius des outils sensibles.
        Le résultat doit être JSON-sérialisable (transmis via stdout).
        """
        import subprocess, tempfile, os
        payload = json.dumps({"source": self.source, "name": self.name, "kwargs": kwargs},
                             default=str, ensure_ascii=False)
        # On ré-exécute la fonction via un微型 runner qui importe le module source.
        runner = (
            "import sys, json\n"
            "sys.path.insert(0, sys.argv[1])\n"
            "mod_name, fn_name = sys.argv[2].split(':')\n"
            "mod = __import__(mod_name, fromlist=[fn_name])\n"
            "fn = getattr(mod, fn_name)\n"
            "kw = json.loads(sys.argv[3])\n"
            "r = fn(**kw)\n"
            "print(json.dumps(r, default=str, ensure_ascii=False)[:100000])\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(runner)
            rfile = f.name
        try:
            proc = subprocess.run(
                [sys.executable, rfile, str(PROJECT), self.source, payload],
                capture_output=True, text=True, timeout=getattr(self, "sandbox_timeout", 30),
            )
            if proc.returncode != 0:
                return {"ok": False, "error": f"sandbox exit {proc.returncode}: {proc.stderr[:500]}"}
            try:
                return json.loads(proc.stdout)
            except json.JSONDecodeError:
                return {"ok": True, "result": proc.stdout}
        finally:
            os.unlink(rfile)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "source": self.source,
            "params": self.params,
            "returns": self.returns,
            "examples": self.examples,
            "tags": self.tags,
            "deprecated": self.deprecated,
        }


def tool(category: str = "general", tags: list = None, returns: str = "",
         examples: list = None, deprecated: bool = False,
         sandboxed: bool = False, sandbox_timeout: int = 30):
    """Décorateur pour enregistrer une fonction comme outil Gaia.

    Usage:
        @tool(category="documents", tags=["pdf", "ocr"], returns="dict{ok,text}")
        def pdf_extract_text(pdf_path: str, pages: str = "all") -> dict:
            ...

        @tool(category="system", sandboxed=True, sandbox_timeout=10)  # P2 #11
        def delete(path: str) -> dict:
            ...

    La fonction sera auto-enregistrée dans ToolRegistry au scan_modules().
    """
    def decorator(fn: Callable) -> Callable:
        # Marquer la fonction avec metadata pour scan_modules
        fn._gaia_tool = True
        fn._gaia_tool_category = category
        fn._gaia_tool_name = fn.__name__
        fn._gaia_tool_tags = tags or []
        fn._gaia_tool_returns = returns
        fn._gaia_tool_examples = examples or []
        fn._gaia_tool_deprecated = deprecated
        fn._gaia_tool_sandboxed = sandboxed
        fn._gaia_tool_sandbox_timeout = sandbox_timeout
        return fn
    return decorator


# Mots-clés -> tags multi-domaines (P1 : un outil peut avoir plusieurs tags)
_TAG_RULES = [
    ("camera", "camera"), ("frigate", "frigate"), ("webcam", "camera"),
    ("detect", "detection"), ("ocr", "ocr"), ("face", "face"),
    ("list", "list"), ("get", "getter"), ("set", "setter"),
    ("send", "messaging"), ("encrypt", "security"), ("decrypt", "security"),
    ("backup", "backup"), ("restore", "backup"),
    ("scan", "scanner"), ("bluetooth", "bluetooth"), ("wifi", "wifi"),
    ("mesh", "mesh"), ("smb", "smb"), ("ssh", "ssh"),
    ("oauth", "oauth"), ("graph", "microsoft_graph"), ("email", "email"),
    ("tts", "tts"), ("stt", "stt"), ("voice", "voice"),
    ("stl", "stl"), ("render", "render"), ("trimesh", "trimesh"),
    ("dream", "dream"), ("narrative", "narrative"),
    ("github", "github"), ("skill", "skill"), ("agent", "agent"),
    ("eval", "evaluation"), ("router", "router"),
    ("pdf", "pdf"), ("markdown", "markdown"), ("docx", "docx"),
    ("rag", "rag"), ("qdrant", "qdrant"), ("ollama", "ollama"),
]


def _guess_tags(name: str, doc: str) -> list:
    """Tags multi-domaines dérivés du nom + doc (en plus de la catégorie)."""
    text = (name + " " + doc).lower()
    out = []
    for kw, tag in _TAG_RULES:
        if kw in text and tag not in out:
            out.append(tag)
    return out


def _guess_category(mod_name: str, fn_name: str, doc: str) -> str:
    """Devine la catégorie d'un outil par son nom/doc."""
    doc_lower = (doc + " " + fn_name + " " + mod_name).lower()
    for kw, cat in [
        ("3d", "3d"), ("stl", "3d"), ("cad", "3d"), ("trimesh", "3d"), ("mesh", "3d"),
        ("face", "vision"), ("vision", "vision"), ("camera", "vision"), ("image", "vision"),
        ("detect", "vision"), ("frigate", "vision"), ("ocr", "vision"), ("preview", "vision"),
        ("voice", "audio"), ("tts", "audio"), ("stt", "audio"), ("sound", "audio"),
        ("transcri", "audio"),
        ("archive", "archive"), ("backup", "archive"), ("snapshot", "archive"),
        ("search", "recherche"), ("find", "recherche"),
        ("dream", "creatif"), ("narrative", "creatif"), ("story", "creatif"),
        ("code", "code"), ("standardize", "code"), ("review", "code"), ("codereview", "code"),
        ("config", "system"), ("audit", "system"), ("diag", "system"), ("diagnose", "system"),
        ("agent", "agent"), ("loop", "agent"), ("eval", "agent"),
        ("mesh", "reseau"), ("notify", "reseau"), ("network", "reseau"), ("wifi", "reseau"),
        ("bluetooth", "reseau"), ("bt_", "reseau"), ("smb", "reseau"),
        ("email", "communication"), ("mail", "communication"), ("oauth", "communication"),
        ("github", "communication"), ("graph", "communication"),
        ("presence", "presence"), ("sense", "sense"),
        ("energy", "system"), ("plan", "project"), ("project", "project"),
        ("publish", "project"), ("render", "3d"), ("request_device", "communication"),
    ]:
        if kw in doc_lower:
            return cat
    return "general"


class ToolRegistry:
    """Registre central de tous les outils Gaia-OS.

    Ga-ia interroge ce registre pour savoir ce qu'elle peut faire.
    Les modules s'enregistrent automatiquement au boot (ou lazy).
    """

    def __init__(self, lazy: bool = True):
        self._tools: dict[str, Tool] = {}
        self._categories: dict[str, list[str]] = {}
        self._scanned = False
        self._lazy = lazy
        # Index par tags (multi-catégories pour recherche sémantique)
        self._tags: dict[str, list[str]] = {}

    def _ensure_scanned(self):
        """Lazy scan: ne scanne qu'à la première utilisation."""
        if not self._scanned:
            self.scan_all()
            self._scanned = True

    # ── Index & Tags ────────────────────────────────────────────

    def tools_by_category(self, category: str) -> list[Tool]:
        """Retourne les outils d'une catégorie (O(1) via index)."""
        self._ensure_scanned()
        names = self._categories.get(category, [])
        return [self._tools[n] for n in names if n in self._tools]

    def tools_by_tag(self, tag: str) -> list[Tool]:
        """Retourne les outils tagués (O(1) via index)."""
        self._ensure_scanned()
        names = self._tags.get(tag, [])
        return [self._tools[n] for n in names if n in self._tools]

    def add_tag(self, tool_name: str, tag: str):
        """Ajoute un tag à un outil (pour recherche multi-dimensionnelle)."""
        if tag not in self._tags:
            self._tags[tag] = []
        if tool_name not in self._tags[tag]:
            self._tags[tag].append(tool_name)

    def all_categories(self) -> list[str]:
        """Liste toutes les catégories (O(1))."""
        self._ensure_scanned()
        return sorted(self._categories.keys())

    def all_tags(self) -> list[str]:
        """Liste tous les tags (O(1))."""
        self._ensure_scanned()
        return sorted(self._tags.keys())

    # ── Enregistrement ─────────────────────────────────────────

    def register(self, tool: Tool):
        """Enregistre un outil.

        Collision de nom -> desambiguisation (module__nom) pour que LES DEUX
        outils restent joignables (aucun ecrasement silencieux). Le 1er enregistre
        garde son nom ; les suivants deviennent `module__nom`.
        """
        name = tool.name
        if name in self._tools:
            short = tool.source.split(":")[-1].split(".")[-1] or "dup"
            new_name = f"{short}__{name}"
            while new_name in self._tools:
                new_name += "_"
            tool.name = new_name
        self._tools[tool.name] = tool
        cat = tool.category
        if cat not in self._categories:
            self._categories[cat] = []
        if tool.name not in self._categories[cat]:
            self._categories[cat].append(tool.name)
        # Auto-tags : catégorie + module source + tags explicites + guessed
        self.add_tag(tool.name, cat)
        mod_tag = tool.source.split(":")[-1] if ":" in tool.source else tool.source
        if mod_tag:
            self.add_tag(tool.name, mod_tag)
        for t in tool.tags:
            self.add_tag(tool.name, t)

    def register_fn(self, name: str, description: str, fn: Callable,
                    category: str = None, source: str = None):
        """Enregistre une fonction comme outil (auto-détection des params + métadonnées)."""
        # Détecter les paramètres
        sig = inspect.signature(fn)
        params = {}
        for pname, param in sig.parameters.items():
            if pname in ("self", "cls"):
                continue
            ptype = "string"
            if param.annotation != inspect.Parameter.empty:
                ann = str(param.annotation)
                if "int" in ann.lower():
                    ptype = "integer"
                elif "float" in ann.lower():
                    ptype = "number"
                elif "bool" in ann.lower():
                    ptype = "boolean"
                elif "list" in ann.lower() or "dict" in ann.lower():
                    ptype = "object"
            params[pname] = {
                "type": ptype,
                "description": "",
                "required": param.default == inspect.Parameter.empty,
            }

        # Deviner la catégorie
        doc = (fn.__doc__ or description)
        cat = category or _guess_category(source or "", name, doc)

        # Métadonnées décorateur @tool (P1 + P2 #11 sandbox)
        expl_tags = getattr(fn, "_gaia_tool_tags", []) or []
        returns = getattr(fn, "_gaia_tool_returns", "")
        examples = getattr(fn, "_gaia_tool_examples", []) or []
        deprecated = getattr(fn, "_gaia_tool_deprecated", False)
        sandboxed = getattr(fn, "_gaia_tool_sandboxed", False)
        sandbox_timeout = getattr(fn, "_gaia_tool_sandbox_timeout", 30)
        # Auto-sandbox P2 #11 : outils sensibles (delete/flash/pentest/encrypt critique)
        SENSITIVE = ("delete", "flash_firmware", "pentest", "encrypt_dir", "decrypt_bytes",
                     "force_unpair", "pair_device", "bt_pair")
        if name in SENSITIVE:
            sandboxed = True
            sandbox_timeout = sandbox_timeout or 30
        # Tags guessed (multi-domaines en plus de la catégorie)
        guessed = _guess_tags(name, doc)
        all_tags = list(dict.fromkeys(expl_tags + guessed))

        tool = Tool(
            name=name,
            description=description or doc.strip()[:120],
            fn=fn,
            category=cat,
            source=source or f"fn:{name}",
            params=params,
            returns=returns,
            examples=examples,
            tags=all_tags,
            deprecated=deprecated,
            sandboxed=sandboxed,
            sandbox_timeout=sandbox_timeout,
        )
        self.register(tool)

    # ── Découverte automatique ─────────────────────────────────

    def scan_modules(self):
        """Scanne modules/*.py et enregistre les fonctions publiques."""
        mod_dir = PROJECT / "modules"
        if not mod_dir.exists():
            return

        sys.path.insert(0, str(PROJECT))

        for f in sorted(mod_dir.glob("*.py")):
            if f.name == "__init__.py":
                continue
            mod_name = f"modules.{f.stem}"
            try:
                mod = importlib.import_module(mod_name)
                self._scan_module(mod, mod_name)
            except Exception:
                # Silencieux — le module peut avoir des dépendances manquantes
                pass

    def _scan_module(self, mod, mod_name: str):
        """Analyse un module et enregistre ses fonctions publiques."""
        for name in dir(mod):
            # Filtrer : fonctions publiques, pas les imports/classes
            if name.startswith("_"):
                continue
            obj = getattr(mod, name)
            if not callable(obj) or inspect.isclass(obj):
                continue
            # Éviter les re-exports de typing/pathlib/dataclasses/builtins :
            # leurs __module__ pointent hors du projet (ex. "typing", "pathlib").
            # On n'enregistre QUE les fonctions définies dans ce module projet.
            obj_mod = getattr(obj, "__module__", "") or ""
            if obj_mod != mod_name and not obj_mod.startswith(("modules.", "core.", "kernel.")):
                continue

            # Priorité 1 : décorateur @tool explicite
            if getattr(obj, "_gaia_tool", False):
                cat = getattr(obj, "_gaia_tool_category", "general")
                tool_name = getattr(obj, "_gaia_tool_name", name)
                doc = (obj.__doc__ or "").strip()
                desc = doc.split("\n")[0][:120]
                source = f"module:{mod_name.split('.')[-1]}"
                self.register_fn(tool_name, desc, obj, category=cat, source=source)
                continue

            # Priorité 2 : fonctions avec docstring (heuristique)
            doc = (obj.__doc__ or "").strip()
            if not doc:
                # Fonction sans docstring — ignorée
                continue

            desc = doc.split("\n")[0][:120]
            source = f"module:{mod_name.split('.')[-1]}"
            # Collision : un outil de meme nom existe deja -> warning (P1 coherence)
            if name in self._tools:
                logging.getLogger("gaia.tool").warning(
                    "Outil '%s' collision avec %s — désambiguïsation module__%s dans %s",
                    name, self._tools[name].source, name, source)
            self.register_fn(name, desc, obj, source=source)

    def scan_kernel(self):
        """Enregistre les services kernel comme outils."""
        # Services déjà exposés via SysAPI
        kernel_tools = [
            ("gaialyzer", "Auditer la structure du projet (9 invariants)", "audit", "kernel:audit"),
            ("router_dispatch", "Dispatcher une intention vers la bonne route", "router", "kernel:router"),
            ("scaffold_module", "Créer un nouveau module depuis un template", "code", "kernel:scaffolder"),
            ("vault_query", "Interroger le vault de connaissance", "system", "kernel:vault"),
            ("nodes_list", "Lister les nœuds du cluster", "system", "kernel:node"),
            ("nodes_healthcheck", "Vérifier la santé des nœuds", "system", "kernel:node"),
            ("eventbus_history", "Consulter l'historique des événements", "system", "kernel:eventbus"),
        ]
        for name, desc, cat, src in kernel_tools:
            self.register_fn(name, desc, self._kernel_stub(name), category=cat, source=src)

    def _kernel_stub(self, name: str) -> Callable:
        """Stub pour les outils kernel (appel via SysAPI au runtime)."""
        def _inner(**kwargs):
            try:
                from .sysapi import get_sysapi
                sa = get_sysapi()
                # Mapper les noms d'outils vers les méthodes SysAPI
                mapper = {
                    "gaialyzer": lambda **kw: sa.run_audit(kw.get("section")),
                    "router_dispatch": lambda **kw: sa.router_dispatch(kw.get("intent", "")),
                    "scaffold_module": lambda **kw: {"ok": True, "info": "voir kernel/scaffolder.py"},
                    "vault_query": lambda **kw: {"ok": True, "info": "kernel/vault.py"},
                    "nodes_list": lambda **kw: sa.nodes_status(),
                    "nodes_healthcheck": lambda **kw: sa.nodes_healthcheck(),
                    "eventbus_history": lambda **kw: sa.events(
                        kw.get("filter"), kw.get("limit", 20)),
                }
                fn = mapper.get(name)
                if fn:
                    return fn(**kwargs)
                return {"ok": False, "error": f"outil kernel '{name}' non trouvé"}
            except Exception as e:
                return {"ok": False, "error": str(e)}
        _inner.__name__ = name
        _inner.__doc__ = f"Outil kernel: {name}"
        return _inner

    def scan_skills(self):
        """Enregistre le catalogue skills (SKILL.md Agent Skills + legacy)."""
        try:
            from core import skills as skills_mod
        except Exception:
            try:
                import skills as skills_mod
            except Exception:
                return
        for name, desc, fn in [
            ("skills_list", "Lister les skills Agent Skills / legacy", skills_mod.list_skills),
            ("skills_get", "Charger une skill SKILL.md par nom", skills_mod.get_skill),
            ("skills_match", "Matcher une intention vers des skills (description)", skills_mod.match_skills),
            ("skills_status", "Statut du catalogue skills local", skills_mod.status),
            ("skills_registry_status", "Registre skills Gaia natif", skills_mod.registry_status),
        ]:
            self.register_fn(name, desc, fn, category="skills", source="module:skills")

    def scan_gaia_manifest(self):
        """Manifest unifié 21 apps + audit réorg agents."""
        try:
            from core import gaia_apps_manifest as gam
        except Exception:
            try:
                import gaia_apps_manifest as gam
            except Exception:
                return
        for name, desc, fn in [
            (
                "gaia_apps_manifest_status",
                "Manifest unifié 21 apps — alignement registry/stack HF",
                gam.status,
            ),
            (
                "gaia_reorg_audit",
                "Audit réorg agents — manifest + ponts agent_loop",
                gam.reorg_audit,
            ),
        ]:
            self.register_fn(name, desc, fn, category="system", source="module:gaia_apps_manifest")

    def scan_integrations(self):
        """Enregistre les alias Autopilot / bridges (noms stables)."""
        aliases = [
            ("ruview_presence", "RuView présence CSI", "modules.ruview_bridge", "presence", "sense"),
            ("ruview_claim_check", "RuView claim-check", "modules.ruview_bridge", "claim_check", "sense"),
            ("openship_status", "Openship status projet", "modules.openship_deploy", "openship_status", "deploy"),
            ("openship_list", "Openship lister projets", "modules.openship_deploy", "openship_list", "deploy"),
            ("openship_deploy", "Openship deploy SIM (Autopilot)", "modules.openship_deploy", "openship_deploy", "deploy"),
            ("crg_build", "Code Review Graph build", "modules.code_review_graph_bridge", "build_or_update", "code"),
            ("crg_impact", "Code Review Graph impact", "modules.code_review_graph_bridge", "get_impact_radius", "code"),
            ("worldmonitor_brief", "WorldMonitor brief SIM", "modules.worldmonitor_feed", "brief", "world"),
            ("orca_spawn", "Orca fleet spawn (Autopilot)", "modules.orca_orchestrator", "spawn_fleet", "fleet"),
            ("omniroute", "OmniRoute local route", "modules.omniroute_local", "route", "llm"),
            ("unreal_status", "Unreal statut projet + Remote Control", "modules.unreal_bridge", "unreal_status", "unreal"),
            ("unreal_project_info", "Unreal info .uproject", "modules.unreal_bridge", "unreal_project_info", "unreal"),
            ("unreal_list_source", "Unreal lister sources C++", "modules.unreal_bridge", "unreal_list_source", "unreal"),
            ("unreal_read_source", "Unreal lire source", "modules.unreal_bridge", "unreal_read_source", "unreal"),
            ("unreal_generate_cpp", "Unreal générer C++ (Ollama)", "modules.unreal_bridge", "unreal_generate_cpp", "unreal"),
            ("hermes_review_unreal", "Hermes revue C++ Unreal", "modules.unreal_bridge", "hermes_review_unreal", "unreal"),
            ("hermes_unreal_workflow", "Hermes workflow Unreal complet", "modules.unreal_bridge", "hermes_unreal_workflow", "unreal"),
            ("unreal_write_source", "Unreal écrire source (Trust=0)", "modules.unreal_bridge", "unreal_write_source", "unreal"),
            ("unreal_remote_call", "Unreal Remote Control call", "modules.unreal_bridge", "unreal_remote_call", "unreal"),
            ("unreal_import_asset", "Unreal importe asset (RC)", "modules.unreal_bridge", "unreal_import_asset", "unreal"),
            ("unreal_list_assets", "Unreal liste assets (RC)", "modules.unreal_bridge", "unreal_list_assets", "unreal"),
            ("unreal_spawn_actor", "Unreal spawn actor (RC)", "modules.unreal_bridge", "unreal_spawn_actor", "unreal"),
            ("unreal_remote_status", "Unreal Remote Control healthcheck", "modules.unreal_bridge", "unreal_remote_status", "unreal"),
            ("integrations_status", "Statut des 10 intégrations", "core.integrations_registry", "status", "system"),
            ("autopilot_status", "Statut Autopilot", "core.autopilot", "status", "system"),
            ("autopilot_enqueue", "Enqueue goal Autopilot", "core.autopilot", "enqueue_goal", "system"),
        ]
        for tool_name, desc, mod_name, fn_name, cat in aliases:
            try:
                mod = importlib.import_module(mod_name)
                fn = getattr(mod, fn_name)
            except Exception:
                continue
            self.register_fn(tool_name, desc, fn, category=cat, source=f"alias:{mod_name}")

    def scan_all(self):
        """Scan complet : modules/ + kernel/ + skills + manifest + integrations aliases.

        Idempotent : reset les index avant de rescanner (evite doublons si appele 2x).
        Conserve les outils plugins (source plugin:*) déjà register_fn.
        """
        preserved = [
            t for t in self._tools.values()
            if str(getattr(t, "source", "") or "").startswith("plugin")
        ]
        self._tools = {}
        self._categories = {}
        self._tags = {}
        self.scan_modules()
        self.scan_kernel()
        self.scan_skills()
        self.scan_gaia_manifest()
        self.scan_integrations()
        for tool in preserved:
            self.register(tool)
        self._scanned = True

    # ── Interrogation ──────────────────────────────────────────

    def get(self, name: str) -> Optional[Tool]:
        self._ensure_scanned()
        return self._tools.get(name)

    def find(self, query: str = "", category: str = None, tag: str = None) -> list[Tool]:
        """Trouve des outils par texte, catégorie ou tag."""
        self._ensure_scanned()
        # Si catégorie ou tag spécifié, utiliser l'index O(1)
        if category:
            base = self.tools_by_category(category)
        elif tag:
            base = self.tools_by_tag(tag)
        else:
            base = list(self._tools.values())
        if not query:
            return base
        query_lower = query.lower()
        return [t for t in base if query_lower in t.name.lower() or query_lower in t.description.lower()]

    def list_by_category(self) -> dict[str, list[dict]]:
        self._ensure_scanned()
        return {
            cat: [self._tools[n].to_dict() for n in names if n in self._tools]
            for cat, names in _iter_categories(self._categories)
        }

    def call(self, tool_name: str, /, **kwargs) -> dict:
        """Appelle un outil par son nom. Retour norme CONVENTIONS.md."""
        self._ensure_scanned()
        tool = self._tools.get(tool_name)
        if not tool:
            return {"ok": False, "error": f"outil '{tool_name}' inconnu"}
        # Trust gate (confirmation toujours requise hors zone verte)
        try:
            from core.trust_mode import gate_tool
            blocked = gate_tool(tool_name, kwargs)
            if blocked is not None:
                return blocked
        except Exception:
            pass
        # Ne pas fuiter les flags de confirmation vers l'outil
        clean = {
            k: v for k, v in kwargs.items()
            if k not in ("user_confirmed", "confirmed", "confirm_token")
        }
        return tool.call(**clean)

    def unregister(self, name: str) -> bool:
        """Retire un outil du registre (V140 : déchargement de plugin)."""
        self._ensure_scanned()
        tool = self._tools.pop(name, None)
        if tool is None:
            return False
        names = self._categories.get(tool.category, [])
        if name in names:
            names.remove(name)
        return True

    def count(self) -> int:
        self._ensure_scanned()
        return len(self._tools)

    def export_json(self, path: str = None) -> dict:
        """Exporte le registre en JSON versionné (P1 : detect drift / rollback / CI gate).

        Contenu : total, categories, hash (sur le dump trié), generated_at, tools[].
        Si `path` fourni, écrit le fichier. Retourne le dict.
        """
        self._ensure_scanned()
        tools = [t.to_dict() for t in self._tools.values()]
        payload = {
            "total": len(tools),
            "categories": {c: len(n) for c, n in _iter_categories(self._categories)},
            "tools": sorted(tools, key=lambda t: t["name"]),
        }
        import hashlib
        dump = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        payload["hash"] = hashlib.sha256(dump.encode("utf-8")).hexdigest()[:16]
        from datetime import datetime, timezone
        payload["generated_at"] = datetime.now(timezone.utc).isoformat()
        if path:
            Path(path).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return payload

    def status(self) -> dict:
        self._ensure_scanned()
        cats = {cat: len(names) for cat, names in self._categories.items()}
        return {
            "total": self.count(),
            "categories": cats,
            "tools": [t.to_dict() for t in self._tools.values()],
        }


def _iter_categories(cats: dict) -> list:
    """Helper : itère (cat, names) trié."""
    return sorted(cats.items())


# Singleton
_registry: Optional[ToolRegistry] = None


def reset_tool_registry() -> None:
    """Réinitialise le singleton (tests uniquement)."""
    global _registry
    _registry = None


def get_tool_registry() -> ToolRegistry:
    """Retourne le registre, avec auto-bootstrap sys.path (modules + core + root)."""
    global _registry
    root = PROJECT
    for path in (root, root / "core", root / "modules"):
        sp = str(path)
        if path.is_dir() and sp not in sys.path:
            sys.path.insert(0, sp)
    # Évite l'ombre package kernel/ si un script a mis kernel/ en tête.
    kernel_dir = str(root / "kernel")
    while kernel_dir in sys.path:
        sys.path.remove(kernel_dir)
    if str(root) in sys.path:
        sys.path.remove(str(root))
    sys.path.insert(0, str(root))

    if _registry is None:
        _registry = ToolRegistry(lazy=True)
        # Scan différé (lazy) : déclenché au 1er get/find/count via _ensure_scanned()
    return _registry
