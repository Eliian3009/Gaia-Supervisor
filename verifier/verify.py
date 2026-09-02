"""
gaia.verifier — Module de vérification isolée (inspiré Blueprint §4-5)
============================================================

Valide la sortie d'un module Gaia par :
  1. Lecture fichier par fichier (injection via chemin, jamais en mémoire partagée)
  2. Exécution de l'assertion bash vérifiable fournie dans la requête (Trust=0 avec token)
  3. Émission d'un verdict [OK] / [ECHEC] sur le bus + journal.jsonl

Contrat d'entrée (gaia.verify.request) :
{
  "task_id": "t-123",
  "files": ["/chemin/vers/sortie.py"],        # fichiers à relire
  "assertion": "python -c \"import ast; ast.parse(open('/chemin/vers/sortie.py').read())\"",
  "module": "vision",                          # module ayant produit la sortie (pour trace)
  "expected": 0,                                # exit code attendu (défaut 0) — int ou "OK" (→ 0)
  "confirm_token": "exp.nonce.sig"             # REQUIS si assertion fournie (Trust=0)
}

Contrat de sortie (gaia.verify.response) :
{
  "task_id": "t-123",
  "verdict": "OK" | "ECHEC",
  "exit_code": 0,
  "stdout": "...",
  "stderr": "...",
  "files_checked": 1,
  "ts": "2026-08-24T14:30:00"
}

Principe intangible (Blueprint §1.4 n°2) : arrêt sur assertion bash vérifiable,
jamais sur jugement qualitatif. Shell commands (Trust=0) require confirmation token.
"""
import asyncio
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Ajout du dossier bus/ au path pour importer GaiaBus
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bus"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "core"))
from client import GaiaBus, gaia_bus
from confirm_tokens import require_token

JOURNAL = Path(__file__).resolve().parent / "journal.jsonl"
VERIFY_SUBJECT = "gaia.verify.request"
RESPONSE_SUBJECT = "gaia.verify.response"


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _run_assertion(assertion: str, expected: int = 0) -> dict:
    """Exécute l'assertion bash et capture stdout/stderr/exit."""
    try:
        proc = subprocess.run(
            assertion,
            shell=True,
            capture_output=True,
            text=True,
            timeout=120,
        )
        ok = (proc.returncode == expected)
        return {
            "exit_code": proc.returncode,
            "stdout": (proc.stdout or "")[:2000],
            "stderr": (proc.stderr or "")[:2000],
            "verdict": "OK" if ok else "ECHEC",
        }
    except subprocess.TimeoutExpired:
        return {"exit_code": -1, "stdout": "", "stderr": "TIMEOUT 120s", "verdict": "ECHEC"}
    except Exception as e:
        return {"exit_code": -2, "stdout": "", "stderr": str(e)[:2000], "verdict": "ECHEC"}


def _check_files(files: list) -> tuple[int, str]:
    """Vérifie que les fichiers existent et sont lisibles (lecture isolée)."""
    missing = [f for f in files if not os.path.isfile(f)]
    if missing:
        return len(missing), f"Fichiers absents: {missing}"
    total = sum(os.path.getsize(f) for f in files)
    return 0, f"{len(files)} fichier(s) lus, {total} octets"


async def handle_verify(subject, payload):
    # payload est déjà décodé par GaiaBus._decode (dict si JSON)
    if isinstance(payload, (bytes, bytearray)):
        payload = GaiaBus._decode(payload)
    task_id = payload.get("task_id", "unknown")
    files = payload.get("files", [])
    assertion = payload.get("assertion", "")
    module = payload.get("module", "unknown")
    confirm_token = payload.get("confirm_token")
    
    # Parse expected: can be int (0, 1, ...) or string ("OK" → 0)
    expected_raw = payload.get("expected", 0)
    if isinstance(expected_raw, str):
        expected = 0 if expected_raw.upper() == "OK" else int(expected_raw)
    else:
        expected = int(expected_raw)

    result = {
        "task_id": task_id,
        "module": module,
        "ts": _now(),
    }

    # 1. Trust=0: shell execution requires confirm token (high severity)
    if assertion:
        token_err = require_token(confirm_token, "verify_shell", task_id)
        if token_err:
            result.update(token_err)
            JOURNAL.parent.mkdir(parents=True, exist_ok=True)
            with open(JOURNAL, "a", encoding="utf-8") as f:
                f.write(json.dumps({**result, "blocked": True}) + "\n")
            return result

    # 2. Lecture isolée fichier par fichier (Blueprint §4.1)
    n_missing, files_status = _check_files(files)

    result["files_checked"] = len(files) - n_missing
    result["files_status"] = files_status

    # 3. Assertion bash vérifiable (si fournie et token valide)
    if assertion:
        verdict = _run_assertion(assertion, expected)
        result.update(verdict)
    else:
        # Pas d'assertion -> on se contente de la présence des fichiers
        result["verdict"] = "OK" if n_missing == 0 else "ECHEC"
        result["exit_code"] = 0 if n_missing == 0 else 1
        result["stdout"] = files_status
        result["stderr"] = ""

    # 4. Journal + publication
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    with open(JOURNAL, "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")

    print(f"[verifier] {task_id} module={module} -> {result['verdict']} "
          f"(files={result['files_checked']}, exit={result['exit_code']})")
    return result


async def main():
    url = os.getenv("NATS_URL", "nats://localhost:4222")
    async with gaia_bus(url) as bus:
        print(f"[verifier] abonné à {VERIFY_SUBJECT} sur {url}")
        await bus.subscribe(VERIFY_SUBJECT, handle_verify)
        # Boucle tant que le processus tourne
        try:
            while True:
                await asyncio.sleep(3600)
        except asyncio.CancelledError:
            pass


if __name__ == "__main__":
    asyncio.run(main())
