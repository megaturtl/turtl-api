import time

import requests
from fastapi import HTTPException


def relative_time(uts: int, fallback: str) -> str:
    SECONDS_IN_HOUR = 3600
    SECONDS_IN_DAY = 86400

    diff = int(time.time()) - uts

    if diff < SECONDS_IN_HOUR:
        minutes = round(diff / 60)
        return f"{minutes} min{'s' if minutes != 1 else ''} ago"
    if diff < SECONDS_IN_DAY:
        hours = round(diff / SECONDS_IN_HOUR)
        return f"{hours} hr{'s' if hours != 1 else ''} ago"
    return fallback


def fetch_json(url: str, *, params: dict | None = None, headers: dict | None = None) -> dict:
    """Wrapper for GET requests to an API URL. Returns the JSON body or raises 502 on failure."""
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as error:
        raise HTTPException(
            status_code=502, detail=f"Error fetching from {url}: {error}"
        ) from error
    return response.json()
