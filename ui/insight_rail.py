"""Colonne droite persistante — modèles prédéfinis + métriques système."""
from __future__ import annotations

import json
import os
import subprocess
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.request import urlopen

from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QRectF, pyqtSlot
from PyQt6.QtGui import QFont, QPainter
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from core.models_config import HERMES_MODEL, list_profile_status, model_is_available
from ui.card_styles import C_ERR, C_MUTED, C_OK, shell_qss, sync_from_theme
from ui.dpi import fluid_bounds
from ui.hardware_gauge import NpuMonitorCard
from ui.status_column import MetricRow, _safe_call
from ui.ui_typography import chrome_font

try:
    from core.monitoring import MONITOR_HOST, MONITOR_PORT
except Exception:
    from os import environ

    MONITOR_HOST = environ.get("GAIA_MONITOR_HOST", "127.0.0.1")
    MONITOR_PORT = int(environ.get("GAIA_MONITOR_PORT", "5500"))


class ModelStatusRow(QFrame):
    """Ligne modèle avec pastille verte (actif) ou rouge (inactif)."""

    def __init__(self, label: str, model_id: str, parent=None):
        super().__init__(parent)
        self.setObjectName("model_status_card")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(8, 5, 8, 5)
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
        self.setProperty("active", active)
        self.style().unpolish(self)
        self.style().polish(self)
        self._dot.setStyleSheet(f"color:{color}; font-size: 11px;")
        self._name.setStyleSheet(
            f"color:{'inherit' if active else C_MUTED}; font-size: 11px; font-weight:{'600' if active else '400'};"
        )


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

        models_title = QLabel("◆  MODÈLES")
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
        for row in (
            self._vram_row,
            self._ram_row,
            self._cpu_row,
            self._gpu_row,
        ):
            outer.addWidget(row)

        outer.addStretch(1)

        self._updated = QLabel("…")
        self._updated.setStyleSheet(f"color:{C_MUTED}; font-size: 9px;")
        self._updated.setAlignment(Qt.AlignmentFlag.AlignRight)
        outer.addWidget(self._updated)

    def paintEvent(self, event) -> None:  # noqa: N802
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
        """Accent ambre du thème — jauge NPU."""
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
        """Applique les métriques dans le thread GUI (même si appelé d'un thread
        de fond). Le collecteur tourne dans un threading.Thread daemon ; on
        marshale via QMetaObject.invokeMethod(QueuedConnection) -> l'event loop
        GUI traite _apply_metrics_gui. Sans ca, le signal/singleShot emis hors
        du thread GUI ne livre pas et les row restent a '—'.
        """
        from PyQt6.QtCore import QMetaObject, Qt, Q_ARG

        try:
            QMetaObject.invokeMethod(
                self, "_apply_metrics_gui", Qt.ConnectionType.QueuedConnection,
                Q_ARG(object, data),
            )
        except Exception:
            # Repli synchrone (risque blocage minime, mais garantit l'affichage)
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
            try:
                import sip

                if sip.isdeleted(self):
                    return
                self._models_ready.emit(profiles + extras)
            except Exception:
                pass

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
        # Monitor d'abord (si le kernel tourne), puis on comble les trous None
        # avec les metriques locales (psutil/win32pdh) pour garantir un affichage
        # live meme si le monitor est indisponible ou partiel.
        data = self._collect_from_monitoring()
        local = self._collect_local_metrics()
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

    def _collect_local_metrics(self) -> dict:
        cpu_pct = ram_pct = gpu_pct = vram_pct = None

        # CPU / RAM : psutil direct (cross-plateforme, marche sous Windows).
        try:
            import psutil

            cpu_pct = int(psutil.cpu_percent(interval=0.2))
            ram_pct = int(psutil.virtual_memory().percent)
        except Exception:
            pass

        # Fallback CPU si psutil absent (cross-plateforme, pas getloadavg Unix-only)
        if cpu_pct is None:
            cpu_pct = _safe_call(self._cpu_fallback)

        # GPU / VRAM : nvidia-smi (NVIDIA) sinon win32pdh (Windows) sinon None.
        gpu_pct, vram_pct = _collect_gpu_metrics()
        npu_info = _collect_npu_info()

        return {
            "cpu": int(cpu_pct) if cpu_pct is not None else None,
            "ram": int(ram_pct) if ram_pct is not None else None,
            "gpu": int(gpu_pct) if gpu_pct is not None else None,
            "vram": int(vram_pct) if vram_pct is not None else None,
            "npu": npu_info.percent,
            "npu_freq_mhz": npu_info.freq_mhz,
            "npu_info": {
                "percent": npu_info.percent,
                "freq_mhz": npu_info.freq_mhz,
            },
        }

    def _cpu_fallback(self) -> Optional[int]:
        # Cross-plateforme : psutil deja tente ailleurs ; ici on evite
        # os.getloadavg (Unix-only -> AttributeError sous Windows).
        try:
            import psutil

            return int(psutil.cpu_percent(interval=0.2))
        except Exception:
            return None


