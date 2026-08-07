"""
kernel/service.py — Base KernelService + Registry pour Gaia-OS.
Cycle de vie: CREATED → INIT → MOUNT → START → RUNNING → STOP → DESTROY
"""

import sys
import enum
import time
import threading
import subprocess
from typing import Any, Optional

from .eventbus import get_bus

# Volume 8 : logger unifié (gaia.log JSON + console) via core.logger
try:
    from core.logger import get_logger
except Exception:  # défensif : jamais d'ImportError au chargement du module
    import logging as _logging

    def get_logger(name: str) -> _logging.Logger:
        return _logging.getLogger(f"gaia.{name}")

# ── Constantes de supervision (Volume 6) ──────────────────────
DEFAULT_MAX_RESTARTS = 3     # redémarrages auto max par enfant/service
SHUTDOWN_BUDGET = 5.0        # budget total d'arrêt gracieux (s) — critère V6
SERVICE_STOP_TIMEOUT = 3.0   # timeout max stop()/join par service (s)
SUPERVISOR_INTERVAL = 2.0    # période de la boucle de supervision (s)

_log = get_logger("supervisor")


class ServiceState(enum.Enum):
    CREATED = "created"
    INITIALIZING = "initializing"
    INITIALIZED = "initialized"
    MOUNTING = "mounting"
    MOUNTED = "mounted"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    FAILED = "failed"


