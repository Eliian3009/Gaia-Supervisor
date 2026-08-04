#!/usr/bin/env python3
"""
Gaia-OS — Vrai point d'entrée système.
Boot du kernel, puis démarrage des services.

Usage:
    python os.py              # Boot + app native (Gaia-Opal) — défaut
    python os.py native       # Boot + app native seulement
    python os.py web          # DÉPRÉCIÉ — refusé (plus de :8001)
    python os.py audit        # Audit seulement (pas de boot)
    python os.py status       # État du système
    python os.py stop         # Arrêt du système

Le boot suit la séquence :
    1. INIT   — import des services, déclaration des dépendances
    2. MOUNT  — ressources (fichiers, DB, IPC)
    3. START  — démarrage effectif (threads, listeners)
    4. READY  — système opérationnel
"""

import sys, os, time, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# ── Boot kernel ─────────────────────────────────────────────
from kernel import (
    boot_os, format_boot_report,
    get_kernel, get_registry, get_sysapi, get_ipc,
    KernelService, cfg
)

PROCESSES = []

_WEB_REFUSED = (
    "Serveur web :8001 désactivé.\n"
    "  → Utilise: python os.py native   (ou Lancer-GaiaOpal-Avec-Ollama.bat)\n"
    "  → Escape (dev only): GAIA_ALLOW_WEB=1 python os.py web"
)


def main():
    args = [a.lower() for a in sys.argv[1:]] if len(sys.argv) > 1 else ["start"]
    cmd = args[0]

    if cmd in ("audit", "check", "test"):
        from kernel.audit import Gaialyzer
        g = Gaialyzer(str(HERE))
        clean = g.run()
        for _, _, r in g.failures:
            print(f"  FAIL {r}")
        for _, _, r in g.warnings:
            print(f"  WARN {r}")
        print(f"Gaialyzer: {'OK' if clean else f'{len(g.failures)} failure(s)'}")
        sys.exit(0 if clean else 1)
        return

    if cmd in ("status", "etat", "state"):
        _show_status()
        return

    if cmd in ("stop", "halt", "arret", "arrêt"):
        k = get_kernel()
        if k.is_running:
            k.shutdown()
            print("Gaia-OS arrêté")
        else:
            print("Gaia-OS n'est pas en cours d'exécution")
        return

    # ── Boot complet ────────────────────────────────────────────
    if cmd in ("start", "demarrer", "lance", "go", "default", "web", "native", "app", "desktop", "serveur", "server"):
        _do_boot(args)
        return

    print(f"Usage: python os.py [start|native|audit|status|stop]")
    print("  (web/serveur refusés — plus de http://127.0.0.1:8001)")


def _do_boot(args):
    """Boot complet du système — native par défaut, web refusé."""
    print("═══ Gaia-OS Booting... ═══")

    try:
        result = boot_os(root=str(HERE), discover=True)
    except Exception as e:
        print(f"  Boot failed: {e}")
        sys.exit(1)

    kernel = result["kernel"]
    print(format_boot_report(result))

    cmd = args[0] if args else "start"
    want_web = cmd in ("web", "serveur", "server")
    # start/default → native only (plus de combo web+native)
    launch_native = cmd in ("start", "default", "native", "app", "desktop")
    launch_web = want_web and os.environ.get("GAIA_ALLOW_WEB") == "1"

    if want_web and not launch_web:
        print(_WEB_REFUSED)
        # bascule native pour ne pas laisser l'utilisateur sans UI
        launch_native = True

    if launch_web:
        print("  [WARN] GAIA_ALLOW_WEB=1 — démarrage supervisor legacy :8001")
        _start_web()
    if launch_native:
        _start_native()

    print(f"\n═══ Gaia-OS Ready ({kernel.status()['uptime']}s) ═══")
    if launch_web:
        print(f"  [legacy] http://127.0.0.1:{cfg('server_port', 8001)}/")
    if launch_native:
        print("  App native Gaia-Opal (PyQt6) — pas de :8001")
    print("  Entrez 'q' pour arrêter")
    _wait_loop()
    _stop_services()


