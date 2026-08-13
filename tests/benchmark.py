"""
Batterie de tests / benchmarks pour Gaia-Supervisor (mode MJPEG).
Usage : python tests/benchmark.py
100% local, necessite le serveur supervisor.py lance (python supervisor.py)
et Ollama actif (gemma4:12b). Mesure les fonctionnalites + perfs.
"""
import os
import sys
import time
import json
import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import devices  # noqa: E402

B = "http://127.0.0.1:8001"
results = []


def rec(name, ok, detail=""):
    results.append({"name": name, "ok": ok, "detail": detail})
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}  {detail}")


def jget(u, timeout=10):
    r = requests.get(u, timeout=timeout)
    return r.status_code, (r.json() if r.content else {})


def jpost(u, payload, timeout=180):
    r = requests.post(u, json=payload, timeout=timeout)
    return r.status_code, (r.json() if r.content else {})


def _grab_mjpeg(n_bytes=4096, wait=3.0):
    """Recupere un bout du flux /video_feed et verifie que c'est du MJPEG valide."""
    rv = requests.get(f"{B}/video_feed", stream=True, timeout=10)
    data = b""
    t0 = time.time()
    for chunk in rv.iter_content(1024):
        data += chunk
        if time.time() - t0 > wait or len(data) >= n_bytes:
            break
    rv.close()
    return rv.status_code, data


def main():
    print("=== Batterie de tests Gaia-Supervisor (MJPEG) ===\n")

    # 1. Peripheriques (devices.py) - local, pas de serveur
    t0 = time.time()
    d = devices.list_all()
    dt = (time.time() - t0) * 1000
    cams = d.get("cameras", [])
    audio = d.get("audio", {})
    rec("devices.list_all()", True,
        f"cameras={len(cams)} mics={len(audio.get('mics', []))} speakers={len(audio.get('speakers', []))} ({dt:.0f} ms)")

    # 2. Serveur en vie
    code, _ = jget(f"{B}/api/devices")
    rec("serveur UP (/api/devices)", code == 200, f"HTTP {code}")

    # 3. Latence /api/devices
    t0 = time.time()
    code, dev = jget(f"{B}/api/devices")
    dt = (time.time() - t0) * 1000
    rec("latence /api/devices", code == 200 and dt < 2000,
        f"{dt:.0f} ms (seuil 2000)")

    if not cams:
        rec("camera presente", False, "AUCUNE camera detectee - branche une camera USB")
        _fin()
        return
    cam0 = cams[0]["index"]

    # 4. Demarrage flux MJPEG + temps avant 1ere frame
    t0 = time.time()
    code, run = jpost(f"{B}/api/run", {"running": True, "cam_index": cam0, "quality": 60})
    dt = (time.time() - t0) * 1000
    rec("demarrage flux MJPEG", code == 200 and run.get("running") is True,
        f"running={run.get('running')} en {dt:.0f} ms")

    # laisser tourner pour stabiliser le flux
    time.sleep(2)

    # 5. Flux /video_feed sert du MJPEG valide (header JPEG ffd8)
    code_v, data = _grab_mjpeg()
    ok_mjpeg = code_v == 200 and (b"image/jpeg" in data) and (b"\xff\xd8" in data)
    rec("flux /video_feed (MJPEG)", ok_mjpeg,
        f"HTTP {code_v} octets={len(data)} mjpeg_valide={ok_mjpeg}")

    # 6. FPS approx : mesure du debit sur 2s de flux
    t0 = time.time()
    code_v2, data2 = _grab_mjpeg(n_bytes=200000, wait=2.0)
    dt2 = time.time() - t0
    kbps = (len(data2) * 8 / dt2 / 1000) if dt2 > 0 else 0
    rec("debit flux approx", kbps > 50, f"~{kbps:.0f} kbps sur {dt2:.1f}s (qualite 60)")

    # 7. Vision @vision (gemma4) via frame MJPEG deja capturee
    t0 = time.time()
    code, desc = jpost(f"{B}/api/describe", {})
    dt = (time.time() - t0) * 1000
    rec("vision @vision (gemma4:12b)", code == 200 and bool(desc.get("reply")),
        f"HTTP {code} en {dt/1000:.1f}s -> {(desc.get('reply') or desc.get('error',''))[:60]}")

    # 8. Arret propre (pas de leak FFmpeg)
    code, run = jpost(f"{B}/api/run", {"running": False, "cam_index": cam0})
    rec("arret propre (running=False)", code == 200 and run.get("running") is False,
        f"running={run.get('running')}")

    _fin()


def _fin():
    n_ok = sum(1 for r in results if r["ok"])
    n_tot = len(results)
    print(f"\n=== RESULTAT : {n_ok}/{n_tot} PASS ===")
    if n_tot and n_ok == n_tot:
        print("Verdict agent_07 : SHIPPABLE ✅")
    elif n_ok >= n_tot * 0.6:
        print("Verdict agent_07 : SHIPPABLE AVEC DETTES ⚠️")
    else:
        print("Verdict agent_07 : NON LIVRABLE ❌")
    with open(os.path.join(BASE, "tests", "last_report.json"), "w", encoding="utf-8") as f:
        json.dump({"total": n_tot, "pass": n_ok, "results": results}, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
