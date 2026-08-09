"""core/nl_intents.py — Routeur d'intentions NL → outils Gaia-Opal (21 apps).

Permet de demander en langage courant une fonctionnalité de n'importe quel module.
Utilisé par gaia_chat.GaiaAgent et modules/agent_loop (goals Autopilot).
"""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

# Outils mutatifs / cloud — exécution directe interdite (Trust=0) ; ouvrir l'app ou enqueue.
TRUST_BLOCKED_TOOLS = frozenset({
    "confirm_send", "mail_confirm_send", "delete_message",
    "wifi_connect", "wifi_disconnect", "wifi_force",
    "bt_pair", "bt_connect", "bt_disconnect", "bt_force",
    "openship_deploy", "orca_spawn",
    "graph_send_draft", "graph_delete_message", "graph_reply", "graph_forward",
})

# Enqueue Autopilot pour ces outils si demandés en NL
AUTOPILOT_ENQUEUE_TOOLS = frozenset({"openship_deploy", "orca_spawn"})


def _norm(text: str) -> str:
    text = (text or "").lower().strip()
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def _strip_prefix(text: str, patterns: list[str]) -> str:
    t = text.strip()
    tn = _norm(t)
    for pat in sorted(patterns, key=len, reverse=True):
        pn = _norm(pat)
        if tn.startswith(pn):
            return t[len(pat):].strip(" :—-.,;")
        idx = tn.find(pn)
        if idx >= 0:
            return t[idx + len(pat):].strip(" :—-.,;")
    return t


def _re_group(patterns: list[str], text: str, group: int = 1) -> str:
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m and m.lastindex and m.group(group):
            return m.group(group).strip(" .,;:!?\"'")
    return ""


@dataclass
class IntentSpec:
    id: str
    app_id: str
    tool: str
    triggers: tuple[str, ...]
    verbs: tuple[str, ...] = ()
    priority: int = 10
    param_patterns: tuple[str, ...] = ()
    param_key: str = "text"
    default_kwargs: dict[str, Any] = field(default_factory=dict)
    trust_blocked: bool = False
    enqueue_autopilot: bool = False
    open_only: bool = False
    label: str = ""


@dataclass
class IntentMatch:
    spec: IntentSpec
    score: float
    kwargs: dict[str, Any]
    raw_text: str


@dataclass
class IntentResult:
    ok: bool
    app_id: str
    tool: str
    message: str
    tool_result: dict[str, Any] | None = None
    enqueue: bool = False


