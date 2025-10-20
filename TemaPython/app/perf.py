from __future__ import annotations

from typing import Any, Callable, Dict, List, Tuple

from .utils import PerfResult, measure_performance


def run_side_by_side(
    operations: List[Tuple[str, Callable[[], Any], str, Callable[[], Any]]]
) -> List[Dict[str, Any]]:
    """
    Run corresponding Pillow and OpenCV operations side-by-side and collect perf.

    operations: list of tuples of the form
      (operation_name, pil_callable, operation_name_cv, cv_callable)

    Returns a list of dicts with results from both libraries.
    """
    results: List[Dict[str, Any]] = []
    for name_pil, fn_pil, name_cv, fn_cv in operations:
        pil_perf, pil_out = measure_performance(fn_pil, library="Pillow", operation=name_pil)
        cv_perf, cv_out = measure_performance(fn_cv, library="OpenCV", operation=name_cv)
        results.append(
            {
                "pil": pil_perf.__dict__,
                "cv": cv_perf.__dict__,
            }
        )
    return results


