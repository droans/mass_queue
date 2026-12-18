"""Utilities related to retrieving information on MA items."""

from typing import TYPE_CHECKING, cast

from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from custom_components.mass_queue.const import ATTR_QUEUE_ID

from .conf_entries import (
    get_control_entities,
    get_mass_queue_entry_for_entity,
    get_music_assistant_config_entry_id_for_entity,
)
from .integration import get_mass_client
from .models.mass_queue import (
    EntityInfoConnectionInformation,
    EntityInfoEntriesInformation,
    EntityInfoResponse,
    EntityInfoServerConnectionInformation,
    EntityInfoServerInformation,
    QueueInfoResponse,
)

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.device_registry import DeviceEntry
    from music_assistant_models.auth import User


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
