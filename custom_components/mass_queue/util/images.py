"""Utilities related to images."""

import asyncio
import base64
import logging
import urllib.parse
from typing import TYPE_CHECKING, Any

import homeassistant.helpers.aiohttp_client
from aiocache.decorators import cached
from aiocache.serializers import PickleSerializer
from aiohttp import ClientTimeout
from homeassistant.core import async_get_hass
from homeassistant.exceptions import ServiceValidationError
from music_assistant_models.enums import ImageType
from music_assistant_models.errors import InvalidProviderURI, MediaNotFoundError, MusicAssistantError

from custom_components.mass_queue.const import DOWNLOAD_IMAGE_TIMEOUT, ImageSize
from custom_components.mass_queue.util.models.mass_queue import ImagePalette

from .validation import ensure_image_size

if TYPE_CHECKING:
    from music_assistant_client import MusicAssistantClient
    from music_assistant_models.media_items import (
        Audiobook,
        ItemMapping,
        MediaItemImage,
        MediaItemType,
        PodcastEpisode,
        Radio,
        SoundEffect,
        Track,
    )
    from music_assistant_models.queue_item import QueueItem

    from .models.media_item import QueueItemRecord

logger = logging.getLogger(__name__)


async def resize_queue_images(
    *,
    mass_client: MusicAssistantClient,
    queue_items: list[QueueItemRecord],
    image_size: ImageSize,
) -> list[QueueItemRecord]:
    """Update images for queue items with an updated image size."""
    awaitables = [
        resize_queue_image(
            mass_client=mass_client,
            queue_item=queue_item,
            image_size=image_size,
        )
        for queue_item in queue_items
    ]
    return await asyncio.gather(*awaitables)


async def resize_queue_image(
    *,
    mass_client: MusicAssistantClient,
    queue_item: QueueItemRecord,
    image_size: ImageSize,
) -> QueueItemRecord:
    """Update the image URI for a single queue item with an updated image size."""
    queue_item.media_image = await get_media_image_url_for_media_uri(
        client=mass_client,
        media_uri=queue_item.media_content_id,
        size=image_size,
    )
    return queue_item


def get_image_url_or_proxy(
    *,
    mass_client: MusicAssistantClient,
    media_item: QueueItem | Track | Radio | PodcastEpisode | Audiobook | SoundEffect,
    config_entry_id: str,
    token: str,
    image_type: ImageType = ImageType.THUMB,
    proxy_inaccessible: bool,
    size: ImageSize | None = None,
) -> str | None:
    """Retrieves the image URL or proxied image if unavailable."""
    media_image = mass_client.music.get_media_item_image(media_item, type=image_type)
    if not media_image:
        return None
    if media_image.remotely_accessible:
        return get_image_url_for_media_image(client=mass_client, media_image=media_image, size=size)
    return (
        get_image_proxy_url(media_item=media_item, config_entry_id=config_entry_id, token=token, size=size)
        if proxy_inaccessible
        else None
    )


async def get_image_for_item(
    *,
    mass_client: MusicAssistantClient,
    queue_item: QueueItem | Track | Radio | PodcastEpisode | Audiobook | SoundEffect,
    download_local: bool,
    image_type: ImageType = ImageType.THUMB,
    size: ImageSize | None = None,
) -> str | None:
    """Get the image URL or b64-encoded string for an image.

    If `download_local` is True and the image is not accessible, returns a b64 encoded string instead.
    """
    media_image = mass_client.music.get_media_item_image(queue_item, type=image_type)
    return (
        await get_image(mass_client=mass_client, image=media_image, download_local=download_local, size=size)
        if media_image
        else None
    )


async def get_image(
    *,
    mass_client: MusicAssistantClient,
    image: MediaItemImage,
    download_local: bool,
    size: ImageSize | None = None,
) -> str:
    """Get the image URL or b64-encoded string for an image.

    If `download_local` is True and the image is not accessible, returns a b64 encoded string instead.
    """
    if not image.remotely_accessible and download_local:
        return await get_local_image(mass_client=mass_client, image=image, size=size)
    return get_image_url_for_media_image(client=mass_client, media_image=image, size=size)


async def get_local_image(
    *,
    mass_client: MusicAssistantClient,
    image: MediaItemImage,
    size: ImageSize | None = None,
) -> str:
    """Download and encode the URL from the image."""
    url = get_image_url_for_media_image(client=mass_client, media_image=image, size=size)
    return await _download_local_image(url)


@cached(serializer=PickleSerializer(), ttl=43200)  # 12 hours
async def _download_local_image(url: str) -> str:
    """Download the image from the URL passed."""
    hass = async_get_hass()
    session = homeassistant.helpers.aiohttp_client.async_get_clientsession(hass)
    timeout = ClientTimeout(total=DOWNLOAD_IMAGE_TIMEOUT)
    try:
        req = await session.get(url, timeout=timeout)
        req.raise_for_status()
        read = await req.content.read()
    except Exception:
        msg = "Received exception when downloading image:"
        logger.exception(msg)
    return f"data:image;base64,{base64.b64encode(read).decode('utf-8')}"


