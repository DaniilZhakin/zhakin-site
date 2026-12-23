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
