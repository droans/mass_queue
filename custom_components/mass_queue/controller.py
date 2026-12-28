"""Player and queue controllers."""

import asyncio
import logging
from typing import TYPE_CHECKING

from homeassistant.exceptions import IntegrationError
from music_assistant_models.enums import EventType
from music_assistant_models.errors import PlayerUnavailableError
from music_assistant_models.player import Player
from music_assistant_models.player_queue import PlayerQueue

from .const import CONF_DOWNLOAD_LOCAL, MASS_QUEUE_EVENT_DOMAIN
from .util.media_items import process_queue_items
from .util.models.mass_queue import (
    ControllerPlayer,
    ControllerQueue,
    PlayerUpdatedDetails,
    QueueUpdatedDetails,
)

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from music_assistant_client import MusicAssistantClient
    from music_assistant_models.event import MassEvent
    from music_assistant_models.queue_item import QueueItem

logger = logging.getLogger(__name__)


class MassQueueController:
    """Controller to hold methods, handle events, and control caches of players and queues."""

    def __init__(
        self,
        hass: HomeAssistant,
        mass_client: MusicAssistantClient,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize class."""
        self._client = mass_client
        self._hass = hass
        self.players = PlayersController(hass, mass_client)
        self.queues = QueuesController(hass, mass_client, config_entry)
        self._config_entry = config_entry
        self._download_local = config_entry.options.get(CONF_DOWNLOAD_LOCAL)

    async def begin_monitoring(self) -> None:
        """Begin monitoring players and queues."""
        logger.debug("Beginning monitoring.")
        async with asyncio.TaskGroup() as group:
            group.create_task(self.players.begin_monitoring())
            group.create_task(self.queues.begin_monitoring())
        logger.debug("Monitoring started.")

    # Events
    def subscribe_events(self):
        """Subscribe to Music Assistant events."""

    def send_ha_event(self, *, event_data: dict | None = None, event_type: str = MASS_QUEUE_EVENT_DOMAIN):
        """Send event to Home Assistant."""
        msg = f"Sending event type {event_type}."
        logger.debug(msg)
        self._hass.bus.async_fire(event_type=event_type, event_data=event_data)


class PlayersController:
    """Class to hold all player caches."""

    def __init__(
        self,
        hass: HomeAssistant,
        mass_client: MusicAssistantClient,
    ) -> None:
        """Initialize class."""
        self._hass = hass
        self._client = mass_client
        self.players: dict[str, ControllerPlayer] = {}

    async def begin_monitoring(self) -> None:
        """Begin monitoring players."""
        logger.debug("Beginning monitoring of players.")
        await self.setup_all_players()
        self.subscribe_events()
        logger.debug("Players are now monitored.")

    async def setup_all_players(self) -> None:
        """Create or update entries for all players."""
        players = self._client.players.players
        player_models = {}
        logger.debug("Setting up all players.")
        for player in players:
            player_id = player.player_id
            msg = f"Setting up player {player_id}"
            logger.debug(msg)
            queue = await self.get_player_active_queue(player_id)
            queue_id = queue.queue_id if queue else None
            player_models[player_id] = ControllerPlayer(
                player_id=player_id,
                active_queue_id=queue_id,
                player_data=player,
            )
        self.players = player_models
        logger.debug("Finished setting up all players.")

    def subscribe_events(self):
        """Subscribe to Music Assistant player events."""
        self._client.subscribe(self.on_player_updated_event, EventType.PLAYER_UPDATED)

    async def on_player_updated_event(self, event: MassEvent) -> None:
        """Callback when a player is updated."""
        logger.debug("Got player updated event.")
        event_type = event.event
        event_object_id = event.object_id
        event_data = event.data
        player_data = Player.from_dict(event_data)
        player_id = player_data.player_id
        current_player = self.get_player(player_id)
        current_player_data = current_player.player_data if current_player else None
        if not current_player:
            logger.info("No record of player found - adding new player.")
            queue = await self.get_player_active_queue(player_id=player_id)
            queue_id = queue.queue_id if queue else None
            self.add_player(player_id=player_id, queue_id=queue_id)
        if player_data.available:
            self.update_player_data(player_id=player_id, player_data=player_data)
        else:
            self.remove_player(player_id=player_id)
        if get_player_update_details(current_player=current_player_data, updated_player=player_data).any:
            logger.debug("Firing event on HA bus.")
            data = {
                "type": event_type,
                "object_id": event_object_id,
                "data": event_data,
            }
            self.send_ha_event(event_data=data)

    async def get_player_active_queue(self, player_id: str) -> PlayerQueue | None:
        """Get the active queue for a player if present."""
        return await self._client.player_queues.get_active_queue(player_id)

    def get_player(self, player_id: str) -> ControllerPlayer | None:
        """Retrieve a single player if it exists."""
        return self.players.get(player_id)

    def add_player(
        self,
        player_id: str,
        queue_id: str | None,
        player_data: Player | None = None,
        update_existing: bool = False,
    ) -> None:
        """Add a new player record."""
        if player_id in self.players and not update_existing:
            msg = f"Cannot add Player ID {player_id} - player already exists!"
            raise IntegrationError(msg)
        if not player_data:
            player_data = self._client.players.get(player_id)
        self.players[player_id] = ControllerPlayer(
            player_id=player_id,
            active_queue_id=queue_id,
            player_data=player_data,
        )

    def remove_player(self, player_id: str) -> None:
        """Remove a player record if it exists."""
        if player_id in self.players:
            self.players.pop(player_id)

    def update_player_data(self, *, player_id: str, player_data: Player) -> None:
        """Update a player's data if the player exists."""
        if player_id not in self.players:
            return
        player = self.get_player(player_id)
        if not player:
            return
        player.player_data = player_data

    def update_player_queue_id(self, *, player_id: str, updated_queue_id: str, create_new: bool = False) -> None:
        """Update a player's queue ID.

        If `create_new` is true, will create a new entry if the player is not recorded.
        Otherwise, raises an error if it does not exist.
        """
        if player_id not in self.players:
            if not create_new:
                msg = f"No player with ID {player_id} could be found!"
                raise PlayerUnavailableError(msg)
            self.add_player(player_id=player_id, queue_id=updated_queue_id)
            return
        self.players[player_id].active_queue_id = updated_queue_id

    def send_ha_event(self, *, event_data: dict | None = None, event_type: str = MASS_QUEUE_EVENT_DOMAIN):
        """Send an event to Home Assistant."""
        msg = f"Sending event type {event_type}."
        logger.debug(msg)
        self._hass.bus.async_fire(event_type=event_type, event_data=event_data)


class QueuesController:
    """Class to hold all queue caches."""

    def __init__(
        self,
        hass: HomeAssistant,
        mass_client: MusicAssistantClient,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize class."""
        self._hass = hass
        self._client = mass_client
        self._config_entry = config_entry
        self._proxy_inaccessible: bool = config_entry.options.get(CONF_DOWNLOAD_LOCAL, False)
        self.queues: dict[str, ControllerQueue] = {}

    def send_ha_event(self, *, event_data: dict | None = None, event_type: str = MASS_QUEUE_EVENT_DOMAIN):
        """Send an event to Home Assistant."""
        msg = f"Sending event type {event_type}."
        logger.debug(msg)
        self._hass.bus.async_fire(event_type=event_type, event_data=event_data)

    async def begin_monitoring(self) -> None:
        """Begin monitoring player queues."""
        logger.debug("Beginning monitoring of queues.")
        await self.setup_all_queues()
        self.subscribe_events()
        logger.debug("Queues now monitored.")

    async def setup_all_queues(self) -> None:
        """Create or update entries for all player queues."""
        logger.debug("Setting up all queues.")
        queues = self._client.player_queues.player_queues
        coros = [self.add_queue_async(queue.queue_id) for queue in queues]
        await asyncio.gather(*coros)

    def subscribe_events(self):
        """Subscribe to Music Assistant queue events."""
        msg = f"Subscribing to event: {EventType.QUEUE_UPDATED}."
        logger.debug(msg)
        self._client.subscribe(self.on_queue_updated_event, EventType.QUEUE_UPDATED)
        self._client.subscribe(self.on_queue_items_updated_event, EventType.QUEUE_ITEMS_UPDATED)

    async def on_queue_items_updated_event(self, event: MassEvent) -> None:
        """Callback when queue items are updated.

        As false alarms are relatively rare, this callback always refreshes the queue.
        """
        event_type = event.event
        event_object_id = event.object_id
        event_data = event.data
        updated_queue_data = PlayerQueue.from_dict(event_data)
        queue_id = updated_queue_data.queue_id
        msg = f"Got updated queue items event for {queue_id}."
        logger.debug(msg)
        await self.update_player_queue(queue_id=queue_id, update_queue_data=True, update_queue_items=True)
        data = {
            "type": event_type,
            "object_id": event_object_id,
            "data": event_data,
        }
        self.send_ha_event(event_data=data)

    async def on_queue_updated_event(self, event: MassEvent) -> None:
        """Callback when a queue is updated."""
        logger.debug("Got updated queue event.")
        event_type = event.event
        event_object_id = event.object_id
        event_data = event.data
        updated_queue_data = PlayerQueue.from_dict(event_data)
        queue_id = updated_queue_data.queue_id
        current_queue = self.get_queue(queue_id)
        current_queue_data = current_queue.queue_data if current_queue else None
        if not current_queue:
            logger.debug("No record of queue found - adding new queue.")
            await self.add_queue_async(queue_id=queue_id, update_existing=True)

        queue_update = get_queue_update_details(current_queue_data, updated_queue_data)
        msg = f"Queue Update: Items: {queue_update.items}, Index: {queue_update.index}, Item ID: {queue_update.queue_item_id}, Any: {queue_update.any}"
        logger.debug(msg)
        if queue_update.any:
            msg = f"Updating {queue_id}"
            logger.debug(msg)
            await self.update_player_queue(
                queue_id=queue_id,
                update_queue_data=True,
                update_queue_items=queue_update.items or queue_update.queue_item_id,
            )
            logger.debug("Firing event on HA bus.")
            data = {
                "type": event_type,
                "object_id": event_object_id,
                "data": event_data,
            }
            self.send_ha_event(event_data=data)

    def get_queue(self, queue_id: str) -> ControllerQueue | None:
        """Retrieve a single player queue if it exists."""
        return self.queues.get(queue_id)

    async def update_player_queue(
        self,
        *,
        queue_id: str,
        create_new: bool = False,
        update_queue_data: bool = True,
        update_queue_items: bool = True,
    ) -> None:
        """Update the data for a player queue."""
        queue = self.get_queue(queue_id=queue_id)
        if not queue:
            msg = f"Cannot update Queue ID {queue_id} - queue doesn't exist!"
            if not create_new:
                raise IntegrationError(msg)
            logger.debug(msg)
            await self.add_queue_async(queue_id=queue_id, update_existing=True)
            return
        msg = f"Updating queue {queue_id} (update queue data: {update_queue_data}, update queue items: {update_queue_items})"
        logger.debug(msg)
        if update_queue_data:
            queue.queue_data = self.get_queue_data(queue_id=queue_id)
        if update_queue_items:
            conf_entry_id = self._config_entry.entry_id
            token = self._config_entry.runtime_data.token
            queue.queue_items = await self.get_queue_items(queue_id=queue_id)
            msg = f"Updated queue items with len {len(queue.queue_items)}"
            logger.debug(msg)
            queue.processed_queue_items = process_queue_items(
                mass_client=self._client,
                queue_items=queue.queue_items,
                config_enry_id=conf_entry_id,
                token=token,
                proxy_inaccessible=self._proxy_inaccessible,
            )
        msg = f"Queue {queue_id} updated."
        logger.debug(msg)

    async def add_queue_async(self, queue_id: str, update_existing: bool = False) -> None:
        """Add a player queue to track."""
        if queue_id in self.queues and not update_existing:
            msg = f"Cannot add Queue ID {queue_id} - queue already exists!"
            raise IntegrationError(msg)
        msg = f"Adding queue {queue_id} (update existing: {update_existing})"
        logger.debug(msg)
        player_queue = self.get_queue_data(queue_id=queue_id)
        queue_items = await self.get_queue_items(queue_id=queue_id)
        conf_entry_id = self._config_entry.entry_id
        token = self._config_entry.runtime_data.token
        processed_queue_items = process_queue_items(
            mass_client=self._client,
            queue_items=queue_items,
            config_enry_id=conf_entry_id,
            token=token,
            proxy_inaccessible=self._proxy_inaccessible,
        )
        msg = f"Queue {queue_id} item length: {len(queue_items)} (processed: {len(processed_queue_items)})"
        logger.debug(msg)
        self.queues[queue_id] = ControllerQueue(
            queue_id=queue_id,
            queue_items=queue_items,
            queue_data=player_queue,
            processed_queue_items=processed_queue_items,
        )
        msg = f"Queue {queue_id} added."
        logger.debug(msg)

    def remove_queue(self, queue_id: str) -> None:
        """Removes a queue record if it exists."""
        if queue_id in self.queues:
            self.queues.pop(queue_id)

    def get_queue_data(self, queue_id: str) -> PlayerQueue | None:
        """Get the PlayerQueue object for a queue ID."""
        return self._client.player_queues.get(queue_id=queue_id)

    async def get_queue_items(self, queue_id: str) -> list[QueueItem]:
        """Get the queue items for a queue ID."""
        return await self._client.player_queues.get_queue_items(queue_id=queue_id)


def get_player_update_details(current_player: Player | None, updated_player: Player | None) -> PlayerUpdatedDetails:
    """Determine if a player updated event should fire an HA event."""
    if not current_player or not updated_player:
        return PlayerUpdatedDetails()
    source_changed = current_player.active_source != updated_player.active_source
    current_uri = current_player.current_media.uri if current_player.current_media else None
    updated_uri = current_player.current_media.uri if current_player.current_media else None
    uri_changed = current_uri != updated_uri
    group_members_changed = current_player.group_members != updated_player.group_members
    availability_changed = current_player.available != updated_player.available
    return PlayerUpdatedDetails(
        source=source_changed,
        uri=uri_changed,
        group_members=group_members_changed,
        availability=availability_changed,
    )


def get_queue_update_details(
    current_player_queue: PlayerQueue | None,
    updated_player_queue: PlayerQueue | None,
) -> QueueUpdatedDetails:
    """Determine if a queue items updated event should fire an HA event."""
    if not current_player_queue or not updated_player_queue:
        return QueueUpdatedDetails()
    item_count_changed = current_player_queue.items != updated_player_queue.items

    index_changed = current_player_queue.current_index != updated_player_queue.current_index
    current_queue_item_id = (
        current_player_queue.current_item.queue_item_id if current_player_queue.current_item else None
    )
    updated_queue_item_id = (
        updated_player_queue.current_item.queue_item_id if updated_player_queue.current_item else None
    )
    queue_item_id_changed = current_queue_item_id != updated_queue_item_id

    return QueueUpdatedDetails(
        items=item_count_changed,
        index=index_changed,
        queue_item_id=queue_item_id_changed,
    )
