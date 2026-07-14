import time

import requests
from fastapi import APIRouter
from pydantic import BaseModel

from ..utils import fetch_json, require_env

router = APIRouter(prefix="/umami", tags=["umami"])

UMAMI_BASE_URL = "https://umami.turtl.cc/api/"
UMAMI_WEBSITE_ID = "ca964212-4615-4e7b-ad3b-33dee8e61501"

UMAMI_USERNAME = require_env("UMAMI_USERNAME")
UMAMI_PASSWORD = require_env("UMAMI_PASSWORD")

# Count of unique viewers before I switched away from Google Analytics
LEGACY_GA_COUNT = 1010


class UmamiStatsFetch(BaseModel):
    """Data fetched from Umami for my personal site."""

    visitors: int = 0


class UmamiResponse(BaseModel):
    visitorsAllTime: int


def get_token() -> str:
    response = requests.post(
        f"{UMAMI_BASE_URL}auth/login",
        json={
            "username": UMAMI_USERNAME,
            "password": UMAMI_PASSWORD,
        },
        timeout=10,
    )

    response.raise_for_status()
    return response.json()["token"]


def fetch_umami_stats(days: int = 9999) -> UmamiStatsFetch:
    end_ms = int(time.time() * 1000)
    start_ms = end_ms - days * 24 * 60 * 60 * 1000

    data = fetch_json(
        f"{UMAMI_BASE_URL}websites/{UMAMI_WEBSITE_ID}/stats",
        params={
            "startAt": start_ms,
            "endAt": end_ms,
        },
        headers={
            "Authorization": f"Bearer {get_token()}",
        },
    )

    return UmamiStatsFetch.model_validate(data)


@router.get("/")
def get_umami_stats() -> UmamiResponse:
    stats = fetch_umami_stats()

    return UmamiResponse(
        visitorsAllTime=stats.visitors + LEGACY_GA_COUNT,
    )
