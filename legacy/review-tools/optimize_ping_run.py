import sys, os, json, datetime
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
total = len(TARGETS)
results = {}


def journal(msg: str):
    """Journal d'avancement progressif (ecrit au fil de l'eau, PAS juste a la fin)."""
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}\n"
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line)
    print(line, end="")


# reinitialise le journal
LOG.write_text("", encoding="utf-8")
journal(f"DEBUT optimisation ping/reactivite — {total} fichiers cibles")

for i, t in enumerate(TARGETS, 1):
    pct = round(100 * i / total)
    journal(f"[{i}/{total} | {pct}%] Traitement : {t} ...")
    try:
        res = cr.review_file(t, model="nemotron-3-ultra:cloud", extra_prompt=PROMPT)
        ok = bool(res.get("ok"))
        fixed_len = len(res.get("fixed_code", "") or "")
        results[t] = {
            "ok": ok,
            "fixed_len": fixed_len,
            "summary": (res.get("summary") or "")[:200],
            "error": res.get("error"),
        }
        if ok and fixed_len:
            journal(f"  -> OK ({fixed_len} car corriges)")
        else:
            journal(f"  -> ECHEC (ok={ok}, fixed_len={fixed_len}, err={results[t].get('error')})")
    except Exception as e:
        results[t] = {"error": repr(e)}
        journal(f"  -> EXCEPTION {repr(e)}")

    # ecrit le resume partiel a chaque etape (progressif)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({t: results[t]}, ensure_ascii=False) + "\n")

journal(f"FIN — {sum(1 for r in results.values() if r.get('ok'))}/{total} reussis")
LOG.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print("OPTIMIZE_PING_DONE")
print(json.dumps(results, indent=2, default=str))