def _build_specs() -> list[IntentSpec]:
    P = IntentSpec
    return [
        # ── Hub & Agent ──────────────────────────────────────────
        P("cube_home", "cube", "", ("dashboard", "accueil", "cube", "tableau de bord"),
          priority=5, open_only=True, label="Dashboard Cube"),
        P("autopilot_on", "autopilot", "__autopilot_on__",
          ("autopilot on", "active l'autopilot", "active autopilot", "mode autonome"),
          verbs=("active", "demarre", "lance"), priority=40, label="Autopilot ON"),
        P("autopilot_off", "autopilot", "__autopilot_off__",
          ("autopilot off", "desactive l'autopilot", "desactive autopilot", "arrete l'autopilot"),
          verbs=("desactive", "arrete", "stop"), priority=40, label="Autopilot OFF"),
        P("autopilot_kill", "autopilot", "__autopilot_kill__",
          ("kill switch", "kill-switch", "autopilot kill", "urgence autopilot"),
          priority=45, label="Kill-switch Autopilot"),
        P("skills_list", "skills", "__skills_list__",
          ("liste les skills", "lister skills", "mes skills", "catalogue skills", "skills", "competences"),
          verbs=("liste", "lister", "montre"), priority=25, label="Lister skills"),
        P("skills_match", "skills", "__skills_match__",
          ("trouve skill", "match skill", "quelle skill", "skill"),
          verbs=("trouve", "match", "cherche"), priority=30,
          param_patterns=(r"(?:skill|competence)\s+(?:pour\s+)?(.+)", r"trouve skill\s+(.+)"),
          label="Matcher skill"),

        # ── Images & Créatif ─────────────────────────────────────
        P("illustrate_image", "dreams", "illustrate",
          ("image", "illustration", "dessin", "dessine", "photo", "genere une image",
           "génère une image", "cree une image", "crée une image", "fais une image",
           "dessine moi", "illustre", "generate image", "draw"),
          verbs=("genere", "génère", "cree", "crée", "dessine", "fais", "illustre", "draw"),
          priority=50,
          param_patterns=(
              r"(?:genere|génère|cree|crée|dessine|fais|illustre)\s+(?:une\s+)?(?:image|illustration|photo|dessin)?\s*(?:de|d'|du|des|moi|:)?\s*(.+)",
              r"(?:image|illustration)\s+(?:de|d'|du|des)\s+(.+)",
              r"(?:dessine|illustre)\s+(?:moi\s+)?(.+)",
          ),
          param_key="text", label="Générer image (SD local)"),
        P("dream_cycle", "dreams", "dream_cycle",
          ("reve", "rêve", "dream", "onirique", "cycle onirique"),
          verbs=("rever", "rêver", "genere un reve", "génère un rêve", "nouveau reve"),
          priority=35, label="Nouveau rêve Gaia"),
        P("dream_last", "dreams", "dream_last",
          ("dernier reve", "dernier rêve", "raconte ton reve", "raconte ton rêve"),
          priority=38, label="Dernier rêve"),
        P("dream_history", "dreams", "dream_all",
          ("historique reve", "historique rêve", "mes reves", "mes rêves"),
          default_kwargs={"limit": 10}, priority=30, label="Historique rêves"),
        P("stl_generate", "studio3d", "generate",
          ("stl", "piece 3d", "pièce 3d", "modele 3d", "modèle 3d", "impression 3d"),
          verbs=("genere", "génère", "cree", "crée", "fabrique"),
          priority=45,
          param_patterns=(
              r"(?:genere|génère|cree|crée|fabrique)\s+(?:un\s+)?(?:stl|modele 3d|modèle 3d|piece 3d|pièce 3d)\s*(?:de|d'|du|des|:)?\s*(.+)",
              r"(?:stl|3d)\s+(?:de|d'|du|des)\s+(.+)",
          ),
          param_key="prompt", label="Générer STL"),
        P("unreal_status", "studio3d", "unreal_status",
          ("statut unreal", "état unreal", "unreal status", "projet unreal"),
          priority=35, label="Statut Unreal"),
        P("unreal_list", "studio3d", "unreal_list_source",
          ("liste sources unreal", "fichiers unreal", "sources c++ unreal"),
          priority=34, label="Sources Unreal"),
        P("unreal_build", "studio3d", "unreal_build",
          ("compile unreal", "build unreal", "compilation unreal"),
          verbs=("compile", "build"), priority=40, trust_blocked=True, label="Build Unreal"),
        P("unreal_generate", "studio3d", "unreal_generate_cpp",
          ("code unreal", "génère c++ unreal", "genere c++ unreal", "actor unreal", "blueprint c++"),
          verbs=("code", "genere", "génère", "cree", "crée"),
          priority=46,
          param_patterns=(
              r"(?:code|genere|génère|cree|crée)\s+(?:un\s+)?(?:actor|component|classe)?\s*(?:unreal)?\s*(?:qui\s+)?(.+)",
              r"unreal\s+(.+)",
          ),
          param_key="prompt", label="Générer C++ Unreal"),
        P("hermes_unreal", "studio3d", "hermes_unreal_workflow",
          ("hermes unreal", "workflow unreal", "revue unreal hermes"),
          verbs=("hermes", "revue", "workflow"),
          priority=48,
          param_patterns=(r"(?:hermes|workflow)\s+unreal\s+(.+)", r"unreal\s+hermes\s+(.+)"),
          param_key="prompt", label="Workflow Hermes × Unreal"),
        P("codegraph_build", "codegraph", "crg_build",
          ("construis le graphe", "build graphe", "indexe le code", "code graph build",
           "code graph", "graphe de code", "impact radius"),
          verbs=("build", "construis", "indexe"), priority=30, label="Build Code Graph"),
        P("codegraph_impact", "codegraph", "crg_impact",
          ("impact code", "rayon impact", "quel impact", "impact", "blast radius"),
          verbs=("impact", "analyse"),
          param_patterns=(r"impact\s+(?:sur\s+)?(.+\.py)", r"fichiers?\s+(.+)"),
          param_key="files", label="Impact Code Graph"),
        P("deploy_status", "deploy", "openship_status",
          ("statut deploy", "statut deploiement", "état deploy", "openship",
           "deploy", "deploiement", "déploiement"),
          verbs=("statut", "status", "etat", "état"), priority=28, label="Statut Deploy"),
        P("deploy_list", "deploy", "openship_list",
          ("liste projets deploy", "projets openship"),
          priority=27, label="Lister projets Deploy"),
        P("deploy_enqueue", "deploy", "openship_deploy",
          ("deploie", "déploie", "deploy le projet", "lance le deploy", "deploy"),
          verbs=("deploie", "déploie", "deploy"),
          priority=42, trust_blocked=True, enqueue_autopilot=True,
          param_patterns=(r"(?:deploie|déploie|deploy)\s+(?:le\s+)?(?:projet\s+)?(.+)",),
          param_key="project", default_kwargs={"project": "gaia-opal"},
          label="Enqueue deploy"),
        P("github_search", "github", "search_repos",
          ("cherche repo", "recherche github", "trouve repo", "github", "repo", "dépôt", "depot"),
          verbs=("cherche", "recherche", "trouve", "search"),
          priority=35,
          param_patterns=(
              r"(?:cherche|recherche|trouve|search)\s+(?:sur\s+)?(?:github\s+)?(?:repo\s+)?(.+)",
              r"github\s+(.+)",
          ),
          param_key="query", label="Recherche GitHub"),

        # ── Intégrations ─────────────────────────────────────────
        P("sense_presence", "sense", "ruview_presence",
          ("presence", "présence", "ruview", "csi", "qui est dans", "sense", "piece", "pièce", "salon"),
          verbs=("presence", "présence", "detecte", "détecte"),
          priority=30, default_kwargs={"room": "salon"}, param_key="room",
          param_patterns=(r"(?:dans|piece|pièce)\s+(?:la\s+)?(\w+)",),
          label="Présence RuView"),
        P("world_brief", "world", "worldmonitor_brief",
          ("brief monde", "brief geopolitique", "brief géopolitique", "actualites", "actualités",
           "world", "monde", "geopolitique", "géopolitique", "news"),
          verbs=("brief", "resume", "résume", "actualite"),
          priority=32, default_kwargs={"category": "world"}, param_key="category",
          label="Brief WorldMonitor"),
        P("fleet_enqueue", "fleet", "orca_spawn",
          ("lance la fleet", "lance fleet", "spawn orca", "agents paralleles", "fleet", "orca"),
          verbs=("lance", "spawn", "enqueue"),
          priority=40, trust_blocked=True, enqueue_autopilot=True,
          param_patterns=(r"fleet\s+(.+)", r"orca\s+(.+)"),
          param_key="goals", label="Enqueue Fleet"),

        # ── Quotidien ────────────────────────────────────────────
        P("agenda_list", "agenda", "agenda_list",
          ("mon agenda", "mes taches", "mes tâches", "quoi aujourd'hui", "planning",
           "agenda", "tache", "tâche", "rappel", "rendez-vous"),
          verbs=("liste", "lister", "affiche", "montre", "quoi"),
          priority=25, label="Lister agenda"),
        P("agenda_add", "agenda", "agenda_add",
          ("ajoute a l'agenda", "ajoute à l'agenda", "nouveau rappel", "nouvelle tache"),
          verbs=("ajoute", "ajouter", "cree", "crée", "planifie"),
          priority=38,
          param_patterns=(
              r"(?:ajoute|ajouter|planifie)\s+(?:a l'agenda|à l'agenda|un rappel|une tache|une tâche)?\s*(.+)",
              r"(?:rappel|tache|tâche)\s*:\s*(.+)",
          ),
          param_key="text", label="Ajouter agenda"),
        P("agenda_overview", "agenda", "overview",
          ("synthese agenda", "synthèse agenda", "overview agenda", "resume du jour"),
          priority=33, label="Synthèse agenda"),
        P("mail_draft", "mail", "draft",
          ("redige un mail", "rédige un mail", "brouillon mail", "ecris un email",
           "mail", "email", "courriel"),
          verbs=("redige", "rédige", "ecris", "écris", "brouillon"),
          priority=35, open_only=True, label="Brouillon mail (UI)"),
        P("mail_list", "mail", "list_messages",
          ("mes emails", "ma boite", "ma boîte", "messages mail", "mail", "email", "courriel", "boite", "boîte"),
          verbs=("liste", "lire", "affiche"), priority=28, label="Boîte mail"),
        P("files_query", "files", "query",
          ("cherche dans mes documents", "question documents", "interroge mes fichiers",
           "document", "fichier", "rag", "corpus"),
          verbs=("cherche", "interroge", "question", "query"),
          priority=35,
          param_patterns=(
              r"(?:cherche|question|interroge)\s+(?:dans\s+)?(?:mes\s+)?(?:documents?|fichiers?)?\s*(.+)",
              r"rag\s+(.+)",
          ),
          param_key="question", label="Requête RAG"),
        P("files_index", "files", "index_docs",
          ("indexe les documents", "indexe mes fichiers", "reindexe"),
          verbs=("indexe", "réindexe", "reindexe"), priority=30, label="Indexer documents"),
        P("files_snapshots", "files", "list_snapshots",
          ("snapshots", "archives fichiers", "liste snapshots"),
          priority=25, label="Snapshots"),

        # ── Centre d'intelligence ────────────────────────────────
        P("know_add", "knowledge", "__knowledge_add__",
          ("ajoute au savoir", "ajoute dans le savoir", "apprends que", "retiens que",
           "mémorise que", "memorise que", "souviens-toi"),
          verbs=("ajoute", "apprends", "retiens", "mémorise", "memorise"),
          priority=45,
          param_patterns=(
              r"(?:ajoute au savoir|retiens|mémorise|memorise|apprends)(?:\s+que)?\s+(.+)",
          ),
          param_key="text", label="Ajouter au savoir"),
        P("know_search", "knowledge", "__knowledge_search__",
          ("cherche dans le savoir", "cherche dans mes connaissances", "question savoir",
           "interroge le savoir", "connaissance"),
          verbs=("cherche", "interroge", "question"),
          priority=42,
          param_patterns=(
              r"cherche dans (?:le |mes )?(?:savoir|connaissances?)\s+(.+)",
              r"question savoir\s+(.+)",
          ),
          param_key="question", label="Chercher savoir"),
        P("know_index", "knowledge", "__knowledge_index__",
          ("indexe le savoir", "indexe tout", "reindexe le savoir", "chunk le savoir"),
          verbs=("indexe", "reindexe", "chunk"), priority=38, label="Indexer savoir"),
        P("know_status", "knowledge", "__knowledge_status__",
          ("état du savoir", "etat du savoir", "stats savoir", "centre intelligence"),
          priority=30, label="État savoir"),

        # ── Système ──────────────────────────────────────────────
        P("wifi_scan", "network", "wifi_scan",
          ("scan wifi", "scanne le wifi", "reseaux wifi", "réseaux wifi", "wifi", "wi-fi", "reseau", "réseau"),
          verbs=("scan", "scanne", "liste", "cherche"), priority=40, label="Scan Wi-Fi"),
        P("wifi_status", "network", "wifi_status",
          ("statut wifi", "suis-je connecte", "suis-je connecté", "connexion wifi"),
          priority=35, label="Statut Wi-Fi"),
        P("bt_scan", "network", "bt_scan",
          ("scan bluetooth", "scan bt", "appareils bluetooth", "bluetooth", "bt"),
          verbs=("scan", "scanne", "liste"),
          priority=38, label="Scan Bluetooth"),
        P("bt_status", "network", "bt_status",
          ("statut bluetooth", "statut bt"), priority=33, label="Statut Bluetooth"),
        P("health_diagnose", "health", "diagnose",
          ("diagnostic", "diagnostique", "sante systeme", "santé système", "sante", "santé", "health"),
          verbs=("diagnose", "diagnostique", "verifie", "vérifie"),
          priority=35, label="Diagnostic santé"),
        P("health_snapshot", "health", "health_snapshot",
          ("snapshot sante", "snapshot santé", "etat cluster", "état cluster", "cluster", "noeud", "nœud"),
          priority=30, label="Snapshot santé"),
        P("health_stack", "health", "__health_stack__",
          ("stack os", "etat gaia", "état gaia", "backends"),
          priority=28, label="Stack OS"),
        P("vision_cameras", "vision", "list_cameras",
          ("liste cameras", "liste caméras", "mes cameras", "mes caméras", "camera", "caméra", "vision"),
          verbs=("liste", "lister", "affiche"), priority=35, label="Lister caméras"),
        P("vision_status", "vision", "get_status",
          ("statut vision", "presence camera", "présence caméra", "detection faciale"),
          priority=32, label="Statut vision"),
        P("face_recognize", "vision", "face_detect",
          ("reconnais", "reconnaître visage", "detecte visage", "détecte visage", "qui est sur", "identifie personne"),
          verbs=("reconnais", "detecte", "détecte", "identifie"), priority=52,
          label="Reconnaître un visage"),
        P("face_verify", "vision", "face_verify",
          ("verifie identite", "vérifie identité", "meme personne", "même personne", "est-ce la meme", "est-ce la même"),
          verbs=("verifie", "vérifie", "compare"), priority=52,
          label="Vérifier une identité"),
        P("voice_speak", "voice", "speak",
          ("dis ", "dis-moi", "parle", "prononce", "lis ", "voix", "tts", "synthese", "synthèse"),
          verbs=("dis", "parle", "prononce", "lis"),
          priority=38,
          param_patterns=(
              r"(?:dis(?:-moi)?|parle|prononce|lis)\s+(.+)",
              r"(?:tts|voix)\s*:\s*(.+)",
          ),
          param_key="text", label="Synthèse vocale"),
        P("voice_devices", "voice", "list_audio_devices",
          ("peripheriques audio", "périphériques audio", "micros", "enceintes"),
          priority=28, label="Périphériques audio"),
        P("home_list", "home", "list_devices",
          ("appareils maison", "domotique", "liste domotique", "home assistant", "maison", "home"),
          verbs=("liste", "lister", "affiche"), priority=30, label="Lister domotique"),
        P("home_toggle", "home", "toggle",
          ("allume", "eteint", "éteint", "toggle", "lampe", "lumiere", "lumière", "prise"),
          verbs=("allume", "eteint", "éteint", "bascule", "toggle"),
          priority=42, open_only=True, label="Toggle domotique (UI)"),

        # ── Cluster / status ─────────────────────────────────────
        P("cluster_status", "health", "__cluster_status__",
          ("cluster", "topologie", "noeuds", "nœuds", "status systeme", "rj45", "10.0.0"),
          verbs=("status", "etat", "état"), priority=30, label="Statut cluster"),
    ]


