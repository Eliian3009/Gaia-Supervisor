"""tests/security/test_audit.py — Volume 41 : structure du rapport d'audit.

Vérifie UNIQUEMENT la structure du rapport renvoyé par
scripts/audit/audit_security.run() — le test ne dépend PAS de l'état réel
de la machine (chaque check passe ou échoue selon l'état, on n'exige ni
l'un ni l'autre ; on exige le contrat de sortie).

Usage (python direct, pytest optionnel) ::

    python tests/security/test_audit.py     # exit 0 = structure conforme

Normes : lecture seule ; aucun chemin/port/IP en dur dans ce test.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.audit import audit_security  # noqa: E402 — après sys.path

# Noms stables des checks — partie du contrat de sortie du Volume 41.
EXPECTED_CHECKS = [
    "ports : uniquement ports attendus (netstat)",
    "service W3SVC (IIS) stoppé",
    "service WAS (IIS) stoppé",
    "service TermService (RDP) stoppé",
    "SMBv1 désactivé (registre SMB1=0)",
    "firewall : règles Ollama présentes",
    "registre : LLMNR EnableMulticast=0",
    "registre : UAC EnableLUA=1",
    "registre : UAC ConsentPromptBehaviorAdmin=5",
    "Defender : AMRunningMode=Normal",
]


def test_run_returns_report_dict():
    """run() renvoie {ok: bool, checks: [{check, pass, proof}]} non vide."""
    res = audit_security.run(verbose=False)
    assert isinstance(res, dict), f"type={type(res)}"
    assert "ok" in res and isinstance(res["ok"], bool), res
    assert "checks" in res and isinstance(res["checks"], list), res
    assert len(res["checks"]) >= 1, "aucun check exécuté"
    for c in res["checks"]:
        assert isinstance(c, dict), f"check={c!r}"
        assert "check" in c and isinstance(c["check"], str) and c["check"]
        assert "pass" in c and isinstance(c["pass"], bool)
        assert "proof" in c and isinstance(c["proof"], str) and c["proof"]


def test_check_names_stable():
    """La liste des checks du Volume 41 est complète (Windows)."""
    res = audit_security.run(verbose=False)
    names = [c["check"] for c in res["checks"]]
    if sys.platform == "win32":
        for expected in EXPECTED_CHECKS:
            assert expected in names, f"check manquant : {expected!r}"
    else:
        assert any("plateforme" in n for n in names), names


def test_report_ok_consistent_with_checks():
    """ok == tous les checks passent (cohérence interne du rapport)."""
    res = audit_security.run(verbose=False)
    assert res["ok"] == all(c["pass"] for c in res["checks"]), res


def test_no_hardcoded_paths_or_ips():
    """Zéro chemin en dur (C:\\, D:\\, /c/Users) et zéro IP littérale."""
    src = Path(audit_security.__file__).read_text(encoding="utf-8")
    forbidden = ["C:\\", "D:\\", "/c/Users", "10.0.0", "192.168"]
    hits = [tok for tok in forbidden if tok in src]
    assert not hits, f"littéraux interdits dans audit_security.py : {hits}"


def _main() -> int:
    tests = [fn for name, fn in sorted(globals().items())
             if name.startswith("test_") and callable(fn)]
    failed = 0
    for fn in tests:
        try:
            fn()
            print(f"[OK]   {fn.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"[FAIL] {fn.__name__} — {e}")
    print(f"TEST AUDIT STRUCTURE: {'OK' if failed == 0 else 'FAIL'} "
          f"({len(tests)} tests)")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(_main())