class KernelService:
    """Classe de base pour tout service Gaia-OS.
    
    Cycle de vie :
        init() → mount() → start() → stop()
    
    Chaque étape émet des événements sur le bus.
    Sous-classes concrètes seulement (ne pas instancier KernelService directement).
    """

    _abstract = True
    name: str = "unnamed"
    depends: list[str] = []
    state: ServiceState = ServiceState.CREATED
    _kernel = None

    def __init__(self):
        if self.name == "unnamed":
            self.name = type(self).__name__.lower().replace("service", "")
        self._services = ServiceRegistry()
        self.bus = get_bus()
        self.start_time: Optional[float] = None
        self.stop_time: Optional[float] = None
        self._health: dict = {"status": "unknown", "last_check": 0.0}
        # ── Supervision (Volume 6) ──
        self.threads: list[threading.Thread] = []   # threads appartenant au service
        self.max_restarts: int = DEFAULT_MAX_RESTARTS
        self.restart_count: int = 0                 # redémarrages déjà effectués
        self.degraded: bool = False                 # True si quota épuisé

    # ── Cycle de vie ────────────────────────────────────────────

    def on_init(self):
        """Phase 1 : importation et déclaration des dépendances."""
        pass

    def on_mount(self):
        """Phase 2 : montage des ressources (fichiers, DB, IPC)."""
        pass

    def on_start(self):
        """Phase 3 : démarrage effectif (threads, listeners)."""
        pass

    def on_stop(self):
        """Phase 4 : arrêt propre."""
        pass

    def on_shutdown(self):
        """Phase 5 : nettoyage final (après arrêt complet)."""
        pass

    # ── Méthodes internes ───────────────────────────────────────

    def init(self):
        if self.state != ServiceState.CREATED:
            return
        self.state = ServiceState.INITIALIZING
        try:
            self.on_init()
            self.state = ServiceState.INITIALIZED
            self.bus.emit(f"service.{self.name}.init", {"name": self.name})
        except Exception as e:
            self.state = ServiceState.FAILED
            self.bus.emit(f"service.{self.name}.error", {"phase": "init", "error": str(e)})
            raise

    def mount(self):
        if self.state not in (ServiceState.INITIALIZED, ServiceState.MOUNTED):
            self.init()  # auto-init si nécessaire
        self.state = ServiceState.MOUNTING
        try:
            self.on_mount()
            self.state = ServiceState.MOUNTED
            self.bus.emit(f"service.{self.name}.mount", {"name": self.name})
        except Exception as e:
            self.state = ServiceState.FAILED
            self.bus.emit(f"service.{self.name}.error", {"phase": "mount", "error": str(e)})
            raise

    def start(self):
        if self.state not in (ServiceState.MOUNTED, ServiceState.RUNNING):
            self.mount()
        self.state = ServiceState.STARTING
        try:
            self.on_start()
            self.start_time = time.time()
            self.state = ServiceState.RUNNING
            self._health["status"] = "ok"
            self._health["last_check"] = self.start_time
            self.bus.emit(f"service.{self.name}.start", {"name": self.name})
        except Exception as e:
            self.state = ServiceState.FAILED
            self.bus.emit(f"service.{self.name}.error", {"phase": "start", "error": str(e)})
            raise

    def stop(self, timeout: float = SERVICE_STOP_TIMEOUT):
        """Arrêt gracieux : on_stop() puis join des threads du service.

        `timeout` borne le join de chaque thread (par défaut 3 s, critère
        Volume 6 : shutdown total < 5 s). Les threads encore vivants après
        le timeout sont signalés (log + log_event) mais ne bloquent pas
        l'arrêt. Idempotent.
        """
        if self.state == ServiceState.STOPPED:
            return
        self.state = ServiceState.STOPPING
        try:
            self.on_stop()
        except Exception as e:
            self.state = ServiceState.FAILED
            self.bus.emit(f"service.{self.name}.error", {"phase": "stop", "error": str(e)})
            self._join_threads(timeout)  # best-effort même en erreur
            raise
        self.stop_time = time.time()
        self.state = ServiceState.STOPPED
        self.bus.emit(f"service.{self.name}.stop", {"name": self.name})
        self._join_threads(timeout)

    def _join_threads(self, timeout: float) -> list[threading.Thread]:
        """Join les threads enregistrés ; retourne ceux encore vivants.

        Les threads non rejoinables (encore actifs après le timeout) sont
        signalés en avertissement — jamais bloquants pour le shutdown.
        """
        still_alive: list[threading.Thread] = []
        for t in list(self.threads):
            if t is threading.current_thread() or not t.is_alive():
                continue
            t.join(timeout=max(0.0, timeout))
            if t.is_alive():
                still_alive.append(t)
        if still_alive:
            names = [t.name for t in still_alive]
            _log.warning("Threads non rejoinables sur '%s': %s", self.name, names)
            try:
                from core.gaia_common import log_event
                log_event(
                    "service",
                    f"Threads non rejoinables sur '{self.name}' (après {timeout}s): {names}",
                    kind="warning",
                )
            except Exception:
                pass
        return still_alive

    def restart(self) -> bool:
        """Redémarre le service (stop → start), quota max_restarts.

        Retourne False si le quota de redémarrages est épuisé (le service
        passe alors en FAILED + degraded) ; True si le redémarrage a abouti.
        """
        if self.restart_count >= self.max_restarts:
            self.state = ServiceState.FAILED
            self.degraded = True
            _log.warning("Service '%s' : quota de %d redémarrages épuisé", self.name, self.max_restarts)
            try:
                from core.gaia_common import log_event
                log_event(
                    "service",
                    f"Quota de {self.max_restarts} redémarrages épuisé pour '{self.name}' → DÉGRADÉ",
                    kind="error",
                )
            except Exception:
                pass
            return False
        self.restart_count += 1
        try:
            self.stop()
            self.start()
            return True
        except Exception:
            self.state = ServiceState.FAILED
            return False

    # ── Supervision ────────────────────────────────────────────

    def register_thread(self, t: Optional[threading.Thread]) -> Optional[threading.Thread]:
        """Enregistre un thread comme appartenant au service (joint au stop)."""
        if t is not None and t not in self.threads:
            self.threads.append(t)
        return t

    def alive(self) -> bool:
        """Santé du service : True tant qu'il doit tourner et tourne.

        À surcharger (ex : retourner `self._worker.is_alive()`). Le défaut
        considère le service vivant tant qu'il est RUNNING.
        """
        return self.state == ServiceState.RUNNING

    # ── Utilitaires ─────────────────────────────────────────────

    @property
    def uptime(self) -> float:
        if self.start_time is None:
            return 0.0
        return time.time() - self.start_time

    @property
    def is_running(self) -> bool:
        return self.state == ServiceState.RUNNING

    @property
    def is_failed(self) -> bool:
        return self.state == ServiceState.FAILED

    def health_check(self) -> dict:
        """Retourne l'état de santé du service."""
        elapsed = time.time() - self._health["last_check"]
        return {
            "name": self.name,
            "state": self.state.value,
            "uptime": round(self.uptime, 1),
            "status": self._health["status"],
            "since_last_check": round(elapsed, 1),
        }


