#!/usr/bin/env python3
"""Audit réorganisation Gaia — workflow assisté par agents.

Enchaîne :
  1. Régénère config/gaia_apps_manifest.json
  2. Valide registry ↔ stack HF (21 apps)
  3. Vérifie ponts agent_loop vs manifest
  4. Lance review_loop --extended (optionnel)
  5. Produit AGENT-REORG-latest.md

Usage:
    python scripts/agent_reorg_audit.py
    python scripts/agent_reorg_audit.py --no-tests
    python scripts/agent_reorg_audit.py --build-only
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "AGENT-REORG-latest.md"

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))


def _run(cmd: list[str], timeout: int = 180) -> tuple[int, str]:
    env = {
        **dict(__import__("os").environ),
        "PYTHONPATH": f"{ROOT}:{ROOT/'core'}:{ROOT/'modules'}:{ROOT/'kernel'}:{ROOT/'tests'}",
        "GAIA_BASE": str(ROOT),
        "GAIA_AUTOPILOT": "1",
        "GAIA_CRG_BACKEND": "real",
        "GAIA_OPENSHIP_BACKEND": "real",
        "GAIA_RUVIEW_BACKEND": "real",
        "GAIA_WORLDMONITOR_BACKEND": "real",
        "QT_QPA_PLATFORM": "offscreen",
    }
    try:
        p = subprocess.run(
            cmd, cwd=ROOT, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout, env=env,
        )
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return 1, str(e)


def _bridge_alignment() -> dict:
    from core.gaia_apps_manifest import bridge_alignment
    return bridge_alignment()


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit réorg Gaia (agents)")
    ap.add_argument("--no-tests", action="store_true", help="Sans review_loop --extended")
    ap.add_argument("--build-only", action="store_true", help="Régénère manifest seulement")
    args = ap.parse_args()

    from core.gaia_apps_manifest import build_manifest, save_manifest, validate_alignment

    manifest_path = save_manifest()
    alignment = validate_alignment()
    manifest = build_manifest()

    bridges = _bridge_alignment()
    bridge_manifest = set(bridges.get("manifest") or [])
    bridge_code = set(bridges.get("code") or [])
    bridge_missing_doc = bridges.get("missing_in_manifest") or []
    bridge_extra_doc = bridges.get("missing_in_code") or []

    tests_ok = None
    tests_out = ""
    if not args.build_only and not args.no_tests:
        code, tests_out = _run([sys.executable, "scripts/review_loop.py", "--extended"])
        tests_ok = code == 0

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Audit réorganisation — Gaia-Opal (agents)",
        "",
        f"**Généré :** {now}  ",
        f"**Script :** `scripts/agent_reorg_audit.py`  ",
        f"**Manifest :** `{manifest_path.relative_to(ROOT)}`  ",
        "",
        "## Alignement 21 apps",
        "",
        f"- **Aligné :** {'✅ oui' if alignment.get('aligned') else '❌ non'}  ",
        f"- **Registry :** {alignment.get('app_count')} apps  ",
    ]
    if alignment.get("missing_in_stack"):
        lines.append(f"- **Manquant stack HF :** `{alignment['missing_in_stack']}`  ")
    if alignment.get("missing_in_registry"):
        lines.append(f"- **Manquant registry :** `{alignment['missing_in_registry']}`  ")

    lines.extend([
        "",
        "## Couches agent",
        "",
        "| Couche | Module | Rôle |",
        "|--------|--------|------|",
    ])
    for lid, layer in (manifest.get("agent_layers") or {}).items():
        lines.append(f"| `{lid}` | `{layer.get('module', '')}` | {layer.get('role', '')} |")

    lines.extend([
        "",
        "## Ponts agent_loop",
        "",
        f"- Code : `{sorted(bridge_code)}`  ",
        f"- Manifest : `{sorted(bridge_manifest)}`  ",
    ])
    if bridge_missing_doc:
        lines.append(f"- ⚠️ Dans code, pas doc manifest : `{bridge_missing_doc}`  ")
    if bridge_extra_doc:
        lines.append(f"- ⚠️ Dans manifest, pas code : `{bridge_extra_doc}`  ")
    if not bridge_missing_doc and not bridge_extra_doc:
        lines.append("- ✅ Ponts synchronisés  ")

    lines.extend([
        "",
        "## Apps par statut",
        "",
        "| Statut | Apps |",
        "|--------|------|",
    ])
    by_status: dict[str, list[str]] = {}
    for app in manifest.get("apps") or []:
        st = app.get("status") or "unknown"
        by_status.setdefault(st, []).append(app.get("app_id", "?"))
    for st in sorted(by_status):
        lines.append(f"| {st} | {', '.join(by_status[st])} |")

    if tests_ok is not None:
        lines.extend([
            "",
            "## Relecture SIM",
            "",
            f"- **review_loop --extended :** {'✅ PASS' if tests_ok else '❌ FAIL'}  ",
            f"```\n{tests_out.strip()[-600:]}\n```",
        ])

    lines.extend([
        "",
        "## Prochaines actions (agents)",
        "",
        "1. `python scripts/agent_reorg_audit.py` après chaque lot de réorg",
        "2. Skill `gaia-reorg` — procédure O-R-A-V réorganisation",
        "3. Doc `docs/AGENT-STACK.md` — pile agent unique",
        "4. M2 : suppression legacy (`gaia_app`, `main_window`) après P0 terrain",
        "5. Lot R2 fait — docs historiques dans `docs/archive/`",
        "",
        "## Workflow O-R-A-V réorg",
        "",
        "| Phase | Agent / humain | Outil |",
        "|-------|----------------|-------|",
        "| Observer | Inventaire apps + legacy | `agent_reorg_audit.py` |",
        "| Raisonner | Prioriser M2 / manifest / doc | `skills/gaia-reorg` |",
        "| Agir | Patch ciblé, pas big-bang | `legacy/review-tools/apply_review.py` |",
        "| Vérifier | review étendue + benchmark | `Lancer-Review-SIM.bat` |",
        "",
    ])

    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Manifest : {manifest_path}")
    print(f"Rapport  : {REPORT}")
    print(f"Aligné   : {alignment.get('aligned')}")

    exit_code = 0
    if not alignment.get("aligned"):
        exit_code = 1
    if tests_ok is False:
        exit_code = 1
    if bridge_missing_doc or bridge_extra_doc:
        exit_code = max(exit_code, 0)  # warning only
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
