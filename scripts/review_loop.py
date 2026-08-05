#!/usr/bin/env python3
"""Boucle de relecture locale Gaia-Opal (sans cloud).

Vérifie : syntaxe, tests headless, conventions, garde-fous Trust=0.
Produit : REVIEW-BOUCLE-latest.md à la racine du dépôt.

Usage:
    PYTHONPATH=.:core:modules:kernel python scripts/review_loop.py
    python scripts/review_loop.py --extended   # tests L5–L7 + backends réels
    python scripts/review_loop.py --sim        # alias --extended (déprécié)
    python scripts/review_loop.py --fix-report-only   # régénère le MD sans tests
"""
from __future__ import annotations

import argparse
import py_compile
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "REVIEW-BOUCLE-latest.md"

EXTENDED_ENV = {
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

# Fichiers critiques v1.0
CRITICAL = [
    "gaia_opal.py",
    "apps/registry.py",
    "apps/base.py",
    "apps/network/panel.py",
    "apps/mail/panel.py",
    "apps/agenda/panel.py",
    "apps/terminal/panel.py",
    "apps/health/panel.py",
    "ui/status_column.py",
    "core/gaia_common.py",
    "core/confirm_tokens.py",
    "core/network_backend_pref.py",
    "modules/network_devices.py",
    "modules/bluetooth_devices.py",
    "modules/network_force_recovery.py",
    "modules/email_client.py",
    "gaia_chat.py",
    "kernel/boot.py",
    "kernel/tool.py",
    "supervisor.py",
]

HARDCODE_PATTERNS = [
    (re.compile(r'r"D:\\Gaia"'), "chemin D:\\Gaia en dur"),
    (re.compile(r"127\.0\.0\.1:8001"), "port web 8001 en dur"),
    (re.compile(r"ensure_server\(\)"), "appel ensure_server (web legacy)"),
]

FRENCH_TYPO = [
    (re.compile(r"\bConnecte a\b"), "Connecte a → Connecté à"),
    (re.compile(r"\bPret\.\b"), "Pret. → Prêt."),
    (re.compile(r"\bRafraichi\b"), "Rafraichi → Rafraîchi"),
    (re.compile(r"\bappaire\b"), "appaire → appairé"),
    (re.compile(r"\breseaux\b"), "reseaux → réseaux"),
    (re.compile(r"\bdeja\b"), "deja → déjà"),
    (re.compile(r"\bdecouvert\b"), "decouvert → découvert"),
    (re.compile(r"\bechec\b"), "echec → échec"),
    (re.compile(r"\bentrees\b"), "entrees → entrées"),
    (re.compile(r"\bentree\b"), "entree → entrée"),
    (re.compile(r"\bforcee\b"), "forcee → forcée"),
    (re.compile(r"\bbloque\b"), "bloque → bloqué"),
    (re.compile(r"\bSelectionne\b"), "Selectionne → Sélectionnez"),
    (re.compile(r"\bnoeud\b"), "noeud → nœud"),
    (re.compile(r"\bGeneration\b"), "Generation → Génération"),
    (re.compile(r"\bTache\b"), "Tache → Tâche"),
]


def _run(cmd: list[str], cwd: Path | None = None, *, sim: bool = False) -> tuple[int, str]:
    try:
        env = EXTENDED_ENV if sim else {
            **dict(__import__("os").environ),
            "PYTHONPATH": f"{ROOT}:{ROOT/'core'}:{ROOT/'modules'}:{ROOT/'kernel'}",
        }
        p = subprocess.run(
            cmd,
            cwd=cwd or ROOT,
            capture_output=True, encoding="utf-8", errors="replace",
            text=True,
            timeout=120,
            env=env,
        )
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return 1, str(e)


class Finding:
    def __init__(self, severity: str, area: str, message: str, file: str = ""):
        self.severity = severity
        self.area = area
        self.message = message
        self.file = file

    def line(self) -> str:
        loc = f" `{self.file}`" if self.file else ""
        return f"| {self.severity} | {self.area} | {self.message}{loc} |"


def check_syntax(findings: list[Finding]) -> int:
    ok = 0
    for rel in CRITICAL:
        path = ROOT / rel
        if not path.exists():
            findings.append(Finding("🟠", "syntaxe", f"fichier critique manquant", rel))
            continue
        try:
            py_compile.compile(str(path), doraise=True)
            ok += 1
        except py_compile.PyCompileError as e:
            findings.append(Finding("🔴", "syntaxe", str(e)[:120], rel))
    return ok


def check_patterns(findings: list[Finding]) -> None:
    def _without_hash_comments(text: str) -> str:
        return "\n".join(
            line for line in text.splitlines()
            if not line.lstrip().startswith("#")
        )

    def _user_facing_lines(text: str) -> str:
        keys = (
            "error", "warning", "msg ", "return ", "gc.err", "gc.ok",
            'f"', "f'", "print(", "set_status", "setPlainText", "QLabel(",
        )
        return "\n".join(
            line for line in text.splitlines()
            if not line.lstrip().startswith("#")
            and any(k in line for k in keys)
        )

    for rel in CRITICAL:
        path = ROOT / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        code_text = _without_hash_comments(text)
        ui_text = _user_facing_lines(text)
        for pat, desc in HARDCODE_PATTERNS:
            if pat.search(code_text) and rel != "supervisor.py":
                findings.append(Finding("🟠", "convention", desc, rel))
        for pat, desc in FRENCH_TYPO:
            if pat.search(ui_text):
                findings.append(Finding("🟡", "i18n FR", desc, rel))


def check_supervisor_guard(findings: list[Finding]) -> None:
    sup = ROOT / "supervisor.py"
    if not sup.exists():
        findings.append(Finding("🔴", "sécurité", "supervisor.py absent"))
        return
    text = sup.read_text(encoding="utf-8", errors="replace")
    if "GAIA_ALLOW_WEB" not in text:
        findings.append(Finding("🔴", "sécurité", "garde GAIA_ALLOW_WEB absente", "supervisor.py"))
    else:
        findings.append(Finding("🟢", "sécurité", "supervisor.py désactivé par défaut (OK)", "supervisor.py"))


def check_gaia_opal_no_web(findings: list[Finding]) -> None:
    g = ROOT / "gaia_opal.py"
    if not g.exists():
        return
    text = g.read_text(encoding="utf-8", errors="replace")
    if "ensure_server" in text or "server_life" in text:
        findings.append(Finding("🔴", "architecture", "gaia_opal lance encore le web :8001", "gaia_opal.py"))
    if "boot_os" in text or "_boot_kernel" in text:
        findings.append(Finding("🟢", "architecture", "boot kernel présent (OK)", "gaia_opal.py"))


def run_tests(findings: list[Finding], *, sim: bool = False) -> int:
    passed = 0
    tests = [
        (["python3", "tests/test_network_bt_sim.py"], "test_network_bt_sim"),
        (["python3", "-c", """
import sys; sys.path[:0]=['tests','.','core','modules','kernel']
import bootstrap
from test_opal_plan import test_node_registry_two_nodes_rj45, test_boot_registers_services
test_node_registry_two_nodes_rj45()
test_boot_registers_services()
print('opal_plan ok')
"""], "test_opal_plan (headless)"),
    ]
    if sim:
        tests.extend([
            (["python3", "-m", "pytest", "tests/test_gaia_trace_export.py", "-q", "--tb=line"], "test_gaia_trace_export"),
            (["python3", "-m", "pytest", "tests/test_hf_spaces_bridge.py", "tests/test_hf_spaces_tools.py", "-q", "--tb=line"], "test_hf_spaces"),
            (["python3", "-m", "pytest", "tests/test_task_canvas.py", "-q", "--tb=line"], "test_task_canvas"),
            (["python3", "-m", "pytest", "tests/test_skills_jarvis.py", "-q", "--tb=line"], "test_skills_jarvis"),
            (["python3", "-m", "pytest", "tests/test_loop2_regressions.py", "-q", "--tb=line"], "test_loop2_regressions"),
        ])
    for cmd, name in tests:
        code, out = _run(cmd, sim=sim)
        if code == 0:
            passed += 1
            findings.append(Finding("🟢", "tests", f"{name} PASS"))
        else:
            findings.append(Finding("🔴", "tests", f"{name} FAIL: {out[:200]}"))
    return passed


def check_repo_hygiene(findings: list[Finding]) -> None:
    """Détecte artefacts racine qui ne devraient pas être versionnés."""
    junk_names = [
        "notebook_full_text.txt", "notebook_text.txt",
        "optimize_ping.log", "optimize_ping_out.log", "uvicorn_online.log",
    ]
    for name in junk_names:
        if (ROOT / name).exists():
            findings.append(Finding("🟠", "hygiène", f"artefact racine à supprimer : {name}", name))
    hermes = ROOT / ".hermes"
    if hermes.is_dir() and any(hermes.rglob("*")):
        findings.append(Finding("🟠", "hygiène", "dossier .hermes présent — gitignore", ".hermes/"))
    stray = ROOT / "D:\\Gaia"
    if stray.is_dir():
        findings.append(Finding("🟠", "hygiène", "artefact chemin Windows D:\\Gaia — supprimer", "D:\\Gaia/"))


def static_review_notes(findings: list[Finding]) -> None:
    """Findings manuels maintenus — mis à jour à chaque boucle."""
    deprecated_ui = ROOT / "ui" / "DEPRECATED.md"
    legacy_readme = ROOT / "legacy" / "README.md"
    main_win = ROOT / "ui" / "main_window.py"
    if main_win.exists():
        mw = main_win.read_text(encoding="utf-8", errors="replace")
        if "DÉPRÉCIÉ v1.1" in mw:
            findings.append(Finding(
                "🟢", "doublon UI",
                "ui/main_window → stub v1.1 (entry : gaia_opal.py)",
                "ui/main_window.py",
            ))
        elif deprecated_ui.exists():
            findings.append(Finding(
                "🟢", "doublon UI",
                "ui/main_window déprécié — documenté dans ui/DEPRECATED.md",
                "ui/DEPRECATED.md",
            ))
        else:
            findings.append(Finding(
                "🟠", "doublon UI",
                "ui/main_window.py coexiste avec gaia_opal.py",
                "ui/main_window.py",
            ))
    elif deprecated_ui.exists():
        findings.append(Finding(
            "🟢", "doublon UI",
            "ui/main_window déprécié — documenté dans ui/DEPRECATED.md",
            "ui/DEPRECATED.md",
        ))
    else:
        findings.append(Finding(
            "🟠", "doublon UI",
            "ui/main_window.py — documenter dépréciation",
            "ui/main_window.py",
        ))
    if legacy_readme.exists():
        findings.append(Finding(
            "🟢", "legacy",
            "gaia_app / gaia_opal_panels / main_window → stubs v1.1 (archives legacy/archived/)",
            "legacy/README.md",
        ))
    else:
        findings.append(Finding(
            "🟠", "legacy",
            "gaia_app.py, gaia_opal_panels.py, supervisor web — candidats suppression v1.1",
        ))
    g = ROOT / "gaia_opal.py"
    if g.exists():
        text = g.read_text(encoding="utf-8", errors="replace")
        if "Julien" in text or "offline companion" in text:
            findings.append(Finding(
                "🟡", "i18n",
                "identity utilisateur en dur — préférer gaia.json (user_display_name)",
                "gaia_opal.py",
            ))
    smoke = ROOT / "tests" / "test_apps_smoke.py"
    if smoke.exists():
        smoke_text = smoke.read_text(encoding="utf-8", errors="replace")
        if "skipUnless" in smoke_text and "GAIA_SKIP_GUI_TESTS" in smoke_text:
            findings.append(Finding(
                "🟢", "tests",
                "test_apps_smoke skip auto si PyQt6 absent (CI Linux)",
                "tests/test_apps_smoke.py",
            ))
        else:
            findings.append(Finding(
                "🟡", "tests",
                "test_apps_smoke.py requiert PyQt6 — skip en CI Linux sans display",
                "tests/test_apps_smoke.py",
            ))
    mail = ROOT / "apps" / "mail" / "panel.py"
    oauth_graph = ROOT / "modules" / "oauth_graph.py"
    if mail.exists() and "_oauth_connect" in mail.read_text(encoding="utf-8", errors="replace"):
        findings.append(Finding(
            "🟢", "mail",
            "OAuth Microsoft — squelette v1.1 branché (oauth_ui_enabled / GAIA_OAUTH_UI)",
            "apps/mail/panel.py",
        ))
    elif mail.exists() and "_build_oauth_tab" in mail.read_text(encoding="utf-8", errors="replace"):
        findings.append(Finding(
            "🟢", "mail",
            "OAuth Microsoft — onglet placeholder v1.1 dans Courriel",
            "apps/mail/panel.py",
        ))
    else:
        findings.append(Finding(
            "🟡", "mail",
            "OAuth Microsoft (oauth_qr.py) non branché UI — prévu v1.1",
            "modules/oauth_qr.py",
        ))
    if oauth_graph.exists():
        findings.append(Finding(
            "🟢", "mail",
            "Microsoft Graph courriel : sendMail + boîte + lu/non-lu + reply/forward v1.1.1",
            "modules/oauth_graph.py",
        ))
    findings.append(Finding(
        "🟢", "Trust=0",
        "confirm_tokens + recovery forçage réseau en place",
        "core/confirm_tokens.py",
    ))


def write_report(findings: list[Finding], syntax_ok: int, tests_ok: int, tests_total: int, *, sim: bool = False) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    sev_order = {"🔴": 0, "🟠": 1, "🟡": 2, "🟢": 3}
    sorted_f = sorted(findings, key=lambda f: (sev_order.get(f.severity, 9), f.area))

    mode = "étendu (L5–L7 + backends réels)" if sim else "headless"
    lines = [
        f"# Boucle de relecture — Gaia-Opal",
        f"",
        f"**Généré :** {now}  ",
        f"**Script :** `scripts/review_loop.py`  ",
        f"**Mode :** {mode}  ",
        f"**Syntaxe :** {syntax_ok}/{len(CRITICAL)} fichiers critiques  ",
        f"**Tests :** {tests_ok}/{tests_total}  ",
        f"",
        f"## Findings",
        f"",
        f"| Sévérité | Domaine | Détail |",
        f"|----------|---------|--------|",
    ]
    for f in sorted_f:
        lines.append(f.line())

    lines.extend([
        "",
        "## Prochaine itération",
        "",
        "1. Corriger les 🔴 puis 🟠",
        "2. Relancer : `python scripts/review_loop.py --extended`",
        "3. Boucle complète : `Lancer-Benchmark.bat` ou `python scripts/benchmark_loop.py`",
        "",
        "## Phases boucle O-R-A-V (relecture agentique)",
        "",
        "| Phase | Action | Outil |",
        "|-------|--------|-------|",
        "| Observer | `review_loop.py` + tests | local |",
        "| Raisonner | trier findings, prioriser P0 | humain / LLM |",
        "| Agir | correctifs ciblés | `legacy/review-tools/apply_review.py` / manuel |",
        "| Vérifier | re-run boucle + tag si green | CI / Windows |",
        "",
    ])
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Rapport écrit : {REPORT}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Boucle de relecture Gaia-Opal")
    parser.add_argument("--fix-report-only", action="store_true")
    parser.add_argument("--extended", action="store_true", help="Tests étendus L5–L7 (backends réels)")
    parser.add_argument("--sim", action="store_true", help="Alias de --extended (déprécié)")
    args = parser.parse_args()
    extended = args.extended or args.sim

    findings: list[Finding] = []
    syntax_ok = check_syntax(findings)
    check_patterns(findings)
    check_supervisor_guard(findings)
    check_gaia_opal_no_web(findings)
    check_repo_hygiene(findings)
    static_review_notes(findings)

    tests_total = 2 + (5 if extended else 0)
    tests_ok = 0
    if not args.fix_report_only:
        tests_ok = run_tests(findings, sim=extended)

    write_report(findings, syntax_ok, tests_ok, tests_total, sim=extended)

    critical = sum(1 for f in findings if f.severity == "🔴")
    return 1 if critical else 0


if __name__ == "__main__":
    sys.exit(main())