_SPECS: list[IntentSpec] | None = None


def get_specs() -> list[IntentSpec]:
    global _SPECS
    if _SPECS is None:
        _SPECS = _build_specs()
    return _SPECS


def _score_spec(spec: IntentSpec, text: str, norm: str) -> float:
    score = float(spec.priority)
    matched_trigger = False
    matched_verb = False
    for trig in spec.triggers:
        tn = _norm(trig)
        if tn in norm:
            score += 8 + min(len(tn) / 5, 6)
            matched_trigger = True
    for verb in spec.verbs:
        vn = _norm(verb)
        if vn in norm:
            score += 6
            matched_verb = True
    if not matched_trigger and not matched_verb:
        return 0.0
    if spec.param_patterns:
        for pat in spec.param_patterns:
            if re.search(pat, text, re.IGNORECASE):
                score += 12
                break
    return score


def _extract_kwargs(spec: IntentSpec, text: str) -> dict[str, Any]:
    kwargs = dict(spec.default_kwargs)
    if spec.param_patterns:
        val = _re_group(list(spec.param_patterns), text)
        if val:
            kwargs[spec.param_key] = val
    elif spec.param_key == "text" and spec.verbs:
        val = _strip_prefix(text, list(spec.verbs) + list(spec.triggers))
        if val and len(val) > 2:
            kwargs[spec.param_key] = val
    return kwargs


