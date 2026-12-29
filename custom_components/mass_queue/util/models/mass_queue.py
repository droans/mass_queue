"""Models for Mass Queue controllers and components."""

import re
from typing import overload

from music_assistant_models.enums import PlayerFeature, PlayerType  # noqa: TC002
from music_assistant_models.player import Player  # noqa: TC002
from music_assistant_models.player_queue import PlayerQueue  # noqa: TC002
from music_assistant_models.queue_item import QueueItem  # noqa: TC002
from pydantic import BaseModel, computed_field

from .media_item import QueueItemRecord  # noqa: TC001

LRC_LYRIC_REGEX = r"^\[(?P<min>\d{2}):(?P<sec>\d{2}(?:\.\d{2})?)\] ?(?P<lrc>.*)"


class PlayerUpdatedDetails(BaseModel):
    """Model for a response on what items were updated for a player."""

    source: bool = True
    uri: bool = True
    group_members: bool = True
    availability: bool = True

    @property
    def any(self) -> bool:
        """Returns True if anything was updated."""
        return self.source or self.uri or self.group_members or self.availability


class QueueUpdatedDetails(BaseModel):
    """Model for a response on what items were updated for a queue."""

    items: bool = True
    index: bool = True
    queue_item_id: bool = True

    @property
    def any(self) -> bool:
        """Returns True if anything was updated."""
        return self.items or self.index or self.queue_item_id


class MediaURI(BaseModel):
    """Model to convert a MA media URI into its components."""

    uri: str

    @computed_field
    @property
    def provider(self) -> str:
        """Return the provider."""
        return self.uri.split("://", 1)[0]

    @computed_field
    @property
    def media_type(self) -> str:
        """Return the provider."""
        _, media_path = self.uri.split("://", 1)
        return media_path.split("/", 1)[0]

    @computed_field
    @property
    def item_id(self) -> str:
        """Return the provider."""
        # Everything after the media type: some providers use item IDs that
        # contain "/" themselves, e.g. Plex "/library/metadata/79069".
        _, media_path = self.uri.split("://", 1)
        return media_path.split("/", 1)[1]


class MediaURIWithDomain(MediaURI):
    """Media URI with Domain added."""

    domain: str


class ControllerPlayer(BaseModel, arbitrary_types_allowed=True):
    """Model for a player stored by the Player Controller."""

    player_id: str
    active_queue_id: str | None
    player_data: Player | None


class ControllerQueue(BaseModel, arbitrary_types_allowed=True):
    """Model for a queue stored by the Queue Controller."""

    queue_id: str
    queue_data: PlayerQueue | None
    queue_items: list[QueueItem] | None
    processed_queue_items: list[QueueItemRecord]


class EntityInfoConnectionInformation(BaseModel):
    """Model for the connection information on EntityInfoResponse."""

    configuration_url: str | None
    url: str | None


class EntityInfoEntriesInformation(BaseModel):
    """Model for the entries information on EntityInfoResponse."""

    music_assistant: str
    mass_queue: str


class EntityInfoServerConnectionInformation(BaseModel):
    """Model for the connection information of the server property on EntityInfoResponse."""

    url: str | None
    websocket: str


class EntityInfoServerInformation(BaseModel):
    """Model for the server information on EntityInfoResponse."""

    connection: EntityInfoServerConnectionInformation


class PlayerControlEntities(BaseModel):
    """Model for a list of entities for the player controls."""

    favorite: str | None = None
    crossfade: str | None = None
    autoplay: str | None = None
    bass: str | None = None
    treble: str | None = None
    loudness: str | None = None
    night_mode: str | None = None
    speech_enhancement: str | None = None


class EntityInfoResponse(BaseModel):
    """Model for the response to an entity info request."""

    available: bool
    can_group_with: list[str]
    connection: EntityInfoConnectionInformation
    entries: EntityInfoEntriesInformation
    features: list[PlayerFeature]
    manufacturer: str | None
    model: str | None
    name: str
    player_id: str
    provider: str
    queue_id: str | None
    server: EntityInfoServerInformation
    synced_to: str | None
    type: PlayerType
    control_entities: PlayerControlEntities


class QueueInfoResponse(BaseModel):
    """Model for the response to a queue info request."""

    autoplay_enabled: bool
    crossfade_enabled: bool
    display_name: str
    ended: bool
    flow_mode: bool
    playback_speed: float
    smart_fades_active: bool
    smart_shuffle_active: bool


@overload
def generate_media_uri(
    *,
    provider: str,
    media_type: str,
    item_id: str,
    domain: str,
) -> MediaURIWithDomain: ...


@overload
def generate_media_uri(
    *,
    provider: str,
    media_type: str,
    item_id: str,
) -> MediaURI: ...


@overload
def generate_media_uri(
    *,
    provider: str,
    media_type: str,
    item_id: str,
    domain: None,
) -> MediaURI: ...


def generate_media_uri(
    *,
    provider: str,
    media_type: str,
    item_id: str,
    domain: str | None = None,
) -> MediaURI | MediaURIWithDomain:
    """Generate a MediaURI from the media parts."""
    uri = f"{provider}://{media_type}/{item_id}"
    if domain:
        return MediaURIWithDomain(uri=uri, domain=domain)
    return MediaURI(uri=uri)


class ProxiedImage(BaseModel):
    """Model for a proxied image response."""

    content_type: str
    content_length: int
    body: bytes


class ImagePalette(BaseModel):
    """Model for the color palette of a media image."""

    primary: tuple[int, int, int] | None = None
    accent: tuple[int, int, int] | None = None
    background_dark: tuple[int, int, int] | None = None
    on_dark: tuple[int, int, int] | None = None
    background_light: tuple[int, int, int] | None = None
    on_light: tuple[int, int, int] | None = None


class TrackLyrics(BaseModel):
    """Model for track lyrics."""

    lyrics: str | None = None
    lrc_lyrics: str | None = None

    @computed_field
    @property
    def parsed_lrc_lyrics(self) -> dict[float, str] | None:
        """Get the parsed LRC lyrics."""
        if not self.lrc_lyrics:
            return None
        return parse_lrc_lyrics(self.lrc_lyrics)


def parse_lrc_lyrics(lyrics: str) -> dict[float, str]:
    """Parse LRC lyrics into a dictionary of {time: lyrics}."""
    regex = re.compile(LRC_LYRIC_REGEX)

    def _parse_lrc_lyric(lyric: str) -> tuple[float, str] | None:
        """Attempt to parse a single LRC lyric line."""
        matches = regex.match(lyric)
        if not matches:
            return None
        match_dict = matches.groupdict()
        minutes = match_dict.get("min")
        seconds = match_dict.get("sec")
        lyrics = match_dict.get("lrc")
        if not isinstance(minutes, str) or not isinstance(seconds, str):
            return None
        try:
            minutes_int = int(minutes)
            seconds_float = float(seconds)
        except ValueError, TypeError:
            return None
        time_ts = (minutes_int * 60) + seconds_float
        return (time_ts, lyrics or "")

    split_lyrics = lyrics.split("\n")
    result: dict[float, str] = {}
    for lyric in split_lyrics:
        parsed = _parse_lrc_lyric(lyric)
        if parsed:
            result[parsed[0]] = parsed[1]
    return result
