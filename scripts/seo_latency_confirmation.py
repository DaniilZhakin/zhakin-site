"""Robust confirmation for one-off homepage latency spikes."""
from statistics import median
from typing import Callable, Tuple, List


def confirm_home_latency(initial_ms: int, sample_fetch: Callable[[], int], threshold_ms: int = 1000) -> Tuple[int, List[int]]:
    """Return the median of up to three samples when the first sample is slow.

    Fast initial responses are left untouched. The callback should perform one
    independent read-only request and return its elapsed time in milliseconds.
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
    return int(round(median(samples))), samples
