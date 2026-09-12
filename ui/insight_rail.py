"""Colonne droite persistante — modèles prédéfinis + métriques système."""
from __future__ import annotations

import json
import threading
from typing import Any, Callable, Optional
from urllib.request import urlopen

from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QRectF, pyqtSlot
from PyQt6.QtGui import QFont, QPainter
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from core.models_config import HERMES_MODEL, list_profile_status, model_is_available
from ui.color_constants import C_MUTED
from ui.card_styles import shell_qss, sync_from_theme
from ui.dpi import fluid_bounds
from ui.hardware_metrics import (
    _collect_gpu_metrics,
    _collect_npu_info,
    _cpu_fallback,
    _pct,
    collect_local_metrics,
)
from ui.hardware_gauge import NpuMonitorCard
from ui.model_status_row import ModelStatusRow
from ui.status_column import MetricRow, _safe_call
from ui.ui_typography import chrome_font

try:
    from core.monitoring import MONITOR_HOST, MONITOR_PORT
except Exception:
    from os import environ

    MONITOR_HOST = environ.get("GAIA_MONITOR_HOST", "127.0.0.1")
    MONITOR_PORT = int(environ.get("GAIA_MONITOR_PORT", "5500"))


class InsightRail(QFrame):
    """Rail droit pleine hauteur — profils modèles + VRAM/RAM/CPU/GPU/NPU."""

    WIDTH = 272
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
        self._skin_accent: str | None = None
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

        live_title = QLabel("◆  ÉTAT LIVE")
        live_title.setObjectName("section_title")
        live_title.setFont(chrome_font(9, weight=QFont.Weight.DemiBold))
        outer.addWidget(live_title)
        self._live_host = QWidget()
        self._live_layout = QVBoxLayout(self._live_host)
        self._live_layout.setContentsMargins(0, 0, 0, 0)
        self._live_layout.setSpacing(2)
        outer.addWidget(self._live_host)
        self._live_rows: dict[str, QLabel] = {}

        models_title = QLabel("◆  MODÈLES")
        models_title.setObjectName("section_title")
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

        metrics_title = QLabel("◆  HARDWARE MONITORING")
        metrics_title.setObjectName("section_title")
        metrics_title.setFont(chrome_font(9, weight=QFont.Weight.DemiBold))
        outer.addWidget(metrics_title)

        self._npu_card = NpuMonitorCard()
        outer.addWidget(self._npu_card)

        self._vram_row = MetricRow("🎞", "VRAM")
        self._ram_row = MetricRow("🧠", "RAM")
        self._cpu_row = MetricRow("⚡", "CPU")
        self._gpu_row = MetricRow("🎮", "GPU")
        for row in (self._vram_row, self._ram_row, self._cpu_row, self._gpu_row):
            outer.addWidget(row)

        outer.addStretch(1)

        self._updated = QLabel("…")
        self._updated.setStyleSheet(f"color:{C_MUTED}; font-size: 9px;")
        self._updated.setAlignment(Qt.AlignmentFlag.AlignRight)
        outer.addWidget(self._updated)

    def paintEvent(self, event) -> None:
        from ui.ambient_paint import paint_insight_rail_bg

        painter = QPainter(self)
        paint_insight_rail_bg(painter, QRectF(self.rect()))
        painter.end()
        super().paintEvent(event)

    def apply_theme(self, panel: str, line: str) -> None:
        from ui.minimal_qss import insight_rail_qss
        from ui.themes import get_t

        sync_from_theme()
        t = get_t()
        qss = shell_qss(panel, line, border_side="left") + insight_rail_qss(t)
        self.setStyleSheet(qss)
        if self._skin_accent:
            self._npu_card.set_accent(self._skin_accent)

    def set_skin_accent(self, accent: str) -> None:
        self._skin_accent = accent
        self._npu_card.set_accent(accent)
        from ui.themes import get_t

        t = get_t()
        self.apply_theme(t["panel"], t["line"])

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
        from PyQt6.QtCore import QMetaObject, Qt, Q_ARG

        try:
            QMetaObject.invokeMethod(
                self, "_apply_metrics_gui", Qt.ConnectionType.QueuedConnection,
                Q_ARG(object, data),
            )
        except Exception:
            try:
                self._apply_metrics_gui(data)
            except Exception:
                pass

    @pyqtSlot(object)
    def _apply_metrics_gui(self, data: dict) -> None:
        try:
            import sip

            if sip.isdeleted(self):
                return
        except Exception:
            pass
        self._apply_metrics(data)

    def _run_bg(self, work: Callable[[], None]) -> None:
        threading.Thread(target=work, daemon=True).start()

    def _refresh_models_sync(self) -> None:
        self._refresh_live()
        profiles = list_profile_status()
        extras = [{
            "profile": "hermes",
            "label": "Hermes (Online)",
            "model_id": HERMES_MODEL,
            "active": model_is_available(HERMES_MODEL),
        }]
        self._apply_models(profiles + extras)

    def _refresh_live(self) -> None:
        try:
            from core.live_status import live_services

            services = live_services()
        except Exception:
            services = [{
                "name": "Ollama",
                "ok": False,
                "label": "Hors ligne",
                "error": "sonde indisponible",
            }]
        for svc in services:
            name = svc.get("name", "?")
            row = self._live_rows.get(name)
            if row is None:
                row = QLabel()
                row.setStyleSheet(f"color:{C_MUTED}; font-size: 11px;")
                self._live_rows[name] = row
                self._live_layout.addWidget(row)
            ok = svc.get("ok") is True
            mark = "●" if ok else "○"
            label = svc.get("label") or ("En ligne" if ok else "Hors ligne")
            if name == "Ollama" and not ok:
                label = "Hors ligne"
            row.setText(f"{mark}  {name}  —  {label}")
            if svc.get("error"):
                row.setToolTip(str(svc["error"]))

    def _poll_models(self) -> None:
        def work():
            profiles = list_profile_status()
            extras = [{
                "profile": "hermes",
                "label": "Hermes (Online)",
                "model_id": HERMES_MODEL,
                "active": model_is_available(HERMES_MODEL),
            }]
            try:
                import sip

                if sip.isdeleted(self):
                    return
                self._models_ready.emit(profiles + extras)
            except Exception:
                pass

        self._refresh_live()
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
        npu_info = data.get("npu_info") or {}
        if npu is None and isinstance(npu_info, dict):
            npu = npu_info.get("percent")
        freq = data.get("npu_freq_mhz")
        if freq is None and isinstance(npu_info, dict):
            freq = npu_info.get("freq_mhz")
        self._npu_card.set_values(npu, freq)
        from datetime import datetime

        self._updated.setText(f"Maj {datetime.now().strftime('%H:%M:%S')}")

    def _collect_metrics(self) -> dict:
        data = self._collect_from_monitoring()
        local = collect_local_metrics()
        merged = dict(local)
        for key in ("vram", "ram", "cpu", "gpu", "npu", "npu_freq_mhz"):
            if data.get(key) is not None:
                merged[key] = data.get(key)
        merged["npu_info"] = local.get("npu_info") or {}
        return merged

    def _collect_from_monitoring(self) -> dict:
        out: dict[str, Any] = {
            "vram": None,
            "ram": None,
            "cpu": None,
            "gpu": None,
            "npu": None,
            "npu_freq_mhz": None,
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
            out["npu_freq_mhz"] = _mhz(m.get("npu_freq_mhz"))
            npu_info = _collect_npu_info()
            if out["npu"] is None:
                out["npu"] = npu_info.percent
            if out["npu_freq_mhz"] is None:
                out["npu_freq_mhz"] = npu_info.freq_mhz
            out["npu_info"] = {
                "percent": out["npu"],
                "freq_mhz": out["npu_freq_mhz"],
            }
            return out
        except Exception:
            return out


def _mhz(value: Any) -> Optional[int]:
    if value is None:
        return None
    try:
        return max(0, int(float(value)))
    except (TypeError, ValueError):
        return None
