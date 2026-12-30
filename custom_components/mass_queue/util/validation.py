"""Utilities related to service validation."""

import logging
from typing import Any, cast

from homeassistant.core import HomeAssistant, ServiceCall, State
from homeassistant.exceptions import ServiceValidationError

from custom_components.mass_queue.const import (
    ATTR_CONFIG_ENTRY_ID,
    ATTR_PLAYER_ENTITY,
    ATTR_QUEUE_ITEM_ID,
    ATTR_URI,
    IMAGE_SIZES_PX,
    ImageSize,
    image_sizes,
)

logger = logging.getLogger(__name__)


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
