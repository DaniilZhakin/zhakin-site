"""Shared, route-aware JSON-LD recommendation policy for Жакин.рф.

JSON-LD is advisory metadata, not an indexability requirement. Keep this list
limited to routes where structured data adds meaningful entity/page context.
"""
from urllib.parse import urlsplit

JSON_LD_RECOMMENDED_PATHS = frozenset({
    "/centers",
    "/centers/analytical/monitoring.html",
    "/centers/asset-valuation",
})


def normalized_path(url_or_path: str) -> str:
    path = urlsplit(url_or_path).path or "/"
    if path != "/":
        path = path.rstrip("/")
    return path


def is_jsonld_recommended(url_or_path: str) -> bool:
    """Whether this route is a current structured-data recommendation."""
    return normalized_path(url_or_path) in JSON_LD_RECOMMENDED_PATHS


def classify_jsonld_routes(routes):
    """Return recommended and optional routes without treating either as required."""
    recommended = []
    optional = []
    for route, has_jsonld in routes:
        target = recommended if is_jsonld_recommended(route) else optional
        if not has_jsonld:
            target.append(route)
    return {
        "recommended_missing_pages": recommended,
        "optional_missing_pages": optional,
    }

def is_jsonld_regression(url_or_path: str, previous_has_jsonld, current_has_jsonld) -> bool:
    """A regression is removal of recommended schema, not its first addition."""
    return (
        is_jsonld_recommended(url_or_path)
        and previous_has_jsonld is True
        and current_has_jsonld is False
    )
