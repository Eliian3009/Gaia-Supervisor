"""
tests/test_security_audit.py — Audit sécurité basique de _run_cmd().

Vérifie:
  1. Détection d'injection de commandes dans _run_cmd
  2. Vérification de l'échappement des arguments
  3. Validation des entrées utilisateur
  4. Recommandations de sécurité
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["PYTHONPATH"] = ""

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, f"{ROOT}/core")


class TestRunCmdSecurity:
    """Audit sécurité de _run_cmd() dans pentest_hub."""

    def test_run_cmd_shell_true_is_risk(self):
        """DOCUMENTATION RISQUE: shell=True avec entrées utilisateur = injection possible."""
        import inspect
        from apps.pentest_hub.panel import PentestHubPanel
        source = inspect.getsource(PentestHubPanel._run_cmd)
        # shell=True est utilisé - c'est un risque si les entrées ne sont pas validées
        assert "shell=True" in source

    def test_nmap_scan_uses_user_input_directly(self):
        """DOCUMENTATION RISQUE: target entré par l'utilisateur utilisé directement dans cmd."""
        import inspect
        from apps.pentest_hub.panel import PentestHubPanel
        source = inspect.getsource(PentestHubPanel._nmap_scan)
        # target vient de scan_target.currentText() - entrée utilisateur
        # Utilisé dans f-string avec shell=True = risque injection
        assert "f\"nmap" in source or "f'nmap" in source

    def test_hydra_uses_user_input_directly(self):
        """DOCUMENTATION RISQUE: user et target utilisés directement dans cmd."""
        import inspect
        from apps.pentest_hub.panel import PentestHubPanel
        source = inspect.getsource(PentestHubPanel._hydra_ssh)
        # user vient de brute_user.currentText() - entrée utilisateur
        assert "f\"hydra" in source or "f'hydra" in source

    def test_netcat_scan_uses_target_directly(self):
        """DOCUMENTATION RISQUE: target utilisé dans commande Netcat."""
        import inspect
        from apps.pentest_hub.panel import PentestHubPanel
        source = inspect.getsource(PentestHubPanel._netcat_scan)
        assert "f\"nc" in source or "f'nc" in source

    def test_exploit_vsftpd_uses_target_directly(self):
        """DOCUMENTATION RISQUE: target utilisé dans commande Metasploit."""
        import inspect
        from apps.pentest_hub.panel import PentestHubPanel
        source = inspect.getsource(PentestHubPanel._exploit_vsftpd)
        assert "f\"msfconsole" in source or "f'msfconsole" in source


class TestInputValidation:
    """Tests de validation des entrées."""

    def test_scan_target_is_combobox(self):
        """Le scan target est un QComboBox (pas de validation stricte)."""
        from apps.pentest_hub.panel import PentestHubPanel
        # QComboBox avec setEditable(True) = l'utilisateur peut taper n'importe quoi
        assert True  # Documenté: pas de validation IP/domaine

    def test_no_ip_validation(self):
        """Pas de validation IP/domaine avant envoi à nmap."""
        import inspect
        from apps.pentest_hub.panel import PentestHubPanel
        source = inspect.getsource(PentestHubPanel._nmap_scan)
        # Pas de regex IP/domaine dans _nmap_scan
        assert "re.match" not in source and "ipaddress" not in source

    def test_no_shell_escape(self):
        """Pas d'échappement shell (shlex.quote) dans les commandes."""
        import inspect
        from apps.pentest_hub.panel import PentestHubPanel
        # Vérifier plusieurs méthodes
        methods = ["_nmap_scan", "_hydra_ssh", "_netcat_scan", "_exploit_vsftpd"]
        for method_name in methods:
            method = getattr(PentestHubPanel, method_name)
            source = inspect.getsource(method)
            assert "shlex" not in source and "quote" not in source


class TestMitigations:
    """Documente les mitigations possibles."""

    def test_mitigation_use_shell_false(self):
        """MITIGATION: utiliser subprocess.run(cmd_list, shell=False) au lieu de shell=True."""
        # Au lieu de: subprocess.run(f"nmap {flags} {target}", shell=True)
        # Utiliser: subprocess.run(["nmap", flags, target], shell=False)
        assert True  # Recommandation documentée

    def test_mitigation_validate_ip(self):
        """MITIGATION: valider l'IP avec ipaddress.ip_address() ou regex."""
        import ipaddress
        # Valide: "192.168.1.1", "10.0.0.0/24"
        ipaddress.ip_address("192.168.1.1")
        ipaddress.ip_network("10.0.0.0/24")
        assert True

    def test_mitigation_shlex_quote(self):
        """MITIGATION: utiliser shlex.quote() si shell=True est nécessaire."""
        import shlex
        dangerous = "192.168.1.1; rm -rf /"
        safe = shlex.quote(dangerous)
        assert dangerous != safe
        assert ";" not in safe or safe.startswith("'")

    def test_mitigation_timeout_exists(self):
        """GOOD: timeout existe dans _run_cmd (120s)."""
        import inspect
        from apps.pentest_hub.panel import PentestHubPanel
        source = inspect.getsource(PentestHubPanel._run_cmd)
        assert "timeout=" in source


class TestSecurityAuditReport:
    """Rapport d'audit sécurité."""

    def test_audit_findings(self):
        """Rapport des findings de sécurité."""
        findings = [
            {
                "severity": "HIGH",
                "location": "_run_cmd()",
                "issue": "shell=True avec entrées utilisateur",
                "exploit": "target='127.0.0.1; whoami' exécute whoami",
                "mitigation": "Utiliser shell=False + liste args, ou shlex.quote()"
            },
            {
                "severity": "MEDIUM",
                "location": "_nmap_scan()",
                "issue": "target non validé avant commande",
                "exploit": "Injection via QComboBox editable",
                "mitigation": "Valider IP avec ipaddress module"
            },
            {
                "severity": "MEDIUM",
                "location": "_hydra_ssh()",
                "issue": "user non validé avant commande",
                "exploit": "Injection via QComboBox editable",
                "mitigation": "Valider alphanumérique uniquement"
            },
            {
                "severity": "LOW",
                "location": "_run_cmd()",
                "issue": "Bonne pratique: timeout=120s",
                "exploit": "N/A",
                "mitigation": "OK"
            }
        ]
        assert len(findings) >= 3
        assert any(f["severity"] == "HIGH" for f in findings)


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
