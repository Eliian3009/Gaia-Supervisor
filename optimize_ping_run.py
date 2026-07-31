import sys, os, json
from pathlib import Path
HERE = Path(".").resolve()
sys.path.insert(0, str(HERE))
for d in (".", "core", "modules", "kernel"):
    p = HERE / d
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import modules.code_reviewer as cr

# Prompt cible : simuler + optimiser pour ping optimal et reactivite
PROMPT = (
    "Relis ce fichier du kernel Gaia-OS. MISSION : simuler le comportement reseau "
    "sur un lien RJ45 direct (10.0.0.1 <-> 10.0.0.2) et OPTIMISER pour un PING OPTIMAL "
    "et une REACTIVITE maximale. Regles : (1) timeouts courts et configures (gaia_common.cfg), "
    "(2) health_check non-bloquant (thread ou cache TTL court), (3) backoff exponentiel sur "
    "echec, (4) pas de import bloquant, (5) AUCUN chemin/IP/port en dur (utilise cfg). "
    "Rends le fixed_code : garde l'API publique, ajoute si besoin des cles de config "
    "(ollama_timeout_*, ping_interval, ping_timeout) lues via cfg()."
)

TARGETS = ["kernel/gaia.py", "kernel/node.py", "core/gaia_common.py"]
LOG = HERE / "optimize_ping.log"
results = {}
for t in TARGETS:
    try:
        res = cr.review_file(t, model="nemotron-3-ultra:cloud", extra_prompt=PROMPT)
        results[t] = {
            "ok": res.get("ok"),
            "fixed_len": len(res.get("fixed_code", "")),
            "summary": res.get("summary", "")[:200],
        }
    except Exception as e:
        results[t] = {"error": repr(e)}

LOG.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print("OPTIMIZE_PING_DONE")
print(json.dumps(results, indent=2, default=str))
