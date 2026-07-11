from fastapi import APIRouter
from pydantic import BaseModel

from ..utils import fetch_json, require_env, upstream_guard

router = APIRouter(prefix="/chiselmon", tags=["chiselmon"])

MODRINTH_BASE_URL = "https://api.modrinth.com/v2/"
MODRINTH_PROJECT_SLUG = "chiselmon"

CURSEFORGE_BASE_URL = "https://api.curseforge.com/v1/"
CURSEFORGE_API_KEY = require_env("CURSEFORGE_STUDIOS_API_KEY")
CURSEFORGE_PROJECT_ID = 1475518


class DownloadsResponse(BaseModel):
    modrinth: int
    curseforge: int


class ChiselmonResponse(BaseModel):
    downloads: DownloadsResponse


def fetch_modrinth_downloads() -> int:
    data = fetch_json(f"{MODRINTH_BASE_URL}project/{MODRINTH_PROJECT_SLUG}")
    return data.get("downloads", 0)


def fetch_curseforge_downloads() -> int:
    HEADERS = {
        "Accept": "application/json",
        "x-api-key": CURSEFORGE_API_KEY,
    }
    data = fetch_json(f"{CURSEFORGE_BASE_URL}mods/{CURSEFORGE_PROJECT_ID}", headers=HEADERS)
    return data["data"].get("downloadCount", 0)


@router.get("/")
def get_total_downloads() -> ChiselmonResponse:
    with upstream_guard():
        return ChiselmonResponse(
            downloads=DownloadsResponse(
                modrinth=fetch_modrinth_downloads(),
                curseforge=fetch_curseforge_downloads(),
            )
        )
