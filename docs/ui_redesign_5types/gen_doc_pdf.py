"""Document technique Ga-ia-OS v4 — plus joli (gardes, TOC, encarts, bandeaux
ambre) + plus complet (boot, benchmark, feedback, i18n, integrations, glossaire).
Schémas + captures reels. fpdf2 + DejaVuSans."""
import os, sys
from pathlib import Path
from fpdf import FPDF

REPO = Path(r"C:\Users\sangoku\Gaia-Supervisor")
SHOTS = REPO / "ui_redesign_5types" / "shots"
OUT = REPO / "ui_redesign_5types" / "DOCUMENT_TECHNIQUE_GAIA_OS.pdf"
FONT = r"C:/Program Files/Python311/Lib/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf"

AMBER=(255,179,71); AMBER_D=(232,135,12); AMBER2=(255,200,120); PANEL=(26,18,10); PANEL2=(46,33,20)
INK=(240,235,225); MUTED=(180,160,130); LINE=(70,55,35); BLUE=(74,163,223); GREEN=(95,191,106); RED=(217,83,79)

class Doc(FPDF):
    def add_page(self,*a,**k):
        super().add_page(*a,**k)
        self.set_fill_color(*PANEL); self.rect(0,0,self.w,self.h,"F")
    def header(self):
        if self.page_no()==1: return
        self.set_fill_color(*PANEL2); self.rect(self.l_margin-4,8,self.w-2*(self.l_margin-4),9,"F")
        self.set_font("DejaVu","",8); self.set_text_color(*MUTED); self.set_x(self.l_margin)
        self.cell(140,6,"Ga-ia-OS — Document technique (architecture + schémas)",align="L",new_x="RIGHT",new_y="TOP")
        self.cell(0,6,f"p.{self.page_no()}",align="R",new_x="LMARGIN",new_y="NEXT")
        self.set_draw_color(*AMBER_D); self.set_line_width(0.3)
        self.line(self.l_margin,self.get_y()+1,self.w-self.r_margin,self.get_y()+1); self.ln(3)
    def footer(self):
        self.set_y(-14); self.set_fill_color(*PANEL2); self.rect(self.l_margin-4,self.h-13,self.w-2*(self.l_margin-4),8,"F")
        self.set_font("DejaVu","",7); self.set_text_color(*MUTED)
        self.cell(0,6,"18/08/2026 — Gaia-Supervisor · exhaustif + schémas · Trust=0",align="C")

doc=Doc("P","mm","A4")
doc.add_font("DejaVu","",FONT); doc.add_font("DejaVu","B",FONT)
doc.set_auto_page_break(True,15); doc.set_margins(18,16,18)

def h1(t):
    doc.ln(2); doc.set_x(doc.l_margin)
    # accent ambre a gauche
    doc.set_fill_color(*AMBER_D); doc.cell(3.5, 7.5, "", fill=True, new_x="RIGHT", new_y="TOP")
    # titre sur panneau sombre
    doc.set_fill_color(*PANEL2); doc.set_draw_color(*AMBER_D)
    doc.set_font("DejaVu", "B", 13); doc.set_text_color(*AMBER)
    doc.set_x(doc.l_margin + 5)
    doc.multi_cell(0, 7.5, t, border=0, fill=True, new_x="LMARGIN", new_y="NEXT")
    doc.set_line_width(0.5); doc.line(doc.l_margin, doc.get_y(), doc.w - doc.r_margin, doc.get_y()); doc.ln(2.5)
def h2(t):
    doc.set_font("DejaVu","B",10.5); doc.set_text_color(*INK)
    doc.ln(1.2); doc.set_x(doc.l_margin); doc.multi_cell(0,5.4,t,new_x="LMARGIN",new_y="NEXT"); doc.ln(0.4)
def h3(t):
    doc.set_font("DejaVu","B",9.3); doc.set_text_color(*AMBER_D)
    doc.ln(0.8); doc.set_x(doc.l_margin); doc.multi_cell(0,4.4,t,new_x="LMARGIN",new_y="NEXT"); doc.ln(0.3)
