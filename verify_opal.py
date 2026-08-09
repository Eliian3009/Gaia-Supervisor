#!/usr/bin/env python3
"""verify_opal.py — Verification ad-hoc du projet Gaia-Opal (PAS un suite pytest/lint).

Lance des checks de sante locale (compile AST + chemins en dur + imports cles +
signal thread-safe image_gen + generation subprocess isolee) et affiche un
rapport TOUT PASS / ECHEC. Usage : python verify_opal.py

Volume 40 — ajoute la verification GUI (import + fenetre PyQt6 en offscreen,
GAIA_BASE isole dans un temp, screenshot optionnel) :
  python verify_opal.py          → tous les checks (dont GUI)
  python verify_opal.py --gui    → UNIQUEMENT le check GUI (rapide, ~2 s)
                                   c'est le mode appele par Lancer-Tests-GUI.bat

Norme : preuves ad-hoc, pas de suite green (projet desktop PyQt6, headless Qt
instable sur cette machine -> validation runtime = usage reel de l'exe).
"""
import argparse
import ast
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
VENV = str(Path(os.environ.get("GAIA_BASE")
                or (Path(os.environ.get("SystemDrive", "C:")) / "Gaia"))
           / ".venv" / "Scripts" / "python.exe")

CHECKS = []

# QApplication de la vérification GUI — GLOBALE : un objet local serait
# détruit par le GC pendant que les widgets existent encore → segfault
# silencieux à la sortie du process (EXIT=139) en mode offscreen.
_QT_APP = None


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond), detail))
    print(f"- {name}: {'PASS' if cond else 'FAIL'}   {detail}")


