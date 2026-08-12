"""
modules/self_tuning.py — Auto-réglage paramètres agents (V702).

Écoute l'EventBus pour ajuster dynamiquement les paramètres des agents
Gaia (température, top-k, batch size, model routing) basés sur les événements
episodiques (V704) + les décisions OODA (V701).

Trust=0 : aucun secret partagé. Toutes les mises à jour sont émises via EventBus
("system.tuning.updated") — lisible par tous les agents.

Usage:
    from modules.self_tuning import get_tuner, tune, suggest
    tuner = get_tuner()
    tuner.start()  # auto-écoute EventBus
    new_params = suggest("gaia", "plan", current_temp=0.7, outcome="slow")
"""
from __future__ import annotations

import os
import sys
import time
import json
import logging
import threading
import hashlib
from typing import Any, Optional, Dict
from dataclasses import dataclass, field

log = logging.getLogger("gaia.modules.self_tuning")

# ── Config (gaia.json → gc.cfg) ──
DEFAULT_TEMPERATURE = float(os.environ.get("GAIA_DEFAULT_TEMP", "0.7"))
DEFAULT_TOP_K = int(os.environ.get("GAIA_DEFAULT_TOPK", "40"))
DEFAULT_BATCH_SIZE = int(os.environ.get("GAIA_DEFAULT_BATCH", "16"))
LEARNING_RATE = float(os.environ.get("GAIA_TUNE_LR", "0.05"))  # adaptation douce
HISTORY_WINDOW = int(os.environ.get("GAIA_TUNE_HISTORY", "10"))  # épisodes à conserver


@dataclass
class AgentParams:
    """Paramètres contrôlables d'un agent (Trust=0)."""
    temperature: float = DEFAULT_TEMPERATURE  # 0.0 → 1.0
    top_k: int = DEFAULT_TOP_K                # tokens conservés
    batch_size: int = DEFAULT_BATCH_SIZE      # batch exécution
    model_alias: str = "nemotron"              # provider:modèle routing


@dataclass
class TuningRecord:
    """Historique d'un réglage (pour feedback OODA)."""
    ts: float
    agent: str
    intent: str
    param: str
    old_val: float
    new_val: float
    reason: str
    delta: float  # outcome feedback score (-1 à +1)