def _start_web():
    """Legacy uvicorn — uniquement si GAIA_ALLOW_WEB=1."""
    port = cfg("server_port", 8001)
    host = cfg("server_host", "127.0.0.1")
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "supervisor:app",
         "--host", host, "--port", str(port)],
        cwd=HERE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env={**os.environ, "GAIA_ALLOW_WEB": "1"},
    )
    PROCESSES.append(("web", proc))


def _start_native():
    """Lance gaia_opal.py ; logs vers logs/opal_native.log (diag bureau)."""
    native = os.environ.get("GAIA_NATIVE", "gaia_opal.py").strip() or "gaia_opal.py"
    native = Path(native).name  # env de fallback, sans chemin arbitraire.
    log_dir = HERE / "logs"
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
    except Exception:
        log_dir = HERE
    log_path = Path(os.environ.get("GAIA_NATIVE_LOG", str(log_dir / "opal_native.log")))
    print(f"  App native (PyQt6) lancée — log: {log_path}")
    try:
        log_fp = open(log_path, "a", encoding="utf-8")
        log_fp.write(f"\n=== native spawn {time.strftime('%Y-%m-%d %H:%M:%S')} exe={sys.executable} script={native} ===\n")
        log_fp.flush()
    except Exception:
        log_fp = subprocess.DEVNULL
    proc = subprocess.Popen(
        [sys.executable, native],
        cwd=HERE,
        stdout=log_fp,
        stderr=subprocess.STDOUT if log_fp is not subprocess.DEVNULL else subprocess.DEVNULL,
    )
    PROCESSES.append(("native", proc))


def _stop_services():
    for name, proc in PROCESSES:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    PROCESSES.clear()
    get_kernel().shutdown()


def _wait_loop():
    if not sys.stdin.isatty():
        # Mode background / pythonw — attendre les enfants (surtout native)
        # plutôt qu'une boucle infinie orpheline.
        try:
            while PROCESSES:
                alive = False
                for _name, proc in list(PROCESSES):
                    code = proc.poll()
                    if code is None:
                        alive = True
                    else:
                        # Retirer les processus terminés
                        PROCESSES[:] = [(n, p) for n, p in PROCESSES if p is not proc]
                if not alive:
                    break
                # Si seul le native est lancé, sortir dès qu'il ferme.
                names = {n for n, _ in PROCESSES}
                if names == {"native"}:
                    native = PROCESSES[0][1]
                    native.wait()
                    PROCESSES.clear()
                    break
                time.sleep(1)
        except (EOFError, KeyboardInterrupt):
            pass
        return
    try:
        while True:
            line = input()
            if line.strip().lower() in ("q", "quit", "exit", "stop"):
                break
    except (KeyboardInterrupt, EOFError):
        pass


def _show_status():
    """Affiche l'état du système (sans dépendre de :8001)."""
    from kernel import get_kernel
    k = get_kernel()
    if not k.is_running:
        # Ollama local = signal santé utile (pas le vieux serveur web)
        try:
            import urllib.request
            ollama = cfg("ollama_base", "http://127.0.0.1:11434").rstrip("/")
            resp = urllib.request.urlopen(f"{ollama}/api/tags", timeout=2)
            print("Gaia-OS: kernel arrêté — Ollama local OK" if resp.status == 200 else "Gaia-OS: arrêté")
        except Exception:
            print("Gaia-OS: arrêté (lance: python os.py native)")
        return

    s = k.status()
    print(f"═══ Gaia-OS Status ═══")
    print(f"  State: {s['state']}")
    print(f"  Uptime: {s['uptime']}s")
    print(f"  Services: {s['services']['running']}/{s['services']['total']} running")
    for name in s['services']['names']:
        svc = k.registry.get(name)
        if svc:
            print(f"    {svc.state.value}  {name}  ({svc.uptime:.1f}s)")
    if s['services']['failed']:
        print(f"  Failed: {s['services']['failed']}")
    print(f"  Events: {s['events']} handlers")
    print("  UI: Gaia-Opal native (pas de serveur :8001)")


if __name__ == "__main__":
    main()
