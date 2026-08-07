"""kernel/selftest.py — Auto-test rapide du noyau Gaia-OS (Volume 10).

Usage (depuis la racine du repo) ::

    python -m kernel.selftest

Chaîne de boot testée (suite de tests boot du roadmap V10) :
    config → bus → registry → kernel boot minimal → dispatch → shutdown propre

- Zéro chemin/port/IP en dur, zéro réseau, zéro serveur requis.
- Ne touche PAS state/boot.lock (un boot réel peut être en cours).
- Idempotent : peut être relancé dans le même process.

Sortie ::

    [OK]   <check> ...
    KERNEL SELFTEST: OK (8 checks)      → exit 0
    KERNEL SELFTEST: FAIL (8 checks)    → exit 1

Réutilisable : run_boot_checks() → (ok, n_checks, details) — utilisé par
smoke_test.py --boot et tests/test_boot_chain.py.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any, Callable, Optional

from .service import KernelService

HERE = Path(__file__).resolve().parent      # kernel/
ROOT = HERE.parent                           # racine du repo


def _ensure_paths() -> None:
    """Injette core/ + modules/ (imports flat existants) dans sys.path.

    kernel/ est déjà résolu via `python -m kernel.selftest` (cwd = racine).
    """
    for d in (str(ROOT), str(ROOT / "core"), str(ROOT / "modules")):
        if d not in sys.path:
            sys.path.insert(0, d)


_ensure_paths()

# Toute la surface du noyau — importée explicitement (check 1).
KERNEL_MODULES: list[str] = [
    "kernel", "kernel.boot", "kernel.config", "kernel.eventbus",
    "kernel.service", "kernel.transport", "kernel.node", "kernel.kernel",
    "kernel.gaia", "kernel.router", "kernel.ipc", "kernel.scheduler",
    "kernel.sysapi", "kernel.tool", "kernel.audit",
    # Palier II : orchestration multi-agent
    "kernel.handoff", "kernel.group_chat", "kernel.supervisor_agent",
    "kernel.a2a", "kernel.agent_memory", "kernel.budget",
    "kernel.eval", "kernel.prompts",
]


class SelftestService(KernelService):
    """Service factice de validation du cycle de vie (aucun effet de bord)."""

    _abstract = False
    name = "selftest"
    depends: list[str] = []

    def __init__(self) -> None:
        super().__init__()
        self.counts: dict[str, int] = {"init": 0, "mount": 0, "start": 0, "stop": 0}

    def on_init(self) -> None:
        self.counts["init"] += 1

    def on_mount(self) -> None:
        self.counts["mount"] += 1

    def on_start(self) -> None:
        self.counts["start"] += 1

    def on_stop(self) -> None:
        self.counts["stop"] += 1


def _check(name: str, fn: Callable[[], Any], results: list[dict],
           verbose: bool) -> bool:
    """Exécute un check ; capture toute exception en échec. Ne lève jamais."""
    t0 = time.time()
    try:
        data = fn()
    except Exception as e:  # noqa: BLE001 — le selftest doit toujours s'afficher
        results.append({"name": name, "ok": False, "error": str(e)})
        if verbose:
            print(f"[FAIL] {name} — {e}")
        return False
    results.append({
        "name": name, "ok": True, "data": data,
        "elapsed": round(time.time() - t0, 3),
    })
    if verbose:
        print(f"[OK]   {name}")
    return True


def run_boot_checks(verbose: bool = True) -> tuple[bool, int, list[dict]]:
    """Exécute la chaîne de boot complète du noyau.

    Retourne (ok, n_checks, details) — n_checks est toujours le nombre total
    de checks exécutés (échecs inclus). Nettoie bus + registry en sortie.
    """
    results: list[dict] = []
    flags: list[bool] = []

    def check(name: str, fn: Callable[[], Any]) -> None:
        flags.append(_check(name, fn, results, verbose))

    # 1. Import complet de la surface du noyau
    def _import_all() -> dict:
        for mod in KERNEL_MODULES:
            __import__(mod)
        from kernel import VERSION
        assert VERSION and VERSION != "0.0.0-dev", f"VERSION={VERSION!r}"
        return {"modules": len(KERNEL_MODULES), "version": VERSION}
    check("import kernel (15 modules)", _import_all)

    # 2. Config : source unique (gaia_common), zéro chemin en dur
    def _config() -> dict:
        from core.gaia_common import GAIA_BASE, cfg, load_cfg
        base = Path(GAIA_BASE)
        assert base.is_dir(), f"GAIA_BASE introuvable : {GAIA_BASE}"
        loaded = load_cfg()
        assert isinstance(loaded, dict) and loaded, "load_cfg() vide"
        port = cfg("server_port", 8001)
        assert port == 8001, f"server_port={port} (attendu 8001)"
        return {"base": str(base), "keys": len(loaded), "port": port}
    check("config (load_cfg + cfg)", _config)

    # 3. Bus : pub/sub roundtrip après reset
    def _bus() -> dict:
        from kernel.eventbus import get_bus, reset_bus
        reset_bus()
        bus = get_bus()
        received: list[str] = []
        bus.subscribe("selftest.ping", lambda ev, _d: received.append(ev))
        bus.emit("selftest.ping", {"ok": True})
        assert received == ["selftest.ping"], f"bus : reçu {received}"
        assert bus.count_handlers() >= 1, "aucun handler enregistré"
        return {"handlers": bus.count_handlers()}
    check("bus (pub/sub roundtrip)", _bus)

    # 4. Registry : enregistrement + ordre de résolution
    def _registry() -> dict:
        from kernel.service import get_registry, reset_registry
        reset_registry()
        reg = get_registry()
        svc = SelftestService()
        reg.register(svc)
        assert reg.get("selftest") is svc, "service absent du registre"
        order = reg.resolve_order()
        assert "selftest" in order, f"ordre {order} sans 'selftest'"
        return {"services": len(reg.all()), "order": order}
    check("registry (register + ordre)", _registry)

    # 5. Kernel minimal : boot sans découverte (config + bus + registry prêts)
    def _boot() -> dict:
        from kernel.eventbus import get_bus
        from kernel.kernel import Kernel
        from kernel.service import get_registry
        k = Kernel(root=str(ROOT))
        # Après reset_registry(), le singleton kernel pointe encore l'ancien
        # registre → resynchronisation (selftest = environnement contrôlé).
        k.registry = get_registry()
        k.bus = get_bus()
        if get_registry().get("selftest") is None:
            get_registry().register(SelftestService())
        assert k.boot(discover=False) is True, "boot() → False"
        assert k.state == k.STATE_RUNNING, \
            f"state={k.state} errors={k.errors}"
        return {"state": k.state}
    check("kernel boot minimal (RUNNING)", _boot)

    # 6. Service de test : cycle de vie complet atteint
    def _service_running() -> dict:
        from kernel.service import get_registry
        svc = get_registry().get("selftest")
        assert svc is not None, "service 'selftest' introuvable"
        assert svc.is_running, f"state={svc.state} counts={svc.counts}"
        assert svc.counts == {"init": 1, "mount": 1, "start": 1, "stop": 0}, \
            f"counts={svc.counts}"
        return {"counts": svc.counts}
    check("service de test RUNNING", _service_running)

    # 7. Dispatcher : routage NL → skill (kernel.router)
    def _dispatch() -> dict:
        from kernel.router import Router
        res = Router().dispatch("audit du système maintenant")
        assert res.get("route") == "os:audit", f"route={res.get('route')!r}"
        assert res.get("confidence") in ("high", "medium", "low"), res
        return {"route": res["route"], "confidence": res.get("confidence")}
    check("dispatch (audit → os:audit)", _dispatch)

    # 8. Shutdown propre : état STOPPED en moins de 5 s (budget Volume 6)
    def _shutdown() -> dict:
        from kernel.kernel import Kernel
        from kernel.service import SHUTDOWN_BUDGET
        k = Kernel()
        t0 = time.time()
        k.shutdown()
        elapsed = time.time() - t0
        assert k.state == k.STATE_STOPPED, f"state={k.state}"
        assert elapsed < SHUTDOWN_BUDGET, \
            f"shutdown {elapsed:.2f}s ≥ budget {SHUTDOWN_BUDGET}s"
        if verbose:
            print(f"       shutdown en {elapsed:.2f}s "
                  f"(budget {SHUTDOWN_BUDGET}s)")
        return {"elapsed": round(elapsed, 3), "budget": SHUTDOWN_BUDGET}
    check("shutdown propre (< 5 s)", _shutdown)

    # Nettoyage final : bus + registry réinitialisés (aucun thread résiduel)
    try:
        from kernel.eventbus import reset_bus
        from kernel.service import reset_registry
        reset_bus()
        reset_registry()
    except Exception:
        pass

    n = len(results)
    ok = all(f for f in flags) and n == len(flags)
    return ok, n, results


def main(argv: Optional[list[str]] = None) -> int:
    """Point d'entrée CLI : python -m kernel.selftest."""
    ok, n, _ = run_boot_checks(verbose=True)
    print("")
    if ok:
        print(f"KERNEL SELFTEST: OK ({n} checks)")
        return 0
    print(f"KERNEL SELFTEST: FAIL ({n} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
