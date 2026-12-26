"""Bounded confirmation for transient SEO page-probe failures."""
import time


def confirm_page_probe(probe, attempts=3, delay_seconds=2, sleep_fn=time.sleep):
    """Retry unavailable or non-canonical page probes; return final evidence."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    if delay_seconds < 0:
        raise ValueError("delay_seconds must not be negative")

    history = []
    last = {}
    for attempt in range(1, attempts + 1):
        last = dict(probe())
        history.append({
            "attempt": attempt,
            "available": bool(last.get("available")),
            "canonical_ok": bool(last.get("canonical_ok")),
            "http_status": last.get("http_status"),
            "probe_error": last.get("probe_error"),
        })
        if last.get("available") and last.get("canonical_ok"):
            break
        if attempt < attempts and delay_seconds > 0:
            sleep_fn(delay_seconds)

    result = dict(last)
    result["probe_attempts"] = len(history)
    result["probe_history"] = history
    return result


def confirm_page_latency(initial_ms, sample, attempts=3, delay_seconds=1, sleep_fn=time.sleep):
    """Confirm a slow page sample with a bounded median of successful timings."""
    from statistics import median

    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    if delay_seconds < 0:
        raise ValueError("delay_seconds must not be negative")
    if initial_ms is None or initial_ms < 0:
        raise ValueError("initial_ms must be a non-negative number")

    samples = [round(initial_ms)]
    errors = []
    for attempt in range(1, attempts):
        if delay_seconds > 0:
            sleep_fn(delay_seconds)
        try:
            value = sample()
            if value is None or value < 0:
                raise ValueError("latency sample must be a non-negative number")
            samples.append(round(value))
            errors.append(None)
        except Exception as exc:
            errors.append(str(exc))

    return {
        "response_time_ms": round(median(samples)),
        "latency_samples_ms": samples,
        "latency_probe_attempts": attempts,
        "latency_probe_errors": errors,
    }
