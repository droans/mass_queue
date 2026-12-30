"""Utilities related to the integration itself."""

from typing import TYPE_CHECKING, cast, overload

from homeassistant.exceptions import ServiceValidationError

from .conf_entries import get_config_entry, get_mass_queue_entry_for_entity

if TYPE_CHECKING:
    from music_assistant_client import MusicAssistantClient

    from custom_components.mass_queue import MusicAssistantQueueEntryData
    from custom_components.mass_queue.actions import MassQueueActions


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
