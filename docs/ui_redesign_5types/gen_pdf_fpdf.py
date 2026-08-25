#!/usr/bin/env python3
"""5 PDF (fpdf2) — un par type d'UI agentique pour inspirer Ga-ia.
Palette ambre/glass simulee. A4, une page par type.
"""
from fpdf import FPDF
from pathlib import Path

OUT = Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)

TTF = r"C:/Program Files/Python311/Lib/site-packages/matplotlib/mpl-data/fonts/ttf"
TTF_N = f"{TTF}/DejaVuSans.ttf"
TTF_B = f"{TTF}/DejaVuSans-Bold.ttf"
TTF_M = f"{TTF}/DejaVuSansMono.ttf"

AMBER = (255, 179, 71)
AMBER_DEEP = (232, 135, 12)
INK = (244, 233, 216)
PANEL = (36, 26, 16)
PANEL2 = (46, 33, 20)
META = (184, 154, 120)
LINE = (120, 95, 60)

class PDF(FPDF):
    def header(self):
        pass
    def footer(self):
        self.set_y(-12)
        self.set_font("DejaVu", "", 7)
        self.set_text_color(*META)
        self.cell(180, 8, "Ga-ia UI inspiration · palette ambre/glass conservee", align="R")

def new_pdf():
    p = PDF(orientation="P", unit="mm", format="A4")
    p.add_font("DejaVu", "", TTF_N)
    p.add_font("DejaVu", "B", TTF_B)
    p.add_font("DejaVuMono", "", TTF_M)
    p.set_auto_page_break(auto=True, margin=15)
    p.set_margins(15, 14, 15)
    p.add_page()
    # fond sombre
    p.set_fill_color(*PANEL)
    p.rect(0, 0, 210, 297, "F")
    return p

def kicker(p, text):
    p.set_font("DejaVu", "B", 9)
    p.set_text_color(*AMBER)
    p.cell(180, 6, text, align="L")
    p.ln(7)

def title(p, text):
    p.set_font("DejaVu", "B", 22)
    p.set_text_color(*AMBER)
    p.multi_cell(180, 9, text)
    p.ln(2)

def h2(p, text):
    p.set_font("DejaVu", "B", 12)
    p.set_text_color(*AMBER)
    p.ln(2)
    p.cell(180, 6, text)
    p.ln(7)
    # souligne
    y = p.get_y()
    p.set_draw_color(*LINE)
    p.line(15, y, 195, y)
    p.ln(2)

def body(p, text):
    p.set_font("DejaVu", "", 10)
    p.set_text_color(*INK)
    p.multi_cell(180, 5, text)
    p.ln(1)

def bullets(p, items):
    p.set_font("DejaVu", "", 9.5)
    for name, desc, meta in items:
        p.set_text_color(*AMBER)
        p.set_font("DejaVu", "B", 9.5)
        p.multi_cell(180, 5, f"- {name}")
        p.set_font("DejaVu", "", 9.5)
        p.set_text_color(*INK)
        p.multi_cell(180, 4.5, f"  {desc}")
        p.set_text_color(*META)
        p.set_font("DejaVu", "", 8)
        p.multi_cell(180, 4, f"  {meta}")
        p.ln(1.5)

def mock(p, lines):
    p.ln(1)
    p.set_x(15)
    txt = "\n".join(lines)
    # boite verre
    p.set_fill_color(*PANEL2)
    p.set_draw_color(*LINE)
    p.set_text_color(*AMBER)
    # on mesure la hauteur apres ecriture
    p.set_font("DejaVuMono", "", 8)
    p.multi_cell(180, 3.8, txt, border=1, fill=True, align="L")
    p.ln(2)

def tags(p, ts):
    p.set_font("DejaVu", "", 8)
    p.ln(1)
    p.set_x(15)
    for t in ts:
        p.set_text_color(*AMBER)
        p.set_fill_color(*PANEL2)
        p.set_draw_color(*LINE)
        w = p.get_string_width(t) + 8
        p.cell(w, 6, t, border=1, align="C", fill=True)
        p.cell(2, 6, "")
    p.ln(8)

