"""
keymap.py - Registre centralisé des raccourcis clavier Gaia-Opal (Volume 83).

Principle : 100% local, offline, Trust=0. Aucun appel cloud, aucune dépendance
réseau. Les raccourcis sont déclarés une fois (action -> touche) et associés
aux QAction/Widgets via `install_shortcuts()`. Les prefs utilisateur
(Override de touche) sont persistées via `gc.cfg('keymap', {})` (hors repo).

Conçu pour être importable headless (CI/ad-hoc) : PyQt6 est importé paresseusement
dans `to_shortcut()` et `install_shortcuts()` ; si Qt absent ou display fermé,
on retourne la forme texte du shortcut (fallback string).
"""
import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import gaia_common as gc  # NORME: prefs via gc.cfg (hors chemin dur)

# Canonical action -> binding. Peuvent être enrichies par les apps via register().
REGISTRY: Dict[str, "KeyBinding"] = {}


@dataclass
class KeyBinding:
    """Lien action canonique <-> raccourci clavier."""
    action: str
    key: str
    description: str = ""
    scope: str = "global"
    # historique des touches qui ont eu conflit (pour debug, non persisté)
    conflicts: List[str] = field(default_factory=list)

    def to_qkey(self):
        """Convertit `key` en QKeySequence (PyQt6) ou retourne la chaîne brute."""
        try:
            from PyQt6.QtGui import QKeySequence
            return QKeySequence(self.key)
        except Exception:
            # Headless (CI / ad-hoc sans display PyQt6) : forme texte stable
            return self.key


# --- registre utilisateur (override) : persisté via gc.cfg('keymap', {}) ---
def _user_map() -> Dict[str, str]:
    """Map action->key override utilisateur (proviens de gc.cfg, offline)."""
    try:
        return gc.cfg("keymap", {})
    except Exception:
        return {}


def _set_user_map(m: Dict[str, str]) -> None:
    try:
        gc.set_cfg("keymap", m)
    except Exception:
        pass


def register(action: str, key: str, description: str = "", scope: str = "global") -> bool:
    """Enregistre un raccourci pour `action`. Last-write-wins, mais trace les conflits.

    Renvoie False si `key` est invalide (vide) ou si `action` existait déjà
    (on écrase mais on consigne le conflit pour debug). Règles : 100% offline,
    jamais de raise.
    """
    if not action or not key:
        return False
    key = _normalize_key(key)
    prev = REGISTRY.get(action)
    conflicted = [a for a, b in REGISTRY.items() if a != action and b.key == key]
    if prev is not None and prev.key != key:
        prev.conflicts.append(key)
    binding = KeyBinding(action=action, key=key, description=description, scope=scope)
    for a in conflicted:
        REGISTRY[a].conflicts.append(key)
    REGISTRY[action] = binding
    # persiste le override utilisateur
    um = _user_map()
    um[action] = key
    _set_user_map(um)
    return True


def _normalize_key(key: str) -> str:
    """Normalise 'ctrl+n', 'Ctrl+N', 'control+n' -> 'Ctrl+N' (forme PyQt6)."""
    if not key:
        return ""
    parts = re.split(r"[\+\s]", key.strip().lower())
    norm = []
    for p in parts:
        if not p:
            continue
        if p in ("ctrl", "control"):
            norm.append("Ctrl")
        elif p == "shift":
            norm.append("Shift")
        elif p in ("alt", "option"):
            norm.append("Alt")
        elif p in ("meta", "cmd", "command"):
            norm.append("Meta")
        else:
            norm.append(p.capitalize() if p.isalpha() and len(p) == 1 else p)
    return "+".join(norm) if norm else key


def lookup(key: str) -> Optional[str]:
    """Résout une touche (normalisée) vers l'action canonique, ou None."""
    key = _normalize_key(key)
    um = _user_map()
    for action, k in um.items():
        if _normalize_key(k) == key:
            return action
    for action, binding in REGISTRY.items():
        if binding.key == key:
            return action
    return None


def bindings_for(action: str) -> List[str]:
    """Retourne toutes les touches liées à `action` (registre + override user)."""
    out = []
    b = REGISTRY.get(action)
    if b is not None:
        out.append(b.key)
    um = _user_map()
    if action in um and _normalize_key(um[action]) not in out:
        out.append(_normalize_key(um[action]))
    return out


def to_shortcut(key: str):
    """`Ctrl+N` -> QKeySequence (PyQt6) ou str si headless. Jamais de raise."""
    try:
        from PyQt6.QtGui import QKeySequence
        return QKeySequence(key)
    except Exception:
        return key


def load_user_keys() -> Dict[str, str]:
    """Copie les overrides utilisateur dans REGISTRY (merge, offline)."""
    um = _user_map()
    for action, key in um.items():
        if action not in REGISTRY or REGISTRY[action].key != _normalize_key(key):
            REGISTRY[action] = KeyBinding(
                action=action, key=_normalize_key(key), description="(user)"
            )
    return um


def set_user_key(action: str, key: str) -> bool:
    """Override utilisateur persistant pour `action`."""
    return register(action, key, description="(user)", scope="user")


def install_shortcuts(widget, mapping: Optional[Dict[str, str]] = None) -> int:
    """Associe QAction.shortcut() sur un widget Qt à partir d'un mapping action->key.

    mapping : optionnel (sinon utilise REGISTRY complet). Retourne le nombre de
    shortcuts installés. Graceful si widget n'est pas un Widget Qt ou si PyQt6
    absent : retourne 0 (headless-safe).
    """
    try:
        from PyQt6.QtGui import QKeySequence
        from PyQt6.QtWidgets import QWidget
        if not isinstance(widget, QWidget):
            return 0
    except Exception:
        return 0  # Headless ou Qt non dispo : safe no-op
    mapping = mapping or {a: b.key for a, b in REGISTRY.items()}
    count = 0
    for action_name, key in mapping.items():
        try:
            ks = _normalize_key(key)
            # On ne peut raccourcir qu'un QAction existant : on parcourt les
            # enfants widgets à la recherche d'un QAction dont objectName/action()
            # correspond à action_name ; si trouvé, on lui fixe le shortcut.
            for child in widget.findChildren(type(widget)):
                obj_name = getattr(child, "objectName", lambda: "")()
                if obj_name == action_name and hasattr(child, "setShortcut"):
                    child.setShortcut(QKeySequence(ks))
                    count += 1
        except Exception:
            continue
    return count


def status() -> dict:
    """État du registre — offline-safe, jamais d'exposé au cloud."""
    return {
        "actions": len(REGISTRY),
        "user_overrides": len(_user_map()),
        "backend": "keymap.py",
    }


if __name__ == "__main__":
    register("app.new", "Ctrl+N", description="Nouveau projet")
    register("app.open", "Ctrl+O", description="Ouvrir")
    print("keymap status:", status())
    print("lookup Ctrl+N:", lookup("ctrl+n"))
    print("bindings_for app.new:", bindings_for("app.new"))
