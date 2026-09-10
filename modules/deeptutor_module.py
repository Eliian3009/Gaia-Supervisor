"""modules/deeptutor_module.py — Intégration DeepTutor dans Gaia-Opal.

DeepTutor: Lifelong Personalized Tutoring (HKUDS)
https://github.com/HKUDS/DeepTutor

Wrappe les fonctionnalités principales:
- Chat REPL (deeptutor chat)
- Knowledge Base (deeptutor kb)
- Memory (deeptutor memory)
- Skills (deeptutor skill)
- Notebook (deeptutor notebook)
"""
from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Chemin vers le repo DeepTutor cloné
DEEPTUTOR_PATH = Path("C:/Users/sangoku/DeepTutor-repo")
DEEPTUTOR_CLI = DEEPTUTOR_PATH / "deeptutor_cli"


class DeepTutorModule:
    """Module d'intégration DeepTutor."""
    
    def __init__(self):
        self.is_available = self._check_availability()
        self._process = None
    
    def _check_availability(self) -> bool:
        """Vérifie si DeepTutor est installé."""
        return DEEPTUTOR_PATH.exists() and (DEEPTUTOR_PATH / "deeptutor_cli" / "main.py").exists()
    
    def _run_cli(self, args: list[str], timeout: int = 30) -> tuple[int, str, str]:
        """Exécute une commande DeepTutor CLI."""
        if not self.is_available:
            return -1, "", "DeepTutor non disponible"
        
        cmd = [sys.executable, str(DEEPTUTOR_CLI / "main.py")] + args
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                cwd=str(DEEPTUTOR_PATH),
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return -1, "", "Timeout"
        except Exception as e:
            return -1, "", str(e)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Chat
    # ═══════════════════════════════════════════════════════════════════════════
    
    def chat(self, message: str, session: Optional[str] = None) -> Optional[str]:
        """Envoie un message au chat DeepTutor."""
        args = ["chat", "send", message]
        if session:
            args.extend(["--session", session])
        
        code, out, err = self._run_cli(args, timeout=60)
        if code == 0:
            return out.strip()
        else:
            logger.error(f"Erreur chat: {err}")
            return None
    
    def chat_repl(self) -> subprocess.Popen:
        """Lance le chat REPL interactif."""
        if not self.is_available:
            return None
        
        cmd = [sys.executable, str(DEEPTUTOR_CLI / "main.py"), "chat", "repl"]
        
        self._process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=str(DEEPTUTOR_PATH),
        )
        return self._process
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Knowledge Base
    # ═══════════════════════════════════════════════════════════════════════════
    
    def kb_list(self) -> list[dict]:
        """Liste les knowledge bases."""
        code, out, err = self._run_cli(["kb", "list"])
        if code == 0:
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                return []
        return []
    
    def kb_create(self, name: str, path: Optional[str] = None) -> bool:
        """Crée une knowledge base."""
        args = ["kb", "create", name]
        if path:
            args.extend(["--path", path])
        
        code, out, err = self._run_cli(args)
        return code == 0
    
    def kb_search(self, query: str, kb_name: Optional[str] = None) -> list[dict]:
        """Recherche dans une knowledge base."""
        args = ["kb", "search", query]
        if kb_name:
            args.extend(["--kb", kb_name])
        
        code, out, err = self._run_cli(args)
        if code == 0:
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                return []
        return []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Memory
    # ═══════════════════════════════════════════════════════════════════════════
    
    def memory_list(self) -> list[dict]:
        """Liste les entrées mémoire."""
        code, out, err = self._run_cli(["memory", "list"])
        if code == 0:
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                return []
        return []
    
    def memory_add(self, content: str, tags: Optional[list[str]] = None) -> bool:
        """Ajoute une entrée mémoire."""
        args = ["memory", "add", content]
        if tags:
            args.extend(["--tags", ",".join(tags)])
        
        code, out, err = self._run_cli(args)
        return code == 0
    
    def memory_search(self, query: str) -> list[dict]:
        """Recherche dans la mémoire."""
        code, out, err = self._run_cli(["memory", "search", query])
        if code == 0:
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                return []
        return []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Skills
    # ═══════════════════════════════════════════════════════════════════════════
    
    def skill_list(self) -> list[dict]:
        """Liste les skills installés."""
        code, out, err = self._run_cli(["skill", "list"])
        if code == 0:
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                return []
        return []
    
    def skill_install(self, skill_name: str) -> bool:
        """Installe un skill depuis un hub."""
        code, out, err = self._run_cli(["skill", "install", skill_name])
        return code == 0
    
    def skill_search(self, query: str) -> list[dict]:
        """Recherche des skills dans les hubs."""
        code, out, err = self._run_cli(["skill", "search", query])
        if code == 0:
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                return []
        return []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Notebook
    # ═══════════════════════════════════════════════════════════════════════════
    
    def notebook_list(self) -> list[dict]:
        """Liste les notebooks."""
        code, out, err = self._run_cli(["notebook", "list"])
        if code == 0:
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                return []
        return []
    
    def notebook_create(self, name: str) -> bool:
        """Crée un notebook."""
        code, out, err = self._run_cli(["notebook", "create", name])
        return code == 0
    
    def notebook_add(self, notebook: str, content: str) -> bool:
        """Ajoute du contenu à un notebook."""
        code, out, err = self._run_cli(["notebook", "add", notebook, content])
        return code == 0
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Config & Doctor
    # ═══════════════════════════════════════════════════════════════════════════
    
    def config_show(self) -> dict:
        """Affiche la configuration."""
        code, out, err = self._run_cli(["config", "show"])
        if code == 0:
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def doctor(self) -> tuple[bool, str]:
        """Vérifie l'état du système."""
        code, out, err = self._run_cli(["doctor"])
        return code == 0, out + err
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Statut
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_status(self) -> dict:
        """Récupère le statut du module."""
        if not self.is_available:
            return {"available": False, "path": str(DEEPTUTOR_PATH)}
        
        code, out, err = self._run_cli(["--version"])
        return {
            "available": True,
            "path": str(DEEPTUTOR_PATH),
            "version": out.strip() if code == 0 else "inconnu",
        }


# Instance globale
deeptutor_module = DeepTutorModule()
