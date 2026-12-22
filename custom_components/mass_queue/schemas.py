"""Actions and component schemas."""

import voluptuous as vol
from homeassistant.helpers import config_validation as cv

from .const import (
    ATTR_COMMAND,
    ATTR_CONFIG_ENTRY_ID,
    ATTR_DATA,
    ATTR_DURATION,
    ATTR_ENABLED,
    ATTR_FAVORITE,
    ATTR_IMAGE_SIZE,
    ATTR_LIMIT,
    ATTR_LIMIT_AFTER,
    ATTR_LIMIT_BEFORE,
    ATTR_LOCAL_IMAGE_ENCODED,
    ATTR_LYRICS_TYPE,
    ATTR_MEDIA_ALBUM_NAME,
    ATTR_MEDIA_ARTIST,
    ATTR_MEDIA_CONTENT_ID,
    ATTR_MEDIA_IMAGE,
    ATTR_MEDIA_TITLE,
    ATTR_OFFSET,
    ATTR_PLAYER_ENTITY,
    ATTR_PLAYLIST_ID,
    ATTR_POSITION,
    ATTR_POSITIONS_TO_REMOVE,
    ATTR_PROVIDERS,
    ATTR_QUEUE_ITEM_ID,
    ATTR_QUEUE_ITEMS,
    ATTR_SKIP_SECONDS,
    ATTR_URI,
    ATTR_USER,
    ATTR_VOLUME_LEVEL,
)

"""Action request schemas."""

"""Generic Music Assistant actions"""
SEND_COMMAND_SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_COMMAND): str,
        vol.Optional(ATTR_DATA, default={}): dict,
        vol.Required(ATTR_CONFIG_ENTRY_ID): str,
    },
)
GET_RECOMMENDATIONS_SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_PLAYER_ENTITY): str,
        vol.Optional(ATTR_PROVIDERS): [str],
        vol.Optional(ATTR_IMAGE_SIZE): str,
    },
)
SERVICE_SCHEMA_PLAYER_ONLY = vol.Schema(
    {
        vol.Required(ATTR_PLAYER_ENTITY): str,
    },
)
SERVICE_SCHEMA_URI_WITH_CONFIG = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): str,
        vol.Required(ATTR_URI): str,
    },
)

SERVICE_SCHEMA_URI_WITH_CONFIG_AND_IMAGE_SIZE = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): str,
        vol.Required(ATTR_URI): str,
        vol.Optional(ATTR_IMAGE_SIZE): str,
    },
)
SERVICE_SCHEMA_GET_TRACK_LYRICS = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): str,
        vol.Required(ATTR_URI): str,
        vol.Optional(ATTR_LYRICS_TYPE): str,
        vol.Optional(ATTR_USER): str,
    },
)

"""Media Actions"""
TRACK_ITEM_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_MEDIA_TITLE): str,
        vol.Optional(ATTR_MEDIA_ALBUM_NAME): str,
        vol.Optional(ATTR_MEDIA_ARTIST): str,
        vol.Required(ATTR_MEDIA_CONTENT_ID): str,
        vol.Required(ATTR_MEDIA_IMAGE): str,
        vol.Required(ATTR_FAVORITE): bool,
        vol.Required(ATTR_DURATION): vol.Any(int, None),
        vol.Optional(ATTR_LOCAL_IMAGE_ENCODED): str,
        vol.Optional(ATTR_POSITION): str,
    },
)
REMOVE_PLAYLIST_TRACKS_SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): str,
        vol.Required(ATTR_PLAYLIST_ID): vol.Any(int, str),
        vol.Required(ATTR_POSITIONS_TO_REMOVE): vol.Any(int, [int], str, [str]),
    },
)

# Queue Actions

QUEUE_ITEM_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_QUEUE_ITEM_ID): str,
        vol.Required(ATTR_MEDIA_TITLE): str,
        vol.Required(ATTR_MEDIA_ALBUM_NAME): str,
        vol.Required(ATTR_MEDIA_ARTIST): str,
        vol.Required(ATTR_MEDIA_CONTENT_ID): str,
        vol.Required(ATTR_MEDIA_IMAGE): str,
        vol.Required(ATTR_FAVORITE): bool,
        vol.Optional(ATTR_LOCAL_IMAGE_ENCODED): str,
    },
)
QUEUE_DETAILS_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_QUEUE_ITEMS): vol.All(
            cv.ensure_list,
            [vol.Schema(QUEUE_ITEM_SCHEMA)],
        ),
    },
)
QUEUE_ITEMS_SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_PLAYER_ENTITY): str,
        vol.Optional(ATTR_OFFSET): int,
        vol.Optional(ATTR_LIMIT): int,
        vol.Optional(ATTR_LIMIT_BEFORE): int,
        vol.Optional(ATTR_LIMIT_AFTER): int,
        vol.Optional(ATTR_IMAGE_SIZE): str,
    },
)
SERVICE_SCHEMA_PLAYER_QUEUE_ITEM = vol.Schema(
    {
        vol.Required(ATTR_PLAYER_ENTITY): str,
        vol.Required(ATTR_QUEUE_ITEM_ID): str,
    },
)

"""Player Actions"""
PLAYER_SKIP_SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_PLAYER_ENTITY): str,
        vol.Required(ATTR_SKIP_SECONDS): int,
    },
)
SET_GROUP_VOLUME_SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_PLAYER_ENTITY): str,
        vol.Required(ATTR_VOLUME_LEVEL): int,
    },
)
SERVICE_SCHEMA_ENABLED_WITH_PLAYER = vol.Schema(
    {
        vol.Required(ATTR_PLAYER_ENTITY): str,
        vol.Required(ATTR_ENABLED): bool,
    },
)
