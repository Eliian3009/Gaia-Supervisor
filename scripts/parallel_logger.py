"""ParallelLogger — thread-safe logger for Gaia-Opal audit trail.

Features:
- log(level, msg, source) with levels INFO/ERROR/DEBUG
- Convenience methods: info(), error(), debug()
- crash_handler() installs sys.excepthook for uncaught exceptions
- Log file: logs/gaia_audit_TIMESTAMP.log (one per session)
- Flush after every write (crash-safe)
- Thread-safe via threading.Lock
"""
from __future__ import annotations

import os
import sys
import threading
import traceback
from datetime import datetime
from pathlib import Path

# Gaia root detection
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def _logs_dir() -> Path:
    """Return (and create) the logs directory under GAIA_BASE."""
    env_base = os.environ.get("GAIA_BASE") or os.environ.get("GAIA_BASE_DIR")
    if env_base:
        base = Path(env_base)
    else:
        base = ROOT
    d = base / "logs"
    d.mkdir(parents=True, exist_ok=True)
    return d


class ParallelLogger:
    """Thread-safe logger writing to logs/gaia_audit_TIMESTAMP.log.

    Usage:
        logger = ParallelLogger()
        logger.info("App started", source="main")
        logger.error("Tool failed", source="call_tool")
        logger.install_crash_handler()  # catches uncaught exceptions
    """

    LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

    def __init__(self, name: str = "gaia_audit") -> None:
        self.name = name
        self._lock = threading.Lock()
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._log_path = _logs_dir() / f"{name}_{ts}.log"
        self._file = open(self._log_path, "a", encoding="utf-8")
        self._write_line(f"=== ParallelLogger started at {datetime.now().isoformat(timespec='seconds')} ===")

    @property
    def log_path(self) -> Path:
        """Return the path to the current log file."""
        return self._log_path

    def _write_line(self, line: str) -> None:
        """Write a line and flush immediately (crash-safe)."""
        with self._lock:
            self._file.write(line + "\n")
            self._file.flush()

    def _format(self, level: str, msg: str, source: str = "") -> str:
        ts = datetime.now().isoformat(timespec="milliseconds")
        src = f"[{source}]" if source else ""
        return f"{ts} {level:<8} {src} {msg}"

    def log(self, level: str, msg: str, source: str = "") -> None:
        """Log a message with the given level and optional source."""
        level = level.upper() if level else "INFO"
        if level not in self.LEVELS:
            level = "INFO"
        self._write_line(self._format(level, msg, source))

    def info(self, msg: str, source: str = "") -> None:
        """Log an INFO message."""
        self.log("INFO", msg, source)

    def error(self, msg: str, source: str = "") -> None:
        """Log an ERROR message."""
        self.log("ERROR", msg, source)

    def debug(self, msg: str, source: str = "") -> None:
        """Log a DEBUG message."""
        self.log("DEBUG", msg, source)

    def warning(self, msg: str, source: str = "") -> None:
        """Log a WARNING message."""
        self.log("WARNING", msg, source)

    def critical(self, msg: str, source: str = "") -> None:
        """Log a CRITICAL message."""
        self.log("CRITICAL", msg, source)

    def crash_handler(self, exc_type, exc_value, exc_tb) -> None:
        """sys.excepthook handler — logs uncaught exceptions."""
        if issubclass(exc_type, KeyboardInterrupt):
            # Don't log KeyboardInterrupt, let default handler work
            sys.__excepthook__(exc_type, exc_value, exc_tb)
            return
        tb_lines = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        self._write_line(self._format("CRITICAL", f"Uncaught exception: {exc_type.__name__}: {exc_value}", source="crash"))
        for line in tb_lines.strip().splitlines():
            self._write_line(f"  {line}")

    def install_crash_handler(self) -> None:
        """Install this logger's crash_handler as sys.excepthook."""
        sys.excepthook = self.crash_handler  # type: ignore[assignment]

    def close(self) -> None:
        """Close the log file."""
        try:
            self._write_line(f"=== ParallelLogger closed at {datetime.now().isoformat(timespec='seconds')} ===")
            self._file.close()
        except Exception:
            pass

    def __del__(self) -> None:
        try:
            self._file.close()
        except Exception:
            pass


# Module-level singleton (lazy)
_logger: ParallelLogger | None = None


def get_logger() -> ParallelLogger:
    """Return the module-level ParallelLogger singleton."""
    global _logger
    if _logger is None:
        _logger = ParallelLogger()
    return _logger
