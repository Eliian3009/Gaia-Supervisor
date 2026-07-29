"""
gaia_standardizer.py - Pipeline d'auto-standardisation M14
Normalise automatiquement tout code entrant selon gaia_common + CONVENTIONS.md
"""
import re
import ast
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

import gaia_common as gc


@dataclass
class Violation:
    """Violation de normalisation détectée."""
    rule: str
    message: str
    line: int
    severity: str  # "error" | "warning" | "info"
    auto_fixable: bool = False
    fix_suggestion: str = ""


@dataclass
class StandardizationResult:
    """Résultat de la standardisation."""
    original_code: str
    fixed_code: str
    violations: List[Violation]
    applied_fixes: List[str]
    success: bool


class GaiaStandardizer:
    """
    Pipeline d'auto-standardisation selon gaia_common + CONVENTIONS.md
    """

    # Patterns de violations (regex, rule_id, message, auto_fixable)
    VIOLATION_PATTERNS = [
        # Chemins en dur D:\Gaia
        (r'D:\\\\Gaia(?![^\\]*gc\.cfg)', "hardcoded_gaia_path",
         "Chemin gc.cfg("base", r"D:\Gaia") en dur — utiliser gc.cfg('base')", True),
        (r'gc.cfg("base", "D:/Gaia")(?![^\\]*gc\.cfg)', "hardcoded_gaia_path_unix",
         "Chemin gc.cfg("base", "D:/Gaia") en dur — utiliser gc.cfg('base')", True),

        # URLs Ollama en dur
        (r'http://127\.0\.0\.1:11434(?![^\\]*ollama_base)', "hardcoded_ollama_url",
         "URL Ollama en dur — utiliser gc.cfg('ollama_base')", True),
        (r'http://localhost:11434(?![^\\]*ollama_base)', "hardcoded_ollama_localhost",
         "URL Ollama localhost en dur — utiliser gc.cfg('ollama_base')", True),

        # Ports en dur
        (r'gc.cfg("server_port")(?![^\\]*server_port)', "hardcoded_port_8001",
         "Port 8001 en dur — utiliser gc.cfg('server_port')", True),
        (r'gc.cfg("preview_port")(?![^\\]*preview_port)', "hardcoded_port_8011",
         "Port 8011 en dur — utiliser gc.cfg('preview_port')", True),

        # Print au lieu de log_event
        (r'^\s*print\((.*?)\)\s*$', "print_instead_of_log",
         "gc.log_event("auto", , "info") utilisé — remplacer par gc.log_event()", True),

        # Bare except
        (r'except\s*:', "bare_except",
         "except: nu — préciser l'exception", False),

        # Import non-standard
        (r'^import\s+(?!gaia_common|gaia_|os|sys|json|re|time|datetime|pathlib|typing|dataclasses|collections|threading|asyncio|math|random|itertools|functools|decimal|fractions|statistics|hashlib|hmac|secrets|uuid|inspect|textwrap|string|io|pathlib|argparse|configparser|logging|unittest|doctest|pdb|profile|cProfile|timeit|trace|gc|weakref|copy|pickle|shelve|marshal|dbm|sqlite3|csv|html|xml|json|re|html|http|urllib|email|mimetypes|base64|binascii|quopri|uu|binhex|locale|gettext|calendar|datetime|time|dateutil|pytz|zoneinfo)(\w+)', "non_standard_import",
         "Import non-standard — vérifier normalisation", False),

        # Chemins relatifs non-resolus
        (r'\.\./\.\./', "relative_path_traversal",
         "Chemin relatif gc.cfg("base") + "/ — utiliser gc.cfg('base')", True),
    ]

    # Fixes automatiques correspondants
    AUTO_FIXES = {
        "hardcoded_gaia_path": lambda c: re.sub(r'D:\\\\Gaia(\\\\\w+)*', 'gc.cfg("base", r"D:\\\\Gaia")', c),
        "hardcoded_gaia_path_unix": lambda c: re.sub(r'gc.cfg("base", "D:/Gaia")', 'gc.cfg("base", "gc.cfg("base", "D:/Gaia")")', c),
        "hardcoded_ollama_url": lambda c: re.sub(
            r"([\"'])http://127\.0\.0\.1:11434\1",
            lambda m: m.group(1) + "gc.cfg('ollama_base')" + m.group(1), c),
        "hardcoded_ollama_localhost": lambda c: re.sub(
            r"([\"'])http://localhost:11434\1",
            lambda m: m.group(1) + "gc.cfg('ollama_base')" + m.group(1), c),
        "hardcoded_port_8001": lambda c: re.sub(r'gc.cfg("server_port")', 'gc.cfg("server_port")', c),
        "hardcoded_port_8011": lambda c: re.sub(r'gc.cfg("preview_port")', 'gc.cfg("preview_port")', c),
        "print_instead_of_log": lambda c: re.sub(
            r'print\((.*?)\)',
            lambda m: 'gc.log_event("auto", ' + m.group(1) + ', "info")', c),
        "relative_path_traversal": lambda c: re.sub(
            r'\.\./\.\./', 'gc.cfg("base") + "/', c),
    }

    def __init__(self):
        self.violations: List[Violation] = []
        self.applied_fixes: List[str] = []

    def scan(self, code: str, filename: str = "<string>") -> List[Violation]:
        """Scanne le code pour violations de normalisation."""
        self.violations = []
        lines = code.split('\n')

        for pattern, rule, message, auto_fixable in self.VIOLATION_PATTERNS:
            for i, line in enumerate(lines, 1):
                if re.search(pattern, line):
                    self.violations.append(Violation(
                        rule=rule,
                        message=message,
                        line=i,
                        severity="error" if auto_fixable else "warning",
                        auto_fixable=auto_fixable,
                        fix_suggestion=self._get_fix_suggestion(rule)
                    ))

        # Vérifications AST supplémentaires
        self._ast_checks(code, filename)

        return self.violations

    def _ast_checks(self, code: str, filename: str):
        """Vérifications syntaxiques avancées via AST."""
        try:
            tree = ast.parse(code, filename=filename)
        except SyntaxError as e:
            self.violations.append(Violation(
                rule="syntax_error",
                message=f"Erreur syntaxique: {e}",
                line=e.lineno or 0,
                severity="error",
                auto_fixable=False
            ))
            return

        for node in ast.walk(tree):
            # Vérifie imports gaia_common en premier
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == 'gaia_common' and not self._is_first_import(tree):
                        self.violations.append(Violation(
                            rule="gaia_common_not_first_import",
                            message="gaia_common doit être le premier import",
                            line=node.lineno,
                            severity="error",
                            auto_fixable=True
                        ))

            # Vérifie appels print
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Attribute):
                    if node.func.attr == 'print':
                        self.violations.append(Violation(
                            rule="print_call",
                            message="gc.log_event("auto", , "info") détecté — utiliser gc.log_event()",
                            line=node.lineno,
                            severity="warning",
                            auto_fixable=True
                        ))

    def _is_first_import(self, tree: ast.AST) -> bool:
        """Vérifie si gaia_common est le premier import non-stdlib."""
        stdlib = {'os', 'sys', 'json', 're', 'time', 'datetime', 'pathlib',
                  'typing', 'dataclasses', 'collections', 'threading', 'asyncio'}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name not in stdlib:
                        return alias.name == 'gaia_common'
            elif isinstance(node, ast.ImportFrom):
                if node.module and node.module not in stdlib:
                    return node.module == 'gaia_common'
        return True

    def _get_fix_suggestion(self, rule: str) -> str:
        suggestions = {
            "hardcoded_gaia_path": "Remplacer par gc.cfg('base', r'gc.cfg("base", r"D:\Gaia")')",
            "hardcoded_ollama_url": "Remplacer par gc.cfg('ollama_base')",
            "print_instead_of_log": "Remplacer gc.log_event("auto", , "info") par gc.log_event()",
            "bare_except": "Préciser l'exception: except Exception as e:",
            "gaia_common_not_first_import": "Déplacer import gaia_common en premier",
        }
        return suggestions.get(rule, "Correction manuelle requise")

    def auto_fix(self, code: str) -> str:
        """Applique les corrections automatiques."""
        fixed = code
        self.applied_fixes = []

        for rule, fix_fn in self.AUTO_FIXES.items():
            if any(v.rule == rule for v in self.violations):
                try:
                    new_code = fix_fn(fixed)
                    if new_code != fixed:
                        self.applied_fixes.append(rule)
                        fixed = new_code
                except Exception as e:
                    gc.log_event("standardizer", f"Fix failed for {rule}: {e}", "error")

        # Fix: gaia_common premier import
        if any(v.rule == "gaia_common_not_first_import" for v in self.violations):
            fixed = self._move_gaia_common_first(fixed)
            if fixed != code:
                self.applied_fixes.append("gaia_common_first_import")

        return fixed

    def _move_gaia_common_first(self, code: str) -> str:
        """Déplace import gaia_common en premier après les stdlib."""
        lines = code.split('\n')
        stdlib = {'os', 'sys', 'json', 're', 'time', 'datetime', 'pathlib',
                  'typing', 'dataclasses', 'collections', 'threading', 'asyncio'}

        # Trouve la ligne gaia_common
        gaia_line = -1
        for i, line in enumerate(lines):
            if 'import gaia_common' in line or 'from gaia_common' in line:
                gaia_line = i
                break

        if gaia_line == -1:
            return code

        # Trouve la dernière ligne d'import stdlib
        last_stdlib = -1
        for i, line in enumerate(lines):
            if line.strip().startswith(('import ', 'from ')):
                mod = line.split()[1].split('.')[0]
                if mod in stdlib:
                    last_stdlib = i

        if last_stdlib >= 0 and gaia_line > last_stdlib + 1:
            # Déplace gaia_common après les stdlib
            gaia_lines = [lines.pop(gaia_line)]
            lines = lines[:last_stdlib+1] + gaia_lines + lines[last_stdlib+1:]
            return '\n'.join(lines)

        return code

    def standardize(self, code: str, filename: str = "<string>") -> StandardizationResult:
        """Pipeline complet de standardisation."""
        self.scan(code, filename)
        fixed = self.auto_fix(code)

        # Re-scan après fix
        remaining = self.scan(fixed, filename)
        remaining_errors = [v for v in remaining if v.severity == "error"]

        return StandardizationResult(
            original_code=code,
            fixed_code=fixed,
            violations=self.violations,
            applied_fixes=self.applied_fixes,
            success=len(remaining_errors) == 0
        )


