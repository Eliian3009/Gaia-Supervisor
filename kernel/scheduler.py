"""
kernel/scheduler.py — Ordonnanceur de tâches pour Gaia-OS.
Timers, interval, cron-like scheduling.
"""

import time
import threading
from typing import Callable
from dataclasses import dataclass


@dataclass
class Job:
    name: str
    interval: float  # secondes
    fn: Callable
    repeat: bool = True
    last_run: float = 0.0
    active: bool = True
    _thread: threading.Thread = None


class Scheduler:
    """Ordonnanceur de tâches périodiques."""

    def __init__(self):
        self._jobs: dict[str, Job] = {}
        self._running = False
        self._thread: threading.Thread = None

    def add(self, name: str, interval: float, fn: Callable, repeat: bool = True):
        """Ajoute un job."""
        self._jobs[name] = Job(name=name, interval=interval, fn=fn, repeat=repeat)

    def remove(self, name: str):
        self._jobs.pop(name, None)

    def start(self):
        """Démarre le scheduler."""
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _loop(self):
        while self._running:
            now = time.time()
            for job in list(self._jobs.values()):
                if job.active and (now - job.last_run) >= job.interval:
                    try:
                        job.fn()
                    except Exception:
                        pass
                    job.last_run = now
                    if not job.repeat:
                        job.active = False
            time.sleep(0.5)

    def status(self) -> list[dict]:
        return [
            {
                "name": j.name,
                "interval": j.interval,
                "repeat": j.repeat,
                "active": j.active,
                "last_run": round(j.last_run, 1),
            }
            for j in self._jobs.values()
        ]


# Singleton
_scheduler: Scheduler | None = None


def get_scheduler() -> Scheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = Scheduler()
    return _scheduler


def reset_scheduler():
    global _scheduler
    _scheduler = None
