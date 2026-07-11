import os

import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/chiselmon", tags=["chiselmon"])

MODRINTH_BASE_URL = "https://api.modrinth.com/v2/"
MODRINTH_PROJECT_SLUG = "chiselmon"

CURSEFORGE_BASE_URL = "https://api.curseforge.com/v1/"
CURSEFORGE_API_KEY = os.environ["CURSEFORGE_STUDIOS_API_KEY"]
CURSEFORGE_PROJECT_ID = 1475518


class DownloadsResponse(BaseModel):
    modrinth: int
    curseforge: int


class ChiselmonResponse(BaseModel):
    downloads: DownloadsResponse


@router.get("/")
def get_total_downloads() -> ChiselmonResponse:
    modrinth_data = fetch_modrinth()
    modrinth_downloads = modrinth_data.get("downloads", [])
    if not modrinth_downloads:
        raise HTTPException(status_code=404, detail="No download data found")

    curseforge_data = fetch_curseforge()
    curseforge_downloads = curseforge_data.get("downloadCount", [])
    if not curseforge_downloads:
        raise HTTPException(status_code=404, detail="No download data found")

    return ChiselmonResponse(
        downloads=DownloadsResponse(
            modrinth=modrinth_downloads,
            curseforge=curseforge_downloads,
        )
    )


def fetch_modrinth() -> dict:
    try:
        response = requests.get(f"{MODRINTH_BASE_URL}project/{MODRINTH_PROJECT_SLUG}")
        response.raise_for_status()
    except requests.RequestException as error:
        raise HTTPException(status_code=502, detail=f"Modrinth API error: {error}") from error

    data = response.json()
    if "error" in data:
        raise HTTPException(status_code=502, detail=data.get("message", "Modrinth API error"))
    return data


def fetch_curseforge() -> dict:
    HEADERS = {
        "Accept": "application/json",
        "x-api-key": CURSEFORGE_API_KEY,
    }
    try:
        response = requests.get(
            f"{CURSEFORGE_BASE_URL}mods/{CURSEFORGE_PROJECT_ID}",
            headers=HEADERS,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        raise HTTPException(status_code=502, detail=f"CurseForge API error: {error}") from error
    data = response.json()
    if "data" not in data:
        raise HTTPException(status_code=502, detail=data.get("message", "CurseForge API error"))
    return data["data"]