# Helpers pratiques
def standardize_file(filepath: Path) -> StandardizationResult:
    """Standardise un fichier Python."""
    code = filepath.read_text(encoding='utf-8')
    std = GaiaStandardizer()
    result = std.standardize(code, str(filepath))

    if result.applied_fixes:
        filepath.write_text(result.fixed_code, encoding='utf-8')
        gc.log_event("standardizer", f"Fixed {filepath}: {result.applied_fixes}", "info")

    return result


def standardize_project(root: Path = Path("modules")) -> Dict[str, Any]:
    """Standardise tout le projet."""
    results = {}
    for py_file in root.rglob("*.py"):
        if "__pycache__" not in str(py_file):
            result = standardize_file(py_file)
            results[str(py_file)] = {
                "success": result.success,
                "fixes": result.applied_fixes,
                "violations": len(result.violations)
            }
    return results


# Point d'entrée CLI
if __name__ == "__main__":
    import sys
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("modules")

    if target.is_file():
        result = standardize_file(target)
        print(f"✓ {target}: {result.applied_fixes}" if result.applied_fixes
              else f"✓ {target}: already clean")
        if not result.success:
            for v in result.violations:
                gc.log_event("auto", f"  [{v.severity}] Line {v.line}: {v.message}", "info")
    else:
        results = standardize_project(target)
        for path, res in results.items():
            status = "✓" if res["success"] else "⚠"
            gc.log_event("auto", f"{status} {path}: {res['fixes']} fixes, {res['violations']} violations", "info")