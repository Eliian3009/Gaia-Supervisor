"""
gaia.verifier — Module de vérification isolée (inspiré Blueprint §4-5)
============================================================

Valide la sortie d'un module Gaia par :
  1. Lecture fichier par fichier (injection via chemin, jamais en mémoire partagée)
  2. Exécution de l'assertion (interpréteur Python allowlisté, jamais via shell)
  3. Émission d'un verdict [OK] / [ECHEC] sur le bus + journal.jsonl

Contrat d'entrée (gaia.verify.request) :
{
  "task_id": "t-123",
  "files": ["/chemin/vers/sortie.py"],        # fichiers à relire
  "assertion": "python -c \"import ast; ast.parse(open('/chemin/vers/sortie.py').read())\"",
  "module": "vision",                          # module ayant produit la sortie (pour trace)
  "expected": 0,                               # exit code attendu, ou "OK" (=0)
  "confirm_token": "<jeton Trust=0>"           # obligatoire si assertion fournie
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
jamais sur jugement qualitatif. Trust=0 : pas d'exécution sans confirm_token.
"""
import json
import os
import shlex
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Ajout du dossier racine + bus/ au path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bus"))
from client import GaiaBus, gaia_bus  # noqa: E402
from core.confirm_tokens import require_token  # noqa: E402

JOURNAL = Path(__file__).resolve().parent / "journal.jsonl"
VERIFY_SUBJECT = "gaia.verify.request"
RESPONSE_SUBJECT = "gaia.verify.response"

_ALLOWED_EXES = {
    "python", "python3", "python.exe", "python3.exe", "py", "py.exe",
}


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _parse_expected(value) -> int:
    """Exit code attendu : int, ou 'OK' (=0) / 'ECHEC' (=1) d'après le contrat."""
    if value is None or value is False:
        return 0
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    s = str(value).strip()
    if not s or s.upper() == "OK":
        return 0
    if s.upper() == "ECHEC":
        return 1
    try:
        return int(s)
    except ValueError:
        return 0


def _is_allowed_exe(path: str) -> bool:
    name = os.path.basename(path).lower()
    if name == os.path.basename(sys.executable).lower():
        return True
    if name in _ALLOWED_EXES:
        return True
    return name.startswith("python")


def _assertion_argv(assertion: str) -> list[str] | None:
    try:
        args = shlex.split(assertion, posix=(os.name != "nt"))
    except ValueError:
        return None
    if not args:
        return None
    if not _is_allowed_exe(args[0]):
        return None
    return [sys.executable, *args[1:]]


def _run_assertion(assertion: str, expected: int = 0) -> dict:
    """Exécute l'assertion (argv, sans shell) et capture stdout/stderr/exit."""
    args = _assertion_argv(assertion)
    if not args:
        return {
            "exit_code": -2,
            "stdout": "",
            "stderr": "assertion refusée (binaire non autorisé ou invalide)",
            "verdict": "ECHEC",
        }
    try:
        proc = subprocess.run(
            args,
            shell=False,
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
    if not isinstance(payload, dict):
        payload = {}
    task_id = payload.get("task_id", "unknown")
    files = payload.get("files", [])
    assertion = payload.get("assertion", "")
    module = payload.get("module", "unknown")
    expected = _parse_expected(payload.get("expected", 0))

    # 1. Lecture isolée fichier par fichier (Blueprint §4.1)
    n_missing, files_status = _check_files(files)

    result = {
        "task_id": task_id,
        "module": module,
        "files_checked": len(files) - n_missing,
        "files_status": files_status,
        "ts": _now(),
    }

    # 2. Assertion (si fournie) — Trust=0 : confirm_token obligatoire
    if assertion:
        denied = require_token(
            payload.get("confirm_token"), "gaia.verify", str(task_id)
        )
        if denied:
            result.update(denied)
            result["verdict"] = "ECHEC"
            result["exit_code"] = -3
            result["stdout"] = ""
            result["stderr"] = denied.get("error", "confirm_token requis")
        else:
            result.update(_run_assertion(assertion, expected))
    else:
        # Pas d'assertion -> on se contente de la présence des fichiers
        result["verdict"] = "OK" if n_missing == 0 else "ECHEC"
        result["exit_code"] = 0 if n_missing == 0 else 1
        result["stdout"] = files_status
        result["stderr"] = ""

    # 3. Journal + publication
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    with open(JOURNAL, "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")

    print(f"[verifier] {task_id} module={module} -> {result['verdict']} "
          f"(files={result['files_checked']}, exit={result['exit_code']})")
    return result


async def main():
    import asyncio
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
    import asyncio
    asyncio.run(main())
