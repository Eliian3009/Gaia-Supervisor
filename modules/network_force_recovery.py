"""Patches de récupération après échec d'une action réseau/BT forcée.

Stratégie (Trust=0, actions explicites uniquement) :
  1. Rescan + retry une fois
  2. Déconnexion interface + retry (Wi-Fi Windows)
  3. Bascule SIM documentée si matériel injoignable (avec warning)
"""
from __future__ import annotations

from typing import Any, Callable

import gaia_common as gc


def _ok_patch(step: str, detail: str, **extra: Any) -> dict:
    data = {"recovery": True, "recovery_step": step, "recovery_detail": detail}
    data.update(extra)
    return gc.ok(**data)


def _err_patch(message: str, **extra: Any) -> dict:
    res = gc.err(message, code="force_recovery_failed")
    res["recovery"] = False
    res["recovery_failed"] = True
    res.update(extra)
    return res


def recover_wifi_connect(
    ssid: str,
    password: str | None,
    force: bool,
    first_error: dict | str,
    connect_fn: Callable[..., dict],
    scan_fn: Callable[..., dict],
    disconnect_fn: Callable[..., dict],
) -> dict:
    """Tente de réparer un échec wifi_connect(force=True)."""
    err_text = first_error.get("error", str(first_error)) if isinstance(first_error, dict) else str(first_error)
    steps: list[str] = []

    # Étape 1 : rescan + retry
    try:
        scan_fn()
        steps.append("rescan")
        retry = connect_fn(ssid=ssid, password=password, force=True)
        if isinstance(retry, dict) and retry.get("ok"):
            retry["recovery"] = True
            retry["recovery_steps"] = steps
            retry["recovery_detail"] = "Connexion réussie après nouveau scan."
            return retry
    except Exception as exc:
        steps.append(f"rescan_failed:{exc}")

    # Étape 2 : déconnexion + retry (Windows netsh)
    try:
        disconnect_fn(force=True)
        steps.append("disconnect_retry")
        retry2 = connect_fn(ssid=ssid, password=password, force=True)
        if isinstance(retry2, dict) and retry2.get("ok"):
            retry2["recovery"] = True
            retry2["recovery_steps"] = steps
            retry2["recovery_detail"] = "Connexion réussie après déconnexion préalable."
            return retry2
    except Exception as exc:
        steps.append(f"disconnect_retry_failed:{exc}")

    # Étape 3 : bascule SIM temporaire (documentée)
    import os

    prev = os.environ.get("GAIA_NET_BACKEND", "")
    os.environ["GAIA_NET_BACKEND"] = "sim"
    try:
        steps.append("sim_fallback")
        sim_retry = connect_fn(ssid=ssid, password=password, force=True)
        if isinstance(sim_retry, dict) and sim_retry.get("ok"):
            sim_retry["recovery"] = True
            sim_retry["recovery_steps"] = steps
            sim_retry["recovery_detail"] = (
                "Matériel injoignable — état enregistré en mode simulation. "
                "Réactivez « Matériel réel » quand le Wi-Fi est disponible."
            )
            sim_retry["warning"] = f"Échec matériel: {err_text[:120]}"
            return sim_retry
    finally:
        if prev:
            os.environ["GAIA_NET_BACKEND"] = prev
        else:
            os.environ.pop("GAIA_NET_BACKEND", None)

    return _err_patch(
        f"Forçage Wi-Fi échoué après récupération ({', '.join(steps)}). Origine: {err_text[:100]}",
        recovery_steps=steps,
        ssid=ssid,
    )


def recover_bt_action(
    action_name: str,
    device: str,
    force: bool,
    first_error: dict | str,
    action_fn: Callable[..., dict],
    scan_fn: Callable[..., dict],
) -> dict:
    """Tente de réparer un échec BT forcé (pair/connect/sync/disconnect)."""
    err_text = first_error.get("error", str(first_error)) if isinstance(first_error, dict) else str(first_error)
    steps: list[str] = []

    try:
        scan_fn()
        steps.append("bt_rescan")
        retry = action_fn(device=device, address=device, name=device, force=force)
        if isinstance(retry, dict) and retry.get("ok"):
            retry["recovery"] = True
            retry["recovery_steps"] = steps
            retry["recovery_detail"] = f"{action_name} réussi après nouveau scan."
            return retry
    except Exception as exc:
        steps.append(f"bt_rescan_failed:{exc}")

    import os

    prev = os.environ.get("GAIA_BT_BACKEND", os.environ.get("GAIA_NET_BACKEND", ""))
    os.environ["GAIA_BT_BACKEND"] = "sim"
    os.environ["GAIA_NET_BACKEND"] = "sim"
    try:
        steps.append("bt_sim_fallback")
        sim_retry = action_fn(device=device, address=device, name=device, force=force)
        if isinstance(sim_retry, dict) and sim_retry.get("ok"):
            sim_retry["recovery"] = True
            sim_retry["recovery_steps"] = steps
            sim_retry["recovery_detail"] = (
                f"{action_name} en mode simulation — Bluetooth matériel injoignable."
            )
            sim_retry["warning"] = f"Échec matériel: {err_text[:120]}"
            return sim_retry
    finally:
        if prev:
            os.environ["GAIA_BT_BACKEND"] = prev
            os.environ["GAIA_NET_BACKEND"] = prev
        else:
            os.environ.pop("GAIA_BT_BACKEND", None)
            os.environ.pop("GAIA_NET_BACKEND", None)

    return _err_patch(
        f"Forçage Bluetooth ({action_name}) échoué après récupération. Origine: {err_text[:100]}",
        recovery_steps=steps,
        device=device,
    )
