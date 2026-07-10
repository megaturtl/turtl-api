import os
from urllib.parse import quote

import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..utils import relative_time

router = APIRouter(prefix="/lastfm", tags=["lastfm"])

BASE_URL = "https://ws.audioscrobbler.com/2.0/"
LASTFM_API_KEY = os.environ["LASTFM_API_KEY"]
LASTFM_USERNAME = "megaturtl"


class NowPlayingTrackResponse(BaseModel):
    name: str
    url: str
    loved: bool
    plays: int
    cover_url: str


class NowPlayingArtistResponse(BaseModel):
    name: str
    url: str


class NowPlayingAlbumResponse(BaseModel):
    name: str
    url: str


class NowPlayingResponse(BaseModel):
    track: NowPlayingTrackResponse
    album: NowPlayingAlbumResponse | None
    artist: NowPlayingArtistResponse
    is_playing: bool
    time_since: str | None


@router.get("/")
def get_current_track() -> NowPlayingResponse:
    # extended=1 includes the loved flag and the artist url
    data = fetch_lastfm("user.getrecenttracks", user=LASTFM_USERNAME, limit=1, extended=1)
    tracks = data["recenttracks"].get("track", [])
    if not tracks:
        raise HTTPException(status_code=404, detail="No track data found")
    track = tracks[0]

    artist = NowPlayingArtistResponse(name=track["artist"]["name"], url=track["artist"]["url"])
    album_name = track["album"]["#text"]
    date = track.get("date")

    return NowPlayingResponse(
        track=NowPlayingTrackResponse(
            name=track["name"],
            url=track["url"],
            loved=track["loved"] == "1",
            plays=fetch_user_playcount(artist.name, track["name"]),
            cover_url=track["image"][0]["#text"],
        ),
        album=NowPlayingAlbumResponse(name=album_name, url=f"{artist.url}/{quote(album_name)}")
        if album_name
        else None,
        artist=artist,
        is_playing=track.get("@attr", {}).get("nowplaying") == "true",
        time_since=relative_time(int(date["uts"]), date["#text"]) if date else None,
    )


def fetch_lastfm(method: str, **params) -> dict:
    try:
        response = requests.get(
            BASE_URL,
            params={"method": method, "format": "json", "api_key": LASTFM_API_KEY, **params},
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        raise HTTPException(status_code=502, detail=f"Last.fm API error: {error}") from error

    data = response.json()
    if "error" in data:
        raise HTTPException(status_code=502, detail=data.get("message", "Last.fm API error"))
    return data


def fetch_user_playcount(artist: str, track: str) -> int:
    try:
        data = fetch_lastfm("track.getInfo", artist=artist, track=track, username=LASTFM_USERNAME)
    except HTTPException:
        return 0
    return int(data.get("track", {}).get("userplaycount") or 0)
