"""Catalogue lecture seule des outils système (nmap, etc.).

Aucune exécution, aucun bruteforce, aucun exploit : détection via ``shutil.which``
uniquement. Les binaires offensifs sont listés en information avec
``automation=refused``.
"""
from __future__ import annotations

import shutil
from typing import Any

TOOL_CATALOG: list[dict[str, Any]] = [
    {
        "id": "nmap",
        "name": "Nmap",
        "binaries": ("nmap",),
        "role": "audit",
        "offensive": False,
        "note": "Scan réseau — détection uniquement, pas de lancement automatique.",
    },
    {
        "id": "wireshark",
        "name": "Wireshark / tshark",
        "binaries": ("wireshark", "tshark"),
        "role": "audit",
        "offensive": False,
        "note": "Capture / analyse — information seule.",
    },
    {
        "id": "curl",
        "name": "cURL",
        "binaries": ("curl",),
        "role": "utilitaire",
        "offensive": False,
        "note": "Client HTTP local.",
    },
    {
        "id": "git",
        "name": "Git",
        "binaries": ("git",),
        "role": "dev",
        "offensive": False,
        "note": "Contrôle de version.",
    },
    {
        "id": "ollama",
        "name": "Ollama",
        "binaries": ("ollama",),
        "role": "ia",
        "offensive": False,
        "note": "Runtime LLM local.",
    },
    {
        "id": "docker",
        "name": "Docker",
        "binaries": ("docker",),
        "role": "ops",
        "offensive": False,
        "note": "Conteneurs — détection seule.",
    },
    {
        "id": "nikto",
        "name": "Nikto",
        "binaries": ("nikto",),
        "role": "audit",
        "offensive": False,
        "note": "Audit web — information seule, pas d'automatisation.",
    },
    {
        "id": "metasploit",
        "name": "Metasploit",
        "binaries": ("msfconsole",),
        "role": "offensif",
        "offensive": True,
        "automation": "refused",
        "note": "Outil offensif — usage offensif refusé, aucune automatisation.",
    },
    {
        "id": "hydra",
        "name": "Hydra",
        "binaries": ("hydra",),
        "role": "offensif",
        "offensive": True,
        "automation": "refused",
        "note": "Bruteforce — usage offensif refusé, aucune automatisation.",
    },
    {
        "id": "sqlmap",
        "name": "sqlmap",
        "binaries": ("sqlmap",),
        "role": "offensif",
        "offensive": True,
        "automation": "refused",
        "note": "Exploitation SQL — usage offensif refusé.",
    },
]


def detect_installed_tools() -> dict[str, Any]:
    """Détecte les binaires du catalogue (lecture seule)."""
    outils: list[dict[str, Any]] = []
    for spec in TOOL_CATALOG:
        path = None
        if not spec.get("offensive"):
            for binary in spec.get("binaries") or ():
                path = shutil.which(binary)
                if path:
                    break
        item = {
            "id": spec["id"],
            "name": spec["name"],
            "role": spec.get("role", ""),
            "installe": bool(path),
            "chemin": path,
            "offensive": bool(spec.get("offensive")),
            "automation": spec.get("automation", "none"),
            "note": spec.get("note", ""),
        }
        outils.append(item)
    return {
        "ok": True,
        "mode": "lecture_seule",
        "outils": outils,
        "detectes": sum(1 for o in outils if o["installe"]),
        "total": len(outils),
    }
