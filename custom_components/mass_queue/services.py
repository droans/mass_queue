"""Mass Queue Services."""

import logging

from homeassistant.core import ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import ServiceValidationError

from .const import (
    ATTR_COMMAND,
    ATTR_DATA,
    ATTR_IMAGE_SIZE,
    ATTR_LIMIT,
    ATTR_LIMIT_AFTER,
    ATTR_LIMIT_BEFORE,
    ATTR_LYRICS_TYPE,
    ATTR_OFFSET,
    ATTR_PLAYLIST_ID,
    ATTR_POSITIONS_TO_REMOVE,
    ATTR_PROVIDERS,
    ATTR_SKIP_SECONDS,
    ATTR_USERNAME,
    ATTR_VOLUME_LEVEL,
    DEFAULT_QUEUE_ITEMS_LIMIT,
    DEFAULT_QUEUE_ITEMS_OFFSET,
    DOMAIN,
    SERVICE_CLEAR_QUEUE_FROM_HERE,
    SERVICE_GET_ALBUM,
    SERVICE_GET_ALBUM_TRACKS,
    SERVICE_GET_ARTIST,
    SERVICE_GET_ARTIST_ALBUMS,
    SERVICE_GET_ARTIST_TOP_ALBUMS,
    SERVICE_GET_ARTIST_TOP_TRACKS,
    SERVICE_GET_ARTIST_TRACKS,
    SERVICE_GET_DYNAMIC_PLAYLIST,
    SERVICE_GET_DYNAMIC_PLAYLIST_TRACKS,
    SERVICE_GET_GROUP_VOLUME,
    SERVICE_GET_PLAYER,
    SERVICE_GET_PLAYLIST,
    SERVICE_GET_PLAYLIST_TRACKS,
    SERVICE_GET_PODCAST,
    SERVICE_GET_PODCAST_EPISODES,
    SERVICE_GET_QUEUE_ITEMS,
    SERVICE_GET_RECOMMENDATIONS,
    SERVICE_GET_SIMILAR_ARTISTS,
    SERVICE_GET_SIMILAR_TRACKS,
    SERVICE_GET_TRACK_LYRICS,
    SERVICE_MOVE_QUEUE_ITEM_DOWN,
    SERVICE_MOVE_QUEUE_ITEM_NEXT,
    SERVICE_MOVE_QUEUE_ITEM_UP,
    SERVICE_PLAY_QUEUE_ITEM,
    SERVICE_REMOVE_PLAYLIST_TRACKS,
    SERVICE_REMOVE_QUEUE_ITEM,
    SERVICE_SEND_COMMAND,
    SERVICE_SET_GROUP_VOLUME,
    SERVICE_SKIP,
    SERVICE_UNFAVORITE_CURRENT_ITEM,
    LyricsType,
)
from .schemas import (
    SCHEMA_ACTION_CLEAR_QUEUE_FROM_HERE,
    SCHEMA_ACTION_GET_ALBUM,
    SCHEMA_ACTION_GET_ALBUM_TRACKS,
    SCHEMA_ACTION_GET_ARTIST,
    SCHEMA_ACTION_GET_ARTIST_ALBUMS,
    SCHEMA_ACTION_GET_ARTIST_TOP_ALBUMS,
    SCHEMA_ACTION_GET_ARTIST_TOP_TRACKS,
    SCHEMA_ACTION_GET_ARTIST_TRACKS,
    SCHEMA_ACTION_GET_DYNAMIC_PLAYLIST,
    SCHEMA_ACTION_GET_DYNAMIC_PLAYLIST_TRACKS,
    SCHEMA_ACTION_GET_GROUP_VOLUME,
    SCHEMA_ACTION_GET_PLAYER,
    SCHEMA_ACTION_GET_PLAYLIST,
    SCHEMA_ACTION_GET_PLAYLIST_TRACKS,
    SCHEMA_ACTION_GET_PODCAST,
    SCHEMA_ACTION_GET_PODCAST_EPISODES,
    SCHEMA_ACTION_GET_QUEUE_ITEMS,
    SCHEMA_ACTION_GET_RECOMMENDATIONS,
    SCHEMA_ACTION_GET_SIMILAR_ARTISTS,
    SCHEMA_ACTION_GET_SIMILAR_TRACKS,
    SCHEMA_ACTION_GET_TRACK_LYRICS,
    SCHEMA_ACTION_MOVE_QUEUE_ITEM_DOWN,
    SCHEMA_ACTION_MOVE_QUEUE_ITEM_NEXT,
    SCHEMA_ACTION_MOVE_QUEUE_ITEM_UP,
    SCHEMA_ACTION_PLAY_QUEUE_ITEM,
    SCHEMA_ACTION_REMOVE_PLAYLIST_TRACKS,
    SCHEMA_ACTION_REMOVE_QUEUE_ITEM,
    SCHEMA_ACTION_SEND_COMMAND,
    SCHEMA_ACTION_SET_GROUP_VOLUME,
    SCHEMA_ACTION_SKIP,
    SCHEMA_ACTION_UNFAVORITE_CURRENT_ITEM,
)
from .util.integration import get_actions_controller
from .util.validation import (
    ensure_config_entry_id,
    ensure_entity_id,
    ensure_queue_item_id,
    ensure_uri,
)