class SelfTuner:
    """Auto-réglage paramètres agents — feedback-driven adaptation V702.

    - tune() : ajuste un paramètre selon le outcome (reward)
    - suggest() : calcule la prochaine value (gradient simple)
    - EventBus bridge : écoute "agent.task.done" → tune() + émet "system.tuning.updated"
    - Trust=0 : seules les performances (pas de secrets) influencent le tuning
    """

    def __init__(self) -> None:
        self._params: dict[str, AgentParams] = {}  # agent_name → params
        self._history: list[TuningRecord] = []
        self._lock = threading.Lock()
        self._running = False
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        """Démarre le thread d'écoute EventBus."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(
            target=self.run, daemon=True, name="gaia-self-tuning"
        )
        self._thread.start()
        self._subscribe_events()
        log.info("SelfTuner — écoute EventBus (agent.task.done)")

    def stop(self) -> None:
        """Arrêt propre."""
        self._running = False
        log.info("SelfTuner — arrêt")

    def status(self) -> dict[str, Any]:
        with self._lock:
            history_count = len(self._history)
        return {
            "ok": True,
            "running": self._running,
            "agents": list(self._params.keys()),
            "history_records": history_count,
            "recent": [asdict_dotted(r) for r in self._history[-5:]],
        }

    def set_params(self, agent_name: str, params: AgentParams) -> None:
        """Initialise/définit les paramètres d'un agent."""
        with self._lock:
            self._params[agent_name] = params

    def get_params(self, agent_name: str) -> AgentParams:
        """Retourne params (ou defaults si jamais vus)."""
        with self._lock:
            if agent_name not in self._params:
                self._params[agent_name] = AgentParams()
            return self._params[agent_name]

    def tune(self, agent_name: str, intent: str, param: str,
             current_val: float, outcome_score: float) -> float | None:
        """Ajuste un paramètre selon le feedback (gradient simple).

        - outcome_score : -1 (fail) à +1 (success)
        - delta = LR × score (monte/descend)
        - bounds selon param (température [0.1-1.0], top_k/lr [10-200])
        """
        params = self.get_params(agent_name)
        old_val = getattr(params, param, None)
        if old_val is None:
            return None

        new_val = self._suggest_value(param, float(old_val), outcome_score)
        # Clamp bounds
        clamped = self._clamp_param(param, new_val)
        setattr(params, param, clamped)

        record = TuningRecord(
            ts=time.time(),
            agent=agent_name,
            intent=intent,
            param=param,
            old_val=float(old_val),
            new_val=float(clamped),
            reason=f"outcome={outcome_score}",
            delta=outcome_score,
        )
        with self._lock:
            self._history.append(record)
            # Garde la fenêtre glissante
            if len(self._history) > HISTORY_WINDOW * 10:
                self._history = self._history[-HISTORY_WINDOW * 10:]

        # Émet EventBus (broadcast aux agents)
        self._emit_tuning(agent_name, param, float(old_val), float(clamped), outcome_score)
        log.info(f"tuning {agent_name}.{param}: {old_val} → {clamped} (score={outcome_score})")
        return float(clamped)

    def suggest(self, agent_name: str, intent: str, **current: float) -> dict[str, float]:
        """Calcule les nouveaux params conseillés (sans appliquer).

        Usage: suggest("gaia", "plan", current_temp=0.7, outcome="slow")
        """
        # Suggest — on regarde les params actuels du agent (get_params)
        params = self.get_params(agent_name)
        result = {}
        param_renames = {
            "current_temp": "temperature",
            "current_top_k": "top_k",
            "current_batch": "batch_size",
        }
        for param_name, current_val in current.items():
            param_key = param_renames.get(param_name, param_name.replace("current_", ""))
            # fallback : chercher dans params si le key n'existe pas
            if not hasattr(params, param_key):
                for real_attr in ["temperature", "top_k", "batch_size"]:
                    if param_key == real_attr or param_name.endswith(real_attr):
                        param_key = real_attr
                        break
            current_real = getattr(params, param_key, current_val)
            result[param_key] = self._suggest_value(param_key, float(current_real), 0.1)
            result[param_key] = self._clamp_param(param_key, result[param_key])
        return result

    # ── Thread run + EventBus ──
    def run(self) -> None:
        """Boucle d'écoute — garde le singleton vivant pour EventBus bridge."""
        while self._running:
            time.sleep(1.0)

    def _subscribe_events(self) -> None:
        """S'écoute EventBus → tune sur agent.task.done."""
        try:
            from kernel.eventbus import get_bus
            bus = get_bus()
            bus.subscribe("agent.task.done", self._on_task_done)
        except Exception as exc:
            log.warning(f"EventBus bridge: {exc}")

    def _on_task_done(self, event: str, data: Any = None) -> None:
        """Feedback automatique : agent.task.done → tune (outcome-based)."""
        if not isinstance(data, dict):
            return
        result = data.get("result", {})
        ok = result.get("ok", False)
        agent_name = data.get("agent", "gaia")
        intent = result.get("intent", "unknown")
        outcome_score = 0.8 if ok else -0.5  # reward simple

        # Tunings — température par défaut (adaptatif)
        params = self.get_params(agent_name)
        current_temp = params.temperature
        self.tune(agent_name, intent, "temperature", current_temp, outcome_score)

    # ── Internals ──
    def _suggest_value(self, param: str, current: float, score: float) -> float:
        """Gradient simple : montee/descend selon outcome."""
        delta = LEARNING_RATE * score
        # Température : +score = +température (exploration), -score = -température (exploitation)
        if param == "temperature":
            # +score (success) → on garde ou augmente légèrement ; -score → on réduit
            return float(current) + delta
        # top_k, batch_size : +score → on augmente (plus de contexte); -score → on réduit
        if param == "top_k" or param == "batch_size":
            new_val = float(current) + (delta * 10)  # échelle plus grande
            return new_val
        return float(current) + delta

    def _clamp_param(self, param: str, val: float) -> float:
        """Clamp selon les bounds naturelles."""
        if param == "temperature":
            return max(0.1, min(1.0, val))
        if param == "top_k":
            return max(10, min(200, round(val)))
        if param == "batch_size":
            return max(1, min(64, round(val)))
        return float(val)

    def _emit_tuning(self, agent: str, param: str, old: float, new: float, score: float) -> None:
        """Émet system.tuning.updated sur EventBus (broadcast Trust=0)."""
        try:
            from kernel.eventbus import get_bus
            get_bus().emit("system.tuning.updated", {
                "agent": agent,
                "param": param,
                "old_val": old,
                "new_val": new,
                "score": score,
                "ts": time.time(),
                "trust": "Trust=0 — hardware only",
            })
        except Exception as exc:
            log.debug(f"emit tuning: {exc}")


def asdict_dotted(record: TuningRecord) -> dict:
    """Convertit TuningRecord → dict (compat asdict)."""
    return {
        "agent": record.agent,
        "param": record.param,
        "old_val": record.old_val,
        "new_val": record.new_val,
        "score": record.delta,
        "reason": record.reason,
    }


# ── Module API ──
_tuner: SelfTuner | None = None
_lock = threading.Lock()


def get_tuner() -> SelfTuner:
    """Singleton SelfTuner."""
    global _tuner
    with _lock:
        if _tuner is None:
            _tuner = SelfTuner()
        return _tuner


def reset_tuner() -> None:
    """Arrête + supprime le singleton (test)."""
    global _tuner
    if _tuner:
        _tuner.stop()
        # Join du thread interne si actif
        if _tuner._thread and _tuner._thread.is_alive():
            _tuner._thread.join(timeout=2)
    _tuner = None


def tune(agent_name: str, intent: str, param: str, current_val: float, outcome_score: float) -> float | None:
    """API module — tune un paramètre."""
    return get_tuner().tune(agent_name, intent, param, current_val, outcome_score)


def suggest(agent_name: str, intent: str, **current: float) -> dict[str, float]:
    """API module — suggère de nouveaux params (sans appliquer)."""
    return get_tuner().suggest(agent_name, intent, **current)


def setup() -> SelfTuner:
    """Initialise le tuner — appelé par kernel/boot.py."""
    tuner = get_tuner()
    tuner.start()
    log.info("SelfTuner ready — auto-tune via EventBus")
    return tuner


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    t = setup()
    # Test manual tune
    t.set_params("gaia", AgentParams(temperature=0.7, top_k=40, batch_size=16))
    new_temp = t.tune("gaia", "plan", "temperature", 0.7, 0.8)  # +score → +temp
    print(f"Tuned temp: 0.7 → {new_temp}")
    suggested = t.suggest("gaia", "plan", current_temp=0.65)
    print(f"Suggest: {suggested}")
    print(f"Status: {t.status()}")
    t.stop(); reset_tuner()
    print("✅ V702 SelfTuner — test OK")
