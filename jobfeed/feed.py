
"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""

import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai"
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    if not city:
        return city

    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())


def min_years(experience):
    """Return the lowest accepted experience value."""
    if not experience:
        return None

    e = experience.lower()

    if "fresher" in e or "intern" in e:
        return 0

    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove duplicate posts, ignoring case and URL tracking parameters."""
    seen, out = set(), []

    for j in jobs:
        url = j.get("url", "")
        parts = urlsplit(url)

        query = [
            (key, value)
            for key, value in parse_qsl(parts.query, keep_blank_values=True)
            if not key.lower().startswith("utm_")
            and key.lower() not in {"fbclid", "gclid"}
        ]

        normalized_url = urlunsplit((
            parts.scheme.lower(),
            parts.netloc.lower(),
            parts.path,
            urlencode(query),
            ""
        ))

        k = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]).casefold(),
            normalized_url
        )

        if k not in seen:
            seen.add(k)
            out.append(j)

    return out


def fresher_feed(jobs):
    return [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
        if is_fresher(j)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by fresher eligibility, city, and title; newest first."""
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [
            dict(job, city=normalize_city(job["city"]))
            for job in dedupe(jobs)
        ]

    if city:
        target_city = normalize_city(city).casefold()
        results = [
            job for job in results
            if normalize_city(job["city"]).casefold() == target_city
        ]

    if role_contains:
        query = role_contains.strip().casefold()
        results = [
            job for job in results
            if query in job["title"].casefold()
        ]

    results.sort(
        key=lambda job: job.get("posted_on", ""),
        reverse=True
    )

    return results