class ServiceRegistry:
    """Registre global des services.
    
    - Enregistrement automatique par scan de dossier
    - Ordre de lancement par dépendances (topological sort)
    """

    def __init__(self):
        self._services: dict[str, KernelService] = {}
        self._start_order: list[str] = []

    def register(self, service: KernelService, replace=False):
        """Enregistre un service dans le registre."""
        if service.name in self._services and not replace:
            raise ValueError(f"Service '{service.name}' déjà enregistré")
        self._services[service.name] = service
        self._start_order = []  # invalidé

    def get(self, name: str) -> Optional[KernelService]:
        return self._services.get(name)

    def all(self) -> dict[str, KernelService]:
        return dict(self._services)

    def running(self) -> list[KernelService]:
        return [s for s in self._services.values() if s.is_running]

    def running_count(self) -> int:
        return len(self.running())

    def failed(self) -> list[KernelService]:
        return [s for s in self._services.values() if s.is_failed]

    def failed_count(self) -> int:
        return len(self.failed())

    def names(self) -> list[str]:
        return list(self._services.keys())

    # ── Résolution d'ordre ──────────────────────────────────────

    def resolve_order(self) -> list[str]:
        """Tri topologique par dépendance."""
        if self._start_order:
            return self._start_order

        visited = set()
        order = []
        temp = set()

        def visit(name):
            if name in order:
                return
            if name in temp:
                raise ValueError(f"Dépendance cyclique: {name}")
            svc = self._services.get(name)
            if not svc:
                return  # dépendance manquante, warning silencieux
            temp.add(name)
            for dep in svc.depends:
                visit(dep)
            temp.remove(name)
            if name not in order:
                order.append(name)

        for name in list(self._services.keys()):
            visit(name)

        self._start_order = order
        return order

    # ── Lifecycle batch ─────────────────────────────────────────

    def init_all(self):
        for name in self.resolve_order():
            svc = self._services[name]
            if svc.state == ServiceState.CREATED:
                svc.init()

    def mount_all(self):
        for name in self.resolve_order():
            svc = self._services[name]
            if svc.state in (ServiceState.INITIALIZED, ServiceState.CREATED):
                svc.mount()

    def start_all(self):
        for name in self.resolve_order():
            svc = self._services[name]
            if svc.state == ServiceState.MOUNTED:
                svc.start()

    def stop_all(self, budget: float = SHUTDOWN_BUDGET,
                 per_service_timeout: float = SERVICE_STOP_TIMEOUT):
        """Arrêt gracieux de tous les services, budget global (Volume 6).

        - `budget` : temps total alloué (défaut 5 s — critère V6).
        - `per_service_timeout` : max par service (défaut 3 s).
        Le timeout réel d'un service est `min(per_service_timeout, budget restant)` ;
        si le budget est épuisé, les services restants sont signalés sans attendre.
        Termine par l'audit des threads daemon orphelins (avertissement).
        """
        started = time.time()
        for name in reversed(self.resolve_order()):
            svc = self._services.get(name)
            if not svc or not svc.is_running:
                continue
            remaining = budget - (time.time() - started)
            if remaining <= 0:
                _log.warning("Budget de shutdown épuisé : service '%s' non arrêté", name)
                try:
                    from core.gaia_common import log_event
                    log_event("service", f"Budget de shutdown ({budget}s) épuisé — service '{name}' non arrêté", kind="warning")
                except Exception:
                    pass
                break
            svc.stop(timeout=min(per_service_timeout, remaining))
        warn_orphan_threads()

    def orphans(self) -> list[threading.Thread]:
        """Threads daemon vivants non suivis (orphelins potentiels)."""
        return orphan_threads()


# Singleton global
_registry: ServiceRegistry | None = None


def get_registry() -> ServiceRegistry:
    global _registry
    if _registry is None:
        _registry = ServiceRegistry()
    return _registry


def reset_registry():
    global _registry
    _registry = None


# ════════════════════════════════════════════════════════════════
# Volume 6 — Gestionnaire de services
#   - joinable() : join borné (threads non rejoinables interdits)
#   - orphan_threads() / warn_orphan_threads() : audit des daemon threads
#   - ServiceSupervisor : redémarrage auto (max 3) + mode dégradé
#   - register_child / start_supervisor / stop_supervisor : API enfants
# ════════════════════════════════════════════════════════════════


def joinable(t: threading.Thread, timeout: float = SERVICE_STOP_TIMEOUT) -> bool:
    """Join borné : retourne True si le thread s'est terminé dans le délai.

    Un thread non rejoinable (encore vivant après `timeout`) est un signe
    d'orphelin : il est signalé en avertissement (Volume 6 — interdire les
    threads non rejoinables).
    """
    if t is None or t is threading.current_thread():
        return True
    if not t.is_alive():
        return True
    t.join(timeout=max(0.0, timeout))
    if t.is_alive():
        _log.warning("Thread non rejoinable après %ss : '%s'", timeout, t.name)
        return False
    return True


