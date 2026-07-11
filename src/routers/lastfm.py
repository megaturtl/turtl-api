from urllib.parse import quote

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..utils import fetch_json, relative_time, require_env, upstream_guard

router = APIRouter(prefix="/lastfm", tags=["lastfm"])

LASTFM_BASE_URL = "https://ws.audioscrobbler.com/2.0/"
LASTFM_API_KEY = require_env("LASTFM_API_KEY")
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


def fetch_lastfm_json(method: str, **params) -> dict:
    return fetch_json(
        LASTFM_BASE_URL,
        params={"method": method, "format": "json", "api_key": LASTFM_API_KEY, **params},
    )


def fetch_recent_track() -> dict:
    data = fetch_lastfm_json("user.getrecenttracks", user=LASTFM_USERNAME, limit=1, extended=1)
    tracks = data.get("recenttracks", {}).get("track", [])
    if not tracks:
        raise HTTPException(status_code=404, detail="No recent tracks found")
    return tracks[0]


def fetch_track_playcount(artist: str, track: str) -> int:
    data = fetch_lastfm_json("track.getInfo", artist=artist, track=track, username=LASTFM_USERNAME)
    return data.get("track", {}).get("userplaycount", 0)


def build_artist(track_data: dict) -> NowPlayingArtistResponse:
    artist = track_data["artist"]
    return NowPlayingArtistResponse(name=artist["name"], url=artist["url"])


def build_album(track_data: dict, artist_url: str) -> NowPlayingAlbumResponse | None:
    album_name = track_data.get("album", {}).get("#text")
    if not album_name:
        return None
    return NowPlayingAlbumResponse(name=album_name, url=f"{artist_url}/{quote(album_name)}")


def build_track(track_data: dict, artist_name: str) -> NowPlayingTrackResponse:
    images = track_data.get("image", [])
    return NowPlayingTrackResponse(
        name=track_data["name"],
        url=track_data["url"],
        loved=track_data["loved"] == "1",
        plays=fetch_track_playcount(artist_name, track_data["name"]),
        cover_url=images[-1]["#text"] if images else "",
    )


def build_now_playing(track_data: dict) -> NowPlayingResponse:
    artist = build_artist(track_data)
    is_playing = track_data.get("@attr", {}).get("nowplaying") == "true"
    played_at = track_data.get("date", {}).get("uts")

    time_since = None
    if not is_playing:
        time_since = relative_time(int(played_at), "") if played_at else ""

    return NowPlayingResponse(
        track=build_track(track_data, artist.name),
        album=build_album(track_data, artist.url),
        artist=artist,
        is_playing=is_playing,
        time_since=time_since,
    )


class LastFmResponse(BaseModel):
    now_playing: NowPlayingResponse


@router.get("/")
def get_current_track() -> LastFmResponse:
    track_data = fetch_recent_track()
    with upstream_guard():
        return LastFmResponse(now_playing=build_now_playing(track_data))