def body(t):
    doc.set_font("DejaVu","",9.2); doc.set_text_color(*INK)
    doc.set_x(doc.l_margin); doc.multi_cell(0,4.5,t,new_x="LMARGIN",new_y="NEXT"); doc.ln(0.7)
def code(t):
    doc.set_font("DejaVu","",7.6); doc.set_text_color(*MUTED); doc.set_fill_color(*PANEL2); doc.set_x(doc.l_margin)
    for line in t.strip("\n").split("\n"):
        doc.multi_cell(0,3.8,"  "+line,fill=True,new_x="LMARGIN",new_y="NEXT")
    doc.ln(1.2)
def bullet(items):
    doc.set_font("DejaVu","",9.2); doc.set_text_color(*INK)
    for it in items:
        doc.set_x(doc.l_margin); doc.multi_cell(0,4.5,"•  "+it,new_x="LMARGIN",new_y="NEXT")
    doc.ln(0.7)
def table(headers,rows,w_fracs,fs=8.0,zh=4.9):
    doc.set_font("DejaVu","B",fs); doc.set_text_color(*PANEL); doc.set_fill_color(*AMBER); doc.set_draw_color(*LINE)
    widths=[(doc.w-doc.l_margin-doc.r_margin)*f/sum(w_fracs) for f in w_fracs]
    for h,w in zip(headers,widths):
        doc.cell(w,5.4,h,border=1,align="L",fill=True,new_x="RIGHT",new_y="TOP")
    doc.ln()
    doc.set_font("DejaVu","",fs-0.4); doc.set_text_color(*INK); fill=False
    for row in rows:
        doc.set_fill_color(*(PANEL2 if fill else PANEL))
        for c,w in zip(row,widths):
            doc.cell(w,zh,str(c)[:58],border=1,align="L",fill=True,new_x="RIGHT",new_y="TOP")
        doc.ln(); fill=not fill
    doc.ln(1.6)
def encart(titre,texte,couleur=AMBER_D):
    doc.set_draw_color(*couleur); doc.set_fill_color(*PANEL2)
    doc.set_line_width(0.4); doc.set_x(doc.l_margin)
    y0=doc.get_y()
    doc.set_font("DejaVu","B",8.6); doc.set_text_color(*couleur)
    doc.multi_cell(0,4.6,"  ▍ "+titre,fill=True,new_x="LMARGIN",new_y="NEXT")
    doc.set_font("DejaVu","",8.6); doc.set_text_color(*INK)
    doc.set_x(doc.l_margin)
    doc.multi_cell(0,4.3,"  "+texte,fill=True,new_x="LMARGIN",new_y="NEXT")
    doc.set_draw_color(*couleur); doc.set_line_width(0.4); doc.ln(1.6)
def shot(name,cap,w=172):
    p=SHOTS/name
    if p.exists():
        doc.image(str(p),w=w,x=(doc.w-w)/2); doc.ln(1)
        doc.set_font("DejaVu","",7.2); doc.set_text_color(*MUTED); doc.set_x(doc.l_margin)
        doc.multi_cell(0,3.7,cap,align="C",new_x="LMARGIN",new_y="NEXT"); doc.ln(2.3)
def schema(name,cap,w=172):
    p=SHOTS/name
    if p.exists():
        doc.image(str(p),w=w,x=(doc.w-w)/2); doc.ln(1)
        doc.set_font("DejaVu","B",7.2); doc.set_text_color(*AMBER_D); doc.set_x(doc.l_margin)
        doc.multi_cell(0,3.7,"Schéma — "+cap,align="C",new_x="LMARGIN",new_y="NEXT"); doc.ln(2.3)
def toc(items):
    doc.set_font("DejaVu","",9.2); doc.set_text_color(*INK)
    for num,t in items:
        doc.set_x(doc.l_margin)
        doc.cell(12,5.2,num,new_x="RIGHT",new_y="TOP")
        doc.multi_cell(0,5.2,t,new_x="LMARGIN",new_y="NEXT")

