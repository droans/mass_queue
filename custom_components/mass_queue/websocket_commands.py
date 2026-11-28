"""Mass Queue Websocket commands."""

import logging
from typing import TYPE_CHECKING

import probatio
from homeassistant.components import websocket_api
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.exceptions import ServiceValidationError

from custom_components.mass_queue.const import ATTR_USER
from custom_components.mass_queue.utils import get_entity_info, get_queue_info, get_user_info

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

logger = logging.getLogger(__name__)


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "mass_queue/get_info",
        probatio.Required("entity_id"): str,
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
    connection.send_result(msg["id"], dumped)


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "mass_queue/get_queue_info",
        probatio.Required("entity_id"): str,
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
    dumped = result.model_dump() if result else {"message": "No queue found."}
    connection.send_result(msg["id"], dumped)


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "mass_queue/download_and_encode_image",
        probatio.Required("url"): str,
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
        probatio.Required("type"): "mass_queue/encode_images",
        probatio.Required("entity_id"): str,
        probatio.Required("images"): list,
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
        probatio.Required("type"): "mass_queue/get_user_info",
        probatio.Required("entity_id"): str,
        probatio.Required("username"): str,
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
    user = msg.get(ATTR_USER)
    if not entity_id:
        log = "Could not get entity ID!"
        raise ServiceValidationError(log)
    if not user:
        log = "Could not get user!"
        raise ServiceValidationError(log)
    user_info = await get_user_info(entity_id, user)
    result = user_info.to_dict() if user_info else {"message": "User not found."}
    connection.send_result(msg["id"], result)
