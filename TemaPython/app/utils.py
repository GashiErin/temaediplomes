from __future__ import annotations

import io
import time
from dataclasses import dataclass
from typing import Callable, Dict, Optional, Tuple

import psutil


@dataclass
class PerfResult:
    library: str
    operation: str
    duration_ms: float
    peak_rss_mb: float
    extra: Dict[str, float] | None = None


def _get_process() -> psutil.Process:
    return psutil.Process()


def measure_performance(func: Callable[[], object], *, library: str, operation: str) -> Tuple[PerfResult, object]:
    process = _get_process()
    before_mem = process.memory_info().rss
    start = time.perf_counter()
    result = func()
    duration_ms = (time.perf_counter() - start) * 1000.0
    after_mem = process.memory_info().rss
    peak_rss_mb = max(before_mem, after_mem) / (1024 * 1024)
    return PerfResult(library=library, operation=operation, duration_ms=duration_ms, peak_rss_mb=peak_rss_mb), result


def bytes_from_file(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def ensure_extension(filename: str, ext_no_dot: str) -> str:
    lower = filename.lower()
    if not lower.endswith("." + ext_no_dot.lower()):
        return f"{filename.rsplit('.', 1)[0]}.{ext_no_dot}"
    return filename


