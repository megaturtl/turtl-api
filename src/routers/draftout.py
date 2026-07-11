from fastapi import APIRouter
from pydantic import BaseModel

from ..utils import fetch_json, upstream_guard

router = APIRouter(prefix="/draftout", tags=["draftout"])

DRAFTOUT_BASE_URL = "https://draftoutmc.com/api/"
DRAFTOUT_USERNAME = "megaturtl"


class DraftoutResponse(BaseModel):
    elo: int
    peak_elo: int
    rank: int


@router.get("/")
def get_draftout_stats() -> DraftoutResponse:
    data = fetch_json(f"{DRAFTOUT_BASE_URL}stats/{DRAFTOUT_USERNAME}")
    with upstream_guard():
        return DraftoutResponse(
            elo=data["player"].get("elo", 0),
            peak_elo=data["aggregate"].get("peakElo", 0),
            rank=data["player"].get("rank", 0),
        )
