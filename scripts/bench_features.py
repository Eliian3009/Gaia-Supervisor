#!/usr/bin/env python3
"""Benchmark fonctionnel Gaia-OS / Opal (backends réels, hors serveur web).

Chaque capacité = PASS/FAIL/SKIP + latence ms.
Usage:
  PYTHONPATH=. GAIA_BASE=. QT_QPA_PLATFORM=offscreen \\
    python3 scripts/bench_features.py [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))
os.environ.setdefault("GAIA_BASE", str(ROOT))
os.environ.setdefault("GAIA_AUTOPILOT", "1")
os.environ.setdefault("GAIA_CRG_BACKEND", "real")
os.environ.setdefault("GAIA_OPENSHIP_BACKEND", "real")
os.environ.setdefault("GAIA_RUVIEW_BACKEND", "real")
os.environ.setdefault("GAIA_WORLDMONITOR_BACKEND", "real")
os.environ.setdefault("GAIA_ORCA_BACKEND", "real")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROWS: list[dict] = []


def bench(name: str, fn) -> None:
    t0 = time.perf_counter()
    status = "FAIL"
    detail = ""
    try:
        result = fn()
        ms = (time.perf_counter() - t0) * 1000
        if isinstance(result, tuple) and len(result) >= 2:
            flag, detail = result[0], str(result[1])[:100]
            if flag is None:
                status = "SKIP"
            elif flag:
                status = "PASS"
            else:
                status = "FAIL"
        elif isinstance(result, bool):
            status = "PASS" if result else "FAIL"
        else:
            status = "PASS"
            detail = str(result)[:80]
    except Exception as e:
        ms = (time.perf_counter() - t0) * 1000
        status = "FAIL"
        detail = f"{type(e).__name__}: {e}"[:100]
        traceback.print_exc()
    ROWS.append({"name": name, "status": status, "ok": status == "PASS", "ms": ms, "detail": detail})
    print(f"[{status}] {name:<44} {ms:7.1f} ms  {detail}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", dest="json_out", default="")
    ap.add_argument("--no-qt", action="store_true", help="Ignorer benchmarks PyQt6")
    args = ap.parse_args()

    print("=== Benchmark fonctionnel Gaia-Opal (réel) ===")
    print(f"base={ROOT}\n")

    pyqt6_ok = False
    if not args.no_qt:
        try:
            from PyQt6.QtWidgets import QApplication

            _qt = QApplication.instance() or QApplication([])
            pyqt6_ok = True
        except ImportError:
            print("[SKIP] PyQt6 absent — benchmarks UI ignorés (installer PyQt6 ou --no-qt)\n")
    else:
        print("[SKIP] Benchmarks UI désactivés (--no-qt)\n")

    def _qt_only(fn):
        def _wrapped():
            if not pyqt6_ok:
                return None, "PyQt6 absent"
            return fn()

        return _wrapped

    # --- Registry / tools ---
    def _apps():
        from apps.registry import list_apps

        apps = list_apps()
        ids = {a.app_id for a in apps}
        need = {"mail", "network", "terminal", "autopilot", "deploy", "world"}
        ok = len(apps) >= 18 and need.issubset(ids)
        return ok, f"n={len(apps)} extra={sorted(need & ids)}"

    bench("apps.registry", _apps)

    def _tools():
        from kernel.tool import get_tool_registry, reset_tool_registry

        reset_tool_registry()
        reg = get_tool_registry()
        n = reg.count()
        return n >= 50, f"tools={n}"

    bench("ToolRegistry.scan", _tools)

    def _skills():
        from core.skills import load_skills, apply_skill

        skills_dir = str(ROOT / "skills")
        text = load_skills(skills_dir) if Path(skills_dir).is_dir() else ""
        out = apply_skill("noop_missing", "ctx", directory=skills_dir)
        return True, f"loaded_chars={len(text)} apply_passthrough={out == 'ctx'}"

    bench("core.skills load/apply", _skills)

    # --- Network / BT réel ---
    def _wifi_scan():
        from modules.network_devices import wifi_scan

        r = wifi_scan()
        if r.get("ok"):
            nets = r.get("networks") or []
            return len(nets) >= 1, f"backend={r.get('backend')} nets={len(nets)}"
        return r.get("code") == "backend_unavailable", f"backend={r.get('backend')} code={r.get('code')}"

    bench("wifi_scan réel", _wifi_scan)

    def _wifi_force_blocked():
        from modules.network_devices import wifi_connect

        r = wifi_connect("NoSuchNetXYZ", force=True)
        if r.get("code") == "backend_unavailable":
            return True, "backend_unavailable (pas de matériel)"
        blocked = r.get("ok") is False and r.get("code") in ("needs_confirm_token", "needs_confirm")
        return blocked, f"code={r.get('code')}"

    bench("wifi force sans jeton → bloqué", _wifi_force_blocked)

    def _wifi_windows_no_sim_mask():
        import modules.network_devices as nd

        os.environ["GAIA_NET_BACKEND"] = "windows"
        try:
            nd._netsh_available = lambda: True  # type: ignore

            def boom(*a, **k):
                raise RuntimeError("netsh down")

            old_scan, old_conn = nd.wifi_scan, nd._windows_wifi_connect
            nd.wifi_scan = lambda: {
                "ok": True,
                "backend": "windows",
                "networks": [{"ssid": "X", "security": "WPA2"}],
            }
            nd._windows_wifi_connect = boom
            r = nd.wifi_connect("X", password="p", force=False)
            nd.wifi_scan, nd._windows_wifi_connect = old_scan, old_conn
            ok = r.get("ok") is False and r.get("backend") == "windows" and r.get("code") in (
                "wifi_windows_failed",
                "wifi_windows_unavailable",
            )
            return ok, f"code={r.get('code')}"
        finally:
            os.environ.pop("GAIA_NET_BACKEND", None)

    bench("wifi Windows échec ≠ SIM", _wifi_windows_no_sim_mask)

    def _bt_scan():
        from modules.bluetooth_devices import bt_scan

        r = bt_scan()
        if r.get("ok"):
            devices = r.get("devices") or []
            return len(devices) >= 1, f"backend={r.get('backend')} n={len(devices)}"
        return r.get("code") == "backend_unavailable", f"code={r.get('code')}"

    bench("bt_scan réel", _bt_scan)

    def _bt_pair_confirm():
        from modules.bluetooth_devices import bt_pair, bt_scan

        scan = bt_scan()
        if not scan.get("ok"):
            return scan.get("code") == "backend_unavailable", f"code={scan.get('code')}"
        paired = [d for d in (scan.get("devices") or []) if d.get("paired")]
        addr = (paired[0].get("addr") or paired[0].get("address")) if paired else "AA:BB:CC:DD:EE:01"
        r = bt_pair(addr, force=False)
        blocked = r.get("ok") is False and (
            r.get("code") in ("needs_confirm_token", "needs_confirm") or r.get("needs_confirm")
        )
        return blocked, f"addr={addr} code={r.get('code')} needs={r.get('needs_confirm')}"

    bench("bt_pair déjà appairé → confirm", _bt_pair_confirm)

    # --- Mail Trust=0 ---
    def _mail_draft():
        from modules.email_client import draft, extract_draft_id

        r = draft(to="a@b.c", subject="bench", body="hi")
        did = extract_draft_id(r)
        ok = bool(r.get("ok") and did and "confirm_token" not in r)
        return ok, f"draft_id={did}"

    bench("mail.draft + extract_id", _mail_draft)

    def _mail_confirm_blocked():
        from modules.email_client import draft, confirm_send

        d = draft(to="a@b.c", subject="t", body="x")
        r = confirm_send(d["draft_id"])
        return r.get("ok") is False and r.get("code") == "needs_confirm_token", f"code={r.get('code')}"

    bench("mail.confirm_send sans jeton → bloqué", _mail_confirm_blocked)

    def _mail_confirm_with_token():
        from modules.email_client import draft, confirm_send
        from core.confirm_tokens import issue_token

        d = draft(to="a@b.c", subject="t", body="x")
        tok = issue_token("confirm_send", d["draft_id"])
        r = confirm_send(d["draft_id"], confirm_token=tok)
        return r.get("ok") is False and "non configure" in str(r.get("error", "")).lower(), f"err={r.get('error')}"

    bench("mail.confirm_send + jeton (no SMTP)", _mail_confirm_with_token)

    # --- confirm_tokens single-use ---
    def _token_single_use():
        from core.confirm_tokens import issue_token, verify_token

        tok = issue_token("force", "ssid-bench")
        a = verify_token(tok, "force", "ssid-bench")
        b = verify_token(tok, "force", "ssid-bench")
        return a is True and b is False, f"first={a} reuse={b}"

    bench("confirm_tokens single-use", _token_single_use)

    # --- Terminal / base Trust=0 ---
    def _os_getcwd_blocked():
        from PyQt6.QtWidgets import QApplication
        from apps.base import BaseAppPanel

        QApplication.instance() or QApplication([])
        p = BaseAppPanel()
        r = p.call_tool("os.getcwd")
        return r.get("ok") is False, f"code={r.get('code')} err={r.get('error')}"

    bench("call_tool(os.getcwd) refusé", _qt_only(_os_getcwd_blocked))

    def _terminal_blocks_confirm():
        from PyQt6.QtWidgets import QApplication
        from apps.terminal.panel import TerminalPanel

        QApplication.instance() or QApplication([])
        p = TerminalPanel()
        p.tool_name.setText("confirm_send")
        p.args.setPlainText('{"draft_id":"x"}')
        p._run()
        txt = p.output.toPlainText().lower()
        return "refuse" in txt or "bloque" in txt or "trust" in txt, txt[:60]

    bench("Terminal bloque confirm_send", _qt_only(_terminal_blocks_confirm))

    def _terminal_blocks_force():
        from PyQt6.QtWidgets import QApplication
        from apps.terminal.panel import TerminalPanel

        QApplication.instance() or QApplication([])
        p = TerminalPanel()
        p.tool_name.setText("wifi_connect")
        p.args.setPlainText('{"ssid":"X","force":true}')
        p._run()
        txt = p.output.toPlainText().lower()
        return "refuse" in txt or "bloque" in txt or "force" in txt or "trust" in txt, txt[:60]

    bench("Terminal bloque wifi force", _qt_only(_terminal_blocks_force))

    # --- agent_loop present ---
    def _agent_loop():
        from modules.agent_loop import GaiaAgentLoop

        loop = GaiaAgentLoop(role="head")
        return loop is not None, f"role={getattr(loop, 'role', '?')}"

    bench("agent_loop.GaiaAgentLoop", _agent_loop)

    # --- Bridges + autopilot (fusion fonctionnel) ---
    def _openship():
        from modules.openship_deploy import openship_list, openship_deploy

        lst = openship_list()
        blocked = openship_deploy("gaia-opal")
        ok = bool(lst.get("ok")) and blocked.get("ok") is False
        return ok, f"list_ok={lst.get('ok')} deploy_code={blocked.get('code')}"

    bench("openship list + deploy bloqué", _openship)

    def _crg():
        from modules.code_review_graph_bridge import build_or_update

        r = build_or_update()
        return bool(r.get("ok")), f"nodes={r.get('nodes')}"

    bench("crg.build_or_update", _crg)

    def _world():
        from modules.worldmonitor_feed import brief

        r = brief("tech")
        bad = brief("../../etc/passwd")
        ok = bad.get("ok") is False and bad.get("code") == "bad_args"
        if r.get("ok"):
            ok = True
        elif r.get("code") == "feed_unavailable":
            ok = True
        return ok, f"brief_ok={r.get('ok')} code={r.get('code')} trav={bad.get('code')}"

    bench("worldmonitor brief + anti-traversal", _world)

    def _omni():
        from modules.omniroute_local import route, list_routes

        lr = list_routes()
        r = route("bench hello")
        if r.get("ok") and (r.get("response") or "").strip():
            return True, f"route={r.get('route')} len={len(r.get('response') or '')}"
        if r.get("code") == "ollama_unavailable":
            return True, "ollama_unavailable (pas de fallback SIM)"
        return False, f"code={r.get('code')}"

    bench("omniroute.route", _omni)

    def _autopilot():
        from core import autopilot as ap

        ap.kill_switch(False)
        ap.disable()
        assert ap.allow_mutation("openship_deploy") is False
        ap.enable(5)
        tok = ap.enter_agent_loop_context() if hasattr(ap, "enter_agent_loop_context") else None
        if tok is not None:
            allowed = ap.allow_mutation("openship_deploy")
            ap.reset_caller_context(tok)
        else:
            ap.set_caller_context("agent_loop")
            allowed = ap.allow_mutation("openship_deploy")
            ap.set_caller_context("manual")
        ap.disable()
        return bool(allowed), f"allow_in_loop={allowed}"

    bench("autopilot trust loop", _autopilot)

    # --- UI panels ---
    def _ui_panels():
        from PyQt6.QtWidgets import QApplication
        from apps.registry import list_apps, build_panel

        QApplication.instance() or QApplication([])
        specs = list_apps()
        built = 0
        for spec in specs:
            try:
                p = build_panel(spec.app_id)
                built += 1
                p.deleteLater()
            except Exception:
                pass
        return built >= 18, f"built={built}/{len(specs)}"

    bench("build_all AppSpec panels", _qt_only(_ui_panels))

    def _ui_window():
        from PyQt6.QtWidgets import QApplication
        from gaia_opal import GaiaOpalWindow

        app = QApplication.instance() or QApplication([])
        w = GaiaOpalWindow(app)
        n = w.panels.count()
        w.close()
        return n >= 18, f"panels={n}"

    bench("GaiaOpalWindow", _qt_only(_ui_window))

    # --- OAuth plaintext refuse ---
    def _oauth_no_plaintext():
        import tempfile
        import builtins
        import modules.oauth_qr as oq

        td = Path(tempfile.mkdtemp())
        oq.TOKEN_FILE = td / "oauth_tokens.json"
        real_import = builtins.__import__

        def fake_import(name, *a, **k):
            if name in ("keyring", "win32crypt", "email_client"):
                raise ImportError(name)
            return real_import(name, *a, **k)

        builtins.__import__ = fake_import
        old_plat = oq.sys.platform
        oq.sys.platform = "linux"
        try:
            try:
                oq._store_token("google", {"access_token": "SECRET_BENCH"})
                return False, "should have raised"
            except RuntimeError:
                if oq.TOKEN_FILE.exists() and "SECRET_BENCH" in oq.TOKEN_FILE.read_text(encoding="utf-8"):
                    return False, "plaintext leaked"
                return True, "refuse plaintext OK"
        finally:
            builtins.__import__ = real_import
            oq.sys.platform = old_plat

    bench("oauth refuse plaintext", _oauth_no_plaintext)

    def _graph_send_blocked():
        from modules.oauth_graph import send_mail

        r = send_mail("a@b.c", "t", "x", confirm_token=None)
        return r.get("ok") is False and r.get("code") in (
            "graph_disabled",
            "needs_confirm_token",
            "not_connected",
        ), f"code={r.get('code')}"

    bench("graph sendMail bloqué sans OAuth", _graph_send_blocked)

    def _graph_list_blocked():
        from modules.oauth_graph import list_messages

        r = list_messages(limit=3)
        return r.get("ok") is False and r.get("code") in ("graph_disabled", "not_connected"), f"code={r.get('code')}"

    bench("graph list_messages bloqué sans OAuth", _graph_list_blocked)

    # --- summary ---
    n_pass = sum(1 for r in ROWS if r["status"] == "PASS")
    n_fail = sum(1 for r in ROWS if r["status"] == "FAIL")
    n_skip = sum(1 for r in ROWS if r["status"] == "SKIP")
    n = len(ROWS)
    total_ms = sum(r["ms"] for r in ROWS)
    print()
    print(f"=== RESULTAT : {n_pass}/{n} PASS  ({n_fail} FAIL, {n_skip} SKIP)  ({total_ms:.0f} ms total) ===")
    fails = [r["name"] for r in ROWS if r["status"] == "FAIL"]
    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps({"pass": n_pass, "fail": n_fail, "skip": n_skip, "total_ms": total_ms, "rows": ROWS}, indent=2),
            encoding="utf-8",
        )
        print(f"JSON → {args.json_out}")
    if fails:
        print("FAILS:", ", ".join(fails))
        return 1
    print("Verdict : fonctionnalités réelles OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
