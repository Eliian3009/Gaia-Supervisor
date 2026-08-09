"""
gaia_mesh.py - Maillage distribue Gaia (NORME gaia_common).
Le mini-PC (tete) et la machine de puissance (inferences) forment un mesh.
Ce module : decouverte des noeuds, heartbeat, bascule auto si un noeud tombe.

Utilisation :
  from gaia_mesh import Mesh
  m = Mesh()
  m.discover()                 # scan le LAN + nodes.json
  node = m.best_node()         # noeud de puissance actif (ou None)
  m.watch(callback=on_change)  # surveille en boucle

Philosophie : un compagnon distribue ne doit jamais etre bloque par la chute
d'un noeud. Si le noeud puissant tombe, le mini-PC repasse en local (780M).
"""
import sys, time, json, threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc

NODES_FILE = HERE / "nodes.json" if (HERE / "nodes.json").exists() else Path(r"F:\gaia\nodes.json")


def _ping_http(ip, port, timeout=2):
    """Retourne True si le endpoint /api/tags Ollama repond."""
    import requests
    try:
        r = requests.get(f"http://{ip}:{port}/api/tags", timeout=timeout)
        return r.status_code == 200
    except Exception:
        return False


def load_nodes():
    """Charge la liste des noeuds depuis nodes.json (local ou cle)."""
    for p in (Path(gc.cfg("base", r"D:\Gaia")) / "config" / "nodes.json",
              Path(r"F:\gaia\nodes.json"),
              HERE / "nodes.json"):
        if p.exists():
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
                return d.get("nodes", []), d.get("tailscale", {})
            except Exception:
                pass
    return [], {}


class Mesh:
    """Gere la decouverte et la sante des noeuds du mesh Gaia."""

    def __init__(self):
        self.nodes, self.tailscale = load_nodes()
        self._state = {}
        self._lock = threading.Lock()
        self._stop = False

    def discover(self):
        with self._lock:
            for n in self.nodes:
                ip = n.get("ip"); port = n.get("ollama_port", 11434)
                alive = _ping_http(ip, port) if ip else False
                self._state[n.get("name")] = {"alive": alive, "last": time.time()}
        return self._state

    def best_node(self, role="puissance"):
        self.discover()
        with self._lock:
            for n in self.nodes:
                if n.get("name") == role or n.get("role") == role:
                    st = self._state.get(n.get("name"), {})
                    if st.get("alive"):
                        return n
        with self._lock:
            for n in self.nodes:
                if self._state.get(n.get("name"), {}).get("alive"):
                    return n
        return None

    def ollama_base_for(self, role="puissance"):
        n = self.best_node(role)
        if n:
            return f"http://{n['ip']}:{n.get('ollama_port', 11434)}"
        return gc.cfg("ollama_base", gc.OLLAMA_BASE_DEFAULT)

    def watch(self, callback=None, interval=15):
        def loop():
            while not self._stop:
                before = dict(self._state)
                self.discover()
                with self._lock:
                    for name, st in self._state.items():
                        prev = before.get(name, {}).get("alive")
                        if prev is not None and prev != st["alive"]:
                            if callback:
                                try:
                                    callback(name, st["alive"])
                                except Exception:
                                    pass
                time.sleep(interval)
        t = threading.Thread(target=loop, daemon=True)
        t.start()
        return t

    def stop(self):
        self._stop = True


_MESH = Mesh()


def discover():
    return _MESH.discover()


def best_node(role="puissance"):
    return _MESH.best_node(role)


def ollama_base_for(role="puissance"):
    return _MESH.ollama_base_for(role)


if __name__ == "__main__":
    m = Mesh()
    m.discover()
    gc.log_event("auto", "Noeuds:", [(n.get("name", "info"), m._state.get(n.get("name"), {}).get("alive"))
                       for n in m.nodes])
    gc.log_event("auto", "Meilleur noeud puissance:", m.best_node("puissance", "info"))
