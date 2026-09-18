# -*- coding: utf-8 -*-
"""Smoke autonomie Ga-iA Opal — READY v1."""
from __future__ import annotations

import importlib
import json
import os
import sys
import time
import traceback
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

report: list[tuple[str, str, str]] = []


def ok(name: str, detail: str = "") -> None:
    report.append(("OK", name, detail))
    print(f"OK  | {name} | {detail}")


def ko(name: str, detail: str = "") -> None:
    report.append(("KO", name, detail))
    print(f"KO  | {name} | {detail}")


def skip(name: str, detail: str = "") -> None:
    report.append(("SKIP", name, detail))
    print(f"SKIP| {name} | {detail}")


def main() -> int:
    # 1 Preflight
    try:
        from modules.preflight import run_preflight

        r = run_preflight()
        (ok if r.ok else ko)("preflight", r.summary_fr())
    except Exception as e:
        ko("preflight", repr(e))

    # 2 Gravure assets
    g = Path("assets/icons/gravure")
    pngs = list(g.glob("*.png")) if g.is_dir() else []
    (ok if len(pngs) >= 7 else ko)("gravure_assets", f"{len(pngs)} png")

    # 3 Projects hub (isolated base)
    try:
        base = Path("state") / "_smoke_projects"
        base.mkdir(parents=True, exist_ok=True)
        os.environ["GAIA_BASE"] = str(base.resolve())
        from modules import projects_store as ps

        importlib.reload(ps)
        p = ps.create_project(f"Smoke-{int(time.time())}")
        ps.set_current_project(p["id"])
        cur = ps.get_current_project()
        assert cur and cur["id"] == p["id"]
        # API variants
        if hasattr(ps, "link_artifact"):
            ps.link_artifact(p["id"], "chat", ref="ping", title="smoke chat")
        elif hasattr(ps, "add_artifact"):
            ps.add_artifact(p["id"], kind="chat", ref="ping", title="smoke chat")
        if hasattr(ps, "add_note"):
            try:
                ps.add_note(p["id"], "smoke", "autonomie")
            except TypeError:
                ps.add_note(p["id"], title="smoke", body="autonomie", author="smoke")
        arts = ps.list_artifacts(p["id"]) if hasattr(ps, "list_artifacts") else []
        notes = ps.list_notes(p["id"]) if hasattr(ps, "list_notes") else []
        ok(
            "projet_hub",
            f"id={p['id'][:8]} arts={len(arts)} notes={len(notes)}",
        )
    except Exception:
        ko("projet_hub", traceback.format_exc(limit=3))

    # 4 Ollama chat
    try:
        tags = json.loads(
            urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=5)
            .read()
            .decode()
        )
        models = [m.get("name") for m in (tags.get("models") or []) if m.get("name")]
        prefer = None
        for cand in models:
            low = cand.lower()
            if "vl:8b" in low or ":8b" in low or "8b" in low:
                prefer = cand
                break
        if not prefer and models:
            prefer = models[0]
        if not prefer:
            ko("chat_ollama", "aucun modele")
        else:
            payload = json.dumps(
                {
                    "model": prefer,
                    "messages": [{"role": "user", "content": "Reponds seulement: PONG"}],
                    "stream": False,
                    "options": {"temperature": 0, "num_predict": 32},
                }
            ).encode()
            req = urllib.request.Request(
                "http://127.0.0.1:11434/api/chat",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            t0 = time.time()
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode())
            dt = time.time() - t0
            content = ((data.get("message") or {}).get("content") or "")[:200]
            ok("chat_ollama", f"model={prefer} {dt:.1f}s -> {content!r}")
            try:
                from modules import projects_store as ps

                cur = ps.get_current_project()
                if cur:
                    if hasattr(ps, "link_artifact"):
                        ps.link_artifact(
                            cur["id"], "chat", ref="PONG", title="smoke ollama"
                        )
                    if hasattr(ps, "add_note"):
                        try:
                            ps.add_note(cur["id"], "smoke ollama", content or "PONG")
                        except TypeError:
                            ps.add_note(
                                cur["id"],
                                title="smoke ollama",
                                body=content or "PONG",
                                author="smoke",
                            )
                    ok("chat_to_projet", "artefact+note")
                else:
                    skip("chat_to_projet", "pas de projet courant")
            except Exception as e:
                ko("chat_to_projet", repr(e))
    except Exception:
        ko("chat_ollama", traceback.format_exc(limit=3))

    # 5 Trust journal + network_control
    try:
        from modules import trust_journal as tj

        tj.record("smoke", "local", allowed=True, detail="autonomie")
        from modules import network_control as nc

        if hasattr(nc, "run_cmd"):
            rc, out, err = nc.run_cmd(["cmd", "/c", "echo smoke"], timeout=10)
            entries = (
                tj.list_entries(20)
                if hasattr(tj, "list_entries")
                else tj.recent(20)
                if hasattr(tj, "recent")
                else []
            )
            ok("trust_journal", f"entries={len(entries)} rc={rc}")
        else:
            ok("trust_journal", "record only")
    except Exception:
        ko("trust_journal", traceback.format_exc(limit=3))

    # 6 Mic + UI offscreen
    try:
        from modules.mic_manager import mic_manager

        mics = mic_manager.list_mics()
        ok("mic_manager", f"{len(mics)} mic(s)")
    except Exception as e:
        ko("mic_manager", repr(e))

    try:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PyQt6.QtWidgets import QApplication, QWidget

        app = QApplication.instance() or QApplication([])
        import gaia_opal as go

        found = [n for n in ("ChatPage", "CreationPage", "ProjetPage") if hasattr(go, n)]
        ok("import_gaia_opal", f"classes={found}")
        from ui.connaissance_page import ConnaissancePage

        class MW:
            pass

        cp = ConnaissancePage(MW(), QWidget())
        if hasattr(cp, "refresh"):
            cp.refresh()
        ok("connaissance", "refresh ok")
    except Exception:
        ko("ui_offscreen", traceback.format_exc(limit=4))

    # 7 Creation meta
    try:
        from modules import projects_store as ps

        cur = ps.get_current_project()
        if cur and hasattr(ps, "add_creation"):
            try:
                ps.add_creation(cur["id"], kind="photo", title="smoke-photo-meta", path=None)
            except TypeError:
                ps.add_creation(cur["id"], "photo", "smoke-photo-meta")
            ok("creation_meta", "add_creation photo meta")
        else:
            skip("creation_meta", "pas de projet ou API")
    except Exception as e:
        ko("creation_meta", repr(e))

    # Report
    out = Path("state") / "SMOKE_REPORT.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    oks = sum(1 for s, _, __ in report if s == "OK")
    kos = sum(1 for s, _, __ in report if s == "KO")
    lines = [
        "# Smoke autonomie Ga-iA Opal",
        "",
        f"Date: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        f"**Score: {oks} OK / {kos} KO / {len(report)} checks**",
        "",
        "| Statut | Check | Detail |",
        "|--------|-------|--------|",
    ]
    for s, n, d in report:
        lines.append(f"| {s} | {n} | {d.replace('|', '/')} |")
    verdict = "GO" if kos == 0 else "NO-GO"
    lines += ["", f"## Verdict: **{verdict}**", ""]
    out.write_text("\n".join(lines), encoding="utf-8")
    print("VERDICT", verdict)
    print("REPORT", out)
    return 0 if kos == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