logger = logging.getLogger(__name__)


@callback
def register_actions(hass) -> None:
    """Registers actions with Home Assistant."""
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_QUEUE_ITEMS,
        get_queue_items,
        schema=SCHEMA_ACTION_GET_QUEUE_ITEMS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_REMOVE_QUEUE_ITEM,
        remove_queue_item,
        schema=SCHEMA_ACTION_REMOVE_QUEUE_ITEM,
        supports_response=SupportsResponse.NONE,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_MOVE_QUEUE_ITEM_DOWN,
        move_queue_item_down,
        schema=SCHEMA_ACTION_MOVE_QUEUE_ITEM_DOWN,
        supports_response=SupportsResponse.NONE,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_MOVE_QUEUE_ITEM_NEXT,
        move_queue_item_next,
        schema=SCHEMA_ACTION_MOVE_QUEUE_ITEM_NEXT,
        supports_response=SupportsResponse.NONE,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_MOVE_QUEUE_ITEM_UP,
        move_queue_item_up,
        schema=SCHEMA_ACTION_MOVE_QUEUE_ITEM_UP,
        supports_response=SupportsResponse.NONE,
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_SKIP,
        skip,
        schema=SCHEMA_ACTION_SKIP,
        supports_response=SupportsResponse.NONE,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_PLAY_QUEUE_ITEM,
        play_queue_item,
        schema=SCHEMA_ACTION_PLAY_QUEUE_ITEM,
        supports_response=SupportsResponse.NONE,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SEND_COMMAND,
        send_command,
        schema=SCHEMA_ACTION_SEND_COMMAND,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_UNFAVORITE_CURRENT_ITEM,
        unfavorite_current_item,
        schema=SCHEMA_ACTION_UNFAVORITE_CURRENT_ITEM,
        supports_response=SupportsResponse.NONE,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_RECOMMENDATIONS,
        get_recommendations,
        schema=SCHEMA_ACTION_GET_RECOMMENDATIONS,
        supports_response=SupportsResponse.ONLY,
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_GROUP_VOLUME,
        get_group_volume,
        schema=SCHEMA_ACTION_GET_GROUP_VOLUME,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_GROUP_VOLUME,
        set_group_volume,
        schema=SCHEMA_ACTION_SET_GROUP_VOLUME,
        supports_response=SupportsResponse.NONE,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_PLAYLIST_TRACKS,
        get_playlist_tracks,
        schema=SCHEMA_ACTION_GET_PLAYLIST_TRACKS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_ALBUM_TRACKS,
        get_album_tracks,
        schema=SCHEMA_ACTION_GET_ALBUM_TRACKS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_ARTIST_TRACKS,
        get_artist_tracks,
        schema=SCHEMA_ACTION_GET_ARTIST_TRACKS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_PODCAST_EPISODES,
        get_podcast_episodes,
        schema=SCHEMA_ACTION_GET_PODCAST_EPISODES,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_ALBUM,
        get_album_details,
        schema=SCHEMA_ACTION_GET_ALBUM,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_ARTIST,
        get_artist_details,
        schema=SCHEMA_ACTION_GET_ARTIST,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_PLAYLIST,
        get_playlist_details,
        schema=SCHEMA_ACTION_GET_PLAYLIST,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_PODCAST,
        get_podcast_details,
        schema=SCHEMA_ACTION_GET_PODCAST,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_SIMILAR_TRACKS,
        get_similar_tracks,
        schema=SCHEMA_ACTION_GET_SIMILAR_TRACKS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_SIMILAR_ARTISTS,
        get_similar_artists,
        schema=SCHEMA_ACTION_GET_SIMILAR_ARTISTS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_REMOVE_PLAYLIST_TRACKS,
        remove_playlist_tracks,
        schema=SCHEMA_ACTION_REMOVE_PLAYLIST_TRACKS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_CLEAR_QUEUE_FROM_HERE,
        clear_queue_from_here,
        schema=SCHEMA_ACTION_CLEAR_QUEUE_FROM_HERE,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_ARTIST_TOP_TRACKS,
        get_artist_top_tracks,
        schema=SCHEMA_ACTION_GET_ARTIST_TOP_TRACKS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_ARTIST_TOP_ALBUMS,
        get_artist_top_albums,
        schema=SCHEMA_ACTION_GET_ARTIST_TOP_ALBUMS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_ARTIST_ALBUMS,
        get_artist_albums,
        schema=SCHEMA_ACTION_GET_ARTIST_ALBUMS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_DYNAMIC_PLAYLIST,
        get_dynamic_playlist,
        schema=SCHEMA_ACTION_GET_DYNAMIC_PLAYLIST,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_DYNAMIC_PLAYLIST_TRACKS,
        get_dynamic_playlist_tracks,
        schema=SCHEMA_ACTION_GET_DYNAMIC_PLAYLIST_TRACKS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_TRACK_LYRICS,
        get_track_lyrics,
        schema=SCHEMA_ACTION_GET_TRACK_LYRICS,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_PLAYER,
        get_player,
        schema=SCHEMA_ACTION_GET_PLAYER,
        supports_response=SupportsResponse.ONLY,
    )


