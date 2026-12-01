"""Mass Queue Websocket commands."""

import logging
from typing import TYPE_CHECKING

import probatio
from homeassistant.components import websocket_api
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.exceptions import ServiceValidationError

from .conf_entries import get_mass_queue_config_entry, get_mass_queue_entry_for_entity
from .const import (
    ATTR_CONFIG_ENTRY_ID,
    ATTR_FORCE_DOWNLOAD,
    ATTR_IMAGES,
    ATTR_MEDIA_URI,
    ATTR_TYPE,
    ATTR_URL,
    ATTR_USERNAME,
    WS_GET_ACCESS_TOKEN,
    WS_GET_IMAGE,
    WS_GET_INFO,
    WS_GET_QUEUE_INFO,
    WS_GET_USER_INFO,
)
from .utils import (
    get_actions_controller,
    get_entity_info,
    get_image,
    get_local_image,
    get_queue_info,
    get_user_info,
)

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

logger = logging.getLogger(__name__)


@websocket_api.websocket_command(
    {
        probatio.Required(ATTR_TYPE): WS_GET_INFO,
        probatio.Required(ATTR_ENTITY_ID): str,
    },
)
def api_get_entity_info(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict,
) -> None:
    """Returns Music Assistant player information about a given player."""
    log = f"Got message: {msg}"
    logger.debug(log)
    entity_id = msg.get(ATTR_ENTITY_ID)
    if not entity_id:
        log = "Could not get entity ID!"
        raise ServiceValidationError(log)
    result = get_entity_info(hass=hass, entity_id=entity_id)
    dumped = result.model_dump()
    dumped["status"] = True
    connection.send_result(msg["id"], dumped)


@websocket_api.websocket_command(
    {
        probatio.Required(ATTR_TYPE): WS_GET_QUEUE_INFO,
        probatio.Required(ATTR_ENTITY_ID): str,
    },
)
def api_get_queue_info(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict,
) -> None:
    """Returns Music Assistant queue information on a given player."""
    log = f"Got message: {msg}"
    logger.debug(log)
    entity_id = msg.get(ATTR_ENTITY_ID)
    if not entity_id:
        log = "Could not get entity ID!"
        raise ServiceValidationError(log)
    result = get_queue_info(hass=hass, entity_id=entity_id)
    if result:
        dumped = result.model_dump()
        dumped["result"] = True
    else:
        dumped = {"result": False, "message": "No queue found."}
    connection.send_result(msg["id"], dumped)


@websocket_api.websocket_command(
    {
        probatio.Required(ATTR_TYPE): "mass_queue/download_and_encode_image",
        probatio.Required(ATTR_URL): str,
    },
)
@websocket_api.async_response
async def api_download_and_encode_image(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict,
) -> None:
    """Download images and return them as b64 encoded."""


@websocket_api.websocket_command(
    {
        probatio.Required(ATTR_TYPE): "mass_queue/encode_images",
        probatio.Required(ATTR_ENTITY_ID): str,
        probatio.Required(ATTR_IMAGES): list,
    },
)
@websocket_api.async_response
async def api_download_images(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict,
) -> None:
    """Download images and return them as b64 encoded."""


@websocket_api.websocket_command(
    {
        probatio.Required(ATTR_TYPE): WS_GET_USER_INFO,
        probatio.Required(ATTR_ENTITY_ID): str,
        probatio.Required(ATTR_USERNAME): str,
    },
)
@websocket_api.async_response
async def api_get_user_info(
    _hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict,
) -> None:
    """Returns the information for a given user."""
    log = f"Got message: {msg}"
    logger.debug(log)
    entity_id = msg.get(ATTR_ENTITY_ID)
    user = msg.get(ATTR_USERNAME)
    if not entity_id:
        log = "Could not get entity ID!"
        raise ServiceValidationError(log)
    if not user:
        log = "Could not get user!"
        raise ServiceValidationError(log)
    user_info = await get_user_info(entity_id, user)
    if user_info:
        result = user_info.to_dict()
        result["status"] = True
    else:
        result = {"status": False, "message": "User not found."}
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {
        probatio.Required(ATTR_TYPE): WS_GET_IMAGE,
        probatio.Optional(ATTR_CONFIG_ENTRY_ID): str,
        probatio.Optional(ATTR_ENTITY_ID): str,
        probatio.Required(ATTR_MEDIA_URI): str,
        probatio.Optional(ATTR_FORCE_DOWNLOAD): bool,
    },
)
@websocket_api.async_response
async def api_fetch_image(
    _hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict,
) -> None:
    """Retrieves and optionally returns them as b64 encoded."""
    config_entry_id = msg.get(ATTR_CONFIG_ENTRY_ID)
    entity_id = msg.get(ATTR_ENTITY_ID)
    if entity_id:
        actions = get_actions_controller(entity_id=entity_id)
    elif config_entry_id:
        actions = get_actions_controller(config_entry_id=config_entry_id)
    else:
        log = "No config entry and/or entity ID received!"
        raise ServiceValidationError(log)

    media_uri = msg.get(ATTR_MEDIA_URI)
    if not media_uri:
        log = "No media URI received!"
        raise ServiceValidationError(log)
    force_download = msg.get(ATTR_FORCE_DOWNLOAD, False)
    log = f"Attempting to get image for URI {media_uri} (force download: {force_download})."
    logger.debug(log)
    download_local = actions._download_local
    client = actions._client
    media_item = await client.music.get_item_by_uri(uri=media_uri)
    image = client.music.get_media_item_image(item=media_item)
    if not image:
        connection.send_result(msg["id"], {"status": False, "message": "No images found"})
        return
    result = (
        await get_local_image(mass_client=client, image=image)
        if force_download
        else await get_image(mass_client=client, image=image, download_local=download_local)
    )
    connection.send_result(msg["id"], {"status": True, "image": result})


@websocket_api.websocket_command(
    {
        probatio.Required(ATTR_TYPE): WS_GET_ACCESS_TOKEN,
        probatio.Optional(ATTR_CONFIG_ENTRY_ID): str,
        probatio.Optional(ATTR_ENTITY_ID): str,
    },
)
def api_get_access_token(
    _hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict,
) -> None:
    """Returns the current active access token."""
    config_entry_id = msg.get(ATTR_CONFIG_ENTRY_ID)
    entity_id = msg.get(ATTR_ENTITY_ID)
    config_entry = ensure_entity_id_or_config_entry_id_for_mass_queue(
        entity_id=entity_id,
        config_entry_id=config_entry_id,
    )
    token = config_entry.runtime_data.token
    connection.send_result(msg["id"], {"status": True, "token": token})


def ensure_entity_id_or_config_entry_id_for_mass_queue(
    *,
    config_entry_id: str | None = None,
    entity_id: str | None = None,
) -> ConfigEntry:
    """Ensures an entity ID or config entry ID were passed, returns a config entry for Mass Queue."""
    if config_entry_id:
        return get_mass_queue_config_entry(config_entry_id=config_entry_id)
    if entity_id:
        return get_mass_queue_entry_for_entity(entity_id=entity_id)
    msg = "No config entry and/or entity ID received!"
    raise ServiceValidationError(msg)
