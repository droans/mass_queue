"""Utilities for providers."""

import logging
from typing import TYPE_CHECKING, Literal, overload

from homeassistant.exceptions import ServiceValidationError
from music_assistant_models.errors import InvalidProviderID
from music_assistant_models.media_items import ItemMapping

from custom_components.mass_queue.const import SKIP_REMAP_PROVIDER_DOMAINS, RequireFunctions

from .media_items import generate_media_uri_with_domain
from .models.mass_queue import MediaURIWithDomain, generate_media_uri

if TYPE_CHECKING:
    from music_assistant_client import MusicAssistantClient
    from music_assistant_models.enums import ProviderFeature

logger = logging.getLogger(__name__)


def get_provider_features(
    *,
    client: MusicAssistantClient,
    provider_instance_id_or_domain: str,
) -> set[ProviderFeature] | None:
    """Get the supported features for a provider."""
    provider = client.get_provider(provider_instance_or_domain=provider_instance_id_or_domain, return_unavailable=True)
    if not provider:
        return None
    return provider.supported_features


@overload
def provider_supports_features(
    *,
    client: MusicAssistantClient,
    provider_instance_id_or_domain: str,
    features: set[ProviderFeature],
) -> bool: ...


@overload
def provider_supports_features(
    *,
    client: MusicAssistantClient,
    provider_instance_id_or_domain: str,
    features: set[ProviderFeature],
    if_not_found: Literal["raise", "return_true", "return_false"],
) -> bool: ...


@overload
def provider_supports_features(
    *,
    client: MusicAssistantClient,
    provider_instance_id_or_domain: str,
    features: set[ProviderFeature],
    if_not_found: Literal["return_none"],
) -> bool | None: ...


def provider_supports_features(
    *,
    client: MusicAssistantClient,
    provider_instance_id_or_domain: str,
    features: set[ProviderFeature],
    if_not_found: Literal["return_true", "return_false", "return_none", "raise"] = "raise",
) -> bool | None:
    """Return True/False if a provider supports the features listed."""
    provider_features = get_provider_features(
        client=client,
        provider_instance_id_or_domain=provider_instance_id_or_domain,
    )
    if not provider_features:
        if if_not_found == "raise":
            msg = f"Could not find provider {provider_instance_id_or_domain}!"
            raise InvalidProviderID(msg)
        if if_not_found == "return_none":
            return None
        return if_not_found == "return_true"
    missing_features = features - provider_features
    return not missing_features


def check_provider_for_required_features_and_functions(
    *,
    client: MusicAssistantClient,
    provider_domain: str,
    features: set[ProviderFeature] | None = None,
    functions: set[RequireFunctions] | None = None,
    if_not_found: Literal["return_true", "return_false", "return_none", "raise"] = "raise",
) -> bool | None:
    """Test if a provider supports all the features and functions."""
    supports_features = (
        provider_supports_features(
            client=client,
            provider_instance_id_or_domain=provider_domain,
            features=features,
            if_not_found=if_not_found,
        )
        if features
        else True
    )
    supports_functions = provider_supports_functions(domain=provider_domain, functions=functions) if functions else True
    return supports_features and supports_functions


def provider_supports_functions(
    *,
    domain: str,
    functions: set[RequireFunctions],
) -> bool:
    """Return True/False if a provider supports the functions listed."""
    if domain not in SKIP_REMAP_PROVIDER_DOMAINS:
        return True
    provider_skip_functions = SKIP_REMAP_PROVIDER_DOMAINS[domain]
    return functions - provider_skip_functions == functions


@overload
async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    require_features: set[ProviderFeature] | None = None,
    require_functions: set[RequireFunctions] | None = None,
    preferred_domain: str | None = None,
) -> MediaURIWithDomain: ...


@overload
async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    raise_for_error: bool,
    require_features: set[ProviderFeature] | None = None,
    require_functions: set[RequireFunctions] | None = None,
    preferred_domain: str | None = None,
) -> MediaURIWithDomain | None: ...


@overload
async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    require_features: set[ProviderFeature] | None = None,
    require_functions: set[RequireFunctions] | None = None,
    raise_if_missing: bool,
    preferred_domain: str | None = None,
) -> MediaURIWithDomain: ...


@overload
async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    require_features: set[ProviderFeature] | None = None,
    require_functions: set[RequireFunctions] | None = None,
    raise_for_error: Literal[True],
    raise_if_missing: bool,
    preferred_domain: str | None = None,
) -> MediaURIWithDomain: ...


@overload
async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    require_features: set[ProviderFeature] | None = None,
    require_functions: set[RequireFunctions] | None = None,
    raise_for_error: bool,
    raise_if_missing: bool,
    preferred_domain: str | None = None,
) -> MediaURIWithDomain | None: ...


async def get_proper_provider_uri(
    *,
    client: MusicAssistantClient,
    uri: str,
    require_features: set[ProviderFeature] | None = None,
    require_functions: set[RequireFunctions] | None = None,
    raise_for_error: bool = True,
    raise_if_missing: bool = False,
    preferred_domain: str | None = None,
) -> MediaURIWithDomain | None:
    """Get the proper URI for a media item."""
    initial_uri = generate_media_uri_with_domain(
        client=client,
        uri=uri,
        return_assumed_if_not_found=not raise_if_missing,
    )
    msg = f"Initial URI: {initial_uri}"
    logger.debug(msg)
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
            raise InvalidProviderID(msg)
        return initial_uri
    proper_mappings = [
        mapping
        for mapping in mappings
        if check_provider_for_required_features_and_functions(
            client=client,
            provider_domain=mapping.provider_domain,
            features=require_features,
            functions=require_functions,
        )
    ]
    msg = f"Found {len(proper_mappings)} mappings"
    logger.debug(msg)
    if preferred_domain:
        preferred_mappings = [mapping for mapping in mappings if mapping.provider_domain == preferred_domain]
        if preferred_mappings:
            msg = f"Found {len(preferred_mappings)} that match preference."
            logger.debug(msg)
            msg = f"Using Mapping: {preferred_mappings[0]}"
            logger.debug(msg)
            return MediaURIWithDomain(
                uri=uri,
                domain=preferred_mappings[0].provider_domain,
            )
    if not proper_mappings:
        if raise_if_missing:
            msg = f"Could not find any acceptable mappings for URI {uri}!"
            raise InvalidProviderID(msg)
        logger.info("Could not find any proper mappings - returning original.")
        return initial_uri
    mapping = proper_mappings[0]
    result = generate_media_uri(
        provider=mapping.provider_instance,
        media_type=media_item.media_type,
        item_id=mapping.item_id,
        domain=mapping.provider_domain,
    )
    msg = f"Final URI: {result}"
    logger.debug(msg)
    return result