def match_intent(text: str, min_score: float = 18.0) -> IntentMatch | None:
    """Trouve la meilleure intention pour un texte NL."""
    if not text or not text.strip():
        return None
    norm = _norm(text)
    best: IntentMatch | None = None
    for spec in get_specs():
        sc = _score_spec(spec, text, norm)
        if sc < min_score:
            continue
        if best is None or sc > best.score:
            best = IntentMatch(spec=spec, score=sc, kwargs=_extract_kwargs(spec, text), raw_text=text)
    return best


def _call_tool(name: str, **kwargs: Any) -> dict[str, Any]:
    try:
        from apps.base import _call_module_fallback, _repair_registry_result, normalize_result
        from kernel.tool import get_tool_registry

        registry = get_tool_registry()
        short = name.split(".")[-1]
        try:
            result = _repair_registry_result(registry.call(short, **kwargs))
            if isinstance(result, dict) and result.get("ok"):
                return result
        except Exception:
            result = {"ok": False}
        return _call_module_fallback(short, **kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:160], "code": "intent_call_error"}


def _format_tool_result(tool: str, res: dict[str, Any]) -> str:
    try:
        from apps.base import BaseAppPanel

        panel = BaseAppPanel()
        summary = panel.format_user_result(res)
    except Exception:
        summary = json.dumps(res, ensure_ascii=False, default=str)[:300]
    if res.get("ok"):
        extra = ""
        if res.get("img"):
            extra = f"\n📁 Image : {res['img']}"
        elif res.get("path"):
            extra = f"\n📁 Fichier : {res['path']}"
        elif isinstance(res.get("result"), dict) and res["result"].get("path"):
            extra = f"\n📁 Fichier : {res['result']['path']}"
        return f"✅ **{tool}** — {summary}{extra}"
    err = res.get("error") or res.get("message") or "échec"
    code = res.get("code", "")
    return f"❌ **{tool}** — {err}" + (f" ({code})" if code else "")


