#!/usr/bin/env python3
"""
Gaia-OS — Vrai point d'entrée système.
Boot du kernel, puis démarrage des services.

Usage:
    python os.py              # Boot + app native (web si GAIA_ALLOW_WEB=1)
    python os.py web          # Boot + serveur web seulement (nécessite GAIA_ALLOW_WEB=1)
    python os.py native       # Boot + app native seulement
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
    KernelService, cfg,
    register_child, start_supervisor, stop_supervisor,
)
from kernel.boot import release_boot_lock

PROCESSES = []


def main():
    try:
        from core.gaia_real_env import apply_real_backends
        apply_real_backends()
    except Exception:
        pass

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

    print(f"Usage: python os.py [start|web|native|audit|status|stop]")


def _do_boot(args):
    """Boot complet du système."""
    print("═══ Gaia-OS Booting... ═══")

    try:
        # Volume 8 : logging unifié (JSON rotatif gaia.log + console lisible).
        # Appel unique — idempotent, ne casse jamais le boot.
        from core.logger import setup_logging
        setup_logging()
    except Exception:
        pass

    try:
        result = boot_os(root=str(HERE), discover=True)
    except Exception as e:
        print(f"  Boot failed: {e}")
        sys.exit(1)

    kernel = result["kernel"]
    print(format_boot_report(result))

    if result.get("degraded"):
        print("  ⚠ MODE DÉGRADÉ : un service critique a échoué 3× de suite")
        print(f"    Journal de boot : {result.get('boot_log', 'boot.log')}")

    # Déterminer les services à lancer
    cmd = args[0] if len(args) > 0 else "start"
    cmd = args[0] if args else "start"

    launch_web = cmd in ("start", "default", "web", "serveur", "server")
    launch_native = cmd in ("start", "default", "native", "app", "desktop")
    # Le lanceur (gaia_opal_run.py) démarre gaia_opal.py lui-même pour
    # garantir l'UI même si READY n'est pas vu. Évite un double shell Qt.
    if launch_native and not _native_ui_enabled():
        launch_native = False

    # Démarrer web ?
    if launch_web:
        _start_web()
    if launch_native:
        _start_native()

    # Volume 6 : supervision des enfants (relance auto max 3, sinon dégradé)
    start_supervisor()

    # Système prêt
    print(f"\n═══ Gaia-OS Ready ({kernel.status()['uptime']}s) ═══")
    if launch_web:
        print(f"  http://127.0.0.1:{cfg('server_port', 8001)}/")
    if launch_native:
        print("  App native (PyQt6)")
    print("  Entrez 'q' pour arrêter")
    _wait_loop()
    _stop_services()


def _start_web():
    """Démarre uvicorn chat-first (opt-in Trust=0, bind loopback)."""
    if os.environ.get("GAIA_ALLOW_WEB") != "1":
        print("  Web :8001 refusé — définir GAIA_ALLOW_WEB=1 pour activer core.web_chat")
        return
    from core.web_chat import resolve_bind_host

    port = cfg("server_port", 8001)
    host = resolve_bind_host(cfg("server_host", "127.0.0.1"))
    target = "supervisor:app" if os.environ.get("GAIA_WEB_LEGACY") == "1" else "core.web_chat:app"
    cmd = [sys.executable, "-m", "uvicorn", target,
           "--host", host, "--port", str(port)]
    proc = subprocess.Popen(
        cmd,
        cwd=HERE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    PROCESSES.append(("web", proc))
    # Volume 6 : supervision + relance auto (max 3) si le process meurt
    register_child("web", proc, restart_cmd=cmd, cwd=str(HERE))


def _native_ui_enabled(env=None) -> bool:
    """False si gaia_opal_run.py possède déjà le process UI (évite un double lancement)."""
    e = os.environ if env is None else env
    return str(e.get("GAIA_LAUNCHER_OWNS_UI", "")).strip() != "1"


def _start_native():
    native = os.environ.get("GAIA_NATIVE", "gaia_opal.py").strip() or "gaia_opal.py"
    native = Path(native).name  # env de fallback, sans chemin arbitraire.
    cmd = [sys.executable, native]
    # Injecte core/ + modules/ (ou bootstrap / imports plats) dans PYTHONPATH de
    # l'enfant : gaia_opal.py fait `import bootstrap` mais le subprocess ne herite
    # pas du sys.path du process hote -> ModuleNotFoundError sinon.
    _child_env = dict(os.environ)
    _pp = _child_env.get("PYTHONPATH", "")
    _extra = [str(HERE), str(HERE / "core"), str(HERE / "modules")]
    _pp_parts = [p for p in _pp.split(os.pathsep) if p] + _extra
    _child_env["PYTHONPATH"] = os.pathsep.join(dict.fromkeys(_pp_parts))
    proc = subprocess.Popen(
        cmd,
        cwd=str(HERE),
        env=_child_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    PROCESSES.append(("native", proc))
    # Volume 6 : supervision + relance auto (max 3) si le process meurt
    register_child("native", proc, restart_cmd=cmd, cwd=str(HERE))


def _stop_services():
    # Volume 6 : arrêt du superviseur d'abord (plus aucune relance auto)
    try:
        stop_supervisor(timeout=3.0)
    except Exception:
        pass
    for name, proc in PROCESSES:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    PROCESSES.clear()
    get_kernel().shutdown()
    # Volume 1 : libère le verrou de boot (arrêt propre)
    try:
        release_boot_lock(HERE)
    except Exception:
        pass


def _wait_loop():
    if not sys.stdin.isatty():
        # Mode background / pythonw — attendre les enfants (surtout native)
        # plutôt qu'une boucle infinie orpheline.
        # Si le lanceur possède l'UI, il n'y a pas d'enfant : on garde le
        # kernel vivant jusqu'à shutdown (stdin=DEVNULL sinon → sortie immédiate).
        try:
            while True:
                still = []
                for _name, proc in list(PROCESSES):
                    if proc.poll() is None:
                        still.append((_name, proc))
                PROCESSES[:] = still
                if PROCESSES:
                    names = {n for n, _ in PROCESSES}
                    if names == {"native"}:
                        native = PROCESSES[0][1]
                        native.wait()
                        PROCESSES.clear()
                        break
                    time.sleep(1)
                    continue
                if not _native_ui_enabled():
                    try:
                        if not get_kernel().is_running:
                            break
                    except Exception:
                        break
                    time.sleep(1)
                    continue
                break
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
    """Affiche l'état du système."""
    from kernel import get_kernel
    k = get_kernel()
    if not k.is_running:
        # Vérifie si un processus tourne
        port = cfg("server_port", 8001)
        try:
            import urllib.request
            resp = urllib.request.urlopen(f"http://127.0.0.1:{port}/api/autonomy/status", timeout=3)
            if resp.status == 200:
                print("Serveur web actif (kernel non booté directement)")
                print("  API répond sur :8001")
                return
        except Exception:
            pass
        print("Gaia-OS: arrêté")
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

    # API check
    port = cfg("server_port", 8001)
    try:
        import urllib.request
        resp = urllib.request.urlopen(f"http://127.0.0.1:{port}/api/autonomy/status", timeout=2)
        print(f"  API: répond sur :{port}")
    except Exception:
        print(f"  API: —")


if __name__ == "__main__":
    main()
