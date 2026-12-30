"""Mass Queue Constants."""

import typing
from enum import StrEnum
from typing import Literal

AUTH_SCHEMA_VERSION = 28
HASSIO_DISCOVERY_SCHEMA_VERSION = 28

CONF_TOKEN = "token"  # noqa: S105

MASS_DOMAIN = "music_assistant"
DOMAIN = "mass_queue"

MUSIC_ASSISTANT_EVENT_DOMAIN = "mass_queue_music_assistant"
MASS_QUEUE_EVENT_DOMAIN = "mass_queue"

DEFAULT_NAME = "Music Assistant Queue Actions"

# Queue Services
SERVICE_CLEAR_QUEUE_FROM_HERE = "clear_queue_from_here"
SERVICE_GET_QUEUE_ITEMS = "get_queue_items"
SERVICE_PLAY_QUEUE_ITEM = "play_queue_item"
SERVICE_MOVE_QUEUE_ITEM_DOWN = "move_queue_item_down"
SERVICE_MOVE_QUEUE_ITEM_NEXT = "move_queue_item_next"
SERVICE_MOVE_QUEUE_ITEM_UP = "move_queue_item_up"
SERVICE_REMOVE_QUEUE_ITEM = "remove_queue_item"
SERVICE_UNFAVORITE_CURRENT_ITEM = "unfavorite_current_item"

# Player Services
SERVICE_GET_GROUP_VOLUME = "get_group_volume"
SERVICE_SET_GROUP_VOLUME = "set_group_volume"
SERVICE_SKIP = "skip"
SERVICE_GET_PLAYER = "get_player"

# Album Services
SERVICE_GET_ALBUM = "get_album"
SERVICE_GET_ALBUM_TRACKS = "get_album_tracks"

# Artist Services
SERVICE_GET_ARTIST = "get_artist"
SERVICE_GET_ARTIST_ALBUMS = "get_artist_albums"
SERVICE_GET_ARTIST_TOP_ALBUMS = "get_artist_top_albums"
SERVICE_GET_ARTIST_TOP_TRACKS = "get_artist_top_tracks"
SERVICE_GET_ARTIST_TRACKS = "get_artist_tracks"
SERVICE_GET_SIMILAR_ARTISTS = "get_similar_artists"

# Playlist Services
SERVICE_GET_DYNAMIC_PLAYLIST = "get_dynamic_playlist"
SERVICE_GET_DYNAMIC_PLAYLIST_TRACKS = "get_dynamic_playlist_tracks"
SERVICE_GET_PLAYLIST = "get_playlist"
SERVICE_GET_PLAYLIST_TRACKS = "get_playlist_tracks"
SERVICE_REMOVE_PLAYLIST_TRACKS = "remove_playlist_tracks"

# Podcast Services
SERVICE_GET_PODCAST = "get_podcast"
SERVICE_GET_PODCAST_EPISODES = "get_podcast_episodes"

# Other Media Services
SERVICE_GET_RECOMMENDATIONS = "get_recommendations"
SERVICE_GET_SIMILAR_TRACKS = "get_similar_tracks"
SERVICE_GET_TRACK_LYRICS = "get_track_lyrics"

# Other Music Assistant Services
SERVICE_SEND_COMMAND = "send_command"


ATTR_COMMAND = "command"
ATTR_CONFIG_ENTRY_ID = "config_entry_id"
ATTR_DATA = "data"
ATTR_DURATION = "duration"
ATTR_ENABLED = "enabled"
ATTR_FAVORITE = "favorite"
ATTR_LIMIT = "limit"
ATTR_LIMIT_AFTER = "limit_after"
ATTR_LIMIT_BEFORE = "limit_before"
ATTR_LOCAL_IMAGE_ENCODED = "local_image_encoded"
ATTR_MEDIA_ALBUM_NAME = "media_album_name"
ATTR_MEDIA_ARTIST = "media_artist"
ATTR_MEDIA_CONTENT_ID = "media_content_id"
ATTR_MEDIA_IMAGE = "media_image"
ATTR_MEDIA_TITLE = "media_title"
ATTR_OFFSET = "offset"
ATTR_PLAYER_ENTITY = "entity"
ATTR_PLAYLIST_ID = "playlist_id"
ATTR_POSITION = "position"
ATTR_POSITIONS_TO_REMOVE = "positions_to_remove"
ATTR_PROVIDERS = "providers"
ATTR_QUEUE_ID = "active_queue"
ATTR_QUEUE_ITEM_ID = "queue_item_id"
ATTR_QUEUE_ITEMS = "queue_items"
ATTR_SKIP_SECONDS = "skip_seconds"
ATTR_URI = "uri"
ATTR_USER = "user"
ATTR_VOLUME_LEVEL = "volume_level"