def _handle_special(spec: IntentSpec, kwargs: dict[str, Any], raw: str) -> IntentResult:
    tool = spec.tool

    if tool == "__autopilot_on__":
        try:
            from core import autopilot as ap
            from modules.agent_loop import start_autonomy_thread

            res = ap.enable(15)
            if res.get("effective_enabled"):
                try:
                    start_autonomy_thread("head")
                except Exception:
                    pass
                return IntentResult(True, spec.app_id, tool, "🚀 Autopilot ON — Trust=1 pour la boucle agent.")
            return IntentResult(False, spec.app_id, tool, f"Autopilot non activé : {res.get('error')}")
        except Exception as e:
            return IntentResult(False, spec.app_id, tool, f"Autopilot : {e}")

    if tool == "__autopilot_off__":
        try:
            from core import autopilot as ap
            ap.disable()
            return IntentResult(True, spec.app_id, tool, "Autopilot OFF — Trust=0 interactif.")
        except Exception as e:
            return IntentResult(False, spec.app_id, tool, str(e))

    if tool == "__autopilot_kill__":
        try:
            from core import autopilot as ap
            ap.kill_switch(True)
            return IntentResult(True, spec.app_id, tool, "⛔ Kill-switch engagé — Autopilot forcé OFF.")
        except Exception as e:
            return IntentResult(False, spec.app_id, tool, str(e))

    if tool == "__skills_list__":
        try:
            from core.skills import list_skills
            res = list_skills()
            n = res.get("count", 0)
            lines = [f"🧩 **{n} skills** disponibles :"]
            for s in (res.get("skills") or [])[:12]:
                lines.append(f"• `{s.get('name')}` — {(s.get('description') or '')[:70]}")
            return IntentResult(True, spec.app_id, tool, "\n".join(lines))
        except Exception as e:
            return IntentResult(False, spec.app_id, tool, f"Skills : {e}")

    if tool == "__skills_match__":
        q = kwargs.get("text") or _strip_prefix(raw, list(spec.triggers) + list(spec.verbs))
        try:
            from core.skills import match_skills
            res = match_skills(q, limit=5)
            lines = [f"Skills pour «{q}» :"]
            for h in res.get("hits") or []:
                lines.append(f"• `{h['name']}` — {(h.get('description') or '')[:80]}")
            return IntentResult(True, spec.app_id, tool, "\n".join(lines) if res.get("hits") else f"Aucune skill pour «{q}»")
        except Exception as e:
            return IntentResult(False, spec.app_id, tool, str(e))

    if tool == "__cluster_status__":
        try:
            from kernel.node import get_node_registry
            st = get_node_registry().status()
            lines = [
                f"Cluster : {st.get('online')}/{st.get('nodes')} en ligne",
                f"Gateway : {st.get('gateway')} (link={st.get('link_policy')})",
            ]
            for n in st.get("list") or []:
                lines.append(f"• {n.get('name')} {n.get('ip')} [{n.get('role')}] — {n.get('state')}")
            return IntentResult(True, spec.app_id, tool, "\n".join(lines))
        except Exception as e:
            return IntentResult(False, spec.app_id, tool, f"Cluster : {e}")

    if tool == "__health_stack__":
        try:
            from core.integrations_registry import status as integ_status
            res = integ_status()
            return IntentResult(True, spec.app_id, tool, _format_tool_result("integrations_status", res))
        except Exception as e:
            return IntentResult(False, spec.app_id, tool, str(e))

    if tool == "__knowledge_add__":
        fact = kwargs.get("text") or _strip_prefix(raw, list(spec.triggers) + list(spec.verbs))
        try:
            from core import knowledge as kn
            res = kn.add_knowledge(fact)
            return IntentResult(True, "knowledge", tool, res.get("message", "Ajouté au savoir."))
        except Exception as e:
            return IntentResult(False, "knowledge", tool, str(e))

    if tool == "__knowledge_search__":
        q = kwargs.get("question") or kwargs.get("text") or _strip_prefix(raw, list(spec.triggers) + list(spec.verbs))
        try:
            from core import knowledge as kn
            return IntentResult(True, "knowledge", tool, kn.format_hits_for_chat(kn.search_all(q)))
        except Exception as e:
            return IntentResult(False, "knowledge", tool, str(e))

    if tool == "__knowledge_index__":
        try:
            from core import knowledge as kn
            res = kn.chunk_and_index()
            return IntentResult(True, "knowledge", tool, res.get("message", "Indexation terminée."))
        except Exception as e:
            return IntentResult(False, "knowledge", tool, str(e))

    if tool == "__knowledge_status__":
        try:
            from core import knowledge as kn
            st = kn.status()
            msg = (
                f"**Centre d'intelligence**\n"
                f"• Faits : {st.get('facts', 0)}\n"
                f"• Docs indexés : {st.get('docs_indexed', 0)}\n"
                f"• Vault : {st.get('vault_chunks', 0)}\n"
                f"• Ingest : {st.get('ingest_files', 0)} fichier(s)"
            )
            return IntentResult(True, "knowledge", tool, msg)
        except Exception as e:
            return IntentResult(False, "knowledge", tool, str(e))

    return IntentResult(False, spec.app_id, tool, "handler spécial inconnu")


