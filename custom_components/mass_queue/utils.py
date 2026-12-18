"""Controllers for the queue and players cache."""

import asyncio
import base64
import logging
import urllib.parse
from typing import TYPE_CHECKING, Any, cast, overload

from aiocache.decorators import cached
from aiocache.serializers import PickleSerializer
from aiohttp import ClientTimeout
from homeassistant.core import HomeAssistant, ServiceCall, State, async_get_hass
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import aiohttp_client
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from music_assistant_models.enums import ImageType
from music_assistant_models.errors import InvalidProviderURI, MediaNotFoundError, MusicAssistantError
from music_assistant_models.media_items import (
    Album,
    Audiobook,
    Track,
)

from .conf_entries import (
    get_config_entry,
    get_mass_queue_entry_for_entity,
    get_music_assistant_config_entry_id_for_entity,
)
from .const import (
    ATTR_CONFIG_ENTRY_ID,
    ATTR_PLAYER_ENTITY,
    ATTR_POSITION,
    ATTR_QUEUE_ID,
    ATTR_QUEUE_ITEM_ID,
    ATTR_URI,
    DOWNLOAD_IMAGE_TIMEOUT,
    IMAGE_SIZES_PX,
    ControlEntityTranslationKeys,
    ImageSize,
    image_sizes,
)
from .models.mass_queue import (
    EntityInfoConnectionInformation,
    EntityInfoEntriesInformation,
    EntityInfoResponse,
    EntityInfoServerConnectionInformation,
    EntityInfoServerInformation,
    PlayerControlEntities,
    QueueInfoResponse,
)
from .models.media_item import PlaylistItem, PodcastEpisodeItem, QueueItemRecord, TrackItem

if TYPE_CHECKING:
    from collections.abc import Sequence

    from homeassistant.helpers.device_registry import DeviceEntry
    from homeassistant.helpers.entity_registry import RegistryEntry
    from music_assistant_client import MusicAssistantClient
    from music_assistant_models.auth import User
    from music_assistant_models.media_items import (
        ItemMapping,
        MediaItemImage,
        MediaItemType,
        PlayableMediaItemType,
        PodcastEpisode,
        Radio,
        SoundEffect,
    )
    from music_assistant_models.queue_item import QueueItem

    from . import MusicAssistantQueueEntryData
    from .actions import MassQueueActions

logger = logging.getLogger(__name__)


def get_mass_client(entity_id: str) -> MusicAssistantClient:
    """Get the Music Assistant Client for an entity."""
    entry = get_mass_queue_entry_for_entity(entity_id=entity_id)
    runtime_data = cast("MusicAssistantQueueEntryData", entry.runtime_data)
    return runtime_data.mass


@overload
def get_actions_controller(*, entity_id: str) -> MassQueueActions: ...


@overload
def get_actions_controller(*, config_entry_id: str) -> MassQueueActions: ...


def get_actions_controller(
    *,
    entity_id: str | None = None,
    config_entry_id: str | None = None,
) -> MassQueueActions:
    """Get the actions controller for the associated entity."""
    if not entity_id and not config_entry_id:
        msg = "Cannot get actions controller - require one of `entity_id` or `config_entry_id`!"
        raise ServiceValidationError(msg)
    if entity_id:
        entry = get_mass_queue_entry_for_entity(entity_id=entity_id)
    elif config_entry_id:
        entry = get_config_entry(config_entry_id=config_entry_id)
    runtime_data = cast("MusicAssistantQueueEntryData", entry.runtime_data)
    return runtime_data.actions


async def resize_queue_images(
    *,
    mass_client: MusicAssistantClient,
    queue_items: list[QueueItemRecord],
    image_size: ImageSize,
) -> list[QueueItemRecord]:
    """Update images for queue items with an updated image size."""
    awaitables = [
        resize_queue_image(
            mass_client=mass_client,
            queue_item=queue_item,
            image_size=image_size,
        )
        for queue_item in queue_items
    ]
    return await asyncio.gather(*awaitables)


async def resize_queue_image(
    *,
    mass_client: MusicAssistantClient,
    queue_item: QueueItemRecord,
    image_size: ImageSize,
) -> QueueItemRecord:
    """Update the image URI for a single queue item with an updated image size."""
    queue_item.media_image = await get_media_image_url_for_media_uri(
        client=mass_client,
        media_uri=queue_item.media_content_id,
        size=image_size,
    )
    return queue_item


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
    )