async def send_command(call: ServiceCall) -> ServiceResponse:
    """Send a command to Music Assistant and receive back the data if present."""
    config_entry_id = ensure_config_entry_id(call)
    command = call.data.get(ATTR_COMMAND)
    data = call.data.get(ATTR_DATA, {})
    if not isinstance(command, str):
        msg = f"Expected string for command, received {type(command)}"
        raise ServiceValidationError(msg)
    if not isinstance(data, dict):
        msg = f"Expected dict for data, received {type(data)}"
        raise ServiceValidationError(msg)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.send_command(command=command, data=data)
    return {"result": result}


async def get_queue_items(call: ServiceCall) -> dict:
    """Retrieve a player queue's items."""
    entity_id = ensure_entity_id(call)
    limit = call.data.get(ATTR_LIMIT, DEFAULT_QUEUE_ITEMS_LIMIT)
    offset = call.data.get(ATTR_OFFSET, DEFAULT_QUEUE_ITEMS_OFFSET)
    limit_before = call.data.get(ATTR_LIMIT_BEFORE, 0)
    limit_after = call.data.get(ATTR_LIMIT_AFTER, 0)
    image_size = call.data.get(ATTR_IMAGE_SIZE, None)
    msg = f"Got request to get queue items for entity {entity_id}"
    logger.debug(msg)
    msg = f"Limit: {limit}, Offset: {offset}, Limit before: {limit_before}, Limit After {limit_after}"
    if image_size:
        msg += f", Image Sizes: {image_size}"
    logger.debug(msg)
    assert entity_id
    actions = get_actions_controller(entity_id=entity_id)
    queue_items = await actions.get_queue_items(
        limit=limit,
        offset=offset,
        limit_before=limit_before,
        limit_after=limit_after,
        entity_id=entity_id,
        image_size=image_size,
    )
    msg = f"Got queue items: {len(queue_items)}"
    dumped = [item.model_dump() for item in queue_items]
    return {entity_id: dumped}


