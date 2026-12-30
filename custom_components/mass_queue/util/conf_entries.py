"""Functions related to interacting with config entries and data."""

import logging
from typing import TYPE_CHECKING, cast

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import async_get_hass, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from custom_components.mass_queue.const import DOMAIN, MASS_DOMAIN, ControlEntityTranslationKeys

from .models.mass_queue import PlayerControlEntities

if TYPE_CHECKING:
    from homeassistant.helpers.device_registry import DeviceEntry
    from homeassistant.helpers.entity_registry import RegistryEntry

logger = logging.getLogger(__name__)


def get_music_assistant_config_entry_for_entity(entity_id: str) -> ConfigEntry:
    """Get the Music Assistant config entry for the passed entity ID."""
    msg = f"Getting Music Assistant config entry for {entity_id}"
    logger.debug(msg)
    entry_id = get_music_assistant_config_entry_id_for_entity(entity_id)
    entries = _get_music_assistant_entries()
    for entry in entries:
        if entry.unique_id == entry_id:
            return entry
    return get_config_entry(entry_id)


def get_mass_queue_entry_for_entity(entity_id: str) -> ConfigEntry:
    """Get the Mass Queue entry for the passed entity."""
    msg = f"Getting Mass Queue config entry for {entity_id}"
    logger.debug(msg)
    mass_entry = get_music_assistant_config_entry_for_entity(entity_id)
    unique_id = mass_entry.unique_id
    entries = _get_mass_queue_entries()
    for entry in entries:
        if entry.unique_id == unique_id:
            return entry
    msg = f"Cannot find entry for Music Assistant Queue Actions with unique ID {unique_id}. Are the integrations for Music Assistant and Music Assistant Queue Actions configured?"
    raise ServiceValidationError(msg)


def get_mass_queue_config_entry(config_entry_id: str) -> ConfigEntry:
    """Get the Mass Queue entry from its config entry ID."""
    mass_queue_entries = _get_mass_queue_entries()
    for entry in mass_queue_entries:
        if entry.entry_id == config_entry_id:
            return entry
    msg = f"Cannot find entry for Music Assistant Queue Actions with entry ID {config_entry_id}."
    raise ServiceValidationError(msg)


def get_music_assistant_config_entry_id_for_entity(entity_id: str) -> str:
    """Get the Music Assistant config entry ID for the passed entity ID."""
    msg = f"Getting Music Assistant config entry ID for {entity_id}"
    logger.debug(msg)
    entry = get_entity_registry_entry(entity_id)
    if not entry:
        msg = f"Couldn't find Music Assistant entry for {entity_id}"
        raise ServiceValidationError(msg)
    result = entry.config_entry_id
    if not result:
        msg = f"Entity {entity_id} doesn't have an associated config entry!"
        raise ServiceValidationError(msg)
    return result


@callback
def get_config_entry(config_entry_id: str) -> ConfigEntry:
    """Get the config entry for Music Assistant by using the entity ID."""
    msg = f"Getting Config entry for ID {config_entry_id}"
    logger.debug(msg)
    hass = async_get_hass()
    entry = hass.config_entries.async_get_entry(config_entry_id)
    if not entry:
        msg = f"Entry {config_entry_id} not found."
        raise ServiceValidationError(msg)
    if entry.state is not ConfigEntryState.LOADED:
        msg = f"Entry {config_entry_id} not loaded."
        raise ServiceValidationError(msg)
    return entry


def _get_mass_queue_entries() -> list[ConfigEntry]:
    """Find all Mass Queue entries."""
    hass = async_get_hass()
    entries = hass.config_entries.async_entries()
    return [entry for entry in entries if entry.domain == DOMAIN]


def _get_music_assistant_entries() -> list[ConfigEntry]:
    """Find all Music Assistant entries."""
    hass = async_get_hass()
    entries = hass.config_entries.async_entries()
    return [entry for entry in entries if entry.domain == MASS_DOMAIN]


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
    entry = get_entity_registry_entry(entity_id)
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


def get_entity_registry_entry(entity_id: str) -> RegistryEntry | None:
    """Get a registry entry for an entity."""
    hass = async_get_hass()
    registry = er.async_get(hass)
    return registry.async_get(entity_id)


def get_device_registry_entry(device_id: str) -> DeviceEntry | None:
    """Get an entry for a device."""
    hass = async_get_hass()
    device_registry = dr.async_get(hass)
    return cast("DeviceEntry | None", device_registry.async_get(device_id))
