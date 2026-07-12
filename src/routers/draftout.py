from fastapi import APIRouter
from pydantic import BaseModel

from ..utils import fetch_json

router = APIRouter(prefix="/draftout", tags=["draftout"])

DRAFTOUT_BASE_URL = "https://draftoutmc.com/api/"
DRAFTOUT_USERNAME = "megaturtl"


class DraftoutPlayerFetch(BaseModel):
    """Data fetched from Draftout's API for a specific player."""

    class Player(BaseModel):
        elo: int = 0
        rank: int = 0

    class Aggregate(BaseModel):
        peakElo: int = 0

    player: Player
    aggregate: Aggregate


class DraftoutResponse(BaseModel):
    elo: int
    peakElo: int
    rank: int


@router.get("/")
def get_draftout_stats() -> DraftoutResponse:
    data = fetch_json(f"{DRAFTOUT_BASE_URL}stats/{DRAFTOUT_USERNAME}")
    stats = DraftoutPlayerFetch.model_validate(data)
    return DraftoutResponse(
        elo=stats.player.elo,
        peakElo=stats.aggregate.peakElo,
        rank=stats.player.rank,
    )