async def remove_queue_item(call: ServiceCall) -> None:
    """Remove a single queue item."""
    entity_id = ensure_entity_id(call)
    username = call.data.get(ATTR_USERNAME)
    queue_item_id = ensure_queue_item_id(call)
    actions = get_actions_controller(entity_id=entity_id)
    await actions.remove_queue_item(entity_id=entity_id, queue_item_id=queue_item_id, username=username)


async def move_queue_item_up(call: ServiceCall) -> None:
    """Move a single queue item up one spot in the queue."""
    entity_id = ensure_entity_id(call)
    username = call.data.get(ATTR_USERNAME)
    queue_item_id = ensure_queue_item_id(call)
    actions = get_actions_controller(entity_id=entity_id)
    await actions.move_queue_item_up(entity_id=entity_id, queue_item_id=queue_item_id, username=username)


async def move_queue_item_down(call: ServiceCall) -> None:
    """Move a single queue item up one spot in the queue."""
    entity_id = ensure_entity_id(call)
    username = call.data.get(ATTR_USERNAME)
    actions = get_actions_controller(entity_id=entity_id)
    queue_item_id = ensure_queue_item_id(call)
    await actions.move_queue_item_down(entity_id=entity_id, queue_item_id=queue_item_id, username=username)


async def move_queue_item_next(call: ServiceCall) -> None:
    """Move a single queue item up one spot in the queue."""
    entity_id = ensure_entity_id(call)
    username = call.data.get(ATTR_USERNAME)
    queue_item_id = ensure_queue_item_id(call)
    actions = get_actions_controller(entity_id=entity_id)
    await actions.move_queue_item_next(entity_id=entity_id, queue_item_id=queue_item_id, username=username)


async def skip(call: ServiceCall) -> None:
    """Skip forwards/backwards by X seconds."""
    entity_id = ensure_entity_id(call)
    username = call.data.get(ATTR_USERNAME)
    skip_seconds = call.data.get(ATTR_SKIP_SECONDS)
    actions = get_actions_controller(entity_id=entity_id)
    if not skip_seconds or not isinstance(skip_seconds, int):
        msg = f"Expected `int` for skip_seconds, received {type(skip_seconds)}"
        raise ServiceValidationError(msg)
    await actions.skip(entity_id=entity_id, seconds=skip_seconds, username=username)


async def play_queue_item(call: ServiceCall) -> None:
    """Play the specified queue item."""
    entity_id = ensure_entity_id(call)
    username = call.data.get(ATTR_USERNAME)
    queue_item_id = ensure_queue_item_id(call)
    actions = get_actions_controller(entity_id=entity_id)
    await actions.play_queue_item(entity_id=entity_id, queue_item_id=queue_item_id, username=username)


async def unfavorite_current_item(call: ServiceCall) -> None:
    """Unfavorite the currently playing item."""
    entity_id = ensure_entity_id(call)
    actions = get_actions_controller(entity_id=entity_id)
    await actions.unfavorite_current_item(entity_id=entity_id)


