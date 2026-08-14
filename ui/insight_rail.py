"""Colonne droite persistante — modèles prédéfinis + métriques système."""
from __future__ import annotations

import json
import subprocess
import threading
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.request import urlopen

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from core.models_config import HERMES_MODEL, list_profile_status, model_is_available
from ui.card_styles import C_ERR, C_MUTED, C_OK, shell_qss, sync_from_theme
from ui.dpi import fluid_bounds
from ui.status_column import MetricRow, _safe_call
from ui.ui_typography import chrome_font

try:
    from core.monitoring import MONITOR_HOST, MONITOR_PORT
except Exception:
    from os import environ

    MONITOR_HOST = environ.get("GAIA_MONITOR_HOST", "127.0.0.1")
    MONITOR_PORT = int(environ.get("GAIA_MONITOR_PORT", "5500"))


class ModelStatusRow(QWidget):
    """Ligne modèle avec pastille verte (actif) ou rouge (inactif)."""

    def __init__(self, label: str, model_id: str, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 2, 0, 2)
        lay.setSpacing(8)
        self._dot = QLabel("●")
        self._dot.setFixedWidth(14)
        self._dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._name = QLabel(label)
        self._name.setStyleSheet(f"color: inherit; font-size: 11px;")
        self._name.setWordWrap(True)
        self._id = QLabel(model_id)
        self._id.setStyleSheet(f"color:{C_MUTED}; font-size: 9px;")
        self._id.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._id.setWordWrap(True)
        text_col = QVBoxLayout()
        text_col.setContentsMargins(0, 0, 0, 0)
        text_col.setSpacing(0)
        text_col.addWidget(self._name)
        lay.addWidget(self._dot)
        lay.addLayout(text_col, 1)
        lay.addWidget(self._id, 1)
        self.set_active(False)

    def set_active(self, active: bool) -> None:
        color = C_OK if active else C_ERR
        self._dot.setStyleSheet(f"color:{color}; font-size: 11px;")
        self._name.setStyleSheet(
            f"color:{'inherit' if active else C_MUTED}; font-size: 11px;"
        )


