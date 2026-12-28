"""Actions controller."""

import logging
from typing import TYPE_CHECKING, Any, Literal, overload

from homeassistant.core import callback
from homeassistant.exceptions import ServiceValidationError
from music_assistant_models.enums import ImageType, MediaType, ProviderFeature
from music_assistant_models.media_items import (
    Album,
    Artist,
    BrowseFolder,
    ItemMapping,
    Track,
)

from .const import (
    ATTR_MEDIA_CONTENT_ID,
    ATTR_QUEUE_ID,
    CONF_DOWNLOAD_LOCAL,
    DEFAULT_QUEUE_ITEMS_LIMIT,
    DEFAULT_QUEUE_ITEMS_OFFSET,
    DYNAMIC_PLAYLIST_PROVIDER_ID,
    ImageSize,
    LyricsType,
)
from .controller import MassQueueController
from .util.images import get_image, resize_queue_images
from .util.media_items import (
    get_lyrics_for_media_uri,
    process_playlist_items,
    process_podcast_episodes,
    process_track_items,
)
from .util.models.mass_queue import MediaURI, TrackLyrics, generate_media_uri
from .util.models.media_item import (
    RecommendationItem,
    RecommendationList,
)
from .util.validation import ensure_entity_exists, ensure_image_size

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from music_assistant_client import MusicAssistantClient
    from music_assistant_models.media_items import (
        Playlist,
        Podcast,
    )

    from .util.models.media_item import (
        PlaylistItem,
        PodcastEpisodeItem,
        QueueItemRecord,
        TrackItem,
    )


logger = logging.getLogger(__name__)


