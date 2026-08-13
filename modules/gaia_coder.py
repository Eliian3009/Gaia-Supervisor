"""
gaia_coder.py - Delegation de generation de code LOCALE et GRATUITE via nemotron-nano:9b (Ollama).
Pas d'API payante. Genere du code Python a partir d'un prompt, et VALIDE
systematiquement (py_compile) avant de retourner. La validation finale
(reste du code, preuve ad-hoc) reste a la charge de l'agent appelant.

Usage:
  from gaia_coder import gen_code
  code = gen_code("fonction qui calcule la somme de deux entiers", model="nemotron-nano:9b")
"""
import json, sys, tempfile, subprocess
from pathlib import Path
import gaia_common as gc  # NORME: ollama_base depuis config unique


OLLAMA = f"{gc.cfg('ollama_base', 'http://127.0.0.1:11434')}/api/chat"  # NORME: respecte ollama_base
SYS = ("Tu es un assistant de programmation Python expert. "
       "Reponds UNIQUEMENT avec le code Python demande, sans explication, "
       "sans markdown, sans bloc ```. Code valide et concis.")


def _ollama(model, prompt, timeout=90):
    import requests
    resp = requests.post(OLLAMA, json={
        "model": model,
        "messages": [{"role": "system", "content": SYS},
                     {"role": "user", "content": prompt}],
        "stream": False, "options": {"num_ctx": 4096}}, timeout=timeout)
    return resp.json().get("message", {}).get("content", "")


def gen_code(prompt: str, model: str = "nemotron-nano:9b", validate: bool = True, timeout: int = 90):
    """Genere du code Python. Si validate=True, verifie la compilation."""
    raw = _ollama(model, prompt, timeout)
    # nettoyage si jamais un bloc ``` traine
    code = raw.strip()
    if code.startswith("```"):
        code = code.split("```")[1]
        if code.startswith("python"):
            code = code[len("python"):]
    # nettoyage backslashes doubles (souvent generes par les LLM sur regex)
    code = code.replace("\\\\", "\\")
    if validate:
        try:
            subprocess.run([sys.executable, "-m", "py_compile", _write_tmp(code)],
                           check=True, capture_output=True, encoding="utf-8", errors="replace", timeout=30)
        except subprocess.CalledProcessError:
            # 2e essai : prompt simplifie pour aider le modele local 9B
            try:
                raw2 = _ollama(model, "Code Python simple et valide pour: " + prompt[:200],
                               timeout=timeout)
                c2 = raw2.strip()
                if c2.startswith("```"):
                    c2 = c2.split("```")[1]
                    if c2.startswith("python"):
                        c2 = c2[len("python"):]
                c2 = c2.replace("\\\\", "\\")
                subprocess.run([sys.executable, "-m", "py_compile", _write_tmp(c2)],
                               check=True, capture_output=True, encoding="utf-8", errors="replace", timeout=30)
                code = c2
            except subprocess.CalledProcessError as e:
                return {"ok": False, "error": "code non compilable",
                        "stderr": e.stderr.decode()[:300], "raw": raw}
    return {"ok": True, "code": code, "model": model}


def _write_tmp(code: str) -> str:
    p = Path(tempfile.gettempdir()) / "gaia_coder_tmp.py"
    p.write_text(code, encoding="utf-8")
    return str(p)


if __name__ == "__main__":
    r = gen_code("def add(a, b):\n    return a + b\n")
    gc.log_event("auto", json.dumps(r, ensure_ascii=False, indent=1), "info")
