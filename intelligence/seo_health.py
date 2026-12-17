"""Deterministic SEO health scoring; optional JSON-LD is reported, not scored."""


def calculate_health(signals, critical_count=0, warning_count=0):
    required_pages = max(1, signals.get("required_pages", 0))
    availability = signals.get("available_pages", 0) / required_pages
    canonical = signals.get("canonical_ok_pages", 0) / required_pages
    noindex = signals.get("noindex_pages", 0)
    avg_ms = signals.get("avg_response_time_ms")

    # JSON-LD is advisory metadata and is not an indexing directive. Do not
    # reduce operational SEO health solely because optional schema is absent.
    score = 0.0
    score += 20.0 * (1.0 if signals.get("robots_ok") else 0.0)
    score += 15.0 * (1.0 if signals.get("sitemap_coverage") else 0.0)
    score += 25.0 * availability
    score += 20.0 * canonical
    score += 10.0 * max(0.0, 1.0 - min(1.0, noindex / required_pages))

    if avg_ms is None:
        speed_score = 0.0
    elif avg_ms <= 500:
        speed_score = 10.0
    elif avg_ms <= 800:
        speed_score = 7.0
    elif avg_ms <= 1200:
        speed_score = 4.0
    else:
        speed_score = 0.0
    score += speed_score

    score -= min(10.0, critical_count * 5.0)
    score -= min(5.0, warning_count * 1.0)
    score = max(0.0, min(100.0, round(score, 1)))
    grade = "healthy" if score >= 90 else ("warning" if score >= 75 else "critical")
    return score, grade