# ============ DONNEES 5 TYPES ============
TYPES = [
 dict(
  kicker="TYPE 01 / SURVEILLER", title="Monitor — Le poste de commandement",
  principle="Vue d'ensemble glanceable : etat des agents, sante du systeme, couts, "
            "historique. On ne pilote pas, on lit. L'oeil balaye une surface unique "
            "pour savoir 'ca tourne ou ca brule'.",
  layout="Grille de cartes (KPI) en haut + flux d'evenements temps reel a droite + "
         "sparklines. Peu de controles, beaucoup de lecture.",
  colors="Verre fume ambre, chiffres lumineux, seuils couleur (vert/orange/rouge sur "
         "fond sombre). Aucun element distracteur.",
  tags=["dashboard","glanceable","health","metrics","real-time"],
  examples=[("pyrate-llama/hermes-ui","Command center pour Hermes Agent — chat, steer, files, browser","★197 · chat+steer+fichiers"),
            ("MattMagg/clawdash","Real-time control plane pour OpenClaw — monitore/gere/configure","★13 · control plane"),
            ("kyyasdev/llm-usage-monitoring","Capture tout le trafic LLM : couts, tokens, latence","monitoring couts")],
  gaia="Ga-ia a besoin d'un 'etat global' visible sans ouvrir de panneau. Inspire le "
       "status_column / live_creations : transforme-les en une vraie carte sante, pas "
       "en widgets fantomes caches.",
  mock=["+-- GA-IA . MONITOR --------------+",
        "| [agents:3] [cpu 42%] [tok 1.2k] |",
        "+--------------+-------------------+",
        "| AGENTS       | FLUX TEMPS REEL   |",
        "| > hermes  OK | > run #447 done   |",
        "| > dsh    OK  | > ollama 28*C     |",
        "| > auto  IDLE | > err 0           |",
        "+--------------+-------------------+",
        "| ___ sparkline tokens/min ___     |",
        "+-------------------------------+"]),

 dict(
  kicker="TYPE 02 / DIALOGUER", title="Converse — Le coeur conversationnel",
  principle="Le chat agentique : messages en flux, outils invisibles ou repliables, "
            "fils threades. L'agent parle, montre ses outils, l'humain repond.",
  layout="Colonne centre de messages + barre de saisie en bas + panneau d'outils "
         "repliable a droite (appels d'outils en accordeon).",
  colors="Bulles ambre sur fond verre, texte clair, 'thinking' en opacite reduite. "
         "Code/resultats dans des cartes verre distinctes.",
  tags=["chat","messages","streaming","agentic","threads"],
  examples=[("ianphil/chamber","Desktop chat UI pour Genesis agents","★11 · chat desktop"),
            ("axelulu/agentx","Assistant desktop open-source, multi-LLM","★12 · multi-LLM"),
            ("HF chat-ui-with-agent-examples","Espace HF demo chat + agents","chat agentic")],
  gaia="Ga-ia est deja chat-centre (CenterStage). Ce type valide de GARDER le chat "
       "comme pilier, mais d'y integrer proprement les appels d'outils (aujourd'hui caches).",
  mock=["+-- GA-IA . CONVERSE --------------+",
        "|                                |",
        "|  o Vous: resume le dossier X   |",
        "|  * Ga-ia: je lis... [file_read]|",
        "|  +-outil: file_read OK-------+ |",
        "|  | 12 lignes extraites        | |",
        "|  +-+-------------------------+ |",
        "|  * Ga-ia: X contient 3 points |",
        "|  > [ tapez ici... ] [envoyer] |",
        "+--------------------------------+"]),

 dict(
  kicker="TYPE 03 / PILOTER", title="Operate — La console de pilotage",
  principle="Surface d'action dense : on lance, arrete, redirige des agents. Pour les "
            "utilisateurs qui veulent un controle fin, pas une conversation passive.",
  layout="Panneaux multiples (un par agent/process) + barre d'actions + statut par "
         "ligne. Souvent TUI ou multi-pane.",
  colors="Verre ambre sombre, bordures vives, etats colores (run/stop/err). "
         "Densite elevee, peu de vide.",
  tags=["console","actions","fleet","control","TUI"],
  examples=[("patrickdappollonio/dux","TUI qui lance plusieurs agents de codage en parallele","★66 · multi-agent TUI"),
            ("dotdevdotdev/agentwire-dev","Cockpit self-hosted clavier pour une flotte d'agents","★20 · cockpit"),
            ("Dicklesworthstone/ntm","Named Tmux Manager : coordonne plusieurs agents","★428 · tmux mgr")],
  gaia="Ga-ia pourrait offrir un mode 'Operate' (au-dela du chat) pour surveiller et "
       "rediriger ses 24 modules/agents en parallele — utile pour le mode expert.",
  mock=["+-- GA-IA . OPERATE ----------------+",
        "| [+ agent] [stop] [restart]      |",
        "+---------+---------+------------+",
        "| hermes  | dsh     | auto       |",
        "| RUN === | RUN ==  | IDLE       |",
        "| #12     | #3      | waiting    |",
        "| [log]   | [log]   | [log]      |",
        "+---------+---------+------------+"]),

 dict(
  kicker="TYPE 04 / CONSTRUIRE", title="Compose — L'atelier visuel",
  principle="On cree des agents / workflows par glisser-deposer : noeuds, connexions, "
            "parametres. Pour l'utilisateur qui veut faire, pas seulement demander.",
  layout="Canvas central + palette de noeuds a gauche + inspecteur de proprietes a "
         "droite. Liens courbes entre blocs.",
  colors="Verre ambre, noeuds lumineux, liens en degrade. Le canvas est la star.",
  tags=["builder","drag-drop","flow","visual","no-code"],
  examples=[("simstudioai/sim","Workspace collaboratif pour build/deploy/monitor agents","★29.4k · builder"),
            ("0xDaniiel/flowforge-ai","Visual workflow builder (Next.js, React Flow)","★33 · flow"),
            ("hubertlim/SkillForge","Drag-drop builder pour skills d'agents composables","★5 · skill builder")],
  gaia="Ga-ia pourrait exposer la composition de ses modules (24) comme un canvas, "
       "inspirant pour le mode 'Builder' — a considerer apres la v1 de nettoyage.",
  mock=["+-- GA-IA . COMPOSE ---------------+",
        "| [palette]   [canvas]    [props] |",
        "| +noeuds+  +----+      +------+   |",
        "| | file |->| LLM|----->| out  |  |",
        "| +------+  +----+      +------+   |",
        "| +web---+          sel: LLM      |",
        "| | fetch|  (glisser-deposer)     |",
        "+-----------------------------+"]),

 dict(
  kicker="TYPE 05 / NAVIGUER VITE", title="Command — La palette clavier",
  principle="Tout par le clavier : Ctrl+K ouvre une palette, on tape, on saute. Zero "
            "souris, zero menu. Pour les power-users qui connaissent leur outil.",
  layout="Overlay centré flottant + liste filtree + raccourcis. Disparait a la selection.",
  colors="Verre ambre profond, flou de fond, surbrillance sur l'item actif. Minimal.",
  tags=["palette","keyboard","fast","cmd-k","navigation"],
  examples=[("PerhapxinLab/dotdotduck","Site -> agent web, Ctrl+K pour agir","★11 · cmd-k"),
            ("IKatsuba/roost","Workspace macOS natif pour sessions Claude Code","★3 · workspace"),
            ("Dicklesworthstone/ntm","Tmux manager : sauter entre sessions au clavier","★428 · jump")],
  gaia="Ga-ia gagnerait une palette Ctrl+K pour sauter entre ses 24 modules / agents "
       "sans cliquer dans une nav eclatee (exactement le probleme actuel d'expert_shell).",
  mock=["+-- GA-IA . COMMAND (Ctrl+K) -------+",
        "|  / allez a...                    |",
        "|  +-----------------------------+ |",
        "|  | > Module: file_list         | |",
        "|  |   Agent: dsh                | |",
        "|  |   Theme: amber_glass        | |",
        "|  |   Action: restart agent     | |",
        "|  +-----------------------------+ |",
        "|  entrer . esc fermer            |",
        "+--------------------------------+"]),
]