class MassQueueActions:
    """Class to manage Music Assistant actions."""

    def __init__(
        self,
        hass: HomeAssistant,
        mass_client: MusicAssistantClient,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize class."""
        self._hass = hass
        self._client = mass_client
        self._config_entry = config_entry
        self._proxy_inaccessible = config_entry.options.get(CONF_DOWNLOAD_LOCAL, False)
        self._controller = MassQueueController(hass, mass_client, config_entry)

    def setup_controller(self):
        """Setup the Mass Queue controller."""
        self._hass.loop.create_task(self._controller.begin_monitoring())

    @overload
    def get_queue_id(self, *, entity_id: str, raise_on_fail: Literal[True]) -> str: ...
    @overload
    def get_queue_id(self, *, entity_id: str, raise_on_fail=False) -> str | None: ...
    @overload
    def get_queue_id(self, *, entity_id: str) -> str | None: ...

    def get_queue_id(self, *, entity_id: str, raise_on_fail: bool = False) -> str | None:
        """Get the queue ID for an entity."""
        entity = self._hass.states.get(entity_id)
        if not entity:
            msg = f"Entity {entity_id} could not be found!"
            raise ServiceValidationError(msg)
        attrs = entity.attributes
        queue_id = attrs.get(ATTR_QUEUE_ID)
        if not queue_id and raise_on_fail:
            msg = f"No queue ID for entity {entity_id}found!"
            raise ServiceValidationError(msg)
        return queue_id

    async def get_queue_items(
        self,
        *,
        entity_id: str,
        limit: int | None = None,
        offset: int | None = None,
        limit_before: int | None = None,
        limit_after: int | None = None,
        image_size: str | ImageSize | None = None,
    ) -> list[QueueItemRecord]:
        """Retrieve the items in a single queue."""
        msg = f"Getting queue items for entity {entity_id} with params: Limit: {limit}, Offset: {offset}, Limit before: {limit_before}, Limit After {limit_after}"
        logger.debug(msg)
        queue_id = self.get_queue_id(entity_id=entity_id)
        msg = f"Queue ID: {queue_id}"
        logger.debug(msg)
        if not queue_id:
            msg = f"Cannot find queue ID for entity {entity_id}."
            logger.debug(msg)
            return []
        queue = self._controller.queues.get_queue(queue_id)
        msg = f"Got queue: {queue}"
        logger.debug(msg)
        if not queue or not queue.queue_data or not queue.processed_queue_items:
            logger.debug("Missing one or more of queue, queue_data, or processed queue items!")
            return []
        queue_data = queue.queue_data
        logger.debug("Got queue data.")
        idx = queue_data.current_index or 0
        if limit_before:
            offset = idx - limit_before
        limit_before = limit_before or 0
        if limit_after:
            limit = limit_before + limit_after + 1
        if offset is None:
            offset = idx + DEFAULT_QUEUE_ITEMS_OFFSET
        if limit is None:
            limit = DEFAULT_QUEUE_ITEMS_LIMIT
        offset = max(offset, 0)
        msg = f"Using: Entity ID {entity_id}, Limit: {limit}, Offset: {offset}"
        logger.debug(msg)
        msg = f"Total queue items: {len(queue.queue_items) if queue.queue_items else 'No queue found!'}"
        logger.debug(msg)
        msg = f"Total processed queue items: {len(queue.processed_queue_items) if queue.processed_queue_items else 'No queue found!'}"
        logger.debug(msg)
        queue_items = queue.processed_queue_items[offset : offset + limit]
        if image_size:
            size = ensure_image_size(image_size)
            return await resize_queue_images(mass_client=self._client, queue_items=queue_items, image_size=size)
        return queue_items

    async def remove_queue_item(self, *, entity_id: str, queue_item_id: str, username: str | None = None) -> None:
        """Remove selected item from the queue."""
        msg = f"Got request to remove queue item ID {queue_item_id} on entity {entity_id}"
        logger.debug(msg)
        queue_id = self.get_queue_id(entity_id=entity_id, raise_on_fail=True)
        await self._client.player_queues.delete_item(queue_id=queue_id, item_id_or_index=queue_item_id, user=username)

    async def move_queue_item_up(self, *, entity_id: str, queue_item_id: str, username: str | None = None) -> None:
        """Move the selected item up one spot in the queue."""
        msg = f"Got request to move queue item ID {queue_item_id} up on entity {entity_id}"
        logger.debug(msg)
        queue_id = self.get_queue_id(entity_id=entity_id, raise_on_fail=True)
        await self._client.player_queues.move_item(
            queue_id=queue_id,
            queue_item_id=queue_item_id,
            pos_shift=-1,
            user=username,
        )

    async def move_queue_item_down(self, *, entity_id: str, queue_item_id: str, username: str | None = None) -> None:
        """Move the selected item down one spot in the queue."""
        msg = f"Got request to move queue item ID {queue_item_id} down on entity {entity_id}"
        logger.debug(msg)
        queue_id = self.get_queue_id(entity_id=entity_id, raise_on_fail=True)
        await self._client.player_queues.move_item(
            queue_id=queue_id,
            queue_item_id=queue_item_id,
            pos_shift=1,
            user=username,
        )

    async def move_queue_item_next(self, *, entity_id: str, queue_item_id: str, username: str | None = None) -> None:
        """Move the selected item to the next spot in the queue."""
        msg = f"Got request to move queue item ID {queue_item_id} next on entity {entity_id}"
        logger.debug(msg)
        queue_id = self.get_queue_id(entity_id=entity_id, raise_on_fail=True)
        await self._client.player_queues.move_item(
            queue_id=queue_id,
            queue_item_id=queue_item_id,
            pos_shift=0,
            user=username,
        )

    async def skip(self, *, entity_id: str, seconds: int, username: str | None = None) -> None:
        """Skip forwards/backwards by x seconds."""
        msg = f"Got request to skip {seconds} seconds on player {entity_id}."
        logger.debug(msg)
        queue_id = self.get_queue_id(entity_id=entity_id, raise_on_fail=True)
        await self._client.player_queues.skip(queue_id=queue_id, seconds=seconds, user=username)

    async def play_queue_item(self, *, entity_id: str, queue_item_id: str, username: str | None = None) -> None:
        """Play selected item in the queue."""
        msg = f"Got request to play queue item ID {queue_item_id} on {entity_id}"
        logger.debug(msg)
        queue_id = self.get_queue_id(entity_id=entity_id, raise_on_fail=True)
        await self._client.player_queues.play_index(queue_id=queue_id, index=queue_item_id, user=username)

    async def send_command(self, *, command: str, data: dict) -> Any:
        """Send a command to Music Assistant."""
        msg = f"Got request to send command {command}"
        if data:
            msg += f" with data: {data}"
        logger.debug(msg)
        return await self._client.send_command(command, require_schema=None, **data)

    async def unfavorite_current_item(self, *, entity_id: str) -> None:
        """Unfavorite a single item."""
        msg = f"Unfavoriting current playing track on {entity_id}"
        logger.debug(msg)
        entity = ensure_entity_exists(self._hass, entity_id)
        media_content_id = entity.attributes[ATTR_MEDIA_CONTENT_ID]
        if not media_content_id:
            msg = f"Cannot unfavorite - nothing playing on {entity_id}!"
            raise ServiceValidationError(msg)
        uri = MediaURI(uri=media_content_id)
        media_type = MediaType(uri.media_type)
        await self._client.music.remove_item_from_favorites(media_type=media_type, library_item_id=uri.item_id)

    async def get_recommendations(
        self,
        *,
        providers: list[str] | None,
        username: str | None = None,
        image_size: str | ImageSize | None = None,
    ) -> list[RecommendationList]:
        """Get recommendations from the passed providers."""
        msg = f"Getting recommendations from providers {providers}"
        logger.debug(msg)
        recs = await self._client.music.recommendations(user=username)
        if providers:
            rec_providers = {rec.provider for rec in recs}
            used_rec_providers = {
                rec_provider
                for rec_provider in rec_providers
                for provider in providers
                if rec_provider.startswith(provider)
            }
            filtered_recommendations = [rec for rec in recs if rec.provider in used_rec_providers]
        else:
            filtered_recommendations = recs
        result = []
        for rec in filtered_recommendations:
            items = await self.get_recommendation_items(
                provider=rec.provider,
                item_id=rec.item_id,
                username=username,
                image_size=image_size,
            )
            image = (
                await get_image(mass_client=self._client, image=rec.image, download_local=self._proxy_inaccessible)
                if rec.image
                else None
            )
            result.append(
                RecommendationList(
                    item_id=rec.item_id,
                    provider=rec.provider,
                    sort_name=rec.sort_name,
                    name=rec.name,
                    uri=rec.uri,
                    icon=rec.icon,
                    image=image,
                    items=items,
                ),
            )
        return result

    async def get_recommendation_items(
        self,
        *,
        provider: str,
        item_id: str,
        username: str | None = None,
        image_size: str | ImageSize | None = None,
    ) -> list[RecommendationItem]:
        """Retrieve the recommendation items."""
        msg = f"Getting recommendation items for provider {provider}, item ID {item_id}"
        logger.debug(msg)
        rec_items = await self._client.music.recommendation_items(provider=provider, item_id=item_id, user=username)
        result = []
        for item in rec_items:
            rec_item_id = item.item_id
            name = item.name
            uri = item.uri
            if not uri:
                continue
            sort_name = item.sort_name
            media_type = item.media_type
            if not isinstance(item, (ItemMapping, BrowseFolder)):
                metadata = item.metadata
                images = metadata.images
                acceptable_images = [image for image in images or [] if image.type == ImageType.THUMB]
            else:
                acceptable_images = None
            image_size = ensure_image_size(image_size) if image_size else None
            image_url = (
                await get_image(
                    mass_client=self._client,
                    image=acceptable_images[0],
                    download_local=self._proxy_inaccessible,
                    size=image_size,
                )
                if acceptable_images
                else None
            )
            result.append(
                RecommendationItem(
                    item_id=rec_item_id,
                    name=name,
                    sort_name=sort_name,
                    uri=uri,
                    image=image_url,
                    media_type=media_type,
                ),
            )
        return result

    async def get_group_volume(self, *, entity_id: str) -> int:
        """Get the group volume using a player in the group to find it."""
        msg = f"Getting group volume for {entity_id}"
        logger.debug(msg)
        queue_id = self.get_queue_id(entity_id=entity_id, raise_on_fail=False)
        if not queue_id:
            return 0
        player = self._client.players.get(queue_id)
        if not player:
            return 0
        return player.group_volume or player.volume_level or 0

    async def set_group_volume(self, *, entity_id: str, volume_level: int) -> None:
        """Set the volume for a group player."""
        msg = f"Setting group volume for {entity_id} to {volume_level}"
        logger.debug(msg)
        player_id = self.get_queue_id(entity_id=entity_id, raise_on_fail=True)
        await self._client.players.group_volume(player_id=player_id, volume_level=volume_level)

    async def get_playlist_tracks(
        self,
        *,
        playlist_uri: str,
        username: str | None = None,
        image_size: str | ImageSize | None = None,
    ) -> list[PlaylistItem]:
        """Get the tracks in a playlist."""
        msg = f"Getting playlist tracks for URI {playlist_uri}"
        logger.debug(msg)
        uri = MediaURI(uri=playlist_uri)
        provider = uri.provider
        item_id = uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        resp = await self._client.music.get_playlist_tracks(
            item_id=item_id,
            provider_instance_id_or_domain=provider,
            user=username,
        )
        image_size = ensure_image_size(image_size) if image_size else None
        return process_playlist_items(
            mass_client=self._client,
            track_items=resp,
            config_entry_id=self._config_entry.entry_id,
            token=self._config_entry.runtime_data.token,
            proxy_inaccessible=self._proxy_inaccessible,
            image_size=image_size,
        )

    async def get_album_tracks(
        self,
        *,
        album_uri: str,
        username: str | None = None,
        image_size: str | ImageSize | None = None,
    ) -> list[TrackItem]:
        """Get the tracks on an album."""
        msg = f"Getting album tracks for URI {album_uri}"
        logger.debug(msg)
        proper_uri = await self.get_proper_provider_uri(uri=album_uri)
        provider = proper_uri.provider
        item_id = proper_uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        resp = await self._client.music.get_album_tracks(
            item_id=item_id,
            provider_instance_id_or_domain=provider,
            user=username,
        )
        image_size = ensure_image_size(image_size) if image_size else None
        return process_track_items(
            mass_client=self._client,
            track_items=resp,
            config_entry_id=self._config_entry.entry_id,
            token=self._config_entry.runtime_data.token,
            proxy_inaccessible=self._proxy_inaccessible,
            image_size=image_size,
        )

    async def get_artist_tracks(
        self,
        *,
        artist_uri: str,
        username: str | None = None,
        image_size: str | ImageSize | None = None,
    ) -> list[TrackItem]:
        """Get the tracks for an artist."""
        msg = f"Getting tracks for artist URI {artist_uri}"
        logger.debug(msg)
        proper_uri = await self.get_proper_provider_uri(uri=artist_uri)
        provider = proper_uri.provider
        item_id = proper_uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        resp = await self._client.music.get_artist_tracks(
            item_id=item_id,
            provider_instance_id_or_domain=provider,
            user=username,
        )
        image_size = ensure_image_size(image_size) if image_size else None
        return process_track_items(
            mass_client=self._client,
            track_items=resp,
            config_entry_id=self._config_entry.entry_id,
            token=self._config_entry.runtime_data.token,
            proxy_inaccessible=self._proxy_inaccessible,
            image_size=image_size,
        )

    async def get_podcast_episodes(
        self,
        *,
        podcast_uri: str,
        username: str | None = None,
        image_size: str | ImageSize | None = None,
    ) -> list[PodcastEpisodeItem]:
        """Retrieve episodes for a podcast."""
        msg = f"Getting episodes for podcast URI {podcast_uri}"
        logger.debug(msg)
        proper_uri = await self.get_proper_provider_uri(uri=podcast_uri)
        provider = proper_uri.provider
        item_id = proper_uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        resp = await self._client.music.get_podcast_episodes(
            item_id=item_id,
            provider_instance_id_or_domain=provider,
            user=username,
        )
        image_size = ensure_image_size(image_size) if image_size else None
        return process_podcast_episodes(
            mass_client=self._client,
            podcast_episodes=resp,
            config_entry_id=self._config_entry.entry_id,
            token=self._config_entry.runtime_data.token,
            proxy_inaccessible=self._proxy_inaccessible,
            image_size=image_size,
        )

    async def get_album(self, *, album_uri: str, username: str | None = None) -> Album:
        """Retrieve details for an album."""
        msg = f"Getting details for album {album_uri}"
        logger.debug(msg)
        uri = MediaURI(uri=album_uri)
        provider = uri.provider
        item_id = uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        return await self._client.music.get_album(
            item_id=item_id,
            provider_instance_id_or_domain=provider,
            user=username,
        )

    async def get_artist(self, *, artist_uri: str, username: str | None = None) -> Artist:
        """Retrieve details for an artist."""
        msg = f"Getting details for artist {artist_uri}"
        logger.debug(msg)
        uri = MediaURI(uri=artist_uri)
        provider = uri.provider
        item_id = uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        return await self._client.music.get_artist(
            item_id=item_id,
            provider_instance_id_or_domain=provider,
            user=username,
        )

    async def get_playlist(self, *, playlist_uri: str, username: str | None = None) -> Playlist:
        """Retrieve details for a playlist."""
        msg = f"Getting details for playlist {playlist_uri}"
        logger.debug(msg)
        uri = MediaURI(uri=playlist_uri)
        provider = uri.provider
        item_id = uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        return await self._client.music.get_playlist(
            item_id=item_id,
            provider_instance_id_or_domain=provider,
            user=username,
        )

    async def get_podcast(self, *, podcast_uri: str, username: str | None = None) -> Podcast:
        """Retrieve details for a podcast."""
        msg = f"Getting details for podcast {podcast_uri}"
        logger.debug(msg)
        uri = MediaURI(uri=podcast_uri)
        provider = uri.provider
        item_id = uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        return await self._client.music.get_podcast(
            item_id=item_id,
            provider_instance_id_or_domain=provider,
            user=username,
        )

    async def get_similar_artists(self, *, artist_uri: str) -> list[Artist]:
        """Retrieve a list of similar artists."""
        msg = f"Finding similar artists for {artist_uri}"
        logger.debug(msg)
        proper_uri = await self.get_proper_provider_uri(uri=artist_uri)
        provider = proper_uri.provider
        item_id = proper_uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        try:
            return await self._client.music.similar_artists(item_id=item_id, provider_instance_id_or_domain=provider)
        except AttributeError:
            # Older client version - use manual command.
            data = await self._client.send_command(
                "music/artists/similar_artists",
                item_id=item_id,
                provider_instance_id_or_domain=provider,
            )
            return [Artist.from_dict(artist) for artist in data]

    async def get_similar_tracks(self, *, track_uri: str, image_size: str | ImageSize | None = None) -> list[TrackItem]:
        """Retrieve similar tracks."""
        msg = f"Finding similar tracks to {track_uri}"
        logger.debug(msg)
        uri = MediaURI(uri=track_uri)
        provider = uri.provider
        item_id = uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        try:
            data = await self._client.music.similar_tracks(item_id=item_id, provider_instance_id_or_domain=provider)
        except AttributeError:
            # Older client version - use manual command.
            resp = await self._client.send_command(
                "music/tracks/similar_tracks",
                item_id=item_id,
                provider_instance_id_or_domain=provider,
            )
            data = [Track.from_dict(track) for track in resp]
        image_size = ensure_image_size(image_size) if image_size else None
        return process_track_items(
            mass_client=self._client,
            track_items=data,
            config_entry_id=self._config_entry.entry_id,
            token=self._config_entry.runtime_data.token,
            proxy_inaccessible=self._proxy_inaccessible,
            image_size=image_size,
        )

    async def remove_playlist_tracks(
        self,
        *,
        playlist_id: str | int,
        positions_to_remove: list[int],
        username: str | None = None,
    ) -> None:
        """Remove one or more items from a playlist based on position."""
        msg = f"Removing from {playlist_id} items at positions {positions_to_remove}"
        logger.debug(msg)
        await self._client.music.remove_playlist_tracks(
            db_playlist_id=playlist_id,
            positions_to_remove=tuple(positions_to_remove),
            user=username,
        )

    async def clear_queue_from_here(self, *, entity_id: str, username: str | None = None) -> None:
        """Clear queue after current position."""
        queue_id = self.get_queue_id(entity_id=entity_id, raise_on_fail=True)
        queue = self._controller.queues.get_queue(queue_id)
        if not queue or not queue.queue_items or not queue.queue_data:
            msg = f"Could not find queue for {entity_id}"
            raise ServiceValidationError(msg)
        queue_data = queue.queue_data
        current_index = queue_data.current_index
        if not current_index:
            msg = f"Queue for entity {entity_id} doesn't have an index!"
            raise ServiceValidationError(msg)
        items = queue.queue_items[current_index + 1 :]
        for item in items:
            await self._client.player_queues.delete_item(
                queue_id=queue_id,
                item_id_or_index=item.queue_item_id,
                user=username,
            )

    async def get_artist_top_tracks(
        self,
        *,
        artist_uri: str,
        image_size: str | ImageSize | None = None,
    ) -> list[TrackItem]:
        """Retrieve the top tracks for an artist."""
        msg = f"Getting top tracks for artist URI {artist_uri}"
        logger.debug(msg)
        proper_uri = await self.get_proper_provider_uri(uri=artist_uri)
        provider = proper_uri.provider
        item_id = proper_uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        try:
            data = await self._client.music.top_tracks(item_id, provider)
        except AttributeError:
            # Older client version - use manual command.
            resp = await self._client.send_command(
                "music/artists/top_tracks",
                item_id=item_id,
                provider_instance_id_or_domain=provider,
            )
            data = [Track.from_dict(item) for item in resp]
        image_size = ensure_image_size(image_size) if image_size else None
        return process_track_items(
            mass_client=self._client,
            track_items=data,
            config_entry_id=self._config_entry.entry_id,
            token=self._config_entry.runtime_data.token,
            proxy_inaccessible=self._proxy_inaccessible,
            image_size=image_size,
        )

    async def get_artist_top_albums(self, *, artist_uri: str) -> list[Album]:
        """Retrieve the top albums for an artist."""
        msg = f"Getting top albums for artist URI {artist_uri}"
        logger.debug(msg)
        proper_uri = await self.get_proper_provider_uri(uri=artist_uri)
        provider = proper_uri.provider
        item_id = proper_uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        try:
            return await self._client.music.top_albums(item_id, provider)
        except AttributeError:
            # Older client version - use manual command.
            albums = await self._client.send_command(
                "music/artists/top_albums",
                item_id=item_id,
                provider_instance_id_or_domain=provider,
            )
            return [Album.from_dict(album) for album in albums]

    async def get_artist_albums(self, *, artist_uri: str, username: str | None = None) -> list[Album]:
        """Retrieve the albums for an artist."""
        msg = f"Getting albums for artist URI {artist_uri}"
        logger.debug(msg)
        proper_uri = await self.get_proper_provider_uri(uri=artist_uri)
        provider = proper_uri.provider
        item_id = proper_uri.item_id
        msg = f"Provider: {provider}, item ID: {item_id}"
        logger.debug(msg)
        return await self._client.music.get_artist_albums(item_id, provider, user=username)

    async def get_dynamic_playlist(self, uri: str, username: str | None = None) -> Playlist:
        """Retrieve the details for a dynamic playlist based on the URI passed."""
        return await self._client.music.get_playlist(
            item_id=uri,
            provider_instance_id_or_domain=DYNAMIC_PLAYLIST_PROVIDER_ID,
            user=username,
        )

    async def get_dynamic_playlist_tracks(
        self,
        uri: str,
        username: str | None = None,
        image_size: str | ImageSize | None = None,
    ) -> list[TrackItem]:
        """Retrieve the tracks for a dynamic playlist based on the URI passed."""
        resp = await self._client.music.get_playlist_tracks(
            item_id=uri,
            provider_instance_id_or_domain=DYNAMIC_PLAYLIST_PROVIDER_ID,
            user=username,
        )
        image_size = ensure_image_size(image_size) if image_size else None
        return process_track_items(
            mass_client=self._client,
            track_items=resp,
            config_entry_id=self._config_entry.entry_id,
            token=self._config_entry.runtime_data.token,
            proxy_inaccessible=self._proxy_inaccessible,
            image_size=image_size,
        )

    @overload
    async def get_proper_provider_uri(self, *, uri: str) -> MediaURI: ...

    @overload
    async def get_proper_provider_uri(self, *, uri: str, raise_for_error: bool) -> MediaURI | None: ...

    @overload
    async def get_proper_provider_uri(self, *, uri: str, raise_if_missing: bool) -> MediaURI: ...

    @overload
    async def get_proper_provider_uri(
        self,
        *,
        uri: str,
        raise_for_error: Literal[True],
        raise_if_missing: bool,
    ) -> MediaURI: ...

    @overload
    async def get_proper_provider_uri(
        self,
        *,
        uri: str,
        raise_for_error: bool,
        raise_if_missing: bool,
    ) -> MediaURI | None: ...

    async def get_proper_provider_uri(
        self,
        *,
        uri: str,
        raise_for_error: bool = True,
        raise_if_missing: bool = False,
    ) -> MediaURI | None:
        """Get the proper URI for a media item."""
        initial_uri = MediaURI(uri=uri)
        try:
            media_item = await self._client.music.get_item_by_uri(uri=uri)
        except Exception as e:
            if raise_for_error:
                msg = f"Cannot find media item for URI {uri}"
                raise ServiceValidationError(msg) from e
            return None
        if isinstance(media_item, ItemMapping):
            if raise_for_error:
                msg = f"Received ItemMapping instead of MediaItemType for URI {uri}"
                raise ServiceValidationError(msg)
            return None
        mappings = media_item.provider_mappings
        if not mappings:
            if raise_if_missing:
                msg = f"Could not find any provider mappings for URI {uri}"
                raise ServiceValidationError(msg)
            return initial_uri
        discovered_mapping = list(mappings)[0]
        if discovered_mapping.provider_domain == "filesystem_local":
            return initial_uri
        provider = discovered_mapping.provider_instance
        item_id = discovered_mapping.item_id
        media_type = initial_uri.media_type
        return generate_media_uri(provider=provider, media_type=media_type, item_id=item_id)

    async def get_lyrics_for_track_uri(
        self,
        *,
        track_uri: str,
        lyrics_type: LyricsType = LyricsType.DEFAULT,
        username: str | None = None,
    ) -> TrackLyrics:
        """Get the lyrics for a track."""
        uri = await self.get_proper_provider_uri(uri=track_uri)
        return await get_lyrics_for_media_uri(
            client=self._client,
            track_uri=uri,
            lyrics_type=lyrics_type,
            username=username,
        )


def get_provider_features(
    *,
    client: MusicAssistantClient,
    provider_instance_id_or_domain: str,
) -> set[ProviderFeature] | None:
    """Get the supported features for a provider."""
    provider = client.get_provider(provider_instance_or_domain=provider_instance_id_or_domain, return_unavailable=True)
    if not provider:
        return None
    return provider.supported_features


@callback
async def setup_actions(
    hass: HomeAssistant,
    mass_client: MusicAssistantClient,
    entry: ConfigEntry,
) -> MassQueueActions:
    """Initialize Mass Queue Actions controller."""
    actions = MassQueueActions(hass, mass_client, entry)
    actions.setup_controller()
    return actions