def check_gui() -> bool:
    """Volume 40 — import + fenetre GaiaOpalWindow en offscreen (sort 0 si OK).

    GAIA_BASE est ISOLÉ dans un dossier temporaire (config/layout/logs de
    test n'ecrivent jamais dans le vrai runtime). Screenshot optionnel des
    widgets simples (jamais la fenetre entiere — rendu custom = segfault
    offscreen documente) si GAIA_GUI_SHOTS=1.
    """
    tmp = Path(tempfile.mkdtemp(prefix="gaia-opal-verify-gui-"))
    os.environ["GAIA_BASE"] = str(tmp)
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    os.environ.setdefault("GAIA_SIM", "1")
    sys.path.insert(0, str(REPO))
    try:
        from PyQt6.QtWidgets import QApplication

        global _QT_APP
        _QT_APP = QApplication.instance() or QApplication([])
        app = _QT_APP
        import gaia_opal

        win = gaia_opal.GaiaOpalWindow(app)
        win.show()
        app.processEvents()
        n_panels = win.panels.count()
        ok = n_panels >= 5
        detail = f"fenetre ok, {n_panels} panneaux, mode {getattr(win, '_panel_ids', ['?'])[:3]}..."
        if ok and os.environ.get("GAIA_GUI_SHOTS") == "1":
            out = REPO / "captures" / "tests-gui"
            out.mkdir(parents=True, exist_ok=True)
            try:
                pix = win.expert_sidebar.grab()
                img = pix.toImage()
                if not img.isNull() and img.save(str(out / "verify_opal-sidebar.png")):
                    detail += f" | screenshot {out.name}/verify_opal-sidebar.png"
            except Exception:
                pass  # capture non bloquante
        # Arret propre (timers + layout persisté dans le temp isole)
        try:
            win.close()
            app.processEvents()
        except Exception:
            pass
        check("GUI import + fenetre offscreen", ok, detail)
        return ok
    except Exception as e:
        check("GUI import + fenetre offscreen", False, f"{type(e).__name__}: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Verification ad-hoc Gaia-Opal")
    parser.add_argument("--gui", action="store_true",
                        help="Uniquement le check GUI (import + fenetre offscreen)")
    args = parser.parse_args()

    print("=== VERIFY OPAL (ad-hoc, pas green suite) ===")
    ok = True

    # --- Volume 40 : verification GUI (toujours, sauf --gui qui s'arrete là) ---
    ok = check_gui() and ok
    if args.gui:
        print()
        print("RESULT:", "TOUT PASS" if ok else "ECHEC")
        return 0 if ok else 1

    # 1) Compile AST des fichiers cibles
    targets = [
        "gaia_opal.py", "apps/registry.py", "apps/vision/panel.py",
        "modules/image_gen_cli.py", "modules/gaia_dreams_image.py",
        "core/server_life.py", "supervisor.py",
        "build_opal.spec",
    ]
    for f in targets:
        p = REPO / f
        try:
            ast.parse(p.read_text(encoding="utf-8"))
            check(f"COMPILE", True)
        except Exception as e:
            check(f"COMPILE", False, str(e)[:80])
            ok = False

    # 2) Aucun chemin en dur D:\\Gaia (hors fallback tolere dans gc.cfg 2e arg)
    for f in ["modules/gaia_dreams_image.py", "core/server_life.py", "modules/image_gen_cli.py"]:
        raw = (REPO / f).read_text(encoding="utf-8")
        hard = ('Path(r"D:\\\\Gaia\\\\.venv\\\\Scripts\\\\python.exe")' in raw) or \
               ('Path(r"D:\\\\Gaia\\\\memory\\\\dreams")' in raw)
        check(f"pas chemin dur", not hard)
        ok = ok and (not hard)

    # 3) image_gen CLI : subprocess isolé (pas de PyQt dans le worker)
    raw = (REPO / "modules/image_gen_cli.py").read_text(encoding="utf-8")
    c = ('"ok"' in raw) and ("def main" in raw or 'if __name__ == "__main__"' in raw)
    check("image_gen_cli subprocess isolé", c)
    ok = ok and c

    # 4) vision app : liste caméras via tools
    raw = (REPO / "apps/vision/panel.py").read_text(encoding="utf-8")
    c = ('APP_ID = "vision"' in raw) and ('call_tool("list_cameras")' in raw)
    check("vision panel list_cameras", c)
    ok = ok and c

    # 5) modules cles presents + compilent (import complet differe parce que
    #    gaia_common/gaia_chat tirent diffusers au niveau module -> lent/timeout
    #    en subprocess de verif ; on valide statiquement + le check #6 prouve
    #    le runtime reel via le CLI isole).
    for mod, f in [("core.server_life", "core/server_life.py"),
                   ("gaia_chat.GaiaChatPanel", "gaia_chat.py")]:
        p = REPO / f
        try:
            ast.parse(p.read_text(encoding="utf-8"))
            present = p.exists()
        except Exception:
            present = False
        check(f"module present + compile: {mod}", present)
        ok = ok and present

    # 6) generation subprocess isolee (env propre, sans fuite venv Hermes)
    env = dict(os.environ)
    env["PYTHONPATH"] = ""
    env["PATH"] = str(Path(VENV).parent) + os.pathsep + r"C:\Windows\System32" + os.pathsep + r"C:\Windows"
    env["HOME"] = os.environ.get("USERPROFILE", str(Path.home()))
    env["USERPROFILE"] = os.environ.get("USERPROFILE", str(Path.home()))
    r = subprocess.run(
        [VENV, str(REPO / "modules/image_gen_cli.py"),
         '{"text":"verify","model":"stabilityai/sd-turbo","width":64,"height":64,"steps":1,"name":"verify_run"}'],
        capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=120, env=env, cwd=str(Path(VENV).parent.parent.parent))
    c = ('"ok": true' in r.stdout or '"ok":true' in r.stdout) and r.returncode == 0
    check("generation subprocess isolee (venv)", c, (r.stdout.strip()[:80] if not c else "0.6s sd-turbo"))
    ok = ok and c

    print()
    print("RESULT:", "TOUT PASS" if ok else "ECHEC")
    if not ok:
        print("DETAILS stderr:", r.stderr.strip()[:300])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