def get_image_url_or_proxy(
    *,
    mass_client: MusicAssistantClient,
    media_item: QueueItem | Track | Radio | PodcastEpisode | Audiobook | SoundEffect,
    config_entry_id: str,
    token: str,
    image_type: ImageType = ImageType.THUMB,
    proxy_inaccessible: bool,
    size: ImageSize | None = None,
) -> str | None:
    """Retrieves the image URL or proxied image if unavailable."""
    media_image = mass_client.music.get_media_item_image(media_item, type=image_type)
    if not media_image:
        return None
    if media_image.remotely_accessible:
        return get_image_url_for_media_image(client=mass_client, media_image=media_image, size=size)
    return (
        get_image_proxy_url(media_item=media_item, config_entry_id=config_entry_id, token=token, size=size)
        if proxy_inaccessible
        else None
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


async def get_image_for_item(
    *,
    mass_client: MusicAssistantClient,
    queue_item: QueueItem | Track | Radio | PodcastEpisode | Audiobook | SoundEffect,
    download_local: bool,
    image_type: ImageType = ImageType.THUMB,
    size: ImageSize | None = None,
) -> str | None:
    """Get the image URL or b64-encoded string for an image.

    If `download_local` is True and the image is not accessible, returns a b64 encoded string instead.
    """
    media_image = mass_client.music.get_media_item_image(queue_item, type=image_type)
    return (
        await get_image(mass_client=mass_client, image=media_image, download_local=download_local, size=size)
        if media_image
        else None
    )


async def get_image(
    *,
    mass_client: MusicAssistantClient,
    image: MediaItemImage,
    download_local: bool,
    size: ImageSize | None = None,
) -> str:
    """Get the image URL or b64-encoded string for an image.

    If `download_local` is True and the image is not accessible, returns a b64 encoded string instead.
    """
    if not image.remotely_accessible and download_local:
        return await get_local_image(mass_client=mass_client, image=image, size=size)
    return get_image_url_for_media_image(client=mass_client, media_image=image, size=size)


async def get_local_image(
    *,
    mass_client: MusicAssistantClient,
    image: MediaItemImage,
    size: ImageSize | None = None,
) -> str:
    """Download and encode the URL from the image."""
    url = get_image_url_for_media_image(client=mass_client, media_image=image, size=size)
    return await _download_local_image(url)


@cached(serializer=PickleSerializer(), ttl=43200)  # 12 hours
async def _download_local_image(url: str) -> str:
    """Download the image from the URL passed."""
    hass = async_get_hass()
    session = aiohttp_client.async_get_clientsession(hass)
    timeout = ClientTimeout(total=DOWNLOAD_IMAGE_TIMEOUT)
    try:
        req = await session.get(url, timeout=timeout)
        req.raise_for_status()
        read = await req.content.read()
    except Exception:
        msg = "Received exception when downloading image:"
        logger.exception(msg)
    return f"data:image;base64,{base64.b64encode(read).decode('utf-8')}"


def ensure_queue_item_id(call: ServiceCall) -> str:
    """Ensures the entity ID is present in the call and is a string."""
    queue_item_id = call.data.get(ATTR_QUEUE_ITEM_ID)
    if not queue_item_id:
        msg = "No queue item ID received in service call!"
        raise ServiceValidationError(msg)
    if not isinstance(queue_item_id, str):
        msg = f"Expected string for queue item ID, received {type(queue_item_id)}."
        raise ServiceValidationError(msg)
    return queue_item_id


def ensure_config_entry_id(call: ServiceCall) -> str:
    """Ensures the entity ID is present in the call and is a string."""
    config_entry_id = call.data.get(ATTR_CONFIG_ENTRY_ID)
    if not config_entry_id:
        msg = "No config entry ID received in service call!"
        raise ServiceValidationError(msg)
    if not isinstance(config_entry_id, str):
        msg = f"Expected string for config entry ID, received {type(config_entry_id)}."
        raise ServiceValidationError(msg)
    return config_entry_id


def ensure_entity_id(call: ServiceCall) -> str:
    """Ensures the entity ID is present in the call and is a string."""
    entity_id = call.data.get(ATTR_PLAYER_ENTITY)
    if not entity_id:
        msg = "No entity ID received in service call!"
        raise ServiceValidationError(msg)
    if not isinstance(entity_id, str):
        msg = f"Expected string for entity ID, received {type(entity_id)}."
        raise ServiceValidationError(msg)
    return entity_id


def ensure_entity_exists(hass: HomeAssistant, entity_id: str) -> State:
    """Ensures the entity exists."""
    entity = hass.states.get(entity_id)
    if not isinstance(entity, State):
        msg = f"Could not find entity with entity ID {entity_id}!"
        raise ServiceValidationError(msg)
    return entity


def ensure_uri(call: ServiceCall) -> str:
    """Ensure URI was passed and was a string."""
    uri = call.data.get(ATTR_URI)
    if not uri:
        msg = "No URI received in service call!"
        raise ServiceValidationError(msg)
    if not isinstance(uri, str):
        msg = f"Expected string for URI, received {type(uri)}."
        raise ServiceValidationError(msg)
    return uri


def ensure_image_size(size: Any) -> ImageSize:
    """Ensure the image size passed is a valid size."""
    if isinstance(size, str):
        if size.lower() in IMAGE_SIZES_PX:
            return IMAGE_SIZES_PX[size]
        if size.isnumeric():
            size = int(size)
    if size not in image_sizes:
        msg = f"Unsupported size {size}, expected one of {', '.join(image_sizes)}"
        logger.info(msg)
        raise ServiceValidationError(msg)
    return cast("ImageSize", size)


def find_control_entity(entries: list[RegistryEntry], translation_key: ControlEntityTranslationKeys) -> str | None:
    """Finds the control entity for a device via the translation key."""
    for entry in entries:
        if entry.translation_key == translation_key:
            return entry.entity_id
    return None


def get_control_entities(entity_id: str) -> PlayerControlEntities:
    """Get the control entities for a player via its entity ID."""
    hass = async_get_hass()
    registry = er.async_get(hass)
    entry = registry.async_get(entity_id)
    if not entry:
        return PlayerControlEntities()
    device_id = entry.device_id
    if not device_id:
        return PlayerControlEntities()
    entries = er.async_entries_for_device(registry, device_id=device_id)

    return PlayerControlEntities(
        favorite=find_control_entity(entries, ControlEntityTranslationKeys.FAVORITE),
        crossfade=find_control_entity(entries, ControlEntityTranslationKeys.CROSSFADE),
        autoplay=find_control_entity(entries, ControlEntityTranslationKeys.AUTOPLAY),
        bass=find_control_entity(entries, ControlEntityTranslationKeys.BASS),
        treble=find_control_entity(entries, ControlEntityTranslationKeys.TREBLE),
        loudness=find_control_entity(entries, ControlEntityTranslationKeys.LOUDNESS),
        night_mode=find_control_entity(entries, ControlEntityTranslationKeys.NIGHT_MODE),
        speech_enhancement=find_control_entity(entries, ControlEntityTranslationKeys.SPEECH_ENHANCEMENT),
    )


def get_entity_info(hass: HomeAssistant, entity_id: str) -> EntityInfoResponse:
    """Retrieve information on an entity."""
    client = get_mass_client(entity_id)
    state = hass.states.get(entity_id)
    if not state:
        msg = f"Could not find any entities matching {entity_id}!"
        raise ServiceValidationError(msg)
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    entity = entity_registry.async_get(entity_id)
    assert entity
    dev_id = entity.device_id
    if not dev_id:
        msg = f"Could not find device for entity {entity_id}!"
        raise ServiceValidationError(msg)
    dev = cast("DeviceEntry", device_registry.async_get(dev_id))
    assert dev
    identifiers = dev.identifiers
    player_id = [_id[1] for _id in identifiers if _id[0] == "music_assistant"][0]
    player = client.players.get(player_id)

    if not player:
        msg = f"Entity {entity_id} is not available yet."
        raise ServiceValidationError(msg)

    mass_entry_id = get_music_assistant_config_entry_id_for_entity(entity_id)
    mass_queue_entry = get_mass_queue_entry_for_entity(entity_id)
    mass_queue_id = mass_queue_entry.entry_id

    queue_id = state.attributes.get(ATTR_QUEUE_ID)

    server_info = client.server_info
    if not server_info:
        msg = "Could not get server info!"
        raise ServiceValidationError(msg)
    server_url = server_info.base_url
    ws_url = client.connection.ws_server_url

    config_url = dev.configuration_url
    manufacturer = dev.manufacturer
    model = dev.model
    available = player.available
    can_group_with = player.can_group_with
    ip_address = player.device_info.ip_address
    features = list(player.supported_features)
    name = player.name
    provider = player.provider
    synced_to = player.synced_to
    player_type = player.type
    server_connection = EntityInfoServerConnectionInformation(
        url=server_url,
        websocket=ws_url,
    )
    entries = EntityInfoEntriesInformation(
        music_assistant=mass_entry_id,
        mass_queue=mass_queue_id,
    )
    connection = EntityInfoConnectionInformation(
        configuration_url=config_url,
        url=ip_address,
    )
    return EntityInfoResponse(
        available=available,
        can_group_with=can_group_with,
        connection=connection,
        entries=entries,
        features=features,
        manufacturer=manufacturer,
        model=model,
        name=name,
        player_id=player_id,
        provider=provider,
        queue_id=queue_id,
        server=EntityInfoServerInformation(connection=server_connection),
        synced_to=synced_to,
        type=player_type,
        control_entities=get_control_entities(entity_id),
    )


def get_queue_info(hass: HomeAssistant, entity_id: str) -> QueueInfoResponse | None:
    """Return the information for a queue."""
    client = get_mass_client(entity_id)
    state = hass.states.get(entity_id)
    if not state:
        msg = f"Could not find any entities matching {entity_id}!"
        raise ServiceValidationError(msg)
    queue_id = state.attributes.get(ATTR_QUEUE_ID)
    if not queue_id:
        return None
    queue_info = client.player_queues.get(queue_id)
    if not queue_info:
        return None
    return QueueInfoResponse(
        autoplay_enabled=queue_info.autoplay_enabled,
        crossfade_enabled=queue_info.crossfade_enabled,
        display_name=queue_info.display_name,
        ended=queue_info.ended,
        flow_mode=queue_info.flow_mode,
        playback_speed=queue_info.playback_speed,
        smart_fades_active=queue_info.smart_fades_active,
        smart_shuffle_active=queue_info.smart_shuffle_active,
    )


async def get_user_info(entity_id: str, username: str) -> User | None:
    """Retrieve information for the given user."""
    client = get_mass_client(entity_id)
    users = await client.auth.list_users()
    filtered = [user for user in users if user.username == username]
    if filtered:
        return filtered[0]
    return None


def get_image_proxy_url(
    media_item: QueueItem | Track | Radio | PodcastEpisode | Audiobook | SoundEffect,
    config_entry_id: str,
    token: str,
    size: ImageSize | None = None,
) -> str | None:
    """Get the proxy API URL for an image."""
    uri = media_item.uri
    if not uri:
        return None
    encoded_uri = urllib.parse.quote(uri, safe="")
    endpoint = f"/api/mass_queue_proxy/image/{config_entry_id}/{encoded_uri}?token={token}"
    if size:
        endpoint += f"&image_size={size}"
    return endpoint


def _clean_resized_image_url(url: str) -> str:
    """Clean size errors in a resized image URL."""
    return url.replace("w=$", "w=").replace("h=$", "h=")


def get_image_url_for_media_item(
    client: MusicAssistantClient,
    media_item: MediaItemType | ItemMapping,
    size: Any | None = None,
) -> str | None:
    """Retrieve a cleaned image URL from Music Assistant for a Media Item."""
    msg = f"Retrieving image for media item {media_item}"
    logger.debug(msg)
    if not size:
        logger.info("No size passed - getting standard URL.")
        return client.get_media_item_image_url(item=media_item)
    msg = f"Size: {size}"
    logger.debug(msg)
    size = ensure_image_size(size)
    media_image_url = client.get_media_item_image_url(item=media_item, size=size)
    msg = f"Got standard media image URL {media_image_url}"
    logger.debug(msg)
    if media_image_url:
        return _clean_resized_image_url(media_image_url)
    return media_image_url


def get_image_url_for_media_image(
    client: MusicAssistantClient,
    media_image: MediaItemImage,
    size: Any | None = None,
) -> str:
    """Retrieve a cleaned image URL from Music Assistant for a Media Item."""
    if not size:
        return client.get_image_url(image=media_image)
    size = ensure_image_size(size)
    return _clean_resized_image_url(client.get_image_url(image=media_image, size=size))


@cached(serializer=PickleSerializer(), ttl=43200)  # 12 hours
async def get_media_image_url_for_media_uri(
    client: MusicAssistantClient,
    media_uri: str,
    size: Any | None = None,
) -> str | None:
    """Retrieve the media image URL for the media URI passed."""
    try:
        media_item = await client.music.get_item_by_uri(uri=media_uri)
    except MediaNotFoundError:
        return None
    except MusicAssistantError as e:
        msg = f"Could not get media image for URI {media_uri}: No controller for media type"
        logger.info(msg)
        raise ServiceValidationError(msg) from e
    except InvalidProviderURI as e:
        msg = f"Could not get media image for URI {media_uri}: URI is invalid."
        logger.info(msg)
        raise ServiceValidationError(msg) from e
    return get_image_url_for_media_item(client=client, media_item=media_item, size=size)
