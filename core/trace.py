"""
trace.py - Trace store UNIFIÉ et NODE-AWARE pour Gaia-OS (logging maison).

Remplace/centralise les logs épars (learning_log, audit, memory) en UNE seule
API offline, atomique, et consciente du CLUSTER :

  - Chaque nœud écrit dans son propre fichier JSONL :
    <GAIA_BASE>/memory/trace/<node>.jsonl
  - 3 nœuds prévus (aucun hardcode du nombre, tout passe par cfg/mesh_nodes) :
      * Mini-PC        (HEAD)  : capture, face, présence  [Windows]
      * PC Puissance   (POWER) : Ollama, compute lourd    [Windows]
      * Interface Tactile (TOUCH): écran tactile, kiosk    [Linux Nobara]
  - export_aggregate() fusionne les traces de tous les nœuds du cluster
    (utile quand le lien RJ45 relie les machines).

100% offline, sans LLM, sans dépendance externe (pas de Langfuse).
Conforme NORME : aucun chemin en dur (via gaia_common.GAIA_BASE).
"""

import os
import re
import json
import time
import socket
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional

# Imports tolérés (gaia_common peut tirer du lourd au 1er import ; onévite le cycle)
try:
    from gaia_common import GAIA_BASE, cfg
except Exception:
    GAIA_BASE = Path(os.environ.get("GAIA_BASE")
                     or (Path(os.environ.get("SystemDrive", "C:")) / "Gaia")).resolve()
    def cfg(key, default=None):
        return default

TRACE_DIR = GAIA_BASE / "memory" / "trace"

# Rôles connus (cohérents avec kernel/node.py)
ROLE_HEAD = "head"      # Mini-PC : capture, face, présence [Windows]
ROLE_POWER = "compute"  # PC Puissance : Ollama, compute lourd [Windows] (Volume 4 : rôle "compute")
ROLE_TOUCH = "touch"    # Interface Tactile : écran tactile, kiosk [Linux Nobara]
ROLE_VECTOR = "vector"  # Qdrant : base vectorielle (embeddings/RAG) [service dédié]
ROLE_UNKNOWN = "unknown"

_lock = threading.Lock()


def _detect_node() -> dict:
    """Détecte le nœud courant sans hardcode.

    Priorité :
      1. kernel.node.get_node_registry() (si dispo dans le contexte)
      2. cfg("node_name") / cfg("node_role")
      3. hostname (heuristique mini-pc / pc-puissance)
    Retourne {name, role, ip}.
    """
    info = {"name": None, "role": ROLE_UNKNOWN, "ip": "127.0.0.1"}

    # 1) kernel.node (contexte Gaia-OS complet)
    try:
        import kernel.node as kn
        reg = kn.get_node_registry()
        # tente de trouver le nœud dont l'IP matche une interface locale
        local_ips = _local_ips()
        for node in reg.all().values():
            if node.ip in local_ips:
                return {"name": node.name, "role": node.role.value, "ip": node.ip}
        # sinon : si un seul nœud configuré pour cette machine, on l'utilise
    except Exception:
        pass

    # 2) config explicite
    name = cfg("node_name")
    role = cfg("node_role")
    if name:
        info["name"] = name
        info["role"] = role or ROLE_UNKNOWN
        return info

    # 3) hostname heuristique (Mini-PC / Puissance / Tactile Nobara / Qdrant)
    host = socket.gethostname().lower()
    if "mini" in host or "head" in host:
        info.update(name="mini-pc", role=ROLE_HEAD)
    elif "puissance" in host or "power" in host:
        info.update(name="pc-puissance", role=ROLE_POWER)
    elif "nobar" in host or "touch" in host or "tactile" in host:
        info.update(name="interface-tactile", role=ROLE_TOUCH)
    elif "qdrant" in host or "vector" in host:
        info.update(name="qdrant", role=ROLE_VECTOR)
    else:
        info["name"] = host or "unknown-node"
    return info


def _local_ips():
    ips = {"127.0.0.1"}
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None):
            ips.add(info[4][0])
    except Exception:
        pass
    return ips


def _node_file(node_name: str) -> Path:
    TRACE_DIR.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^a-zA-Z0-9_\-]", "_", node_name or "unknown")
    return TRACE_DIR / f"{safe}.jsonl"


def trace(event: str, level: str = "info", node: Optional[str] = None,
          role: Optional[str] = None, **meta) -> dict:
    """Écrit UN événement de trace (JSONL atomique) pour un nœud.

    Args:
        event : description courte de l'événement
        level : debug | info | warn | error
        node  : nom du nœud (défaut = nœud courant détecté)
        role  : rôle du nœud (head/power/vm) — auto si None
        **meta : champs libres (source, latency_ms, model, ok, ...)

    Retourne l'entrée écrite (dict).
    """
    if node is None:
        det = _detect_node()
        node = det["name"]
        if role is None:
            role = det["role"]
    entry = {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "node": node,
        "role": role or ROLE_UNKNOWN,
        "level": level,
        "event": event,
    }
    if meta:
        entry["meta"] = {k: v for k, v in meta.items() if v is not None}

    line = json.dumps(entry, ensure_ascii=False)
    path = _node_file(node)
    with _lock:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    # relais vers le log tolérant existant (learning_log)
    try:
        from gaia_common import log_event
        log_event(f"trace:{node}:{level}", event)
    except Exception:
        pass
    return entry


def read(node: str, limit: int = 200, level: Optional[str] = None) -> list:
    """Lit les N dernières entrées d'un nœud."""
    path = _node_file(node)
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    out = []
    for ln in lines[-limit:]:
        try:
            e = json.loads(ln)
        except Exception:
            continue
        if level and e.get("level") != level:
            continue
        out.append(e)
    return out


def export_aggregate(nodes: Optional[list] = None) -> dict:
    """Fusionne les traces de plusieurs nœuds (cluster complet).

    Si `nodes` est None, utilise cfg("mesh_nodes") + le nœud courant.
    Retourne {node: [entries...]} prêt à être agrégé/exporté.
    """
    if nodes is None:
        nodes = list(cfg("mesh_nodes", [])) or []
        cur = _detect_node()["name"]
        if cur not in nodes:
            nodes.append(cur)
    agg = {}
    for n in nodes:
        agg[n] = read(n, limit=10_000)
    return agg


# --- API de convenance par rôle (Mini-PC / Puissance / Tactile / Qdrant) ---

def trace_head(event, **meta):
    """Trace depuis le Mini-PC (capture/face/présence) [Windows]."""
    return trace(event, node="mini-pc", role=ROLE_HEAD, **meta)

def trace_power(event, **meta):
    """Trace depuis le PC Puissance (Ollama/compute) [Windows]."""
    return trace(event, node="pc-puissance", role=ROLE_POWER, **meta)

def trace_touch(event, **meta):
    """Trace depuis l'Interface Tactile (kiosk) [Linux Nobara]."""
    return trace(event, node="interface-tactile", role=ROLE_TOUCH, **meta)

def trace_vector(event, **meta):
    """Trace depuis Qdrant (base vectorielle embeddings/RAG)."""
    return trace(event, node="qdrant", role=ROLE_VECTOR, **meta)


if __name__ == "__main__":
    # Smoke test hors LLM
    t = trace("boot terminé", level="info", source="kernel")
    print("trace écrite:", t)
    print("lecture:", read(t["node"], limit=1))
