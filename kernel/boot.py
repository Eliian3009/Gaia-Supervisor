"""
kernel/boot.py — Séquence de boot Gaia-OS.
Point d'entrée pour les scripts externes (os.py, supervisor.py).
"""

import json
import logging
import threading
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent

# Configuration du logger (Volume 8 : unifié via core.logger → gaia.log JSON)
try:
    from core.logger import get_logger
except Exception:  # défensif : jamais d'ImportError au chargement du module
    def get_logger(name: str) -> logging.Logger:
        return logging.getLogger(f"gaia.{name}")

logger = get_logger("boot")

# ── Volume 1 : journal de boot horodaté (boot.log) ──────────────────────────
_BOOT_LOG_HANDLER = None


def _boot_log_path(root: Path) -> Path:
    """Chemin du journal de boot — TOUJOURS via la config (zéro chemin en dur)."""
    try:
        from core.gaia_common import PATHS, cfg
        base_logs = cfg("base_logs") or PATHS.get("logs")
        if base_logs:
            return Path(base_logs) / "boot.log"
    except Exception:
        pass
    return Path(root) / "logs" / "boot.log"


def _init_boot_logger(root: Path) -> None:
    """Attache un FileHandler sur le logger gaia.boot (idempotent)."""
    global _BOOT_LOG_HANDLER
    try:
        path = _boot_log_path(root)
        path.parent.mkdir(parents=True, exist_ok=True)
        if _BOOT_LOG_HANDLER is None:
            fh = logging.FileHandler(path, encoding="utf-8")
            fh.setFormatter(logging.Formatter(
                "%(asctime)s [%(levelname)s] %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            ))
            logger.addHandler(fh)
            _BOOT_LOG_HANDLER = fh
    except Exception:
        pass  # le journal ne doit jamais faire échouer le boot


def _boot_log(msg: str, level: str = "INFO") -> None:
    """Écrit une ligne horodatée dans le journal de boot (toujours tolérant)."""
    try:
        getattr(logger, level.lower(), logger.info)(msg)
    except Exception:
        pass


# ── Volume 1 : verrou de boot (state/boot.lock) + reprise après crash ──────

def _pid_alive(pid: int) -> bool:
    """True si le pid existe. psutil si dispo, sinon os.kill(pid, 0)."""
    try:
        import psutil  # type: ignore
        return psutil.pid_exists(pid)
    except Exception:
        pass
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False
    except Exception:
        return True  # incertain → ne pas nettoyer (prudent)


def acquire_boot_lock(root: Path) -> dict:
    """Écrit state/boot.lock ; détecte et nettoie un verrou orphelin (crash).

    Retourne {"orphan_cleaned": bool, "old_pid": int|None, "pid": int, "path": str}.
    """
    state_dir = Path(root) / "state"
    lock = state_dir / "boot.lock"
    state_dir.mkdir(parents=True, exist_ok=True)
    info = {"orphan_cleaned": False, "old_pid": None, "pid": os.getpid(), "path": str(lock)}

    if lock.exists():
        try:
            data = json.loads(lock.read_text(encoding="utf-8"))
            old_pid = int(data.get("pid", -1))
            info["old_pid"] = old_pid
            if old_pid > 0 and not _pid_alive(old_pid):
                lock.unlink(missing_ok=True)
                info["orphan_cleaned"] = True
                _boot_log(
                    f"REPRISE : boot.lock orphelin (pid {old_pid} mort) nettoyé", level="WARN"
                )
            elif old_pid != os.getpid():
                _boot_log(
                    f"boot.lock détenu par un pid vivant ({old_pid}) — boot concurrent ?",
                    level="WARN",
                )
        except Exception as e:
            _boot_log(f"boot.lock illisible ({e}) — remplacé", level="WARN")
            lock.unlink(missing_ok=True)

    lock.write_text(
        json.dumps({"pid": os.getpid(), "ts": time.time(), "root": str(Path(root))}),
        encoding="utf-8",
    )
    return info


def release_boot_lock(root: Path) -> bool:
    """Libère state/boot.lock à l'arrêt propre (seulement si c'est notre pid)."""
    lock = Path(root) / "state" / "boot.lock"
    try:
        if lock.exists():
            data = json.loads(lock.read_text(encoding="utf-8"))
            if int(data.get("pid", -1)) == os.getpid():
                lock.unlink(missing_ok=True)
                _boot_log("boot.lock libéré (arrêt propre)")
                return True
    except Exception:
        pass
    return False


def ensure_syspath(root: Optional[Path] = None) -> None:
    """Injette les chemins indispensables dans sys.path.
    
    Les répertoires sont lus depuis la config si dispo, sinon fallback par défaut.
    """
    root = root or HERE.parent
    # Tentative de lecture depuis gaia_common (source unique de config)
    extra_dirs: List[str] = ["core", "modules", "kernel"]
    try:
        from core.gaia_common import cfg as _cfg
        dirs = _cfg("syspath_dirs", "")
        if isinstance(dirs, (list, tuple)) and dirs:
            extra_dirs = list(dirs)
    except Exception:
        # Config absente ou invalide : on garde les défauts
        pass

    for d_name in extra_dirs:
        d = str(root / d_name)
        if d not in sys.path:
            sys.path.insert(0, d)
            logger.debug("Ajouté au sys.path: %s", d)


def boot_os(
    root: Optional[str] = None,
    discover: bool = True,
    profile: str = "auto",
) -> Dict[str, Any]:
    """Point d'entrée unique pour démarrer Gaia-OS.
    
    Ordre d'init explicite (Volume 1) :
        1. CONFIG   — chargement de la config (gaia_common) AVANT tout service
        2. BUS      — reset du bus d'événements + du registre de services
        3. SERVICES — découverte + boot du kernel (init → mount → start)
        4. UI       — démarrée par l'appelant (os.py) après boot_os()

    Garde-fou (Volume 1) : si un service critique échoue 3× de suite,
    le kernel bascule en mode dégradé au lieu de faire échouer tout le boot.
    Reprise (Volume 1) : un state/boot.lock orphelin (processus mort) est
    nettoyé automatiquement et la reprise est journalisée.

    Args:
        root: Racine du projet (None = auto-détection depuis ce fichier).
        discover: Si True, découverte automatique des services.
        profile: Profil de déploiement (`auto`, `windows`, `minipc`, `tablet`,
            `mobile` ou `omarchy`). Les clients ne sont jamais inscrits comme
            nœuds canoniques.

    Returns:
        Dict avec clés: kernel, audit, root, profile, success, error, degraded,
        boot_log.
    """
    proj = Path(root) if root else HERE.parent
    resolved_profile = str(profile or "auto")
    # Volume 8 : logging unifié (JSON rotatif + console) — idempotent,
    # l'appel unique de os.py suffit, celui-ci couvre les autres entrées.
    try:
        from core.logger import setup_logging
        setup_logging()
    except Exception:
        pass
    _init_boot_logger(proj)
    _boot_log(f"=== Boot Gaia-OS démarré (pid={os.getpid()}, root={proj}) ===")

    # Injection des chemins AVANT les imports relatifs qui en dépendent
    ensure_syspath(proj)

    # ── 1. CONFIG : source unique, pré-chargée avant tout service ──
    try:
        from core.gaia_common import load_cfg
        load_cfg()
        _boot_log("Config chargée (gaia_common)")
    except Exception as e:
        _boot_log(f"Config indisponible ({e}) — défauts utilisés", level="WARN")

    # Le profil est une vue runtime : aucun fichier n'est réécrit au boot et les
    # clients/tablettes/Omarchy ne deviennent jamais des nœuds canoniques.
    try:
        from core.device_profiles import profile_overrides, resolve_profile
        from core.gaia_common import update_runtime_config

        resolved_profile = resolve_profile(profile)
        update_runtime_config(profile_overrides(resolved_profile))
        _boot_log(f"Profil appareil appliqué : {resolved_profile}")
    except Exception as e:
        _boot_log(f"Profil appareil invalide ({e})", level="ERROR")
        return {
            "kernel": None,
            "audit": {"clean": False, "failures": 1, "warnings": 0},
            "root": str(proj),
            "profile": resolved_profile,
            "success": False,
            "error": f"Device profile failed: {e}",
            "degraded": False,
            "boot_log": str(_boot_log_path(proj)),
        }

    # ── Volume 9 : validation de la config au boot (warnings/errors loggés) ──
    try:
        from core.gaia_common import validate_config
        for prob in validate_config():
            level = "ERROR" if prob.get("level") == "error" else "WARN"
            _boot_log(f"[config:{prob.get('key')}] {prob.get('message')}", level=level)
    except Exception as e:
        _boot_log(f"Validation config indisponible ({e})", level="WARN")

    # Imports locaux (après ensure_syspath pour éviter ModuleNotFoundError)
    try:
        from .kernel import Kernel
        from .eventbus import reset_bus, get_bus
        from .service import reset_registry, get_registry
        from .audit import Gaialyzer
    except ImportError as e:
        logger.exception("Import critique échoué")
        _boot_log(f"Import critique échoué: {e}", level="ERROR")
        return {
            "kernel": None,
            "audit": {"clean": False, "failures": 1, "warnings": 0},
            "root": str(proj),
            "profile": resolved_profile,
            "success": False,
            "error": f"ImportError: {e}",
            "degraded": False,
            "boot_log": str(_boot_log_path(proj)),
        }

    # ── 2. BUS : reset complet (évite les states résiduels) ──
    try:
        reset_bus()
        reset_registry()
        _boot_log("Bus + registre réinitialisés")
    except Exception as e:
        logger.warning("Reset bus/registry partiel: %s", e)

    # ── Reprise après crash : verrou de boot ──
    lock_info = acquire_boot_lock(proj)
    if lock_info.get("orphan_cleaned"):
        _boot_log(
            f"REPRISE DÉTECTÉE : boot.lock orphelin (pid {lock_info.get('old_pid')}) nettoyé",
            level="WARN",
        )

    # Audit de pré-boot
    # OPTIM: Gaialyzer prend ~20–30s — ne bloque plus le boot par défaut.
    # Force sync: GAIA_BOOT_AUDIT=1. Audit complet: python os.py audit
    audit_report = {"clean": True, "failures": 0, "warnings": 0, "deferred": True}
    _force_audit = (os.environ.get("GAIA_BOOT_AUDIT") or "").strip().lower() in (
        "1", "true", "yes", "on",
    )
    if _force_audit:
        audit_report = {"clean": False, "failures": 0, "warnings": 0, "deferred": False}
        try:
            g = Gaialyzer(str(proj))
            audit_ok = g.run()
            audit_report = {
                "clean": bool(audit_ok),
                "failures": len(getattr(g, "failures", [])),
                "warnings": len(getattr(g, "warnings", [])),
                "deferred": False,
            }
        except Exception as e:
            logger.exception("Audit pré-boot échoué")
            _boot_log(f"Audit pré-boot échoué: {e}", level="ERROR")
            audit_report = {
                "clean": False,
                "failures": 1,
                "warnings": 0,
                "error": str(e),
                "deferred": False,
            }
    else:
        def _audit_bg(root: str = str(proj)) -> None:
            try:
                g = Gaialyzer(root)
                ok = g.run()
                _boot_log(
                    f"Audit différé: clean={bool(ok)} "
                    f"fail={len(getattr(g, 'failures', []))} "
                    f"warn={len(getattr(g, 'warnings', []))}"
                )
            except Exception as e:
                _boot_log(f"Audit différé échoué: {e}", level="WARN")
        threading.Thread(target=_audit_bg, name="gaia-preboot-audit", daemon=True).start()
        _boot_log("Audit pré-boot différé (GAIA_BOOT_AUDIT=1 pour forcer sync)")

    # ── 3. SERVICES : boot du kernel (init → mount → start) avec garde-fou 3× ──
    kernel = None
    try:
        kernel = Kernel(root=str(proj))
        kernel.boot(discover=discover)
    except Exception as e:
        logger.exception("Boot kernel échoué")
        _boot_log(f"Boot kernel échoué: {e}", level="ERROR")
        return {
            "kernel": kernel,
            "audit": audit_report,
            "root": str(proj),
            "profile": resolved_profile,
            "success": False,
            "error": f"Kernel boot failed: {e}",
            "degraded": False,
            "boot_log": str(_boot_log_path(proj)),
        }

    degraded = bool(getattr(kernel, "state", None) == "degraded")
    _boot_log(f"Boot terminé — state={getattr(kernel, 'state', '?')}")

    # ── V140 : plugins tiers — après kernel, en arrière-plan (ne retarde pas READY) ──
    def _load_plugins_bg() -> None:
        try:
            from core.plugin_loader import discover, load
            found = discover()
            loaded_ok = []
            for plug in found:
                r = load(plug["name"])
                if r.get("ok"):
                    loaded_ok.append(plug["name"])
                else:
                    _boot_log(
                        f"[plugin:{plug['name']}] échec: {r.get('error')}",
                        level="WARN",
                    )
            if loaded_ok:
                _boot_log(f"Plugins chargés (bg): {', '.join(loaded_ok)}")
            else:
                _boot_log("Plugins: aucun chargé (bg)")
        except Exception as e:
            _boot_log(f"[plugins] indisponible ({e})", level="WARN")

    threading.Thread(
        target=_load_plugins_bg, name="gaia-plugins-bg", daemon=True
    ).start()

    return {
        "kernel": kernel,
        "audit": audit_report,
        "root": str(proj),
        "profile": resolved_profile,
        "success": True,
        "error": None,
        "degraded": degraded,
        "boot_log": str(_boot_log_path(proj)),
    }


def format_boot_report(result: Dict[str, Any]) -> str:
    """Formatte le rapport de boot pour la console (défensif)."""
    kernel = result.get("kernel")
    audit = result.get("audit", {})
    lines = []
    lines.append("═══ Gaia-OS Boot ═══")
    
    if audit.get("clean"):
        lines.append(f"  ✓ Audit: clean ({audit.get('failures', 0)} failures, {audit.get('warnings', 0)} warnings)")
    else:
        lines.append(f"  ⚠ Audit: {audit.get('failures', '?')} failures, {audit.get('warnings', '?')} warnings")
        if "error" in audit:
            lines.append(f"    Erreur: {audit['error']}")

    if kernel is None:
        lines.append("  ✗ Kernel: non initialisé")
        if result.get("error"):
            lines.append(f"    Erreur: {result['error']}")
        return "\n".join(lines)

    # État kernel
    state = getattr(kernel, "state", "unknown")
    lines.append(f"  ✓ Kernel: {state}")

    # Services
    registry = getattr(kernel, "registry", None)
    if registry is not None:
        try:
            all_services = registry.all() if hasattr(registry, "all") else []
            lines.append(f"  ✓ Services: {len(all_services)} enregistrés")
            
            resolve_order = registry.resolve_order() if hasattr(registry, "resolve_order") else []
            for name in resolve_order:
                svc = registry.get(name) if hasattr(registry, "get") else None
                if svc:
                    icon = "✓" if getattr(svc, "is_running", False) else " "
                    svc_state = getattr(getattr(svc, "state", None), "value", "unknown")
                    lines.append(f"    {icon} {name} [{svc_state}]")
        except Exception as e:
            logger.warning("Erreur lors du listage des services: %s", e)
            lines.append("  ⚠ Services: erreur de lecture")
    else:
        lines.append("  ✗ Registry: non disponible")

    # Uptime
    try:
        status = kernel.status() if hasattr(kernel, "status") else {}
        uptime = status.get("uptime", "?")
        lines.append(f"  ✓ Temps: {uptime}s")
    except Exception:
        lines.append("  ✓ Temps: ?")

    return "\n".join(lines)