def execute_intent(match: IntentMatch) -> IntentResult:
    """Exécute une intention matchée."""
    spec = match.spec
    tool = spec.tool
    kwargs = dict(match.kwargs)

    if tool.startswith("__"):
        return _handle_special(spec, kwargs, match.raw_text)

    if spec.open_only:
        label = spec.label or spec.app_id
        return IntentResult(
            True, spec.app_id, tool or spec.id,
            f"J'ouvre **{label}** — complète l'action dans le panneau dédié.",
        )

    if spec.enqueue_autopilot or tool in AUTOPILOT_ENQUEUE_TOOLS:
        try:
            from core import autopilot as ap
            goal = match.raw_text.strip()
            if tool == "openship_deploy":
                proj = kwargs.get("project", "gaia-opal")
                goal = f"deploy project {proj}"
            elif tool == "orca_spawn":
                goal = kwargs.get("goals") or match.raw_text
            res = ap.enqueue_goal(goal)
            return IntentResult(
                True, "autopilot", tool,
                f"📋 Objectif enqueue dans Autopilot : «{goal[:80]}»\n"
                "Active **Autopilot ON** pour l'exécution (Trust=1).",
                enqueue=True,
            )
        except Exception as e:
            return IntentResult(False, "autopilot", tool, f"Enqueue : {e}")

    if spec.trust_blocked or tool in TRUST_BLOCKED_TOOLS:
        return IntentResult(
            True, spec.app_id, tool,
            f"Action **{spec.label or tool}** — ouvre l'app pour confirmation (Trust=0).",
        )

    # Normalisation kwargs outils
    if tool == "crg_impact" and "files" in kwargs:
        fl = kwargs.pop("files")
        kwargs["files"] = [f.strip() for f in fl.split(",") if f.strip()] if isinstance(fl, str) else fl
    if tool == "agenda_add":
        if "text" in kwargs:
            kwargs["texte"] = kwargs.pop("text")
    if tool == "search_repos" and "query" not in kwargs:
        kwargs["query"] = _strip_prefix(match.raw_text, list(spec.triggers) + list(spec.verbs)) or "gaia"
    if tool == "illustrate" and "text" not in kwargs:
        kwargs["text"] = match.raw_text
    if tool == "generate" and "prompt" not in kwargs:
        kwargs["prompt"] = kwargs.get("text") or match.raw_text
    if tool == "openship_status":
        kwargs.setdefault("project_id", kwargs.pop("project", "gaia-opal"))

    # Ponts modules (non ToolRegistry)
    bridge_calls: dict[str, tuple[str, str]] = {
        "crg_build": ("modules.code_review_graph_bridge", "build_or_update"),
        "crg_impact": ("modules.code_review_graph_bridge", "get_impact_radius"),
        "ruview_presence": ("modules.ruview_bridge", "presence"),
        "worldmonitor_brief": ("modules.worldmonitor_feed", "brief"),
        "openship_status": ("modules.openship_deploy", "openship_status"),
        "openship_list": ("modules.openship_deploy", "openship_list"),
        "unreal_status": ("modules.unreal_bridge", "unreal_status"),
        "unreal_list_source": ("modules.unreal_bridge", "unreal_list_source"),
        "unreal_generate_cpp": ("modules.unreal_bridge", "unreal_generate_cpp"),
        "hermes_unreal_workflow": ("modules.unreal_bridge", "hermes_unreal_workflow"),
        "unreal_build": ("modules.unreal_bridge", "unreal_build"),
        # ── V62 (UniFace) : reconnaissance faciale via bridge ──
        "face_detect": ("modules.face_uniface", "detect"),
        "face_embedding": ("modules.face_uniface", "get_embedding"),
        "face_verify": ("modules.face_uniface", "verify"),
    }
    if tool in bridge_calls:
        mod_name, fn_name = bridge_calls[tool]
        try:
            import importlib
            mod = importlib.import_module(mod_name)
            fn = getattr(mod, fn_name)
            if tool == "crg_impact":
                files = kwargs.get("files") or ["modules/agent_loop.py"]
                res = fn(files)
            elif tool == "ruview_presence":
                res = fn(room=kwargs.get("room", "salon"))
            elif tool == "worldmonitor_brief":
                res = fn(category=kwargs.get("category", "world"), country=kwargs.get("country", ""))
            elif tool == "openship_status":
                res = fn(project_id=kwargs.get("project_id", "gaia-opal"))
            elif tool == "unreal_generate_cpp":
                res = fn(prompt=kwargs.get("prompt", ""), class_name=kwargs.get("class_name", ""))
            elif tool == "hermes_unreal_workflow":
                res = fn(prompt=kwargs.get("prompt", ""), relative_path=kwargs.get("relative_path", ""))
            elif tool in ("unreal_status", "unreal_list_source", "unreal_build"):
                res = fn()
            elif tool == "face_detect":
                res = fn(kwargs.get("image_path", kwargs.get("path", "")))
            elif tool == "face_embedding":
                res = fn(kwargs.get("image_path", kwargs.get("path", "")))
            elif tool == "face_verify":
                res = fn(kwargs.get("image_a", kwargs.get("path", "")),
                         kwargs.get("image_b", kwargs.get("path2", "")),
                         threshold=float(kwargs.get("threshold", 0.5)))
            else:
                res = fn()
            if isinstance(res, dict) and "ok" in res:
                pass
            elif isinstance(res, dict):
                res = {"ok": True, **res}
            else:
                res = {"ok": True, "result": res}
        except Exception as e:
            res = {"ok": False, "error": str(e)[:160]}
        msg = _format_tool_result(tool, res)
        msg += f"\n→ App **{spec.app_id}**"
        return IntentResult(bool(res.get("ok")), spec.app_id, tool, msg, tool_result=res)

    res = _call_tool(tool, **kwargs)
    msg = _format_tool_result(tool, res)
    msg += f"\n→ App **{spec.app_id}**"
    return IntentResult(bool(res.get("ok")), spec.app_id, tool, msg, tool_result=res)


