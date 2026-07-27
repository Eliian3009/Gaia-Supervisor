"""smoke_test.py - Test de fumee P1 (pas suite green CI, lance a la main).
Verifie les endpoints critiques sur :8001 :
  /api/health, /api/status, /api/run (start/stop), /api/memory, /api/3d/generate (cube).
Usage:
  "/d/Gaia/.venv/Scripts/python.exe" smoke_test.py
Interprete un code de sortie 0 = OK, 1 = echec.
"""
import urllib.request, json, sys

BASE = "http://127.0.0.1:8001"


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


def main():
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


if __name__ == "__main__":
    main()
