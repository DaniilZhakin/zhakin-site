"""Robust confirmation for one-off homepage latency spikes."""
from statistics import median
from typing import Callable, Tuple, List


def confirm_home_latency(initial_ms: int, sample_fetch: Callable[[], int], threshold_ms: int = 1000) -> Tuple[int, List[int]]:
    """Use the median only when both independent confirmation requests succeed.

    Fast initial responses are left untouched. If either confirmation request
    fails, preserve the initial measurement rather than allowing one successful
    retry to suppress a potentially real latency anomaly.
    """
    samples = [int(initial_ms)]
    if initial_ms >= threshold_ms:
        for _ in range(2):
            try:
                sample = int(sample_fetch())
            except Exception:
                continue
            if sample >= 0:
                samples.append(sample)
    effective_ms = int(round(median(samples))) if len(samples) == 3 else int(initial_ms)
    return effective_ms, samples