def try_nl_intent(text: str, min_score: float = 18.0) -> IntentResult | None:
    """Point d'entrée chat : match + exécute si trouvé."""
    match = match_intent(text, min_score=min_score)
    if not match:
        return None
    return execute_intent(match)


def resolve_goal(goal: str) -> dict[str, Any] | None:
    """Point d'entrée Autopilot : exécution directe si intent clair (score élevé)."""
    match = match_intent(goal, min_score=22.0)
    if not match:
        return None
    result = execute_intent(match)
    return {
        "ok": result.ok,
        "status": "success" if result.ok else "failed",
        "goal": goal,
        "intent_id": match.spec.id,
        "tool": result.tool,
        "app_id": result.app_id,
        "message": result.message,
        "tool_result": result.tool_result,
        "enqueue": result.enqueue,
        "history": [{"name": result.tool or match.spec.id, "status": "success" if result.ok else "failed"}],
    }


def intent_catalog_for_llm(limit: int = 40) -> str:
    """Résumé compact pour le prompt agent_loop."""
    lines = ["Outils NL disponibles (exemples) :"]
    for spec in get_specs()[:limit]:
        if spec.open_only or spec.tool.startswith("__"):
            continue
        sample = spec.triggers[0] if spec.triggers else spec.id
        lines.append(f"- {spec.tool} ({spec.app_id}) : «{sample}»")
    return "\n".join(lines)


def list_intents_summary() -> str:
    """Aide utilisateur — liste des familles d'intentions."""
    by_app: dict[str, list[str]] = {}
    for spec in get_specs():
        by_app.setdefault(spec.app_id or "?", []).append(spec.label or spec.id)
    lines = ["**Intentions NL** — exemples par module :"]
    for app_id, labels in sorted(by_app.items()):
        if not app_id:
            continue
        lines.append(f"\n**{app_id}** : " + ", ".join(labels[:4]))
    lines.append("\n💡 Ex. « génère une image d'un chat », « scan wifi », « mon agenda », « brief monde »")
    return "\n".join(lines)
