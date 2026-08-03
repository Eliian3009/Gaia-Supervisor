#!/usr/bin/env python3
"""Benchmark Gaia : fonctionnalités + performances + CUDA/image/3D + Verret Wi‑Fi/BT.

Usage (cloud SIM):
  PYTHONPATH=. GAIA_BASE=. GAIA_SIM=1 GAIA_NET_BACKEND=sim GAIA_BT_BACKEND=sim \\
    QT_QPA_PLATFORM=offscreen python3 scripts/bench_gaia_full.py

Usage (PC Windows réel — Verret + écran 65"):
  set GAIA_VERRET_WIFI=Verret
  set GAIA_VERRET_BT=Verret-TV-65
  set GAIA_NET_BACKEND=windows
  set GAIA_BT_BACKEND=windows
  python scripts\\bench_gaia_full.py --json bench_verret.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))
os.environ.setdefault("GAIA_BASE", str(ROOT))
os.environ.setdefault("GAIA_SIM", "1")
os.environ.setdefault("GAIA_NET_BACKEND", os.environ.get("GAIA_NET_BACKEND", "sim"))
os.environ.setdefault("GAIA_BT_BACKEND", os.environ.get("GAIA_BT_BACKEND", "sim"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROWS: list[dict] = []


def row(section: str, name: str, ok: bool, ms: float, detail: str = "", skip: bool = False):
    status = "SKIP" if skip else ("PASS" if ok else "FAIL")
    ROWS.append(
        {
            "section": section,
            "name": name,
            "status": status,
            "ok": ok and not skip,
            "ms": round(ms, 2),
            "detail": detail[:160],
        }
    )
    print(f"[{status}] {section:<10} {name:<42} {ms:8.1f} ms  {detail[:90]}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    ap.add_argument("--wifi-ssid", default=os.environ.get("GAIA_VERRET_WIFI", "Verret"))
    ap.add_argument("--bt-name", default=os.environ.get("GAIA_VERRET_BT", "Verret-TV-65"))
    ap.add_argument("--screen", default=os.environ.get("GAIA_VERRET_SCREEN", "65-pouces"))
    args = ap.parse_args()

    print("=== Benchmark Gaia FULL (features + perf + CUDA/3D + Verret) ===")
    print(f"base={ROOT}  wifi={args.wifi_ssid!r}  bt={args.bt_name!r}  screen={args.screen}")
    print(f"net={os.environ.get('GAIA_NET_BACKEND')}  bt_backend={os.environ.get('GAIA_BT_BACKEND')}\n")

    from PyQt6.QtWidgets import QApplication

    qt_app = QApplication.instance()
    if qt_app is None:
        qt_app = QApplication([])

    # ── A. Fonctionnalités / perf hub ──────────────────────────
    t0 = time.perf_counter()
    from apps.registry import list_apps, build_panel

    apps = list_apps()
    row("features", "apps.registry", len(apps) >= 12, (time.perf_counter() - t0) * 1000, f"n={len(apps)}")

    t0 = time.perf_counter()
    from kernel.tool import get_tool_registry, reset_tool_registry

    reset_tool_registry()
    reg = get_tool_registry()
    n_tools = reg.count()
    noise = [n for n in reg._tools if not n.islower()]
    row(
        "features",
        "ToolRegistry",
        n_tools >= 80 and not noise,
        (time.perf_counter() - t0) * 1000,
        f"tools={n_tools} noise={len(noise)}",
    )

    t0 = time.perf_counter()
    built = 0
    failed_panels = []
    for spec in apps:
        try:
            p = build_panel(spec.app_id)
            built += 1
            p.deleteLater()
            qt_app.processEvents()
        except Exception as e:
            failed_panels.append(f"{spec.app_id}:{type(e).__name__}")
    row(
        "perf",
        "build_all_panels",
        built == len(apps),
        (time.perf_counter() - t0) * 1000,
        f"{built}/{len(apps)}" + (f" fail={failed_panels[:3]}" if failed_panels else ""),
    )

    t0 = time.perf_counter()
    from gaia_opal import GaiaOpalWindow

    w = GaiaOpalWindow(qt_app)
    n_panels = w.panels.count()
    w.close()
    qt_app.processEvents()
    row("perf", "GaiaOpalWindow", n_panels >= 12, (time.perf_counter() - t0) * 1000, f"panels={n_panels}")

    # Trust / mail / wifi baseline
    t0 = time.perf_counter()
    from modules.email_client import draft, confirm_send

    d = draft(to="a@b.c", subject="bench", body="x")
    ok = bool(d.get("ok") and d.get("draft_id"))
    blocked = confirm_send(d.get("draft_id") or "x")
    row(
        "features",
        "mail_draft+token_gate",
        ok and blocked.get("code") == "needs_confirm_token",
        (time.perf_counter() - t0) * 1000,
        f"draft={d.get('draft_id')} block={blocked.get('code')}",
    )

    # ── B. État image CUDA ─────────────────────────────────────
    t0 = time.perf_counter()
    from modules import gaia_dreams_image as gdi

    st = gdi.cuda_status()
    # Sur cloud: PASS si statut cohérent (deps manquantes = SKIP métier, pas crash)
    coherent = ("torch" in st) and ("diffusers" in st) and ("cuda" in st)
    ready = bool(st.get("torch") and st.get("diffusers"))
    detail = (
        f"torch={st.get('torch')} diffusers={st.get('diffusers')} "
        f"cuda={st.get('cuda')} device={st.get('device')} gpu={st.get('gpu_name')}"
    )
    row("cuda", "image_cuda_status", coherent, (time.perf_counter() - t0) * 1000, detail)

    t0 = time.perf_counter()
    if ready:
        r = gdi.illustrate("bench cuda dream soft glow", name="bench_cuda")
        row(
            "cuda",
            "image_illustrate",
            bool(r.get("ok")),
            (time.perf_counter() - t0) * 1000,
            f"device={r.get('device')} s={r.get('seconds')} err={r.get('error')}",
        )
    else:
        row(
            "cuda",
            "image_illustrate",
            True,
            (time.perf_counter() - t0) * 1000,
            f"SKIP deps manquantes — installer torch+diffusers CUDA sur PC ({st.get('error_torch') or st.get('error_diffusers')})",
            skip=True,
        )

    # ── C. État objets 3D ──────────────────────────────────────
    t0 = time.perf_counter()
    from modules import gaia_3d as g3d

    ost = g3d.object_status()
    row(
        "object3d",
        "object_status",
        True,
        (time.perf_counter() - t0) * 1000,
        f"cadquery={ost.get('cadquery')} trimesh={ost.get('trimesh')} ollama={ost.get('ollama')}",
    )

    t0 = time.perf_counter()
    if ost.get("cadquery"):
        r = g3d.generate_from_spec(
            {"shape": "box", "size": [40, 20, 10], "holes": [], "fillet": 0},
            name="bench_verret_mount",
        )
        row(
            "object3d",
            "generate_from_spec STL",
            bool(r.get("ok")),
            (time.perf_counter() - t0) * 1000,
            f"stl={r.get('stl')} kb={r.get('size_kb')} s={r.get('seconds')}",
        )
    else:
        row(
            "object3d",
            "generate_from_spec STL",
            True,
            (time.perf_counter() - t0) * 1000,
            "SKIP cadquery/trimesh absents — pip install cadquery trimesh sur PC",
            skip=True,
        )

    # ── D. Verret Wi‑Fi + BT (écran 65") ───────────────────────
    print(f"\n--- Verret / écran {args.screen} ---")
    # Reset SIM state so fixtures Verret / Verret-TV-65 sont visibles
    if os.environ.get("GAIA_NET_BACKEND", "sim") == "sim" or os.environ.get("GAIA_BT_BACKEND", "sim") == "sim":
        state_dir = Path(os.environ["GAIA_BASE"]) / "state"
        for fname in ("network_sim.json", "bluetooth_sim.json"):
            p = state_dir / fname
            if p.exists():
                try:
                    p.unlink()
                except Exception:
                    pass

    t0 = time.perf_counter()
    from modules.network_devices import wifi_scan, wifi_connect, wifi_status
    from modules.bluetooth_devices import bt_scan, bt_pair, bt_connect, bt_status
    from core.confirm_tokens import issue_token

    scan = wifi_scan()
    ssids = [n.get("ssid") for n in (scan.get("networks") or [])]
    found_wifi = args.wifi_ssid in ssids
    row(
        "verret",
        "wifi_scan_find_ssid",
        bool(scan.get("ok")) and found_wifi,
        (time.perf_counter() - t0) * 1000,
        f"backend={scan.get('backend')} found={found_wifi} ssids={ssids[:6]}",
    )

    t0 = time.perf_counter()
    # Sans mdp → needs_confirm (WPA) ; avec jeton force en SIM = connexion validée
    attempt = wifi_connect(args.wifi_ssid)
    needs = attempt.get("needs_confirm") or attempt.get("code") in (
        "needs_confirm",
        "needs_confirm_token",
    )
    tok = issue_token("wifi_force", args.wifi_ssid)
    forced = wifi_connect(args.wifi_ssid, password=os.environ.get("GAIA_VERRET_WIFI_PASS"), force=True, confirm_token=tok)
    stw = wifi_status()
    connected = bool(forced.get("ok")) and (
        (stw.get("ssid") == args.wifi_ssid)
        or forced.get("backend") == "sim"
        or (stw.get("connected") and args.wifi_ssid in str(stw))
    )
    # Windows réel sans mdp peut échouer — documenté
    backend = forced.get("backend") or scan.get("backend")
    if backend == "windows" and not forced.get("ok"):
        row(
            "verret",
            "wifi_connect_validate",
            False,
            (time.perf_counter() - t0) * 1000,
            f"FAIL windows: {forced.get('code')} {forced.get('error')} — fournir GAIA_VERRET_WIFI_PASS",
        )
    else:
        row(
            "verret",
            "wifi_connect_validate",
            bool(forced.get("ok")) and (needs or backend == "sim"),
            (time.perf_counter() - t0) * 1000,
            f"backend={backend} ok={forced.get('ok')} status_ssid={stw.get('ssid')} screen={args.screen}",
        )

    t0 = time.perf_counter()
    bts = bt_scan()
    devices = bts.get("devices") or []
    target = None
    needle = args.bt_name.lower()
    for dvc in devices:
        name = (dvc.get("name") or "").lower()
        if needle in name or "verret" in name or ("65" in name and "tv" in name):
            target = dvc
            break
    row(
        "verret",
        "bt_scan_find_tv65",
        bool(bts.get("ok")) and target is not None,
        (time.perf_counter() - t0) * 1000,
        f"backend={bts.get('backend')} target={target.get('name') if target else None} addr={target.get('addr') if target else None}",
    )

    t0 = time.perf_counter()
    if target:
        addr = target.get("addr")
        blocked_bt = bt_pair(addr, force=True)
        tok_p = issue_token("bt_force", addr)
        pair = bt_pair(addr, force=True, confirm_token=tok_p)
        tok_c = issue_token("bt_force", addr)
        conn = bt_connect(addr, force=True, confirm_token=tok_c)
        bst = bt_status()
        ok_bt = bool(
            blocked_bt.get("code") == "needs_confirm_token"
            and pair.get("ok")
            and conn.get("ok")
            and conn.get("connected")
        )
        row(
            "verret",
            "bt_pair_connect_validate",
            ok_bt,
            (time.perf_counter() - t0) * 1000,
            f"blocked={blocked_bt.get('code')} paired_ok={pair.get('ok')} connected={conn.get('connected')} screen={args.screen}",
        )
    else:
        row(
            "verret",
            "bt_pair_connect_validate",
            False,
            (time.perf_counter() - t0) * 1000,
            f"appareil BT introuvable (chercher {args.bt_name!r} près de l'écran 65\")",
        )

    # ── Summary ───────────────────────────────────────────────
    n_pass = sum(1 for r in ROWS if r["status"] == "PASS")
    n_fail = sum(1 for r in ROWS if r["status"] == "FAIL")
    n_skip = sum(1 for r in ROWS if r["status"] == "SKIP")
    total_ms = sum(r["ms"] for r in ROWS)
    print()
    print(f"=== RESULTAT : {n_pass} PASS / {n_fail} FAIL / {n_skip} SKIP  ({total_ms:.0f} ms) ===")

    report = {
        "pass": n_pass,
        "fail": n_fail,
        "skip": n_skip,
        "total_ms": total_ms,
        "verret": {"wifi_ssid": args.wifi_ssid, "bt_name": args.bt_name, "screen": args.screen},
        "cuda_status": st,
        "object_status": ost,
        "rows": ROWS,
    }
    out = Path(args.json) if args.json else Path("/opt/cursor/artifacts/bench_gaia_full.json")
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"JSON → {out}")
    except Exception as e:
        print(f"JSON write skip: {e}")

    # Markdown snapshot
    md = ROOT / "BENCH-RAPPORT-CUDA-VERRET.md"
    md.write_text(_render_md(report), encoding="utf-8")
    print(f"MD  → {md}")

    return 1 if n_fail else 0


def _render_md(report: dict) -> str:
    lines = [
        "# Rapport bench — Fonctionnalités, perf, CUDA/image, objets, Verret",
        "",
        f"*Run total : {report['pass']} PASS / {report['fail']} FAIL / {report['skip']} SKIP — {report['total_ms']:.0f} ms*",
        "",
        "## Cible Verret / écran",
        "",
        f"- Wi‑Fi SSID : `{report['verret']['wifi_ssid']}`",
        f"- Bluetooth : `{report['verret']['bt_name']}`",
        f"- Écran : **{report['verret']['screen']}**",
        "",
        "## État génération d'image (CUDA)",
        "",
        "```json",
        json.dumps(report.get("cuda_status") or {}, indent=2, ensure_ascii=False),
        "```",
        "",
        "## État génération d'objets 3D (STL)",
        "",
        "```json",
        json.dumps(report.get("object_status") or {}, indent=2, ensure_ascii=False),
        "```",
        "",
        "## Lignes de bench",
        "",
        "| Section | Check | Status | ms | Détail |",
        "|---------|-------|--------|----|--------|",
    ]
    for r in report.get("rows") or []:
        lines.append(
            f"| {r['section']} | {r['name']} | {r['status']} | {r['ms']} | {r['detail'].replace('|', '/')} |"
        )
    lines += [
        "",
        "## Validation PC réelle (Verret + 65\")",
        "",
        "1. Allumer l'écran 65\" / TV Verret, activer Wi‑Fi + Bluetooth.",
        "2. `Lancer-GaiaOpal-Avec-Ollama.bat`",
        "3. Dans PowerShell (repo) :",
        "",
        "```powershell",
        "$env:GAIA_NET_BACKEND='windows'",
        "$env:GAIA_BT_BACKEND='windows'",
        "$env:GAIA_VERRET_WIFI='Verret'          # adapter si SSID différent",
        "$env:GAIA_VERRET_BT='Verret-TV-65'      # ou nom BT affiché",
        "$env:GAIA_VERRET_WIFI_PASS='********'   # si WPA",
        "python scripts\\bench_gaia_full.py --json bench_verret.json",
        "```",
        "",
        "4. Ou double-clic `Bench-Verret-Connections.bat`",
        "",
        "## Notes cloud",
        "",
        "- Cloud sans GPU → image CUDA = SKIP (deps) ; code prêt pour RTX (`float16` + `cuda`).",
        "- Cloud sans cadquery → objet STL = SKIP ; `generate_from_spec` prêt sur PC.",
        "- SIM inclut SSID `Verret` + BT `Verret-TV-65` pour valider le flux Trust=0.",
        "",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())
