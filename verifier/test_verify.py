"""
Test réel du module gaia.verifier :
  1. Crée un fichier Python valide -> assertion ast.parse -> doit renvoyer OK
  2. Crée un fichier invalide -> assertion échoue -> doit renvoyer ECHEC
Prouve la boucle fermée (Blueprint §1.4 n°2) de bout en bout.
"""
import asyncio
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bus"))
from client import gaia_bus
from core.confirm_tokens import issue_token

VERIFY_SUBJECT = "gaia.verify.request"
RESPONSE_SUBJECT = "gaia.verify.response"


async def main():
    tmp = Path(tempfile.gettempdir()) / "gaia_verify_test"
    tmp.mkdir(exist_ok=True)

    valid = tmp / "valid_module.py"
    valid.write_text("def hello():\n    return 'world'\n", encoding="utf-8")

    invalid = tmp / "invalid_module.py"
    invalid.write_text("def oops(:\n    return )\n", encoding="utf-8")

    async with gaia_bus(os.getenv("NATS_URL", "nats://localhost:4222")) as bus:
        # Cas 1 : fichier valide
        req1 = {
            "task_id": "t-valid",
            "files": [str(valid)],
            "assertion": f"python -c \"import ast; ast.parse(open(r'{valid}').read())\"",
            "module": "vision",
            "confirm_token": issue_token("gaia.verify", "t-valid"),
        }
        r1 = await bus.request(VERIFY_SUBJECT, req1, timeout=30)

        # Cas 2 : fichier invalide
        req2 = {
            "task_id": "t-invalid",
            "files": [str(invalid)],
            "assertion": f"python -c \"import ast; ast.parse(open(r'{invalid}').read())\"",
            "module": "vision",
            "confirm_token": issue_token("gaia.verify", "t-invalid"),
        }
        r2 = await bus.request(VERIFY_SUBJECT, req2, timeout=30)

        print(f"[test] t-valid: {r1.get('verdict') if r1 else 'TIMEOUT'} (exit={r1.get('exit_code') if r1 else '?'})")
        print(f"[test] t-invalid: {r2.get('verdict') if r2 else 'TIMEOUT'} (exit={r2.get('exit_code') if r2 else '?'})")

    ok = bool(r1 and r1.get("verdict") == "OK")
    fail = bool(r2 and r2.get("verdict") == "ECHEC")
    passed = ok and fail
    print(f"\n[test] VALIDE={ok} | INVALIDE={fail} -> {'PASS ✅' if passed else 'FAIL ❌'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
