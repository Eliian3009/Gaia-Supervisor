"""tests/test_v157_security_audit.py — V157 : sécurité avancée.

Valide core/security_audit.py (monkeypatch des sources) :
  1. audit() détecte un secret en clair ajouté au repo (fichier temp suivi).
  2. audit() signale un plugin sans manifest (V140).
  3. audit() signale un preset altéré (signature invalide, V142).
  4. audit() signale des exclusions backup incomplètes (V146).
  5. Le score est borné et jamais négatif.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_secret_en_clair_detecte(tmp_path, monkeypatch):
    from core import security_audit as sa
    # simule un fichier suivi par git contenant un secret (pattern réel)
    fake = tmp_path / "etat_pi.txt"
    fake.write_text('winrm_password = "hunter2-secret"', encoding="utf-8")
    monkeypatch.setattr(sa, "_git_files", lambda: [fake])
    findings = sa._check_secrets_repo()
    assert any(f["check"] in ("secret_en_repo", "secret_litteral") for f in findings)


def test_plugin_sans_manifest_detecte(tmp_path, monkeypatch):
    from core import security_audit as sa
    d = tmp_path / "plugins"
    d.mkdir()
    (d / "rogue_plugin.py").write_text("def t(): pass", encoding="utf-8")
    (d / "manifest.json").write_text('{"plugins": []}', encoding="utf-8")
    monkeypatch.setattr(sa, "ROOT", tmp_path)
    findings = sa._check_plugins_manifests()
    assert any("plugin_sans_manifest" == f["check"] for f in findings)


def test_preset_altere_detecte(tmp_path, monkeypatch):
    from core import security_audit as sa
    import types
    # fake preset_market : verify() retourne False (signature invalide)
    fake_pm = types.SimpleNamespace(verify=lambda data: False)
    # injecte le fake dans sys.modules (l'import global le verra)
    monkeypatch.setitem(sys.modules, "core.preset_market", fake_pm)
    # dossier presets temp avec preset altéré
    d = tmp_path / "presets"
    d.mkdir()
    (d / "bad.preset.json").write_text('{"hash": "abc", "payload": {}}', encoding="utf-8")
    monkeypatch.setattr(sa, "ROOT", tmp_path)
    findings = sa._check_presets_signes()
    assert any("preset_altere" == f["check"] for f in findings)


def test_backup_exclusions_incompletes_detectees(monkeypatch):
    from core import security_audit as sa
    class _FakeBackup:
        def status(self):
            return {"exclusions": ["auto.key"]}  # tokens.json manquant
    import types
    fake_gb = types.SimpleNamespace(status=lambda: {"exclusions": ["auto.key"]})
    monkeypatch.setitem(sys.modules, "core.gaia_backup", fake_gb)
    # _check_backup_exclusions importe gaia_backup au premier appel
    def fake_import(name, *a, **k):
        if name == "core.gaia_backup":
            return fake_gb
        return __import__(name, *a, **k)
    monkeypatch.setattr(sa.sys, "modules", {**sa.sys.modules, "core.gaia_backup": fake_gb})
    findings = sa._check_backup_exclusions()
    assert any("backup_exclusions" == f["check"] for f in findings)


def test_audit_score_borne():
    from core import security_audit as sa
    r = sa.audit()
    assert 0 <= r["score"] <= 100
    # ok = aucun finding sévère (invariant Trust=0)
    assert r["ok"] is (r["severe"] == 0)


if __name__ == "__main__":
    print("Note: tests unitaires via pytest (monkeypatch)")