ATTR_ITEM_ID = "item_id"
ATTR_NAME = "name"
ATTR_SORT_NAME = "sort_name"
ATTR_MEDIA_TYPE = "media_type"
ATTR_METADATA = "metadata"
ATTR_IMAGES = "images"
ATTR_MEDIA_URI = "media_uri"
ATTR_FORCE_DOWNLOAD = "force_download"
ATTR_TYPE = "type"
ATTR_USERNAME = "username"
ATTR_TOKEN = "token"  # noqa: S105
ATTR_IMAGE_SIZE = "image_size"
ATTR_LYRICS_TYPE = "lyrics_type"

WS_GET_INFO = "mass_queue/get_info"
WS_GET_QUEUE_INFO = "mass_queue/get_queue_info"
WS_GET_USER_INFO = "mass_queue/get_user_info"
WS_GET_IMAGE = "mass_queue/get_image"
WS_GET_IMAGE_PALETTE = "mass_queue/get_image_palette"
WS_GET_ACCESS_TOKEN = "mass_queue/get_access_token"  # noqa: S105

CONF_DOWNLOAD_LOCAL = "download_local"
DYNAMIC_PLAYLIST_PROVIDER_ID = "radio_playlist"

DEFAULT_QUEUE_ITEMS_LIMIT = 500
DEFAULT_QUEUE_ITEMS_OFFSET = -5
OPTION_DEFAULT_IMAGE_SIZE = "default"
MUSIC_ASSISTANT_SOURCE = "Music Assistant Queue"

DOWNLOAD_IMAGE_TIMEOUT = 15


class ControlEntityTranslationKeys(StrEnum):
    """Control entity translation keys."""

    FAVORITE = "favorite_now_playing"
    CROSSFADE = "queue_crossfade"
    AUTOPLAY = "queue_autoplay"
    BASS = "bass"
    TREBLE = "treble"
    LOUDNESS = "loudness"
    NIGHT_MODE = "night_mode"
    SPEECH_ENHANCEMENT = "speech_enhancement"


ImageSize = Literal[0, 80, 160, 256, 512, 1024]
image_sizes = list(typing.get_args(ImageSize))
ImageSizeString = Literal["default", "80px", "160px", "256px", "512px", "1024px"]
image_size_strings = list(typing.get_args(ImageSizeString))


IMAGE_SIZES_PX: dict[ImageSizeString, ImageSize] = {
    OPTION_DEFAULT_IMAGE_SIZE: 0,
    "80px": 80,
    "160px": 160,
    "256px": 256,
    "512px": 512,
    "1024px": 1024,
}


class LyricsType(StrEnum):
    """Types for lyrics."""

    DEFAULT = "default"
    LRC_LYRICS = "lrc_lyrics"
    ALL = "all"


# Provider domains below will cause issues when remapping.
class RequireFunctions(StrEnum):
    """Functions which may require skipping a remap."""

    GET_ALBUM_TRACKS = "get_album_tracks"
    GET_ARTIST_TRACKS = "get_artist_tracks"


SKIP_REMAP_PROVIDER_DOMAINS: dict[str, set[RequireFunctions]] = {
    "plex": {RequireFunctions.GET_ALBUM_TRACKS, RequireFunctions.GET_ARTIST_TRACKS},
}
