from fastapi import APIRouter
from pydantic import BaseModel

from ..utils import fetch_json, require_env

router = APIRouter(prefix="/chiselmon", tags=["chiselmon"])

MODRINTH_BASE_URL = "https://api.modrinth.com/v2/"
MODRINTH_PROJECT_SLUG = "chiselmon"

CURSEFORGE_BASE_URL = "https://api.curseforge.com/v1/"
CURSEFORGE_API_KEY = require_env("CURSEFORGE_STUDIOS_API_KEY")
CURSEFORGE_PROJECT_ID = 1475518


class ModrinthProjectFetch(BaseModel):
    """Data fetched from Modrinth's API for a specific project."""

    downloads: int = 0


class CurseForgeModFetch(BaseModel):
    """Data fetched from CurseForge's API for a specific mod."""

    class Data(BaseModel):
        downloadCount: int = 0

    data: Data


class ChiselmonResponse(BaseModel):
    class Downloads(BaseModel):
        modrinth: int
        curseforge: int

    downloads: Downloads


def fetch_modrinth_downloads() -> int:
    data = fetch_json(f"{MODRINTH_BASE_URL}project/{MODRINTH_PROJECT_SLUG}")
    return ModrinthProjectFetch.model_validate(data).downloads


def fetch_curseforge_downloads() -> int:
    HEADERS = {
        "Accept": "application/json",
        "x-api-key": CURSEFORGE_API_KEY,
    }
    data = fetch_json(f"{CURSEFORGE_BASE_URL}mods/{CURSEFORGE_PROJECT_ID}", headers=HEADERS)
    return CurseForgeModFetch.model_validate(data).data.downloadCount


@router.get("/")
def get_total_downloads() -> ChiselmonResponse:
    return ChiselmonResponse(
        downloads=ChiselmonResponse.Downloads(
            modrinth=fetch_modrinth_downloads(),
            curseforge=fetch_curseforge_downloads(),
        )
    )
