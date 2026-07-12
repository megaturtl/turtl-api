from urllib.parse import quote

from fastapi import APIRouter, HTTPException
from pydantic import AliasPath, BaseModel, Field

from ..utils import fetch_json, relative_time, require_env

router = APIRouter(prefix="/lastfm", tags=["lastfm"])

LASTFM_BASE_URL = "https://ws.audioscrobbler.com/2.0/"
LASTFM_API_KEY = require_env("LASTFM_API_KEY")
LASTFM_USERNAME = "megaturtl"


class RecentTracksFetch(BaseModel):
    """Data fetched from Lastfm's API for the most recently played tracks of the user."""

    class Track(BaseModel):
        class Artist(BaseModel):
            name: str
            url: str

        class Album(BaseModel):
            name: str = Field("", validation_alias="#text")

        class Image(BaseModel):
            url: str = Field("", validation_alias="#text")

        class Date(BaseModel):
            uts: int

        class Attr(BaseModel):
            nowplaying: bool = False

        name: str
        url: str
        loved: bool = False
        artist: Artist
        album: Album = Field(default_factory=Album)
        image: list[Image] = Field(default_factory=list)
        date: Date | None = None
        attr: Attr | None = Field(None, validation_alias="@attr")

    tracks: list[Track] = Field(validation_alias=AliasPath("recenttracks", "track"))


class TrackInfoFetch(BaseModel):
    """Data fetched from Lastfm's API for a specific track in relation to the user."""

    class Track(BaseModel):
        userplaycount: int = 0

    track: Track


class LastFmResponse(BaseModel):
    class NowPlaying(BaseModel):
        class Track(BaseModel):
            name: str
            url: str
            loved: bool
            plays: int
            cover_url: str

        class Artist(BaseModel):
            name: str
            url: str

        class Album(BaseModel):
            name: str
            url: str

        track: Track
        album: Album | None
        artist: Artist
        is_playing: bool
        time_since: str | None

    now_playing: NowPlaying


def fetch_lastfm_json(method: str, **params) -> dict:
    return fetch_json(
        LASTFM_BASE_URL,
        params={"method": method, "format": "json", "api_key": LASTFM_API_KEY, **params},
    )


def fetch_recent_track() -> RecentTracksFetch.Track:
    data = fetch_lastfm_json("user.getrecenttracks", user=LASTFM_USERNAME, limit=1, extended=1)
    recent = RecentTracksFetch.model_validate(data)
    if not recent.tracks:
        raise HTTPException(status_code=404, detail="No recent tracks found")
    return recent.tracks[0]


def fetch_track_playcount(artist: str, track: str) -> int:
    data = fetch_lastfm_json("track.getInfo", artist=artist, track=track, username=LASTFM_USERNAME)
    return TrackInfoFetch.model_validate(data).track.userplaycount


def build_now_playing(track: RecentTracksFetch.Track) -> LastFmResponse.NowPlaying:
    NowPlaying = LastFmResponse.NowPlaying
    artist = NowPlaying.Artist(name=track.artist.name, url=track.artist.url)

    album = None
    if track.album.name:
        album = NowPlaying.Album(
            name=track.album.name, url=f"{artist.url}/{quote(track.album.name)}"
        )

    now_playing = track.attr.nowplaying if track.attr else False
    played_at = track.date.uts if track.date else None

    time_since = None
    if not now_playing:
        time_since = relative_time(played_at, "") if played_at else ""

    return NowPlaying(
        track=NowPlaying.Track(
            name=track.name,
            url=track.url,
            loved=track.loved,
            plays=fetch_track_playcount(track.artist.name, track.name),
            cover_url=track.image[-1].url if track.image else "",
        ),
        album=album,
        artist=artist,
        is_playing=now_playing,
        time_since=time_since,
    )


@router.get("/")
def get_current_track() -> LastFmResponse:
    track = fetch_recent_track()
    return LastFmResponse(now_playing=build_now_playing(track))
