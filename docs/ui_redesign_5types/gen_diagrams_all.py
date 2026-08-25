"""Genere les 8 schemas de Ga-ia-OS (matplotlib, style amber/glass).
Corrige les labels (edge_llm, llm_streamer) et la sequence coherente.
Temp, deleted after run."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

SHOTS = Path(r"C:\Users\sangoku\Gaia-Supervisor\ui_redesign_5types\shots")
SHOTS.mkdir(parents=True, exist_ok=True)
BG="#1a120a"; AMBER="#ffb347"; AMBERD="#e8870c"; BLUE="#4aa3df"; INK="#f0ebe1"; MUTED="#b4a082"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9})

def setup(ax,title):
    ax.set_facecolor(BG); ax.set_xlim(0,10); ax.set_ylim(0,10); ax.axis("off")
    ax.text(0.1,9.6,title,color=AMBER,fontsize=12,fontweight="bold")

def box(ax,x,y,w,h,text,fc=BG,ec=AMBERD,tc=INK,fs=9,wrap=True):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.08,rounding_size=0.12",
                 fc=fc,ec=ec,lw=1.4))
    if wrap:
        import textwrap
        lines=textwrap.wrap(text,int(22*(w/2.2))) or [text]
    else:
        lines=[text]
    yy=y+h/2+(len(lines)-1)*0.28
    for ln in lines:
        ax.text(x+w/2,yy,ln,color=tc,fontsize=fs,ha="center",va="center")
        yy-=0.56

def arrow(ax,x1,y1,x2,y2,ec=AMBERD):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",
                 color=ec,lw=1.4,mutation_scale=12,shrinkA=1,shrinkB=1))

# 1. ARCHI
fig,ax=plt.subplots(figsize=(10,5.2)); setup(ax,"ARCHITECTURE GLOBALE — couches")
layers=[("UI (PyQt6, 4 modes + Ctrl+K)",9.0,1.7),("Agents & Routage (9 agents)",7.6,1.7),
        ("Noyau (monitoring, supervisor, planner)",6.2,1.7),("Models (Ollama / edge_llm)",4.8,1.7),
        ("Memoires (4 types + unified)",3.4,1.7),("Securite & Trust (sandbox, mfa)",2.0,1.7),
        ("Edge & Deploy (cluster, InnoSetup)",0.6,1.7)]
for txt,yy,w in layers: box(ax,0.3,yy,w,0.9,txt,ec=AMBERD)
for y in [8.3,6.9,5.5,4.1,2.7,1.3]: arrow(ax,1.2,y+0.9,1.2,y+0.05)
ax.text(5,0.3,"Fig — empilement des couches de l'OS (offline-first, Trust=0)",color=MUTED,fontsize=7,ha="center")
fig.savefig(SHOTS/"schema_archi.png",dpi=150,bbox_inches="tight"); plt.close(fig)

# 2. ROUTING
fig,ax=plt.subplots(figsize=(10,5.2)); setup(ax,"LOGIQUE DE ROUTAGE — detect_agent")
box(ax,0.4,6.5,3.2,0.9,"detect_agent(text, forced)",ec=BLUE,tc=INK)
box(ax,4.3,6.5,3.0,0.9,"forced in BY_ID ?",ec=BLUE,tc=INK)
arrow(ax,3.6,6.95,4.3,6.95)
box(ax,4.3,5.2,3.6,0.9,"APP_HINTS (kw->app_id)",ec=AMBERD,tc=INK)
arrow(ax,5.8,6.5,5.8,6.1)
box(ax,4.3,3.9,3.6,0.9,"score = Σ kw in text",ec=AMBERD,tc=INK)
arrow(ax,5.8,5.2,5.8,4.8)
box(ax,4.3,2.6,3.6,0.9,"score=0 -> auto",ec=AMBERD,tc=INK)
arrow(ax,5.8,3.9,5.8,2.6)
box(ax,4.3,1.3,3.6,0.9,"app_ids[0] / auto",ec=AMBERD,tc=INK)
arrow(ax,5.8,2.6,5.8,1.3)
box(ax,0.4,1.3,3.2,0.9,"resolve_app_id",ec=BLUE,tc=INK)
arrow(ax,3.6,1.75,4.3,1.75)
ax.text(5,0.3,"forced -> APP_HINTS -> mots-cles -> fallback auto",color=MUTED,fontsize=7,ha="center")
fig.savefig(SHOTS/"schema_routing.png",dpi=150,bbox_inches="tight"); plt.close(fig)

# 3. FLUX
fig,ax=plt.subplots(figsize=(10,5.2)); setup(ax,"FLUX D'UNE REQUETE UTILISATEUR")
steps=["Utilisateur\n(UI SurfaceStack)","routing\ndetect_agent()\n① QUI ?","GaiaAgent\n(gaia_chat.py)",
       "memory_store /\nunified_memory\n② QUOI ?","model_router ->\nOllama edge_llm\n③ QUEL modele ?",
       "trust_guard.check()\nsandbox.run_isolated()\n④ AUTORISE ?"]
x=0.3
for i,s in enumerate(steps):
    box(ax,x,5.2,1.45,1.3,s,ec=AMBERD)
    if i<5: arrow(ax,x+1.45,5.85,x+1.85,5.85)
    x+=1.85
box(ax,3.8,2.6,2.6,1.1,"observability.snapshot()\n(2 noeuds)",ec=BLUE,tc=INK)
arrow(ax,4.5,5.2,4.6,3.7)
ax.text(5,0.4,"UI -> routage -> agent -> memoire -> modele -> trust",color=MUTED,fontsize=7,ha="center")
fig.savefig(SHOTS/"schema_flux.png",dpi=150,bbox_inches="tight"); plt.close(fig)

# 4. MEMORY
fig,ax=plt.subplots(figsize=(10,5.2)); setup(ax,"SYSTEME DE MEMOIRE — 4 types + facade")
boxes=[("Episodique\nstate/episodic.json",0.3,6.6),("Souvenirs (M6)\nmemory.json",0.3,5.2),
       ("RAG vecteur\nm6_index.json",0.3,3.8),("Image RAG\nimage_rag_index",0.3,2.4),
       ("Profils\nprofiles/*.json",0.3,1.0)]
for t,x,y in boxes: box(ax,x,y,3.4,0.95,t,ec=AMBERD)
box(ax,5.0,3.6,4.0,1.4,"unified_memory.py\nremember / recall / forget / status",ec=BLUE,tc=INK)
for y in [7.07,5.67,4.27,2.87,1.47]: arrow(ax,3.7,y,5.0,y+0.45,ec=AMBERD)
ax.text(5,0.3,"les 4 memoires + facade unifiee (stockage + contenu)",color=MUTED,fontsize=7,ha="center")
fig.savefig(SHOTS/"schema_memory.png",dpi=150,bbox_inches="tight"); plt.close(fig)

# 5. SECURITY
fig,ax=plt.subplots(figsize=(10,5.2)); setup(ax,"SECURITE & TRUST — pipeline garde-fous")
box(ax,0.3,5.4,3.6,1.0,"Action utilisateur",ec=AMBERD,tc=INK)
box(ax,4.4,5.4,3.6,1.0,"trust_guard.check()",ec=AMBERD,tc=INK)
arrow(ax,3.9,5.9,4.4,5.9)
box(ax,4.4,4.0,3.6,1.0,"sandbox.run_isolated()",ec=AMBERD,tc=INK)
arrow(ax,4.4,5.4,4.4,5.0)
box(ax,4.4,2.6,3.6,1.0,"mfa + gdpr + encrypt_at_rest",ec=BLUE,tc=INK)
arrow(ax,4.4,4.0,4.4,3.6)
box(ax,4.4,1.2,3.6,1.0,"security_audit (log)",ec=BLUE,tc=INK)
arrow(ax,4.4,2.6,4.4,2.2)
box(ax,0.3,1.2,3.6,1.0,"safe_join / scan_ports",ec=BLUE,tc=INK)
arrow(ax,3.9,1.7,4.4,1.7)
ax.text(5,0.3,"Action -> trust_guard -> sandbox -> mfa/gdpr -> audit",color=MUTED,fontsize=7,ha="center")
fig.savefig(SHOTS/"schema_security.png",dpi=150,bbox_inches="tight"); plt.close(fig)

# 6. EDGE (labels corriges)
fig,ax=plt.subplots(figsize=(10,5.2)); setup(ax,"CLUSTER EDGE & DEPLOIEMENT")
box(ax,3.9,7.4,2.2,1.0,"Gaia-OS (mini-PC)",ec=AMBERD,tc=INK)
bx=[("EdgeLLM\n(edge_llm.py)",0.3,5.4),("gaia_service\n(Win svc)",3.1,5.4),
    ("node_agent",5.9,5.4),("llm_streamer\n(edge/)",8.7,5.4)]
for t,x,y in bx:
    box(ax,x,y,1.9,1.1,t,ec=BLUE,tc=INK); arrow(ax,5.0,7.4,x+0.95,6.5)
dep=[("deploy/*.ps1\n(SMB)",0.3,3.0),("installer/*.iss\n(InnoSetup)",3.1,3.0),
     ("sign-msi\n(MSI)",6.0,3.0)]
for t,x,y in dep: box(ax,x,y,2.6,1.1,t,ec=AMBERD,tc=INK)
arrow(ax,3.0,5.4,3.4,4.2,ec=AMBERD); arrow(ax,5.0,5.4,5.4,4.2,ec=AMBERD)
arrow(ax,7.6,5.4,7.0,4.2,ec=AMBERD)
ax.text(5,0.3,"Cluster edge + deploiment (mini-PC, InnoSetup, MSI)",color=MUTED,fontsize=7,ha="center")
fig.savefig(SHOTS/"schema_edge.png",dpi=150,bbox_inches="tight"); plt.close(fig)

# 7. INTEGRATIONS
fig,ax=plt.subplots(figsize=(10,5.2)); setup(ax,"INTEGRATIONS OFFLINE & CLUSTER")
box(ax,3.5,7.4,3.0,1.0,"Gaia-OS core",ec=AMBERD,tc=INK)
mid=[("unreal-hermes\n(Unreal)",0.3,5.4),("worldmonitor\n(World)",3.1,5.4),
     ("orca\n(Fleet)",5.9,5.4),("omni_route\n(Route)",8.7,5.4)]
for t,x,y in mid:
    box(ax,x,y,1.9,1.1,t,ec=BLUE,tc=INK); arrow(ax,5.0,7.4,x+0.95,6.5)
bot=[("integration_hub",0.3,3.0),("integrations_registry",3.1,3.0),("adapters Trust-aware",6.0,3.0)]
for t,x,y in bot: box(ax,x,y,2.6,1.1,t,ec=AMBERD,tc=INK)
arrow(ax,4.0,5.4,4.4,4.2,ec=AMBERD); arrow(ax,6.8,5.4,6.4,4.2,ec=AMBERD); arrow(ax,9.6,5.4,8.2,4.2,ec=AMBERD)
ax.text(5,0.3,"Offline-first · pas de clone de monorepos · docs/INTEGRATIONS.md",color=MUTED,fontsize=7,ha="center")
fig.savefig(SHOTS/"schema_integrations.png",dpi=150,bbox_inches="tight"); plt.close(fig)

# 8. SEQUENCE (coherente)
fig,ax=plt.subplots(figsize=(10,5.6)); setup(ax,"SEQUENCE DETAILLEE — une requete utilisateur")
top=[("Utilisateur",0.3,8.4),("UI SurfaceStack",2.5,8.4),("routing\ndetect_agent()",4.7,8.4),("GaiaAgent\ngaia_chat.py",6.9,8.4)]
for t,x,y in top:
    box(ax,x,y,2.0,0.95,t,ec=AMBERD if x!=4.7 else BLUE,tc=INK)
    if x<6.9: arrow(ax,x+2.0,y+0.47,x+2.5,y+0.47)
bot=[("memory_store + RAG",0.3,6.6),("model_router -> Ollama",3.0,6.6),("trust_guard + sandbox",5.7,6.6),("observability 2 noeuds",8.4,6.6)]
for t,x,y in bot: box(ax,x,y,2.5,0.95,t,ec=BLUE,tc=INK)
arrow(ax,3.8,8.4,4.5,7.6,ec=AMBERD); arrow(ax,7.9,8.4,9.0,7.6,ec=AMBERD)
box(ax,2.5,3.6,5.0,1.1,"LLM local (Ollama / edge_llm) -> reponse streamee",ec=AMBERD,tc=INK)
for x in [1.55,4.25,6.95]: arrow(ax,x,6.6,x-0.3,4.7,ec=BLUE)
ax.text(5,0.4,"① QUI ② QUOI ③ QUEL modele ④ AUTORISE",color=MUTED,fontsize=7.5,ha="center")
fig.savefig(SHOTS/"schema_sequence.png",dpi=150,bbox_inches="tight"); plt.close(fig)

print("OK 8 schemas")