class InsightRail(QFrame):
    """Rail droit pleine hauteur — profils modèles + VRAM/RAM/CPU/GPU/NPU."""

    WIDTH = 252
    model_selected = pyqtSignal(str)
    _models_ready = pyqtSignal(object)
    _metrics_ready = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("insight_rail")
        min_w, max_w = fluid_bounds(self.WIDTH)
        self.setMinimumWidth(min_w)
        self.setMaximumWidth(max_w)
        self.setFixedWidth(self.WIDTH)
        self._model_rows: dict[str, ModelStatusRow] = {}
        self._models_ready.connect(self._apply_models)
        self._metrics_ready.connect(self._apply_metrics)
        self._build_ui()
        self._refresh_models_sync()
        self._start_timers()
        QTimer.singleShot(200, self.refresh_all)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(10)

        models_title = QLabel("MODÈLES")
        models_title.setObjectName("section_title")
        from PyQt6.QtGui import QFont
        models_title.setFont(chrome_font(9, weight=QFont.Weight.DemiBold))
        outer.addWidget(models_title)

        self._models_host = QWidget()
        models_lay = QVBoxLayout(self._models_host)
        models_lay.setContentsMargins(0, 0, 0, 0)
        models_lay.setSpacing(4)
        outer.addWidget(self._models_host)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setObjectName("insight_sep")
        outer.addWidget(sep)

        metrics_title = QLabel("RESSOURCES")
        metrics_title.setObjectName("section_title")
        outer.addWidget(metrics_title)

        self._vram_row = MetricRow("🎞", "VRAM")
        self._ram_row = MetricRow("🧠", "RAM")
        self._cpu_row = MetricRow("⚡", "CPU")
        self._gpu_row = MetricRow("🎮", "GPU")
        self._npu_row = MetricRow("🧩", "NPU")
        for row in (
            self._vram_row,
            self._ram_row,
            self._cpu_row,
            self._gpu_row,
            self._npu_row,
        ):
            outer.addWidget(row)

        outer.addStretch(1)

        self._updated = QLabel("…")
        self._updated.setStyleSheet(f"color:{C_MUTED}; font-size: 9px;")
        self._updated.setAlignment(Qt.AlignmentFlag.AlignRight)
        outer.addWidget(self._updated)

    def apply_theme(self, panel: str, line: str) -> None:
        sync_from_theme()
        self.setStyleSheet(shell_qss(panel, line, border_side="left"))

    def _start_timers(self) -> None:
        self._t_models = QTimer(self)
        self._t_models.timeout.connect(self._poll_models)
        self._t_models.start(12000)

        self._t_metrics = QTimer(self)
        self._t_metrics.timeout.connect(self._poll_metrics)
        self._t_metrics.start(5000)

        self._poll_models()

    def stop_timers(self) -> None:
        for name in ("_t_models", "_t_metrics"):
            t = getattr(self, name, None)
            if t is not None:
                t.stop()

    def refresh_all(self) -> None:
        self._poll_models()
        self._poll_metrics()

    def _gui_apply_metrics(self, data: dict) -> None:
        try:
            import sip

            if sip.isdeleted(self):
                return
            self._metrics_ready.emit(data)
        except Exception:
            pass

    def _run_bg(self, work: Callable[[], None]) -> None:
        threading.Thread(target=work, daemon=True).start()

    def _refresh_models_sync(self) -> None:
        profiles = list_profile_status()
        extras = [{
            "profile": "hermes",
            "label": "Hermes (Online)",
            "model_id": HERMES_MODEL,
            "active": model_is_available(HERMES_MODEL),
        }]
        self._apply_models(profiles + extras)

    def _poll_models(self) -> None:
        def work():
            profiles = list_profile_status()
            extras = [{
                "profile": "hermes",
                "label": "Hermes (Online)",
                "model_id": HERMES_MODEL,
                "active": model_is_available(HERMES_MODEL),
            }]
            self._models_ready.emit(profiles + extras)

        self._run_bg(work)

    def _poll_metrics(self) -> None:
        def work():
            self._gui_apply_metrics(self._collect_metrics())

        self._run_bg(work)

    def _apply_models(self, items: list[dict]) -> None:
        seen: set[str] = set()
        for item in items:
            key = item.get("profile") or item.get("model_id", "")
            if key in seen:
                continue
            seen.add(key)
            row = self._model_rows.get(key)
            if row is None:
                row = ModelStatusRow(item.get("label", key), item.get("model_id", ""))
                self._model_rows[key] = row
                self._models_host.layout().addWidget(row)
            else:
                row._name.setText(item.get("label", key))
                row._id.setText(item.get("model_id", ""))
            row.set_active(bool(item.get("active")))

    def _apply_metrics(self, data: dict) -> None:
        self._vram_row.set_value(data.get("vram"), extra="N/A" if data.get("vram") is None else "")
        self._ram_row.set_value(data.get("ram"))
        self._cpu_row.set_value(data.get("cpu"))
        self._gpu_row.set_value(data.get("gpu"), extra="N/A" if data.get("gpu") is None else "")
        npu = data.get("npu")
        self._npu_row.set_value(npu, extra="N/A" if npu is None else "")
        from datetime import datetime

        self._updated.setText(f"Maj {datetime.now().strftime('%H:%M:%S')}")

    def _collect_metrics(self) -> dict:
        data = self._collect_from_monitoring()
        if data.get("cpu") is not None or data.get("ram") is not None:
            return data
        return self._collect_local_metrics()

    def _collect_from_monitoring(self) -> dict:
        out: dict[str, Optional[int]] = {
            "vram": None,
            "ram": None,
            "cpu": None,
            "gpu": None,
            "npu": None,
        }
        try:
            with urlopen(
                f"http://{MONITOR_HOST}:{MONITOR_PORT}/metrics/json", timeout=2
            ) as resp:
                m = json.loads(resp.read().decode("utf-8"))
            out["cpu"] = _pct(m.get("cpu_percent"))
            out["ram"] = _pct(m.get("ram_percent"))
            out["gpu"] = _pct(m.get("gpu_util"))
            out["vram"] = _pct(m.get("gpu_mem_percent"))
            out["npu"] = _pct(m.get("npu_percent"))
            if out["npu"] is None:
                out["npu"] = _collect_npu_percent()
            return out
        except Exception:
            return out

    def _collect_local_metrics(self) -> dict:
        cpu_pct = ram_pct = gpu_pct = vram_pct = npu_pct = None

        diag = _safe_call(
            lambda: __import__("modules.hardware_diag", fromlist=["diagnose"]).diagnose()
        )
        if isinstance(diag, dict):
            cpu = diag.get("cpu") or {}
            ram = diag.get("ram") or {}
            cpu_pct = cpu.get("percent")
            ram_pct = ram.get("percent")

        if cpu_pct is None:
            cpu_pct = _safe_call(self._cpu_fallback)

        try:
            out = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=utilization.gpu,memory.used,memory.total",
                    "--format=csv,noheader,nounits",
                ],
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                text=True,
                timeout=2,
            )
            if out.returncode == 0 and out.stdout.strip():
                parts = [p.strip() for p in out.stdout.strip().split("\n")[0].split(",")]
                if parts and parts[0].isdigit():
                    gpu_pct = int(parts[0])
                if len(parts) >= 3:
                    used, total = float(parts[1]), float(parts[2])
                    if total > 0:
                        vram_pct = int(100 * used / total)
        except Exception:
            pass

        npu_pct = _collect_npu_percent()

        return {
            "cpu": int(cpu_pct) if cpu_pct is not None else None,
            "ram": int(ram_pct) if ram_pct is not None else None,
            "gpu": int(gpu_pct) if gpu_pct is not None else None,
            "vram": int(vram_pct) if vram_pct is not None else None,
            "npu": int(npu_pct) if npu_pct is not None else None,
        }

    def _cpu_fallback(self) -> Optional[int]:
        try:
            import os

            load = os.getloadavg()[0]
            cores = os.cpu_count() or 1
            return min(100, int(100 * load / cores))
        except Exception:
            return None


def _pct(value: Any) -> Optional[int]:
    if value is None:
        return None
    try:
        return max(0, min(100, int(float(value))))
    except (TypeError, ValueError):
        return None


def _collect_npu_percent() -> Optional[int]:
    """Détection NPU Intel (Linux sysfs) — None si absent."""
    for base in Path("/sys/class").glob("accel_intel_npu*"):
        util = base / "device" / "utilization"
        if util.is_file():
            try:
                raw = util.read_text(encoding="utf-8").strip()
                return _pct(raw)
            except Exception:
                return 0
        if base.exists():
            return 0
    for base in Path("/sys/class").glob("accel_*"):
        name = base.name.lower()
        if "npu" not in name:
            continue
        util = base / "device" / "utilization"
        if util.is_file():
            try:
                return _pct(util.read_text(encoding="utf-8").strip())
            except Exception:
                return 0
    return None
