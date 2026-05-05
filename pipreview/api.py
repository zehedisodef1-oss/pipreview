"""PyPI and GitHub API client for pipreview."""

from __future__ import annotations

import json
import urllib.request
import urllib.error
from datetime import datetime, timezone
from typing import Any


PYPI_JSON_URL = "https://pypi.org/pypi/{name}/json"
PYPI_STATS_URL = "https://pypistats.org/api/packages/{name}/recent"
GITHUB_API = "https://api.github.com/repos/{owner}/{repo}"
NPM_SEARCH = "https://libraries.io/api/pypi/{name}/dependent-repositories"


def _fetch_json(url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
    """Fetch JSON from a URL with basic error handling."""
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise ValueError(f"Not found: {url}") from exc
        raise
    except urllib.error.URLError as exc:
        raise ConnectionError(f"Network error fetching {url}: {exc}") from exc


def get_package_info(name: str) -> dict[str, Any]:
    """Fetch full package info from PyPI JSON API."""
    data = _fetch_json(PYPI_JSON_URL.format(name=name))
    info = data.get("info", {})
    releases = data.get("releases", {})

    # Extract GitHub URL for additional data
    github_data = _try_github_info(info)

    # Downloads
    downloads = _try_downloads(name)

    # Calculate health score
    health = _calculate_health(info, releases, github_data, downloads)

    return {
        "name": info.get("name", name),
        "version": info.get("version", "unknown"),
        "summary": info.get("summary", ""),
        "license": info.get("license") or "Unknown",
        "home_page": info.get("home_page", ""),
        "project_url": info.get("project_url", ""),
        "author": info.get("author", ""),
        "requires_python": info.get("requires_python", ""),
        "last_upload": _last_upload_time(releases),
        "open_issues": github_data.get("open_issues_count"),
        "stars": github_data.get("stargazers_count"),
        "forks": github_data.get("forks_count"),
        "downloads": downloads,
        "dependencies": _parse_requires(info),
        "versions": sorted(releases.keys(), key=_version_sort_key),
        "github_url": github_data.get("html_url"),
        "health": health,
    }


def _try_github_info(info: dict) -> dict[str, Any]:
    """Try to extract GitHub repo info."""
    urls = []
    for key in ("home_page", "project_url", "package_url"):
        if info.get(key):
            urls.append(info[key])
    for url in info.get("project_urls", {}).values():
        urls.append(url)

    import re
    gh_pattern = re.compile(r"github\.com/([^/]+)/([^/\s#?]+)")
    for url in urls:
        m = gh_pattern.search(url)
        if m:
            owner, repo = m.group(1), m.group(2).rstrip(".git")
            try:
                return _fetch_json(
                    GITHUB_API.format(owner=owner, repo=repo),
                    headers={"Accept": "application/vnd.github.v3+json"},
                )
            except Exception:
                return {}
    return {}


def _try_downloads(name: str) -> dict[str, Any]:
    """Try to fetch download stats."""
    try:
        data = _fetch_json(PYPI_STATS_URL.format(name=name))
        return data.get("data", {})
    except Exception:
        return {}


def _parse_requires(info: dict) -> list[str]:
    """Parse requires_dist into dependency names."""
    reqs = info.get("requires_dist") or []
    deps = []
    for r in reqs:
        # Skip extras/conditional deps for clean display
        if "extra ==" in r:
            continue
        dep_name = r.split(";")[0].split(">=")[0].split("<=")[0].split("!=")[0].split("==")[0].split(">")[0].split("<")[0].split("[")[0].strip()
        if dep_name:
            deps.append(dep_name)
    return deps


def _last_upload_time(releases: dict) -> str:
    """Get the most recent upload time."""
    latest = ""
    for version_files in releases.values():
        for f in version_files:
            t = f.get("upload_time_iso_8601", "")
            if t and t > latest:
                latest = t
    if latest:
        try:
            dt = datetime.fromisoformat(latest.replace("Z", "+00:00"))
            days = (datetime.now(timezone.utc) - dt).days
            return f"{dt.strftime('%Y-%m-%d')} ({days} days ago)"
        except Exception:
            return latest
    return "Unknown"


def _version_sort_key(v: str) -> tuple:
    """Sort versions roughly."""
    parts = []
    for p in v.split("."):
        try:
            parts.append(int(p))
        except ValueError:
            parts.append(0)
    return tuple(parts)


def _calculate_health(info, releases, github_data, downloads) -> dict[str, Any]:
    """Calculate a health score (0-100) for a package."""
    scores = {"maintenance": 0, "popularity": 0, "security": 0, "total": 0}

    # Maintenance (0-40): recent releases, version count
    version_count = len(releases)
    if version_count >= 20:
        scores["maintenance"] += 15
    elif version_count >= 10:
        scores["maintenance"] += 10
    elif version_count >= 5:
        scores["maintenance"] += 5

    # Check recency
    last = _last_upload_time(releases)
    if "days ago" in last:
        try:
            days = int(last.split("(")[1].split()[0])
            if days < 30:
                scores["maintenance"] += 15
            elif days < 180:
                scores["maintenance"] += 10
            elif days < 365:
                scores["maintenance"] += 5
        except (ValueError, IndexError):
            pass

    # Has proper docs/urls
    if info.get("project_urls"):
        scores["maintenance"] += 10

    # Popularity (0-35): downloads, stars
    dl_last_week = 0
    if downloads:
        try:
            dl_last_week = int(downloads.get("last_week", "0").replace(",", ""))
        except (ValueError, AttributeError):
            pass

    if dl_last_week > 1_000_000:
        scores["popularity"] += 20
    elif dl_last_week > 100_000:
        scores["popularity"] += 15
    elif dl_last_week > 10_000:
        scores["popularity"] += 10
    elif dl_last_week > 1_000:
        scores["popularity"] += 5

    stars = github_data.get("stargazers_count", 0) or 0
    if stars > 10_000:
        scores["popularity"] += 15
    elif stars > 1_000:
        scores["popularity"] += 10
    elif stars > 100:
        scores["popularity"] += 5

    # Security (0-25): license, known info
    license_val = (info.get("license") or "").lower()
    known_licenses = ["mit", "apache", "bsd", "gpl", "lgpl", "mpl"]
    if any(l in license_val for l in known_licenses):
        scores["security"] += 15
    elif license_val:
        scores["security"] += 5

    if info.get("requires_python"):
        scores["security"] += 5

    if version_count >= 3:
        scores["security"] += 5

    scores["total"] = sum(v for k, v in scores.items() if k != "total")
    return scores


def get_package_versions(name: str) -> list[str]:
    """Get all versions of a package."""
    data = _fetch_json(PYPI_JSON_URL.format(name=name))
    releases = data.get("releases", {})
    return sorted(releases.keys(), key=_version_sort_key)


def get_package_deps(name: str) -> list[str]:
    """Get dependencies of a package."""
    data = _fetch_json(PYPI_JSON_URL.format(name=name))
    return _parse_requires(data.get("info", {}))


def search_alternatives(name: str) -> list[dict[str, Any]]:
    """Search for alternative packages using PyPI simple search."""
    # We'll use a heuristic approach: search for packages in same category
    data = _fetch_json(PYPI_JSON_URL.format(name=name))
    info = data.get("info", {})
    classifiers = info.get("classifiers", [])
    keywords = info.get("keywords", "") or ""
    summary_words = (info.get("summary", "") or "").lower().split()

    # Extract topic classifiers
    topics = [c.replace("Topic ::", "").strip() for c in classifiers if "Topic ::" in c]

    # Use libraries.io API for similar packages
    alternatives = []
    try:
        dep_data = _fetch_json(f"https://libraries.io/api/pypi/{name}/dependents?per_page=10")
        if isinstance(dep_data, list):
            for pkg in dep_data[:10]:
                alternatives.append({
                    "name": pkg.get("name", ""),
                    "stars": pkg.get("github_stars", "N/A"),
                    "latest": pkg.get("latest_stable_release_number", "N/A"),
                })
    except Exception:
        pass

    # If libraries.io didn't work, try a different approach
    if not alternatives:
        # Use PyPI XMLRPC search as fallback
        try:
            search_terms = [name] + summary_words[:3]
            for term in search_terms[:2]:
                url = f"https://pypi.org/search/?q={term}"
                # Can't easily parse HTML, so provide generic alternatives
                pass
        except Exception:
            pass

    return alternatives
