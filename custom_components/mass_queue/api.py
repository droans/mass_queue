"""API endpoint to serve media images."""

import logging
from typing import TYPE_CHECKING, cast

from aiocache.decorators import cached
from aiohttp import ClientTimeout, web
from homeassistant.components.http import KEY_AUTHENTICATED, HomeAssistantView
from homeassistant.helpers import aiohttp_client

from custom_components.mass_queue.models.mass_queue import ProxiedImage
from custom_components.mass_queue.utils import get_image_url_for_media_item

from .conf_entries import get_mass_queue_config_entry
from .const import ATTR_IMAGE_SIZE, ATTR_TOKEN, DOWNLOAD_IMAGE_TIMEOUT

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from . import MusicAssistantQueueEntryData

logger = logging.getLogger(__name__)


class MediaImageView(HomeAssistantView):
    """API to return proxied media images."""

    requires_auth = False
    url = "/api/mass_queue_proxy/image/{config_entry_id}/{media_item_uri}"
    name = "api:mass_queue:image_proxy"

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize view."""
        self.hass = hass

    def validate_token(self, config_entry_data: MusicAssistantQueueEntryData, token: str) -> bool:
        """Check if token is valid."""
        return config_entry_data.token == token

    async def get(self, request: web.Request, config_entry_id: str, media_item_uri: str) -> web.StreamResponse:
        """Start a download request."""
        token = request.query.get(ATTR_TOKEN, "")
        config_entry = get_mass_queue_config_entry(config_entry_id=config_entry_id)
        config_entry_data = cast("MusicAssistantQueueEntryData", config_entry.runtime_data)
        authenticated = request[KEY_AUTHENTICATED] or self.validate_token(
            config_entry_data=config_entry.runtime_data,
            token=token,
        )
        if not authenticated:
            raise web.HTTPUnauthorized
        image_size = request.query.get(ATTR_IMAGE_SIZE)
        msg = f"Got request to proxy image for media URI {media_item_uri}"
        msg = msg + f" size: {image_size}" if image_size else msg
        logger.debug(msg)
        client = config_entry_data.mass
        media_item = await client.music.get_item_by_uri(uri=media_item_uri)
        media_image_url = get_image_url_for_media_item(
            client=client,
            media_item=media_item,
            size=image_size,
        )
        logger.debug(msg)
        if not media_image_url:
            msg = f"Cannot find media image for URI {media_item_uri}!"
            logger.error(msg)
            raise web.HTTPNotFound
        msg = f"Got image URL: {media_image_url}"
        logger.debug(msg)
        image = cast("ProxiedImage", await download_image(hass=self.hass, url=media_image_url))
        return web.Response(
            content_type=image.content_type,
            body=image.body,
            headers={"Content-Length": str(image.content_length)},
        )


@cached(ttl=14400)  # 4 hours
async def download_image(hass: HomeAssistant, url: str) -> ProxiedImage:
    """Download a single image."""
    timeout = ClientTimeout(total=DOWNLOAD_IMAGE_TIMEOUT)
    session = aiohttp_client.async_get_clientsession(hass)
    image = await session.get(url, timeout=timeout)
    image.raise_for_status()
    content_type = image.content_type
    content_length = image.content_length or image.content.total_bytes
    body = await image.content.read()
    return ProxiedImage(
        content_length=content_length,
        content_type=content_type,
        body=body,
    )
