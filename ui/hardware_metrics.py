"""ui/hardware_metrics.py — Collecte métriques GPU/NPU/CPU/RAM."""
from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from ui.status_column import _safe_call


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
                freq_mhz = raw // 1000 if raw > 10000 else raw
            break
    return NpuInfo(percent=percent, freq_mhz=freq_mhz)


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


def _collect_npu_percent() -> Optional[int]:
    return _collect_npu_info().percent


def _collect_gpu_metrics() -> tuple[Optional[int], Optional[int]]:
    """Renvoie (gpu_util_pct, vram_pct) best-effort, cross-plateforme."""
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

    # 2) Windows : PDH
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
            used = sum(v[1] for v in used_arr[4]) if used_arr[4] else 0
            limit = sum(v[1] for v in used_arr[5]) if used_arr[5] else 0
            if limit > 0:
                return min(100, int(100 * used / limit))
        finally:
            win32pdh.CloseQuery(q)
    except Exception:
        pass
    return None


def _cpu_fallback() -> Optional[int]:
    try:
        import psutil
        return int(psutil.cpu_percent(interval=0.2))
    except Exception:
        return None


def collect_local_metrics() -> dict:
    """Collecte les métriques locales (CPU, RAM, GPU, VRAM, NPU)."""
    cpu_pct = ram_pct = gpu_pct = vram_pct = None

    try:
        import psutil
        cpu_pct = int(psutil.cpu_percent(interval=0.2))
        ram_pct = int(psutil.virtual_memory().percent)
    except Exception:
        pass

    if cpu_pct is None:
        cpu_pct = _safe_call(_cpu_fallback)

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
