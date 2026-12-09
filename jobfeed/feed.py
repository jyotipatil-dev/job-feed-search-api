"""Job feed for freshers. Load, clean, filter and search job posts."""

import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = city.strip().casefold()
    return CITY_ALIASES.get(c, c.title())


def min_years(experience):
    """Return the smallest number of years accepted."""
    e = experience.lower()

    if "fresher" in e or "intern" in e:
        return 0

    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def canonical_url(url):
    """Remove tracking parameters when comparing job URLs."""
    if not url:
        return ""

    parts = urlsplit(url.strip())
    tracking = {"fbclid", "gclid"}

    query = [
        (key, value)
        for key, value in parse_qsl(parts.query)
        if not key.lower().startswith("utm_")
        and key.lower() not in tracking
    ]

    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path,
        urlencode(sorted(query)),
        ""
    ))


def dedupe(jobs):
    """Remove duplicate jobs ignoring text case and URL tracking."""
    seen_identity = set()
    seen_urls = set()
    out = []

    for j in jobs:
        identity = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            j["city"].strip().casefold()
        )

        url = canonical_url(j.get("url", ""))

        if identity in seen_identity or (url and url in seen_urls):
            continue

        seen_identity.add(identity)

        if url:
            seen_urls.add(url)

        out.append(j)

    return out


def fresher_feed(jobs):
    return [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
        if is_fresher(j)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Search jobs by city and role, newest posts first."""
    results = [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
    ]

    if fresher_only:
        results = [j for j in results if is_fresher(j)]

    if city:
        wanted_city = normalize_city(city).casefold()
        results = [
            j for j in results
            if j["city"].casefold() == wanted_city
        ]

    if role_contains:
        role = role_contains.strip().casefold()
        results = [
            j for j in results
            if role in j["title"].casefold()
        ]

    return sorted(
        results,
        key=lambda j: j.get("posted_on", ""),
        reverse=True
    )
    
