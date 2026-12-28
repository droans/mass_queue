"""Utilities for providers."""

from typing import TYPE_CHECKING, Literal, overload

from homeassistant.exceptions import ServiceValidationError
from music_assistant_models.media_items import ItemMapping

from .models.mass_queue import MediaURI, generate_media_uri

if TYPE_CHECKING:
    from music_assistant_client import MusicAssistantClient


@overload
async def get_proper_provider_uri(*, client: MusicAssistantClient, uri: str) -> MediaURI: ...


@overload
async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    raise_for_error: bool,
) -> MediaURI | None: ...


@overload
async def get_proper_provider_uri(*, client: MusicAssistantClient, uri: str, raise_if_missing: bool) -> MediaURI: ...


@overload
async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    raise_for_error: Literal[True],
    raise_if_missing: bool,
) -> MediaURI: ...


@overload
async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    raise_for_error: bool,
    raise_if_missing: bool,
) -> MediaURI | None: ...


async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    raise_for_error: bool = True,
    raise_if_missing: bool = False,
) -> MediaURI | None:
    """Get the proper URI for a media item."""
    initial_uri = MediaURI(uri=uri)
    try:
        media_item = await client.music.get_item_by_uri(uri=uri)
    except Exception as e:
        if raise_for_error:
            msg = f"Cannot find media item for URI {uri}"
            raise ServiceValidationError(msg) from e
        return None
    if isinstance(media_item, ItemMapping):
        if raise_for_error:
            msg = f"Received ItemMapping instead of MediaItemType for URI {uri}"
            raise ServiceValidationError(msg)
        return None
    mappings = media_item.provider_mappings
    if not mappings:
        if raise_if_missing:
            msg = f"Could not find any provider mappings for URI {uri}"
            raise ServiceValidationError(msg)
        return initial_uri
    discovered_mapping = list(mappings)[0]
    if discovered_mapping.provider_domain == "filesystem_local":
        return initial_uri
    provider = discovered_mapping.provider_instance
    item_id = discovered_mapping.item_id
    media_type = initial_uri.media_type
    return generate_media_uri(provider=provider, media_type=media_type, item_id=item_id)
