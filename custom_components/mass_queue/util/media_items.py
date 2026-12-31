"""Utilities related to media items."""

import logging
from typing import TYPE_CHECKING, cast

from homeassistant.exceptions import ServiceValidationError
from music_assistant_models.errors import InvalidProviderURI, MediaNotFoundError, MusicAssistantError
from music_assistant_models.media_items import (
    Album,
    Audiobook,
    PlayableMediaItemType,
    PodcastEpisode,
    Radio,
    SoundEffect,
    Track,
)

from custom_components.mass_queue.const import ATTR_POSITION, ImageSize, LyricsType
from custom_components.mass_queue.util.models.mass_queue import MediaURI, MediaURIWithDomain, TrackLyrics

from .images import get_image_url_or_proxy
from .models.media_item import PlaylistItem, PodcastEpisodeItem, QueueItemRecord, TrackItem

if TYPE_CHECKING:
    from collections.abc import Sequence

    from music_assistant_client import MusicAssistantClient
    from music_assistant_models.queue_item import QueueItem

logger = logging.getLogger(__name__)


def process_playlist_items(
    *,
    mass_client: MusicAssistantClient,
    track_items: Sequence[Track | Radio | PodcastEpisode | Audiobook | SoundEffect],
    config_entry_id: str,
    token: str,
    proxy_inaccessible: bool,
    image_size: ImageSize | None = None,
) -> list[PlaylistItem]:
    """Process the playlist items for responses."""
    return [
        process_playlist_item(
            mass_client=mass_client,
            track_item=track_item,
            config_entry_id=config_entry_id,
            token=token,
            proxy_inaccessible=proxy_inaccessible,
            image_size=image_size,
        )
        for track_item in track_items
    ]


def process_playlist_item(
    *,
    mass_client: MusicAssistantClient,
    track_item: Track | Radio | PodcastEpisode | Audiobook | SoundEffect,
    config_entry_id: str,
    token: str,
    proxy_inaccessible: bool,
    image_size: ImageSize | None = None,
) -> PlaylistItem:
    """Process a single playlist item for response."""
    processed_track = process_track_item(
        mass_client=mass_client,
        track_item=track_item,
        config_entry_id=config_entry_id,
        token=token,
        proxy_inaccessible=proxy_inaccessible,
        image_size=image_size,
    )
    dumped = processed_track.model_dump()
    dumped[ATTR_POSITION] = track_item.position
    return PlaylistItem.model_validate(dumped)


def process_podcast_episodes(
    *,
    mass_client: MusicAssistantClient,
    podcast_episodes: Sequence[PodcastEpisode],
    config_entry_id: str,
    token: str,
    proxy_inaccessible: bool,
    image_size: ImageSize | None = None,
) -> list[PodcastEpisodeItem]:
    """Process the podcast episodes for responses."""
    return [
        process_podcast_episode(
            mass_client=mass_client,
            podcast_episode=podcast_episode,
            config_entry_id=config_entry_id,
            token=token,
            proxy_inaccessible=proxy_inaccessible,
            image_size=image_size,
        )
        for podcast_episode in podcast_episodes
    ]


def process_podcast_episode(
    *,
    mass_client: MusicAssistantClient,
    podcast_episode: PodcastEpisode,
    config_entry_id: str,
    token: str,
    proxy_inaccessible: bool,
    image_size: ImageSize | None = None,
) -> PodcastEpisodeItem:
    """Process a single podcast episode for response."""
    image = get_image_url_or_proxy(
        mass_client=mass_client,
        media_item=podcast_episode,
        config_entry_id=config_entry_id,
        token=token,
        proxy_inaccessible=proxy_inaccessible,
        size=image_size,
    )
    media_title = podcast_episode.name
    media_content_id = podcast_episode.uri or ""
    favorite = podcast_episode.favorite or False
    duration = podcast_episode.duration
    metadata = podcast_episode.metadata.to_dict()
    release_date = metadata.get("release_date") or "1970-01-01T00:00:00+00:00"

    return PodcastEpisodeItem(
        media_title=media_title,
        media_content_id=media_content_id,
        duration=duration,
        media_image=image,
        favorite=favorite,
        release_date=release_date,
        available=podcast_episode.available,
    )


def process_track_items(
    *,
    mass_client: MusicAssistantClient,
    track_items: Sequence[Track | Radio | PodcastEpisode | Audiobook | SoundEffect],
    config_entry_id: str,
    token: str,
    proxy_inaccessible: bool,
    image_size: ImageSize | None = None,
) -> list[TrackItem]:
    """Process the track items for responses."""
    return [
        process_track_item(
            mass_client=mass_client,
            track_item=track_item,
            config_entry_id=config_entry_id,
            token=token,
            proxy_inaccessible=proxy_inaccessible,
            image_size=image_size,
        )
        for track_item in track_items
    ]


def process_track_item(
    *,
    mass_client: MusicAssistantClient,
    track_item: Track | Radio | PodcastEpisode | Audiobook | SoundEffect,
    config_entry_id: str,
    token: str,
    proxy_inaccessible: bool,
    image_size: ImageSize | None = None,
) -> TrackItem:
    """Process a single track item for response."""
    image = get_image_url_or_proxy(
        mass_client=mass_client,
        media_item=track_item,
        config_entry_id=config_entry_id,
        token=token,
        proxy_inaccessible=proxy_inaccessible,
        size=image_size,
    )
    album = cast("Album | None", track_item.album) if hasattr(track_item, "album") else None
    media_album_name = album.name if album else None
    media_title = track_item.name
    media_content_id = track_item.uri or ""
    favorite = track_item.favorite or False
    artists = get_media_artists_string(track_item)
    duration = track_item.duration or 0
    return TrackItem(
        media_title=media_title,
        media_content_id=media_content_id,
        duration=duration,
        media_image=image,
        favorite=favorite,
        media_album_name=media_album_name,
        media_artist=artists,
        available=track_item.available,
    )