def get_image_proxy_url(
    media_item: QueueItem | Track | Radio | PodcastEpisode | Audiobook | SoundEffect,
    config_entry_id: str,
    token: str,
    size: ImageSize | None = None,
) -> str | None:
    """Get the proxy API URL for an image."""
    uri = media_item.uri
    if not uri:
        return None
    encoded_uri = urllib.parse.quote(uri, safe="")
    endpoint = f"/api/mass_queue_proxy/image/{config_entry_id}/{encoded_uri}?token={token}"
    if size:
        endpoint += f"&image_size={size}"
    return endpoint


def _clean_resized_image_url(url: str) -> str:
    """Clean size errors in a resized image URL."""
    return url.replace("w=$", "w=").replace("h=$", "h=")


def get_image_url_for_media_item(
    client: MusicAssistantClient,
    media_item: MediaItemType | ItemMapping,
    size: Any | None = None,
) -> str | None:
    """Retrieve a cleaned image URL from Music Assistant for a Media Item."""
    msg = f"Retrieving image for media item {media_item}"
    logger.debug(msg)
    if not size:
        logger.info("No size passed - getting standard URL.")
        return client.get_media_item_image_url(item=media_item)
    msg = f"Size: {size}"
    logger.debug(msg)
    size = ensure_image_size(size)
    media_image_url = client.get_media_item_image_url(item=media_item, size=size)
    msg = f"Got standard media image URL {media_image_url}"
    logger.debug(msg)
    if media_image_url:
        return _clean_resized_image_url(media_image_url)
    return media_image_url


def get_image_url_for_media_image(
    client: MusicAssistantClient,
    media_image: MediaItemImage,
    size: Any | None = None,
) -> str:
    """Retrieve a cleaned image URL from Music Assistant for a Media Item."""
    if not size:
        return client.get_image_url(image=media_image)
    size = ensure_image_size(size)
    return _clean_resized_image_url(client.get_image_url(image=media_image, size=size))


@cached(serializer=PickleSerializer(), ttl=43200)  # 12 hours
async def get_media_image_url_for_media_uri(
    client: MusicAssistantClient,
    media_uri: str,
    size: Any | None = None,
) -> str | None:
    """Retrieve the media image URL for the media URI passed."""
    try:
        media_item = await client.music.get_item_by_uri(uri=media_uri)
    except MediaNotFoundError:
        return None
    except MusicAssistantError as e:
        msg = f"Could not get media image for URI {media_uri}: No controller for media type"
        logger.info(msg)
        raise ServiceValidationError(msg) from e
    except InvalidProviderURI as e:
        msg = f"Could not get media image for URI {media_uri}: URI is invalid."
        logger.info(msg)
        raise ServiceValidationError(msg) from e
    return get_image_url_for_media_item(client=client, media_item=media_item, size=size)


async def get_image_for_media_uri(
    client: MusicAssistantClient,
    media_uri: str,
    _type: ImageType = ImageType.THUMB,
) -> MediaItemImage | None:
    """Get the image for a media URI."""
    try:
        media_item = await client.music.get_item_by_uri(uri=media_uri)
    except MediaNotFoundError:
        return None
    except MusicAssistantError as e:
        msg = f"Could not get media image for URI {media_uri}: No controller for media type"
        logger.info(msg)
        raise ServiceValidationError(msg) from e
    except InvalidProviderURI as e:
        msg = f"Could not get media image for URI {media_uri}: URI is invalid."
        logger.info(msg)
        raise ServiceValidationError(msg) from e
    return client.music.get_media_item_image(item=media_item, type=_type)


async def get_image_palette_for_media_uri(
    client: MusicAssistantClient,
    media_uri: str,
) -> ImagePalette:
    """Retrieve the palette for a media image."""
    image = await get_image_for_media_uri(client=client, media_uri=media_uri)
    if not image:
        return ImagePalette()
    return await get_image_palette_for_media_image(client=client, media_image=image)


async def get_image_palette_for_media_image(
    client: MusicAssistantClient,
    media_image: MediaItemImage,
) -> ImagePalette:
    """Retrieve the palette for a media image."""
    if not media_image.proxy_id:
        return ImagePalette()
    palette = await client.metadata.get_image_palette(image_id=media_image.proxy_id)
    if not palette:
        return ImagePalette()
    return ImagePalette(
        primary=palette.primary,
        accent=palette.accent,
        background_dark=palette.background_dark,
        background_light=palette.background_light,
        on_dark=palette.on_dark,
        on_light=palette.on_light,
    )