for i, t in enumerate(TYPES, 1):
    p = new_pdf()
    print(f"[{i}] start", flush=True)
    kicker(p, t["kicker"]); print("  kicker", flush=True)
    title(p, t["title"]); print("  title", flush=True)
    h2(p, "Principe"); print("  h2-1", flush=True)
    body(p, t["principle"]); print("  body-1", flush=True)
    h2(p, "Layout typique"); print("  h2-2", flush=True)
    body(p, t["layout"]); print("  body-2", flush=True)
    h2(p, "Couleurs / Matiere"); print("  h2-3", flush=True)
    body(p, t["colors"]); print("  body-3", flush=True)
    tags(p, t["tags"]); print("  tags", flush=True)
    p.ln(4)
    h2(p, "Exemples reels (GitHub / HF)"); print("  h2-4", flush=True)
    bullets(p, t["examples"]); print("  bullets", flush=True)
    h2(p, "Pertinence pour Ga-ia"); print("  h2-5", flush=True)
    body(p, t["gaia"]); print("  body-4", flush=True)
    h2(p, "Maquette (esprit)"); print("  h2-6", flush=True)
    mock(p, t["mock"]); print("  mock", flush=True)
    fn = OUT / f"{i:02d}-{t['kicker'].split()[1].lower()}.pdf"
    p.output(str(fn))
    print(f"OK {fn.name} ({fn.stat().st_size//1024} KB)", flush=True)

print("DONE 5 PDF")