def process_queue_items(
    *,
    mass_client: MusicAssistantClient,
    queue_items: Sequence[QueueItem],
    config_enry_id: str,
    token: str,
    proxy_inaccessible: bool,
) -> list[QueueItemRecord]:
    """Process queue items."""
    return [
        process_queue_item(
            mass_client=mass_client,
            queue_item=queue_item,
            config_entry_id=config_enry_id,
            token=token,
            proxy_inaccessible=proxy_inaccessible,
        )
        for queue_item in queue_items
    ]


def process_queue_item(
    *,
    mass_client: MusicAssistantClient,
    queue_item: QueueItem,
    config_entry_id: str,
    token: str,
    proxy_inaccessible: bool,
) -> QueueItemRecord:
    """Process a single queue item."""
    image = get_image_url_or_proxy(
        mass_client=mass_client,
        media_item=queue_item,
        config_entry_id=config_entry_id,
        token=token,
        proxy_inaccessible=proxy_inaccessible,
    )
    media_item = queue_item.media_item
    album_name = get_media_album_name(media_item=media_item)
    media_title = media_item.name if media_item else ""
    media_content_id = media_item.uri if media_item else ""
    favorite = (media_item.favorite if media_item else "") or False
    artists = get_media_artists_string(media_item)
    return QueueItemRecord(
        queue_item_id=queue_item.queue_item_id,
        media_title=media_title,
        media_album_name=album_name,
        media_artist=artists,
        media_content_id=media_content_id or "",
        media_image=image or "",
        favorite=favorite,
        available=queue_item.available,
        duration=queue_item.duration,
    )


def get_media_artists_string(media_item: PlayableMediaItemType | None) -> str:
    """Return the media artists as a joined string if they are present."""
    if isinstance(media_item, Audiobook):
        artists = media_item.authors
    elif isinstance(media_item, (Track, Album)):
        artists = media_item.artists
    else:
        return ""
    return ", ".join([artist if isinstance(artist, str) else artist.name for artist in artists])


def get_media_album_name(media_item: PlayableMediaItemType | None) -> str:
    """Return the media album name if present."""
    if not isinstance(media_item, (Track)):
        return ""
    album = media_item.album
    if not album:
        return ""
    return album.name


async def get_track_from_uri(
    client: MusicAssistantClient,
    media_uri: MediaURI,
    username: str | None = None,
) -> Track | None:
    """Get the track for a media URI."""
    try:
        track = await client.music.get_track(
            item_id=media_uri.item_id,
            provider_instance_id_or_domain=media_uri.provider,
            user=username,
        )
    except MediaNotFoundError:
        return None
    except MusicAssistantError:
        msg = f"Could not get media image for URI {media_uri}: No controller for media type"
        logger.info(msg)
        return None
    except InvalidProviderURI:
        msg = f"Could not get media image for URI {media_uri}: URI is invalid."
        logger.info(msg)
        return None
    return track


async def get_lyrics_for_media_uri(
    client: MusicAssistantClient,
    track_uri: MediaURI,
    lyrics_type: LyricsType,
    username: str | None = None,
) -> TrackLyrics:
    """Get the lyrics for a media item."""
    track = await get_track_from_uri(client=client, media_uri=track_uri)
    if not track:
        return TrackLyrics()
    return await get_lyrics_for_track(client=client, track=track, lyrics_type=lyrics_type, username=username)


async def get_lyrics_for_track(
    client: MusicAssistantClient,
    track: Track,
    lyrics_type: LyricsType,
    username: str | None = None,
) -> TrackLyrics:
    """Get the lyrics for a media item."""
    lyrics, lrc_lyrics = await client.metadata.get_track_lyrics(track=track, user=username)
    if lyrics_type == LyricsType.DEFAULT:
        return TrackLyrics(lyrics=lyrics)
    if lyrics_type == LyricsType.LRC_LYRICS:
        return TrackLyrics(lrc_lyrics=lrc_lyrics)
    return TrackLyrics(lyrics=lyrics, lrc_lyrics=lrc_lyrics)


def generate_media_uri_with_domain(
    *,
    client: MusicAssistantClient,
    uri: str,
    return_assumed_if_not_found: bool = False,
) -> MediaURIWithDomain:
    """Generate a media URI with the domain included."""
    initial_uri = MediaURI(uri=uri)
    provider = client.get_provider(provider_instance_or_domain=initial_uri.provider)
    if not provider:
        if not return_assumed_if_not_found:
            msg = f"Cannot find domain for provider {initial_uri.provider}!"
            raise ServiceValidationError(msg)
        """Cannot find provider and params allow assuming."""
        assumed_domain = initial_uri.provider.split("-")[0]
        return MediaURIWithDomain(uri=initial_uri.uri, domain=assumed_domain)
    return MediaURIWithDomain(uri=initial_uri.uri, domain=provider.domain)
