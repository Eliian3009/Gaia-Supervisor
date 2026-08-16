"""smoke_test.py - Test de fumee P1 (pas suite green CI, lance a la main).

Deux modes :
  python smoke_test.py            → API HTTP : /api/health, /api/status, /api/run
                                    (start/stop), /api/memory, /api/3d/generate (cube).
                                    Nécessite un serveur Gaia actif.
  python smoke_test.py --boot     → chaîne de boot complète du noyau, in-process :
                                    config → bus → registry → dispatcher →
                                    shutdown propre (kernel.selftest). Sans réseau.

La base API est lue depuis la config (gc.cfg — zéro IP/port en dur, Volume 9),
avec repli défensif si la config est indisponible.

Interprete un code de sortie 0 = OK, 1 = echec.
"""
import json
import sys
import urllib.request


def _api_base() -> str:
    """Base URL de l'API — depuis gaia_common.cfg (norme : zéro IP/port en dur)."""
    try:
        from core.gaia_common import cfg
        host = cfg("server_host", "127.0.0.1")
        port = cfg("server_port", 8001)
        return f"http://{host}:{port}"
    except Exception:
        return "http://127.0.0.1:8001"


BASE = _api_base()


def get(path):
    try:
        r = urllib.request.urlopen(BASE + path, timeout=20)
        return r.status, json.loads(r.read())
    except Exception as e:
        return None, {"error": str(e)[:100]}


def post(path, data=None, timeout=150):
    req = urllib.request.Request(BASE + path, data=json.dumps(data or {}).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        return r.status, json.loads(r.read())
    except Exception as e:
        return None, {"error": str(e)[:100]}


def ck(name, cond, d=None):
    ok = "PASS" if cond else "FAIL"
    print(f"[{ok}] {name}" + (f"  {str(d)[:60]}" if d else ""))
    return cond


def main_api():
    """Mode par défaut : endpoints critiques de l'API (serveur actif requis)."""
    fails = []
    s, d = get("/api/health")
    fails.append(not ck("health", s == 200, d))
    s, d = get("/api/status")
    fails.append(not ck("status", s == 200, d))
    s, d = post("/api/run", {"running": True, "cam_index": 0, "quality": 60})
    fails.append(not ck("run start", s == 200, d))
    s, d = post("/api/run", {"running": False})
    fails.append(not ck("run stop", s == 200, d))
    s, d = get("/api/memory/list")
    fails.append(not ck("memory", s == 200, d))
    s, d = post("/api/3d/generate", {"prompt": "un cube de 20mm", "name": "smoke_cube"})
    fails.append(not ck("3d cube", s == 200 and d.get("ok"), d))
    res = not any(fails)
    print("\nRESULT:", "GREEN" if res else "RED", "(smoke-test, pas suite green)")
    sys.exit(0 if res else 1)


def main_boot():
    """Mode --boot (Volume 10) : chaîne de boot complète du noyau, sans réseau."""
    from kernel.selftest import run_boot_checks
    ok, n, _ = run_boot_checks(verbose=True)
    print("\nRESULT:", "GREEN" if ok else "RED", f"(boot chain — {n} checks)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    if "--boot" in sys.argv:
        main_boot()
    else:
        main_api()