def orphan_threads() -> list[threading.Thread]:
    """Threads daemon vivants (orphelins potentiels) à l'exception du main
    et du thread appelant."""
    main = threading.main_thread()
    cur = threading.current_thread()
    return [t for t in threading.enumerate()
            if t is not main and t is not cur and t.is_alive() and t.daemon]


def warn_orphan_threads() -> list[threading.Thread]:
    """Log d'avertissement pour chaque thread daemon orphelin (shutdown)."""
    orphans = orphan_threads()
    if orphans:
        names = [t.name for t in orphans]
        _log.warning("Threads daemon orphelins au shutdown : %s", names)
        try:
            from core.gaia_common import log_event
            log_event("service", f"Threads daemon orphelins au shutdown : {names}", kind="warning")
        except Exception:
            pass
    return orphans


class ServiceSupervisor(threading.Thread):
    """Supervise les enfants (subprocess) ET les services du registre.

    - Détecte un enfant mort (proc.poll() != None) et le relance via sa
      commande de redémarrage, max `max_restarts` fois (log_event à chaque
      redémarrage).
    - Détecte un service RUNNING mais non vivant (alive() == False) et le
      redémarre (stop → start), max `max_restarts` fois.
    - Quota épuisé → alerte (log_event kind="error") + état dégradé :
      `degraded=True` et kernel basculé en STATE_DEGRADED (si en marche).
    """

    def __init__(self, registry: Optional[ServiceRegistry] = None,
                 children: Optional[list[dict]] = None,
                 interval: float = SUPERVISOR_INTERVAL,
                 max_restarts: int = DEFAULT_MAX_RESTARTS):
        super().__init__(name="gaia-supervisor", daemon=True)
        self.registry = registry if registry is not None else get_registry()
        self._children: list[dict] = children if children is not None else []
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self.interval = max(0.1, float(interval))
        self.max_restarts = max(1, int(max_restarts))
        self.degraded = False
        self._restarts: dict[str, int] = {}   # clé "child:<name>" / "svc:<name>"
        self.last_alert: Optional[str] = None

    # ── API enfants ────────────────────────────────────────────

    def register_child(self, name: str, proc: Any, restart_cmd: Optional[list] = None,
                       cwd: Optional[str] = None) -> None:
        with self._lock:
            self._children.append({
                "name": name, "proc": proc, "cmd": restart_cmd, "cwd": cwd,
            })

    def unregister_child(self, proc: Any) -> None:
        with self._lock:
            self._children = [c for c in self._children if c.get("proc") is not proc]

    def children(self) -> list[dict]:
        with self._lock:
            return [dict(c) for c in self._children]

    # ── Boucle ─────────────────────────────────────────────────

    def run(self):
        while not self._stop_event.is_set():
            try:
                self._check_children()
                self._check_services()
            except Exception as e:  # la boucle ne doit jamais mourir
                _log.exception("Erreur boucle supervision : %s", e)
            self._stop_event.wait(self.interval)

    def stop(self, timeout: float = SERVICE_STOP_TIMEOUT) -> bool:
        """Arrête la boucle et joint le thread ; True si terminé."""
        self._stop_event.set()
        if self.is_alive():
            self.join(timeout=max(0.0, timeout))
        return not self.is_alive()

    # ── Vérifications ──────────────────────────────────────────

    def _check_children(self):
        for child in list(self._children):
            proc = child.get("proc")
            if proc is None or proc.poll() is None:
                continue  # vivant
            name = child.get("name", "?")
            key = f"child:{name}"
            n = self._restarts.get(key, 0) + 1
            if n > self.max_restarts:
                self._set_degraded(f"enfant '{name}' : {self.max_restarts} redémarrages épuisés")
                self._log_event(f"enfant '{name}' mort (exit={proc.returncode}), quota épuisé → DÉGRADÉ", kind="error")
                continue
            self._log_event(f"enfant '{name}' mort (exit={proc.returncode}), redémarrage {n}/{self.max_restarts}", kind="warning")
            new_proc = self._spawn(child)
            if new_proc is not None:
                with self._lock:
                    child["proc"] = new_proc
            # Compteur publié APRÈS le remplacement du proc (pas de fenêtre
            # où un observateur verrait l'ancien proc mort avec n>=1).
            self._restarts[key] = n

    def _check_services(self):
        for name, svc in list(self.registry.all().items()):
            if not svc.is_running or svc.alive():
                continue
            key = f"svc:{name}"
            n = self._restarts.get(key, 0) + 1
            if n > self.max_restarts:
                svc.state = ServiceState.FAILED
                svc.degraded = True
                self._set_degraded(f"service '{name}' : {self.max_restarts} redémarrages épuisés")
                self._log_event(f"service '{name}' mort, quota épuisé → DÉGRADÉ", kind="error")
                continue
            self._restarts[key] = n
            self._log_event(f"service '{name}' mort → redémarrage {n}/{self.max_restarts}", kind="warning")
            try:
                if not svc.restart():
                    svc.state = ServiceState.FAILED
                    svc.degraded = True
                    self._set_degraded(f"service '{name}' : redémarrage refusé (quota)")
            except Exception as e:
                svc.state = ServiceState.FAILED
                self._log_event(f"redémarrage de '{name}' en échec : {e}", kind="error")

    def _spawn(self, child: dict) -> Optional[Any]:
        """Relance un enfant via sa commande de redémarrage (norme utf-8)."""
        cmd = child.get("cmd")
        if not cmd:
            self._log_event(f"enfant '{child.get('name', '?')}' : pas de commande de redémarrage", kind="warning")
            return None
        try:
            return subprocess.Popen(
                list(cmd), cwd=child.get("cwd"),
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                encoding="utf-8", errors="replace",
            )
        except Exception as e:
            self._log_event(f"relance de '{child.get('name', '?')}' en échec : {e}", kind="error")
            return None

    def _set_degraded(self, reason: str) -> None:
        self.degraded = True
        self.last_alert = reason
        try:
            from .kernel import get_kernel
            k = get_kernel()
            if k.state not in (k.STATE_DEGRADED, k.STATE_STOPPING, k.STATE_STOPPED):
                k.state = k.STATE_DEGRADED
                k.bus.emit("system.degraded", {"reason": reason, "uptime": round(k.uptime, 1)})
        except Exception:
            pass

    def _log_event(self, text: str, kind: Optional[str] = None) -> None:
        _log.warning("%s", text) if kind == "warning" else _log.error("%s", text)
        try:
            from core.gaia_common import log_event
            log_event("supervisor", text, kind=kind)
        except Exception:
            pass

    def status(self) -> dict:
        children = [{
            "name": c["name"],
            "alive": c["proc"] is not None and c["proc"].poll() is None,
            "restarts": self._restarts.get(f"child:{c['name']}", 0),
        } for c in self.children()]
        services = [{
            "name": s.name,
            "alive": s.alive(),
            "state": s.state.value,
            "restarts": self._restarts.get(f"svc:{s.name}", 0),
        } for s in self.registry.all().values() if s.is_running]
        return {
            "running": self.is_alive(),
            "degraded": self.degraded,
            "interval": self.interval,
            "max_restarts": self.max_restarts,
            "children": children,
            "services": services,
        }


