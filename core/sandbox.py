"""core/sandbox.py — Exécution de code (LLM) isolée. Volume 48 (volet-05-securite).

Trust=0 : le code généré par un LLM n'est JAMAIS exécuté dans le process
principal. Trois défenses complémentaires :

1. sanitize_code(code) — analyse statique AST : rejette les imports hors
   whitelist et tout nom/attribut dangereux (open, exec, eval, os, sys,
   socket, requests, subprocess, __import__, importlib, shutil, ctypes,
   pathlib, urllib, getattr/globals/locals/vars/dir...).
2. run_isolated(code) — exécute le code dans un sous-processus Python
   jetable : whitelist appliquée À L'EXÉCUTION (hook d'import restrictif),
   timeout STRICT (kill du process), sortie plafonnée, et AUCUNE élévation
   de privilèges.
3. safe_eval(expr) — évalue une expression simple (arithmétique/logique/
   littéraux) par parcours AST : aucun exec/eval, aucun appel de fonction.

=== Limites documentées (honnêteté de sécurité) ===
- Un sandbox Python pur (exec + builtins restreints) n'est PAS une frontière
  de sécurité infranchissable : des échappements connus par introspection
  d'objets (().__class__.__base__.__subclasses__() ...) peuvent atteindre le
  module os réel. sanitize_code + hook d'import sont des FILTRES qui arrêtent
  le code naïf/malveillant simple (le cas réel des LLM) ; ils ne remplacent
  pas l'isolation.
- La VRAIE frontière est le sous-processus jetable : même un code échappé
  tourne dans un process sans privilèges, dans un répertoire scratch
  temporaire, tué par le timeout. Trust=0 = on suppose la compromission du
  code, on la CONTIENT (process jetable), on ne prétend pas l'empêcher.
- NE JAMAIS exécuter avec des privilèges élevés : run_isolated lance
  sys.executable (l'interpréteur courant, contexte utilisateur courant),
  jamais runas/UAC/admin. Ne pas modifier ce comportement.

Normes :
- subprocess TOUJOURS text=True, encoding='utf-8', errors='replace'
  (miroir de gc.run_cmd — jamais UnicodeDecodeError).
- Zéro chemin en dur : tempfile.gettempdir(), sys.executable, cwd scratch
  temporaire.
- Stdlib pure (aucune dépendance) : testable seul, aucun cycle d'import.
"""

import ast
import builtins
import json
import operator
import os
import subprocess
import sys
import tempfile
from types import SimpleNamespace

__all__ = [
    "ALLOWED_IMPORTS",
    "DANGEROUS_NAMES",
    "sanitize_code",
    "run_isolated",
    "safe_eval",
]

# --- whitelist d'imports (Volume 48) ---
# json : autorisé en LECTURE (json.loads sur chaînes) ; open() étant interdit,
# aucune écriture de fichier n'est possible via json.
ALLOWED_IMPORTS = frozenset({
    "cadquery", "trimesh", "math", "numpy", "json", "re",
    "itertools", "collections", "dataclasses", "typing", "enum",
})

# Noms interdits partout : Name.id / Attribute.attr / builtins retirés du
# sandbox. pathlib est entièrement rejeté (plus strict que "si écriture" :
# il n'est pas dans la whitelist — Trust=0).
DANGEROUS_NAMES = frozenset({
    "open", "exec", "eval", "compile", "__import__", "breakpoint",
    "input", "help", "getattr", "setattr", "delattr", "globals",
    "locals", "vars", "dir",
    "os", "sys", "socket", "requests", "subprocess", "importlib",
    "shutil", "ctypes", "pathlib", "urllib",
})


# ---------------------------------------------------------------- sanitize --
def sanitize_code(code, allowed_imports=None):
    """Analyse statique (AST) du code : ok=True s'il est conforme à la whitelist.

    Retourne {"ok": bool, "reason": str}. Rien n'est exécuté.
    """
    allowed = set(ALLOWED_IMPORTS) | set(allowed_imports or ())
    if not isinstance(code, str):
        return {"ok": False, "reason": "code non textuel"}
    try:
        tree = ast.parse(code, mode="exec")
    except SyntaxError as e:
        return {"ok": False, "reason": "syntaxe invalide: %s" % e.msg}

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) \
                else ([node.module] if node.module else [])
            for m in mods:
                top = m.split(".")[0]
                if top not in allowed:
                    return {"ok": False,
                            "reason": "import interdit: %s (whitelist: %s)"
                                      % (m, ", ".join(sorted(allowed)))}
            if isinstance(node, ast.ImportFrom):
                for a in node.names:
                    if a.name in DANGEROUS_NAMES:
                        return {"ok": False, "reason": "import interdit: %s" % a.name}
        elif isinstance(node, ast.Name):
            if node.id in DANGEROUS_NAMES:
                return {"ok": False, "reason": "nom interdit: %s" % node.id}
        elif isinstance(node, ast.Attribute):
            if node.attr in DANGEROUS_NAMES:
                return {"ok": False, "reason": "attribut interdit: %s" % node.attr}
    return {"ok": True, "reason": ""}


