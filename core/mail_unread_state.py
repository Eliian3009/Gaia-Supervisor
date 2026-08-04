"""État partagé badge courriel non-lus (Graph)."""
from __future__ import annotations

_last_unread: int = 0
_last_notified: int = -1


def get_last_unread() -> int:
    return _last_unread


def update_unread(count: int) -> tuple[int, int]:
    """Met à jour le compteur. Retourne (ancien, nouveau)."""
    global _last_unread
    old = _last_unread
    _last_unread = max(0, int(count))
    return old, _last_unread


def should_notify(new_count: int) -> bool:
    """True si le compteur a augmenté depuis la dernière notif."""
    global _last_notified
    if new_count > _last_notified and new_count > 0:
        _last_notified = new_count
        return True
    if new_count < _last_notified:
        _last_notified = new_count
    return False