# ── Singleton superviseur + registre global d'enfants ─────────

_supervisor: Optional[ServiceSupervisor] = None
_children: list[dict] = []


def register_child(name: str, proc: Any, restart_cmd: Optional[list] = None,
                   cwd: Optional[str] = None) -> None:
    """Enregistre un enfant (subprocess) pour la supervision (os.py PROCESSES).

    Fonctionne avant le démarrage du superviseur : les enfants sont stockés
    et adoptés par start_supervisor(). `restart_cmd` sert à la relance auto.
    """
    _children.append({"name": name, "proc": proc, "cmd": restart_cmd, "cwd": cwd})


def unregister_child(proc: Any) -> None:
    """Retire un enfant de la supervision (arrêt volontaire, pas un crash)."""
    global _children
    _children = [c for c in _children if c.get("proc") is not proc]
    if _supervisor is not None:
        _supervisor.unregister_child(proc)


def start_supervisor(registry: Optional[ServiceRegistry] = None,
                     interval: float = SUPERVISOR_INTERVAL,
                     max_restarts: int = DEFAULT_MAX_RESTARTS) -> ServiceSupervisor:
    """Démarre le superviseur global (idempotent) ; adopte les enfants déjà
    enregistrés via register_child()."""
    global _supervisor
    if _supervisor is not None and _supervisor.is_alive():
        return _supervisor
    _supervisor = ServiceSupervisor(registry=registry, children=_children,
                                    interval=interval, max_restarts=max_restarts)
    _supervisor.start()
    return _supervisor


def stop_supervisor(timeout: float = SERVICE_STOP_TIMEOUT) -> bool:
    """Arrête le superviseur global ; True si terminé dans le délai."""
    global _supervisor
    if _supervisor is None:
        return True
    ok = _supervisor.stop(timeout=timeout)
    _supervisor = None
    return ok


def get_supervisor() -> Optional[ServiceSupervisor]:
    return _supervisor