# --------------------------------------------------------------- runner -----
# Script exécuté dans le sous-processus jetable. argv :
#   [1] whitelist d'imports (JSON list) ; [2] noms dangereux (JSON list) ;
#   [3] chemin du fichier contenant le code utilisateur.
_RUNNER = r'''
import sys, json, builtins

_ALLOWED = set(json.loads(sys.argv[1]))
_DANGEROUS = set(json.loads(sys.argv[2]))
_real_import = builtins.__import__

def _restricted_import(name, globals=None, locals=None, fromlist=(), level=0):
    top = (name or "").split(".")[0]
    if top not in _ALLOWED:
        raise ImportError("import refuse: %s (whitelist sandbox)" % name)
    return _real_import(name, globals, locals, fromlist, level)

# builtins restreints : on retire les capacités dangereuses, on remplace
# __import__ par le hook de whitelist.
_safe_builtins = {}
for _k, _v in vars(builtins).items():
    if _k in _DANGEROUS or _k == "__import__":
        continue
    _safe_builtins[_k] = _v
_safe_builtins["__import__"] = _restricted_import

_OUT = sys.stdout
_cap = []

class _Cap:
    def write(self, s):
        if len(_cap) < 400:
            _cap.append(str(s)[:5000])
    def flush(self):
        pass

def main():
    code = open(sys.argv[3], "r", encoding="utf-8").read()
    sys.stdout = _Cap()
    g = {"__builtins__": _safe_builtins, "__name__": "__sandbox__"}
    try:
        exec(compile(code, "<sandbox>", "exec"), g, g)
        result = {"ok": True, "output": "".join(_cap)[:20000]}
    except BaseException as e:
        import traceback
        result = {"ok": False, "error": "%s: %s | %s"
                  % (type(e).__name__, str(e)[:200],
                     traceback.format_exc(limit=3).strip().splitlines()[-1] if traceback.format_exc(limit=3).strip() else "")}
    finally:
        sys.stdout = _OUT
    sys.stdout.write(json.dumps(result, ensure_ascii=False) + "\n")
    sys.stdout.flush()

main()
'''


def _run_utf8(cmd, timeout=60, cwd=None):
    """Miroir de gc.run_cmd : subprocess text=True encoding='utf-8'
    errors='replace', timeout strict (kill). TimeoutExpired -> returncode=-1."""
    try:
        return subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=timeout, cwd=cwd,
        )
    except subprocess.TimeoutExpired as e:
        out = e.stdout if isinstance(e.stdout, str) else (e.stdout or b"").decode("utf-8", "replace")
        err = e.stderr if isinstance(e.stderr, str) else (e.stderr or b"").decode("utf-8", "replace")
        return SimpleNamespace(
            returncode=-1,
            stdout=out or "",
            stderr="timeout après %ss" % timeout + ("\n" + err if err else ""),
        )