async def get_recommendations(call: ServiceCall) -> dict:
    """Get recommendations from various providers."""
    entity_id = ensure_entity_id(call)
    username = call.data.get(ATTR_USERNAME)
    providers = call.data.get(ATTR_PROVIDERS)
    image_size = call.data.get(ATTR_IMAGE_SIZE, None)
    actions = get_actions_controller(entity_id=entity_id)
    recommendations = await actions.get_recommendations(providers=providers, username=username, image_size=image_size)
    dumped = [rec.model_dump() for rec in recommendations]
    return {"response": dumped}


async def get_group_volume(call: ServiceCall) -> dict:
    """Get the volume for a player group."""
    entity_id = ensure_entity_id(call)
    actions = get_actions_controller(entity_id=entity_id)
    volume = await actions.get_group_volume(entity_id=entity_id)
    return {"volume_level": volume}


async def set_group_volume(call: ServiceCall) -> None:
    """Set the volume for a player group."""
    entity_id = ensure_entity_id(call)
    volume = call.data.get(ATTR_VOLUME_LEVEL)
    if not isinstance(volume, int):
        msg = f"Expected `int` for volume level, got {type(volume)}"
        raise ServiceValidationError(msg)
    actions = get_actions_controller(entity_id=entity_id)
    await actions.set_group_volume(entity_id=entity_id, volume_level=volume)


async def get_playlist_tracks(call: ServiceCall) -> dict:
    """Retrieve the tracks from a playlist."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    image_size = call.data.get(ATTR_IMAGE_SIZE, None)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_playlist_tracks(playlist_uri=uri, username=username, image_size=image_size)
    dumped = [track.model_dump() for track in result]
    return {"tracks": dumped}


async def get_album_tracks(call: ServiceCall) -> dict:
    """Retrieve the tracks on an album."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    image_size = call.data.get(ATTR_IMAGE_SIZE, None)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_album_tracks(album_uri=uri, username=username, image_size=image_size)
    dumped = [track.model_dump() for track in result]
    return {"tracks": dumped}


async def get_artist_tracks(call: ServiceCall) -> dict:
    """Retrieve the tracks for an artist."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    image_size = call.data.get(ATTR_IMAGE_SIZE, None)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_artist_tracks(artist_uri=uri, username=username, image_size=image_size)
    dumped = [track.model_dump() for track in result]
    return {"tracks": dumped}


async def get_podcast_episodes(call: ServiceCall) -> dict:
    """Retrieve episodes for a podcast."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    image_size = call.data.get(ATTR_IMAGE_SIZE, None)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_podcast_episodes(podcast_uri=uri, username=username, image_size=image_size)
    dumped = [track.model_dump() for track in result]
    return {"episodes": dumped}


async def get_album_details(call: ServiceCall) -> dict:
    """Retrieve details for an album."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_album(album_uri=uri, username=username)
    return result.to_dict()


async def get_artist_details(call: ServiceCall) -> dict:
    """Retrieve details for an artist."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_artist(artist_uri=uri, username=username)
    return result.to_dict()


async def get_playlist_details(call: ServiceCall) -> dict:
    """Retrieve details for a playlist."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_playlist(playlist_uri=uri, username=username)
    return result.to_dict()


async def get_podcast_details(call: ServiceCall) -> dict:
    """Retrieve details for a podcast."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_podcast(podcast_uri=uri, username=username)
    return result.to_dict()


async def get_similar_artists(call: ServiceCall) -> dict:
    """Retrieve similar artists."""
    config_entry_id = ensure_config_entry_id(call)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    artists = await actions.get_similar_artists(artist_uri=uri)
    dumped = [artist.to_dict() for artist in artists]
    return {
        "artists": dumped,
    }


async def get_similar_tracks(call: ServiceCall) -> dict:
    """Retrieve similar tracks."""
    config_entry_id = ensure_config_entry_id(call)
    image_size = call.data.get(ATTR_IMAGE_SIZE, None)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    tracks = await actions.get_similar_tracks(track_uri=uri, image_size=image_size)
    dumped = [track.model_dump() for track in tracks]
    return {
        "tracks": dumped,
    }


