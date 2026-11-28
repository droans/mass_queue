"""Models for media items."""

from homeassistant.components.media_player import MediaType  # noqa: TC002
from pydantic import BaseModel


class BaseMediaItem(BaseModel):
    """Base model for a media item."""

    media_title: str
    media_content_id: str
    duration: int
    media_image: str | None
    favorite: bool = False


class QueueItemRecord(BaseModel):
    """Model for a queue item returned."""

    queue_item_id: str
    media_title: str
    media_album_name: str
    media_artist: str
    media_content_id: str
    media_image: str
    favorite: bool = False


class TrackItem(BaseMediaItem):
    """Model for a single track."""

    media_album_name: str | None
    media_artist: str


class PodcastEpisodeItem(BaseMediaItem):
    """Model for a single podcast episode."""

    release_date: str


class PlaylistItem(TrackItem):
    """Model for a playlist item."""

    position: int


class RecommendationItem(BaseModel):
    """Model for a single item in a recommendation list."""

    item_id: str
    name: str
    sort_name: str | None
    uri: str
    media_type: MediaType
    image: str | None


class RecommendationList(BaseModel):
    """Model for a single recommendation."""

    item_id: str
    provider: str
    sort_name: str | None
    name: str
    uri: str | None
    icon: str | None
    image: str | None
    items: list[RecommendationItem]