# ---------------------------------------------------------------- isolated --
def run_isolated(code, timeout=5.0, allowed_imports=None):
    """Exécute `code` dans un sous-processus Python jetable (whitelist + timeout).

    Retourne {"ok": bool, "output": str, "error": str}.
    - sanitize_code d'abord : échec -> retour immédiat, RIEN n'est exécuté.
    - sous-processus [sys.executable, runner, whitelist, dangereux, code_file],
      cwd = répertoire scratch temporaire (aucun accès au repo).
    - timeout STRICT : le process est tué (subprocess.run), retour
      {"ok": False, "error": "timeout après Xs"}.
    - AUCUNE élévation de privilèges (sys.executable courant, contexte user).
    """
    allowed = sorted(set(ALLOWED_IMPORTS) | set(allowed_imports or ()))
    chk = sanitize_code(code, allowed_imports=allowed)
    if not chk["ok"]:
        return {"ok": False, "output": "", "error": "refusé: " + chk["reason"]}

    tmpdir = tempfile.gettempdir()
    fd_c, code_path = tempfile.mkstemp(prefix="gaia_sandbox_", suffix=".py", dir=tmpdir)
    os.close(fd_c)
    fd_r, run_path = tempfile.mkstemp(prefix="gaia_sandbox_run_", suffix=".py", dir=tmpdir)
    os.close(fd_r)
    try:
        with open(code_path, "w", encoding="utf-8") as f:
            f.write(code)
        with open(run_path, "w", encoding="utf-8") as f:
            f.write(_RUNNER)
        cp = _run_utf8(
            [sys.executable, run_path,
             json.dumps(allowed), json.dumps(sorted(DANGEROUS_NAMES)),
             code_path],
            timeout=timeout, cwd=tmpdir,
        )
        if cp.returncode == -1:
            return {"ok": False, "output": (cp.stdout or "")[:2000],
                    "error": "timeout après %ss" % timeout}
        # la dernière ligne de stdout est le JSON de résultat du runner
        result = None
        for line in reversed((cp.stdout or "").splitlines()):
            try:
                result = json.loads(line)
                break
            except Exception:
                continue
        if result is None:
            return {"ok": False, "output": (cp.stdout or "")[:2000],
                    "error": (cp.stderr or "sortie illisible")[:300]}
        return {
            "ok": bool(result.get("ok")),
            "output": str(result.get("output") or "")[:20000],
            "error": str(result.get("error") or ("" if result.get("ok") else "échec"))[:300],
        }
    finally:
        for p in (code_path, run_path):
            try:
                os.unlink(p)
            except OSError:
                pass


# ---------------------------------------------------------------- safe_eval --
_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg, ast.Not: operator.not_}
_CMP = {
    ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
    ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
    ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b,
    ast.Is: operator.is_, ast.IsNot: operator.is_not,
}
_MAX_NODES = 200


def safe_eval(expr, allowed=None):
    """Évalue une expression SIMPLE (littéraux, arithmétique, logique) sans exec.

    - Parcours AST uniquement : aucun eval/exec, aucun appel de fonction,
      aucun accès attribut, aucune introspection.
    - `allowed` : dict nom -> valeur pour les variables autorisées (défaut {}).
    - Lève ValueError pour toute construction non autorisée.
    - Taille plafonnée (_MAX_NODES) contre les expressions démesurées.
    """
    allowed = dict(allowed or {})
    if not isinstance(expr, str):
        raise ValueError("expression non textuelle")
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise ValueError("syntaxe invalide: " + str(e.msg))
    if sum(1 for _ in ast.walk(tree)) > _MAX_NODES:
        raise ValueError("expression trop grande")

    def _ev(node):
        if isinstance(node, ast.Constant):
            v = node.value
            if v is None or isinstance(v, (bool, int, float, str)):
                return v
            raise ValueError("constante interdite: %s" % type(v).__name__)
        if isinstance(node, ast.Name):
            if node.id in allowed:
                return allowed[node.id]
            raise ValueError("nom inconnu: %s" % node.id)
        if isinstance(node, ast.BinOp):
            fn = _BINOPS.get(type(node.op))
            if fn is None:
                raise ValueError("opérateur binaire interdit")
            return fn(_ev(node.left), _ev(node.right))
        if isinstance(node, ast.UnaryOp):
            fn = _UNARY.get(type(node.op))
            if fn is None:
                raise ValueError("opérateur unaire interdit")
            return fn(_ev(node.operand))
        if isinstance(node, ast.BoolOp):
            vals = [_ev(v) for v in node.values]
            return all(vals) if isinstance(node.op, ast.And) else any(vals)
        if isinstance(node, ast.Compare):
            left = _ev(node.left)
            for op, comp in zip(node.ops, node.comparators):
                fn = _CMP.get(type(op))
                if fn is None:
                    raise ValueError("comparaison interdite")
                right = _ev(comp)
                if not fn(left, right):
                    return False
                left = right
            return True
        if isinstance(node, ast.List):
            return [_ev(e) for e in node.elts]
        if isinstance(node, ast.Tuple):
            return tuple(_ev(e) for e in node.elts)
        if isinstance(node, ast.Set):
            return {_ev(e) for e in node.elts}
        if isinstance(node, ast.Dict):
            return {_ev(k): _ev(v) for k, v in zip(node.keys, node.values)}
        if isinstance(node, ast.Subscript):
            return _ev(node.value)[_ev(node.slice)]
        if isinstance(node, ast.Slice):
            return slice(
                _ev(node.lower) if node.lower is not None else None,
                _ev(node.upper) if node.upper is not None else None,
                _ev(node.step) if node.step is not None else None,
            )
        raise ValueError("construction interdite: %s" % type(node).__name__)

    return _ev(tree.body)
