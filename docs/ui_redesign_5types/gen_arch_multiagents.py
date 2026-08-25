"""Schema architecture multi-agents (22/08/2026) - style amber/glass comme doc Gaia."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import os

OUT = r"C:\Users\sangoku\Gaia-Supervisor\ui_redesign_5types\arch_multiagents_2026-08-22.png"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

fig, ax = plt.subplots(figsize=(14, 9))
fig.patch.set_facecolor("#0d0f14")
ax.set_facecolor("#0d0f14")
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

AMBER = "#ffb347"; AMBER2 = "#ff9e3d"; TXT = "#e8e8e8"
GREEN = "#5fd38d"; BLUE = "#5fa8d3"; PURPLE = "#b48ef0"

def box(x, y, w, h, title, sub, color, fc="#161a22"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=2",
                 linewidth=2, edgecolor=color, facecolor=fc))
    ax.text(x+w/2, y+h-4.5, title, ha="center", va="top", color=color, fontsize=11, weight="bold")
    ax.text(x+w/2, y+h-10, sub, ha="center", va="top", color=TXT, fontsize=8)

def arrow(x1,y1,x2,y2,color=AMBER,lw=1.6):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2), arrowstyle="-|>",
                 mutation_scale=14, linewidth=lw, edgecolor=color, connectionstyle="arc3,rad=0.05"))

ax.text(50, 97, "ARCHITECTURE MULTI-AGENTS - 22/08/2026", ha="center", color=AMBER, fontsize=16, weight="bold")
ax.text(50, 93, "RTX 4070 Ti 12GB | Ollama local + OpenCode distant + DeepSeek Harness sidecar", ha="center", color=TXT, fontsize=9)

box(38, 80, 24, 11, "ORCHESTRATEUR", "Hermes (Hy3 / Nous Portal)", AMBER)
box(41, 82.5, 18, 3.2, "Mémoire + Skills par profil", "edite-hemers", AMBER2)

box(4, 58, 26, 13, "OPENCODE #1 - nvidia.build", "Code (Solar Pro4 XHigh)", BLUE)
box(4, 61, 26, 2.6, "RTX 4070 Ti / GPU build", TXT, AMBER, fc="#10141c")
box(37, 58, 26, 13, "OPENCODE #2 - zen", "Code (Nemotron 3 Ultra)", BLUE)
box(37, 61, 26, 2.6, "Agent principal de codage", TXT, AMBER, fc="#10141c")
box(70, 58, 26, 13, "OPENCODE #3 - local Qwen2.5", "Vérification (Ollama)", GREEN)
box(70, 61, 26, 2.6, "qwen25-7b:q4km - 64.5 tok/s", GREEN, GREEN, fc="#10141c")

box(37, 38, 26, 11, "DEEPSEEK HARNESS (dsh)", "Headless sidecar via dsh-bridge", PURPLE)
box(40, 40.5, 20, 2.6, "Route Ollama qwen3:14b (offline)", PURPLE, PURPLE, fc="#161024")

box(20, 15, 60, 15, "OLLAMA LOCAL - :11434", "RTX 4070 Ti 12GB VRAM", GREEN)
models = ["qwen25-7b:q4km (7B Q4, 6GB)", "qwen38-27b:q2kxl (27B Q2, 10.7GB)",
          "qwen3:14b (9.3GB)", "qwen3.6 (23GB)", "deepseek-r1:8b", "qwen2.5vl:7b"]
for i, m in enumerate(models):
    cx = 24 + (i % 3) * 19
    cy = 25.5 - (i // 3) * 4.2
    ax.text(cx, cy, m, ha="center", color=TXT, fontsize=7.5,
            bbox=dict(boxstyle="round,pad=0.3", fc="#10141c", ec=GREEN, lw=0.8))

arrow(50, 80, 17, 71)
arrow(50, 80, 50, 71)
arrow(50, 80, 83, 71)
arrow(50, 80, 50, 49)
arrow(17, 58, 50, 30)
arrow(50, 58, 50, 30)
arrow(83, 58, 80, 30)
arrow(50, 38, 50, 30)
arrow(83, 58, 50, 49, BLUE)

ax.text(50, 7, "FLUX: Orchestrateur dirige 3 OpenCode (code) + dsh (sidecar) | Ollama local sert tous les LLM | Qwen2.5 verifie tout",
        ha="center", color=AMBER2, fontsize=8.5)

plt.tight_layout()
plt.savefig(OUT, dpi=130, facecolor=fig.get_facecolor())
print("SCHEMA:", OUT)