def _pct(value: Any) -> Optional[int]:
    if value is None:
        return None
    try:
        return max(0, min(100, int(float(value))))
    except (TypeError, ValueError):
        return None


def _mhz(value: Any) -> Optional[int]:
    if value is None:
        return None
    try:
        return max(0, int(float(value)))
    except (TypeError, ValueError):
        return None


@dataclass
class NpuInfo:
    percent: Optional[int] = None
    freq_mhz: Optional[int] = None


def _read_int_file(path: Path) -> Optional[int]:
    try:
        raw = path.read_text(encoding="utf-8").strip()
        return int(float(raw))
    except Exception:
        return None


def _collect_npu_info() -> NpuInfo:
    """Détection NPU Intel (Linux sysfs) — utilisation % et fréquence MHz."""
    freq_candidates = ("gt_freq", "cur_freq", "current_freq", "npu_freq", "frequency")
    util_candidates = ("utilization", "npu_utilization", "busy")

    for base in Path("/sys/class").glob("accel_intel_npu*"):
        info = _npu_info_from_sysfs(base, util_candidates, freq_candidates)
        if info.percent is not None or info.freq_mhz is not None:
            return info
        if base.exists():
            return NpuInfo(percent=0, freq_mhz=None)

    for base in Path("/sys/class").glob("accel_*"):
        if "npu" not in base.name.lower():
            continue
        info = _npu_info_from_sysfs(base, util_candidates, freq_candidates)
        if info.percent is not None or info.freq_mhz is not None:
            return info

    return NpuInfo()


def _npu_info_from_sysfs(
    base: Path,
    util_candidates: tuple[str, ...],
    freq_candidates: tuple[str, ...],
) -> NpuInfo:
    device = base / "device"
    percent = None
    freq_mhz = None
    for name in util_candidates:
        path = device / name
        if path.is_file():
            percent = _pct(_read_int_file(path))
            break
    for name in freq_candidates:
        path = device / name
        if path.is_file():
            raw = _read_int_file(path)
            if raw is not None:
                # Certains drivers exposent kHz
                freq_mhz = raw // 1000 if raw > 10000 else raw
            break
    return NpuInfo(percent=percent, freq_mhz=freq_mhz)


def _collect_npu_percent() -> Optional[int]:
    return _collect_npu_info().percent


def _collect_gpu_metrics() -> tuple[Optional[int], Optional[int]]:
    """Renvoie (gpu_util_pct, vram_pct) best-effort, cross-plateforme.

    NVIDIA : nvidia-smi. Windows : PDH (\\GPU Engine\\Utilization Percentage agrege,
    \\GPU Adapter Memory\\Local Usage). Defaut : (None, None) -> l'UI affiche 'N/A'.
    """
    # 1) NVIDIA (nvidia-smi)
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
            gpu = int(parts[0]) if parts and parts[0].isdigit() else None
            vram = None
            if len(parts) >= 3:
                used, total = float(parts[1]), float(parts[2])
                vram = int(100 * used / total) if total > 0 else None
            return gpu, vram
    except Exception:
        pass

    # 2) Windows : PDH (GPU perf counters souvent absents -> on degrade en N/A)
    if os.name == "nt":
        try:
            import win32pdh

            gpu_util = _pdh_gpu_utilization(win32pdh)
            vram_pct = _pdh_gpu_memory(win32pdh)
            if gpu_util is not None or vram_pct is not None:
                return gpu_util, vram_pct
        except Exception:
            pass

    return None, None


def _pdh_gpu_utilization(win32pdh) -> Optional[int]:
    """Agrège \\GPU Engine(*)\\Utilization Percentage via PDH."""
    try:
        q = win32pdh.OpenQuery()
        try:
            win32pdh.AddCounter(q, r"\GPU Engine(*)\Utilization Percentage")
            win32pdh.CollectQueryData(q)
            _, _, _, _, vals = win32pdh.GetFormattedCounterArray(
                q, win32pdh.PDH_FMT_DOUBLE
            )
            if vals:
                total = sum(v[1] for v in vals)
                return min(100, int(round(total)))
        finally:
            win32pdh.CloseQuery(q)
    except Exception:
        pass
    return None


def _pdh_gpu_memory(win32pdh) -> Optional[int]:
    """\\GPU Adapter Memory(*)\\Local Usage (octets) vs DedicatedLimit."""
    try:
        q = win32pdh.OpenQuery()
        try:
            win32pdh.AddCounter(q, r"\GPU Adapter Memory(*)\Local Usage")
            win32pdh.AddCounter(q, r"\GPU Adapter Memory(*)\Dedicated Limit")
            win32pdh.CollectQueryData(q)
            used_arr = win32pdh.GetFormattedCounterArray(q, win32pdh.PDH_FMT_LARGE)
            # used_arr[1] = premier compteur (Local Usage), valeurs en octets
            used = sum(v[1] for v in used_arr[4]) if used_arr[4] else 0
            limit = sum(v[1] for v in used_arr[5]) if used_arr[5] else 0
            if limit > 0:
                return min(100, int(100 * used / limit))
        finally:
            win32pdh.CloseQuery(q)
    except Exception:
        pass
    return None