try:
    # ============ PAGE DE GARDE (redessinee) ============
    doc.add_page()
    doc.set_fill_color(*PANEL); doc.rect(0,0,doc.w,doc.h,"F")
    doc.set_draw_color(*AMBER_D); doc.set_line_width(1.2)
    doc.line(doc.l_margin,42,doc.w-doc.r_margin,42)
    doc.line(doc.l_margin,doc.h-42,doc.w-doc.r_margin,doc.h-42)
    doc.set_fill_color(*PANEL2); doc.rect(doc.l_margin,60,doc.w-2*doc.l_margin,doc.h-120,"F")
    doc.set_text_color(*AMBER); doc.set_font("DejaVu","B",34)
    doc.set_y(78); doc.cell(0,14,"Ga-ia-OS",align="C",new_x="LMARGIN",new_y="NEXT")
    doc.set_text_color(*INK); doc.set_font("DejaVu","",13)
    doc.cell(0,8,"Document technique — architecture globale + schémas",align="C",new_x="LMARGIN",new_y="NEXT")
    doc.set_text_color(*AMBER2); doc.set_font("DejaVu","B",10)
    doc.set_y(doc.h-78)
    doc.cell(0,6,"Companion IA personnel · 100% offline · Trust=0",align="C",new_x="LMARGIN",new_y="NEXT")
    doc.set_text_color(*MUTED); doc.set_font("DejaVu","",9)
    doc.cell(0,6,"103 modules core · 127 modules · 32 panneaux · 9 agents · 8 schémas",align="C",new_x="LMARGIN",new_y="NEXT")
    doc.cell(0,6,"PyQt6 · Ollama local · 18/08/2026",align="C",new_x="LMARGIN",new_y="NEXT")

    # ============ TOC ============
    doc.add_page()
    h1("Table des matières")
    toc([("01","Vue d'ensemble de Ga-ia-OS"),("02","Architecture globale + schéma"),
         ("03","Noyau (monitoring, supervisor, planner…)"),("04","Sécurité & Trust + schéma"),
         ("05","Mémoires (4 types) + schéma"),("06","Agents & Routage + schéma"),
         ("07","Models & Routing"),("08","Cluster Edge & Déploiement + schéma"),
         ("09","Marketplace & Plugins"),("10","Intégrations offline + schéma"),
         ("11","UI Refonte (4 modes + Ctrl+K) + schéma flux"),("12","Apps / Panneaux (32)"),
         ("13","Backups, State & Unified Memory"),("14","Automation, Bench & Boot"),
         ("15","Observability & Feedback Learning"),("16","Synthèse & État du projet"),
         ("17","Glossaire")])

    # ============ 1. VUE ENSEMBLE ============
    doc.add_page()
    h1("1. Vue d'ensemble de Ga-ia-OS")
    body("Ga-ia-OS est un SYSTEME D'EXPLOITATION PERSONNEL offline : un compagnon IA "
         "local qui orchestre chat agentique, domotique, sécurité, cluster edge, "
         "marketplace de skills et déploiement mini-PC. 100% offline (Ollama local), "
         "sans donnée externe — principe Trust=0.")
    encart("Principe fondamental — Trust=0","Aucune donnée sensible n'est exposée ; "
           "chaque action passe par des garde-fous (trust_guard) et s'exécute en sandbox isolée.")
    h2("Principes")
    bullet(["Offline-first : aucune dépendance réseau externe en production (Ollama local)",
            "Trust=0 : garde-fous stricts, pas de donnée sensible exposée",
            "Modulaire : 103 modules core + 127 modules + 32 panneaux apps",
            "Extensible : marketplace de skills, plugins, presets",
            "Déployable : mini-PC SMB, service Windows, InnoSetup/MSI"])
    h2("Chiffres clés")
    table(["Composant","Quantité","Emplacement"],
        [["Modules core/","103","core/*.py"],["Modules fonctionnels","127","modules/*.py"],
         ["Panneaux apps","32","apps/ (registry._APPS)"],["Agents","9","core/agents/team.py"],
         ["Mémoires","4 types","memory_store + episodic + unified"],
         ["Dossiers top-level","35+","racine repo"],["Bridge externe","dsh-bridge 23/23","skills/dsh-bridge"]],
        [1.5,1.0,2.5])

    # ============ 2. ARCHITECTURE ============
    doc.add_page()
    h1("2. Architecture globale")
    body("Arborescence complète des 35+ dossiers du repo (réels).")
    code("""Gaia-Supervisor/  (35+ dossiers)
├── gaia_opal.py / gaia_opal_run.py   # Fenetre principale + launcher
├── core/ (103) noyau, securite, memoires, agents, models
├── modules/ (127) domotic, email, crawl4ai, dspy, face, calendar
├── apps/ (32) gaia_hub, mail, settings, github, vision...
├── edge/ edge_llm, gaia_service (Win svc), node_agent, llm_streamer
├── integrations/ adapters offline Trust-aware (unreal-hermes...)
├── automation/ n8n (docker), workflows.py (routines)
├── boot/ supervisor.py, gaia.py, agent_loop.py, config.py
├── bench/ eval_models_*.json | deploy/ *.ps1 | installer/ InnoSetup+MSI
├── skills/ ToolRegistry | memory/ state/ vault/ models/ config/ data/ logs/""")
    schema("schema_archi.png","couches de l'OS (UI -> Agents -> Noyau -> Modeles -> Memoire -> Securite -> Edge/Deploy)")
    shot("shot_header.png","Fig.1 — En-tete Ga-ia-OS : barre 4 modes + switch Simple/Expert.")

    # ============ 3. NOYAU ============
    doc.add_page()
    h1("3. Noyau (core/ — concepts système)")
    body("Le noyau vit dans core/ : monitoring, cycle de vie serveur, planification "
         "autonome, autopilot, eval continue, observabilité.")
    table(["Module","Rôle clé","Fonctions"],
        [["monitoring","Métriques système","SystemMetrics, MetricsCollector, start/stop_monitoring"],
         ["server_life","Vie serveur :8001","server_up, get_pid, ensure_server, stop_server"],
         ["autonomous_planner","Planification V155","plan_goal, run_pending, progress, cancel, stats"],
         ["autopilot","Contexte agent","is_enabled, set_caller_context, allow_mutation"],
         ["eval_loop","Eval continue V132","run_once, maybe_run(24h), history, status"],
         ["observability","2 nœuds réels V145","local_snapshot, peer_status, snapshot, services_status"]],
        [1.6,1.8,3.2])
    h3("Boot — Supervisor (kernel)")
    bullet(["boot/supervisor.py : SupervisorBootService(KernelService)",
            "Unifie get_supervisor_agent() (pattern Supervisor Volume 11)",
            "ipc.register_api('supervisor', ...) — API bootable du noyau"])
    shot("shot_mode_monitor.png","Fig.2 — MonitoringDashboard (CPU/RAM/Disk/GPU).")

    # ============ 4. SECURITE ============
    doc.add_page()
    h1("4. Sécurité & Trust")
    body("Couche de garde-fous stricte (Trust=0). Chaque action passe par trust_guard ; "
         "le code LLM s'exécute en sandbox isolée ; MFA/GDPR/chiffrement présents.")
    table(["Module","Fonctions clés"],
        [["trust_guard (V177)","level, policy, check, audit, report (gardes-fous)"],
         ["sandbox","sanitize_code, run_isolated(timeout), safe_eval"],
         ["mfa","enroll, verify, enable, disable (TOTP)"],
         ["gdpr","anonymize, export_user_data, erase_user_data, consent_register"],
         ["encryption_at_rest","encrypt_bytes/decrypt_bytes/encrypt_file"],
         ["security_utils","safe_join, is_safe_under (anti path-traversal)"],
         ["security_audit","scan_open_ports, scan_hardcoded_secrets, verify_backup_integrity"]],
        [1.8,4.8])
    schema("schema_security.png","pipeline Action -> trust_guard -> sandbox -> mfa/gdpr -> chiffrement -> audit")

    # ============ 5. MEMOIRES ============
    doc.add_page()
    h1("5. Les mémoires de Ga-ia-OS")
    body("Quatre types de mémoire coexistent. core/memory_store.py est la SOURCE "
         "UNIQUE (3 couches). unified_memory.py en est le facade.")
    table(["Mémoire","Module","Stockage","Contenu"],
        [["Épisodique","core/episodic_memory.py","state/episodic.json","Événements datés + tags"],
         ["Souvenirs (M6)","core/memory_store.py","memory/memory.json","Faits/retours + poids"],
         ["RAG vecteur","modules/vector_store + rag_docs","memory/m6_index.json","Vault perso (cosine)"],
         ["Image RAG","modules/image_rag.py","memory/image_rag_index.json","Descriptions vision"],
         ["Profils","core/memory_store.py","memory/profiles/*.json","Préférences/personne"],
         ["Unifiée","core/unified_memory.py","(facade)","remember/recall/forget/status"]],
        [1.0,1.8,1.7,1.8])
    schema("schema_memory.png","les 4 mémoires + facade unified_memory (stockage + contenu)")
    h3("Détails couche 1 (Souvenirs)")
    bullet(["remember(text, category, weight, sujet) → UUID v4 + poids + date",
            "recall(query, top_k) → score = rag_judge(text) × weight (sans LLM)",
            "reinforce(mem_id, delta) → poids clampé [0.1, 5.0]"])

    # ============ 6. AGENTS ============
    doc.add_page()
    h1("6. Agents & Routage")
    body("9 agents dans core/agents/team.py. 5 visibles UI, 4 internes.")
    table(["Agent","UI","App liée","Mots-clés (extrait)"],
        [["auto (#0)","oui","gaia_hub","(routage global, fallback)"],
         ["creative","oui","creation_hub…","image, 3d, stl, rêve, voix, tts"],
         ["connection","oui","connection_hub","wifi, bluetooth, usb"],
         ["life","oui","agenda/mail…","agenda, mail, domotique, maison"],
         ["settings","oui","settings/auto…","paramètres, sync, compte"],
         ["knowledge","non","knowledge","mémoire, savoir, doc"],
         ["vision","non","vision","caméra, visage, seuil"],
         ["system","non","system/health","santé, diagnostic, observabilité"],
         ["ops","non","fleet/deploy","flotte, déploiement, ops"]],
        [1.1,0.6,1.7,3.0])
    schema("schema_routing.png","logique detect_agent : forced -> APP_HINTS -> score mots-clés -> auto")
    h3("Flux (routing.py)")
    code("""detect_agent(text, forced=None)
  si forced in BY_ID -> forced
  sinon : score = Σ(kw in text.lower() for kw in agent.keywords)
          fallback "auto" si score = 0
resolve_app_id(text, forced_agent)
  1. APP_HINTS (kw -> app_id direct)   [priorite]
  2. sinon detect_agent -> app_ids[0]""")
    encart("Note","hermes / dsh NE SONT PAS des agents Ga-ia : providers/intégrations externes (dsh-bridge 23/23).")

    # ============ 7. MODELS ============
    doc.add_page()
    h1("7. Models & Routing")
    table(["Module","Fonctions"],
        [["models_config","hermes_base, deepseek_base, nemotron_v3_base (URLs locales)"],
         ["model_router","tier_for_intent, route, batch, status"],
         ["model_distill","recommend(device,task), quant_estimate, list_gguf"],
         ["ui_model_switcher","ModelSwitcher(QFrame), _ModelLoader(QObject)"]],
        [1.8,4.8])
    shot("shot_panel_settings.png","Fig.3 — Panel Paramètres (SettingsPanel).")

    # ============ 8. EDGE ============
    doc.add_page()
    h1("8. Cluster Edge & Déploiement")
    table(["Module","Rôle"],
        [["edge/edge_llm.py","EdgeLLM, LLMMetrics, get_llm/setup (inférence locale)"],
         ["edge/gaia_service.py","GaiaEdgeService (service Windows pywin32)"],
         ["edge/node_agent.py","NodeCapabilities, NodeAgent (cluster)"],
         ["edge/llm_streamer.py","LLMStreamClient (streaming)"],
         ["deploy/*.ps1","build_and_deploy, mini-pc-deploy (SMB)"],
         ["installer/*.iss","InnoSetup, Build-Installer, MSI sign"]],
        [1.8,4.8])
    schema("schema_edge.png","cluster edge + déploiement (mini-PC, InnoSetup, MSI)")

    # ============ 9. MARKETPLACE ============
    doc.add_page()
    h1("9. Marketplace & Plugins")
    table(["Module","Fonctions"],
        [["skills","Skill, load_registry_config, discover_skills"],
         ["skill_market","publish_skill, search_skills, list_skills, get_skill"],
         ["plugin_loader","approve, load, loaded (chargement sécurisé)"],
         ["plugin_install","install(zip,verify), install_dir, list_installed, uninstall"],
         ["preset_market","export/verify/import_preset/list_presets"],
         ["marketplace","publish, search, list_all, install_item"]],
        [1.8,4.8])
    shot("shot_panel_knowledge.png","Fig.4 — Panel Connaissance (KnowledgePanel).")

    # ============ 10. INTEGRATIONS ============
    doc.add_page()
    h1("10. Intégrations offline")
    body("Adapters offline Trust-aware vers projets externes. Pas de clone de monorepos "
         "(WorldMonitor, Orca, OmniRoute, Openship). Voir docs/INTEGRATIONS.md.")
    table(["Intégration","Type","Trust","Module"],
        [["unreal-hermes","bridge","manual_trust0","unreal_bridge"],
         ["worldmonitor","feed","safe","worldmonitor_feed"],
         ["ai-agent-book","skill","safe","agent-formula"],
         ["orca","bridge","safe","(fleet)"],
         ["omni_route","bridge","safe","(route)"]],
        [1.8,1.2,1.8,2.0])
    bullet(["integrations_registry : déclare les intégrations (id, source, skill, module, tags)",
            "integration_hub : point d'entrée unifié des bridges"])
    schema("schema_integrations.png","intégrations offline + cluster (unreal/world/orca/omni -> hub -> adapters)")
    shot("shot_panel_mail.png","Fig.5 — Panel Courriel (MailPanel, nécessite cryptography).")

    # ============ 11. UI REFONTE ============
    doc.add_page()
    h1("11. UI Refonte — 4 modes + Ctrl+K + Compose")
    body("La refonte garde la palette ambre/glass. Le stage devient un SurfaceStack "
         "piloté par une barre de 4 modes. Ctrl+K ouvre une palette filtrable sur 32 panneaux.")
    table(["Mode","Vue","Source"],
        [["Chat","CenterStage (chat agentique)","ui/center_stage.py"],
         ["Monitor","MonitoringDashboard (CPU/RAM/GPU)","ui/monitoring_dashboard.py"],
         ["Operate","Grille multi-agents","ui/surface_views.py"],
         ["Compose","Canvas glisser-déposer HERMES","ui/compose_canvas.py"]],
        [1.2,3.2,2.2])
    schema("schema_flux.png","flux d'une requête (UI -> routage -> agent -> memoire -> modele -> trust)")
    schema("schema_sequence.png","séquence détaillée : ① QUI ② QUOI ③ QUEL modèle ④ AUTORISÉ")
    shot("shot_mode_chat.png","Fig.6 — Mode Chat.")
    shot("shot_mode_operate.png","Fig.7 — Mode Operate.")
    shot("shot_mode_compose.png","Fig.8 — Mode Compose.")

    doc.add_page()
    h2("11.2 Canvas Compose & Palette Ctrl+K")
    shot("shot_composecanvas.png","Fig.9 — ComposeCanvas : nodes draggables + liens.")
    shot("shot_commandpalette.png","Fig.10 — CommandPalette : filtre 'chat' → 2 résultats.")

    # ============ 12. PANNEAUX ============
    doc.add_page()
    h1("12. Apps / Panneaux (32)")
    body("Le registry apps/registry.py (_APPS) déclare 32 panneaux via factory_path "
         "(lazy import). Liste exacte :")
    table(["App id","Label","Rôle"],
        [["cube","Cube","Accueil minimaliste (masqué expert)"],
         ["gaia_hub","Ga-ia","Chat, modèle, mode auto"],["creation_hub","Création","Hub création multimédia"],
         ["connection_hub","Connexion","Wi-Fi/Bluetooth/USB"],["settings","Paramètres","Sync comptes/métadonnées"],
         ["notes","Bloc-notes","Notes locales"],["contacts","Contacts","Carnet d'adresses"],
         ["chat","Chat","Conversation avec Ga-ia"],["autopilot","Autopilot","File d'objectifs autonome"],
         ["skills","Skills","Hub Agent Skills"],["plugins","Plugins","Écosystème open-source"],
         ["codegraph","Code Graph","Impact radius code"],["deploy","Deploy","Openship SIM"],
         ["sense","Sense","RuView présence SIM"],["world","World","Briefs WorldMonitor SIM"],
         ["fleet","Fleet","Orca multi-goals"],["files","Fichiers","RAG documents/snapshots"],
         ["knowledge","Savoir","Centre d'intelligence"],["terminal","Terminal","ToolRegistry direct"],
         ["agenda","Calendrier","Événements"],["network","Réseau","Wi-Fi/Bluetooth"],
         ["mail","Courriel","Email (cryptography)"],["studio3d","3D","Génération STL"],
         ["unreal","Unreal","Pilotage Unreal × Hermes"],["dreams","Rêves","Rêves + illustration"],
         ["imagegen","Images","Génération d'images"],["health","Santé","Diagnostic système"],
         ["system","Système","Observabilité 2 nœuds"],["github","GitHub","Repo/métadonnées"],
         ["vision","Vision","Caméras + seuil facial"],["voice","Voix","Audio local + synthèse"],
         ["home","Maison","Domotique locale"]],
        [1.6,1.6,2.6])

    # ============ 13. BACKUPS ============
    doc.add_page()
    h1("13. Backups, State & Unified Memory")
    table(["Module","Fonctions"],
        [["state_store","write_json/read_json (versionnés), checkpoint(keep=5)"],
         ["gaia_backup","backup(tag), list_backups, restore(path,dry_run), status"],
         ["modules/backup","SupervisorState, BackupManager, backup_commit(paths)"],
         ["backup_encryption","derive_key(salt,50000), encrypt/decrypt_bytes, encrypt_file"],
         ["unified_memory","remember(kind), recall(query,limit,sources), forget, status"]],
        [1.8,4.8])

    # ============ 14. AUTOMATION/BENCH/BOOT ============
    doc.add_page()
    h1("14. Automation, Bench & Boot")
    h3("Automation/")
    bullet(["workflows.py : register_wf, list_workflows, run_workflow, routine_matin, routine_soir",
            "n8n/ : docker-compose.n8n.yml, ntfy.yml, workflow-watch-tests.json, workflow-webhook-review.json",
            "ci_local.py : CI locale"])
    h3("Bench/ (évaluation de modèles)")
    bullet(["core/benchmark.py (V170) : record(tag) -> state/benchmarks.json (200 runs)",
            "bench/eval_models_latest.json : score_moyen_global, n_modeles, n_questions",
            "eval_loop.maybe_run(interval_h=24) : évaluation continue des modèles locaux"])
    h3("Boot/")
    bullet(["supervisor.py (KernelService bootable), gaia.py, agent_loop.py, config.py",
            "legacy/ : archived, review-tools (code historique)"])

    # ============ 15. OBSERVABILITY & FEEDBACK ============
    doc.add_page()
    h1("15. Observability & Feedback Learning")
    h3("Observabilité (core/observability.py V145)")
    bullet(["local_snapshot() / peer_status(peer_ip) / snapshot(include_peer)","services_status() — 2 nœuds temps réel (cluster local)"])
    h3("Feedback Learning (core/feedback_learning.py)")
    bullet(["report_feedback(text, intent) — capture retour utilisateur","pending_feedback() — file d'attente d'amélioration",
            "franchit les intents valides (_valid_intents)"])
    h3("i18n (core/i18n.py)")
    bullet(["t(key, **kwargs) — traduit une clé dans la langue active","available() / lang() / _profile_lang() — langue du profil"])
    h3("Distillation & LoRA")
    bullet(["model_distill.recommend(device='mini_pc', task='chat') — modèle conseillé",
            "quant_estimate(fp16_gb, quant='q4_K_M') — taille GGUF estimée","feedback_lora / model_distill : adaptation locale"])

    # ============ 16. SYNTHESE ============
    doc.add_page()
    h1("16. Synthèse & État du projet")
    body("Flux global d'une requête dans Ga-ia-OS :")
    code("""Utilisateur -> UI (SurfaceStack / Chat)
   -> routing.detect_agent()         [QUI repond]
   -> GaiaAgent (gaia_chat.py)
        |- memory_store / unified_memory   [QUOI sait le LLM]
        |- model_router -> Ollama (edge_llm) [QUEL modele]
        |- trust_guard.check()              [AUTORISE ?]
        |- sandbox.run_isolated()          [execution sure]
        `- observability.snapshot()        [etat cluster]
Noyau : monitoring + server_life (supervisor :8001) + autonomous_planner
Deployee : mini-PC SMB (deploy/*.ps1) + service Windows (edge/gaia_service)""")
    h2("État (18/08/2026)")
    bullet(["[OK] Cœur sain : chat + 32 panneaux, 9 thèmes, refonte 4 modes, monitoring",
            "[OK] Fixes : cryptography (Mail), import core.gaia_chat (Novice/Minimal)",
            "[OK] Ctrl+K + ComposeCanvas implémentés et instanciés (offscreen)",
            "[OK] dsh-bridge : 23/23 tests verts",
            "[OK] Doc exhaustif v4 : 8 schémas + 10 captures + TOC + glossaire",
            "[ATTENTION] Compose canvas = v1 (nodes fixes) ; à enrichir",
            "[ATTENTION] kernel/ vide (impl dans core/) ; clustering edge à valider sur mini-PC"])

    # ============ 17. GLOSSAIRE ============
    doc.add_page()
    h1("17. Glossaire")
    table(["Terme","Définition"],
        [["Trust=0","Principe : aucune donnée sensible exposée, garde-fous stricts"],
         ["Ollama","Serveur LLM local (inférence offline)"],
         ["RAG","Retrieval-Augmented Generation (mémoire vectorielle)"],
         ["Edge LLM","Inférence locale sur nœud périphérique (edge_llm)"],
         ["SaaS","(absent) — Ga-ia-OS est 100% offline, pas de SaaS"],
         ["Supervisor","Noyau bootable (KernelService) unifiant les agents"],
         ["Unreal-hermes","Bridge Unreal Engine × Hermes (remote control + codegen)"],
         ["APP_HINTS","Table de mots-clés -> app_id dans routing.py"],
         ["SurfaceStack","Widget central à 4 modes (Chat/Monitor/Operate/Compose)"],
         ["dsh-bridge","Bridge DeepSeek Harness (23/23 tests verts)"]],
        [2.0,4.6])

    doc.output(str(OUT))
    print("PDF genere:", OUT, OUT.stat().st_size, "bytes")
except Exception as e:
    import traceback; traceback.print_exc()
    print("CRASH page", doc.page_no(), "y=", round(doc.get_y(),1))