async def remove_playlist_tracks(call: ServiceCall) -> None:
    """Remove tracks from a playlist."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    playlist_id = call.data.get(ATTR_PLAYLIST_ID)
    if not isinstance(playlist_id, str):
        msg = f"Expected `str` for playlist_id, received {type(playlist_id)}"
        raise ServiceValidationError(msg)
    positions_to_remove = call.data.get(ATTR_POSITIONS_TO_REMOVE)
    if not isinstance(positions_to_remove, str):
        msg = f"Expected `str` for positions_to_remove, received {type(positions_to_remove)}"
        raise ServiceValidationError(msg)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    await actions.remove_playlist_tracks(
        playlist_id=playlist_id,
        positions_to_remove=positions_to_remove,
        username=username,
    )


async def get_artist_top_tracks(call) -> dict:
    """Retrieve the top tracks for an artist."""
    config_entry_id = ensure_config_entry_id(call)
    image_size = call.data.get(ATTR_IMAGE_SIZE, None)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_artist_top_tracks(artist_uri=uri, image_size=image_size)
    dumped = [track.model_dump() for track in result]
    return {"tracks": dumped}


async def get_artist_top_albums(call) -> dict:
    """Retrieve the top albums for an artist."""
    config_entry_id = ensure_config_entry_id(call)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_artist_top_albums(artist_uri=uri)
    dumped = [album.to_dict() for album in result]
    return {"albums": dumped}


async def get_artist_albums(call) -> dict:
    """Retrieve the albums for an artist."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_artist_albums(artist_uri=uri, username=username)
    dumped = [album.to_dict() for album in result]
    return {"albums": dumped}


async def get_dynamic_playlist(call) -> dict:
    """Retrieve a dynamic playlist based on the passed URI."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_dynamic_playlist(uri=uri, username=username)
    return result.to_dict()


async def get_dynamic_playlist_tracks(call) -> dict:
    """Retrieve the albums for an artist."""
    config_entry_id = ensure_config_entry_id(call)
    username = call.data.get(ATTR_USERNAME)
    image_size = call.data.get(ATTR_IMAGE_SIZE, None)
    uri = ensure_uri(call)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_dynamic_playlist_tracks(uri=uri, username=username, image_size=image_size)
    dumped = [track.model_dump() for track in result]
    return {"tracks": dumped}


async def clear_queue_from_here(call: ServiceCall) -> None:
    """Clear all upcoming items in a queue."""
    entity_id = ensure_entity_id(call)
    username = call.data.get(ATTR_USERNAME)
    actions = get_actions_controller(entity_id=entity_id)
    await actions.clear_queue_from_here(entity_id=entity_id, username=username)


async def get_track_lyrics(call: ServiceCall) -> dict:
    """Get the lyrics for a track."""
    config_entry_id = ensure_config_entry_id(call)
    uri = ensure_uri(call)
    username = call.data.get(ATTR_USERNAME)
    lyrics_type = call.data.get(ATTR_LYRICS_TYPE)
    lyric_types = {
        "default": LyricsType.DEFAULT,
        "lrc_lyrics": LyricsType.LRC_LYRICS,
        "all": LyricsType.ALL,
    }
    used_lyrics_type = lyric_types.get(lyrics_type) if lyrics_type else LyricsType.DEFAULT
    if not used_lyrics_type:
        msg = f"Cannot find lyrics type for {lyrics_type}"
        raise ServiceValidationError(msg)
    actions = get_actions_controller(config_entry_id=config_entry_id)
    result = await actions.get_lyrics_for_track_uri(track_uri=uri, lyrics_type=used_lyrics_type, username=username)
    return result.model_dump()


async def get_player(call: ServiceCall) -> dict:
    """Get the details for a player."""
    entity_id = ensure_entity_id(call)
    actions = get_actions_controller(entity_id=entity_id)
    result = actions.get_player(entity_id=entity_id)
    return result.to_dict()
