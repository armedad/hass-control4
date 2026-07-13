"""Platform for Control4 Covers (blinds/shades and garage doors)."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.cover import (
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from pyControl4.blind import C4Blind

from . import Control4Entity
from .const import (
    CONF_DIRECTOR,
    CONF_DIRECTOR_ALL_ITEMS,
    CONTROL4_ENTITY_TYPE,
    DOMAIN,
)
from .director_utils import director_get_entry_variables

_LOGGER = logging.getLogger(__name__)

# Substrings commonly found in Control4 proxy identifiers for window coverings
_COVER_PROXY_SUBSTRINGS = (
    "shade",
    "blind",
    "windowcover",
    "curtain",
    "drap",
)

CONTROL4_GARAGE_DOOR_PROXY = "relaycontact_garagedoor_c4"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Control4 covers from a config entry."""
    entry_data = hass.data[DOMAIN][entry.entry_id]
    all_items: list[dict[str, Any]] = entry_data[CONF_DIRECTOR_ALL_ITEMS]

    # Build quick lookup by id for parent data
    items_by_id = {item.get("id"): item for item in all_items if "id" in item}

    def _is_cover_proxy(proxy_value: str | None) -> bool:
        if not proxy_value or not isinstance(proxy_value, str):
            return False
        p = proxy_value.lower()
        return any(s in p for s in _COVER_PROXY_SUBSTRINGS)

    # Identify blind/shade cover entities via proxy type heuristics
    cover_items: list[dict[str, Any]] = [
        item
        for item in all_items
        if item.get("type") == CONTROL4_ENTITY_TYPE
        and item.get("id")
        and _is_cover_proxy(item.get("proxy"))
    ]

    garage_items: list[dict[str, Any]] = [
        item
        for item in all_items
        if item.get("type") == CONTROL4_ENTITY_TYPE
        and item.get("id")
        and item.get("proxy") == CONTROL4_GARAGE_DOOR_PROXY
    ]

    entity_list: list[CoverEntity] = []

    for item in cover_items:
        try:
            item_name = str(item["name"])
            item_id = item["id"]
            item_area = item.get("roomName")
            item_parent_id = item["parentId"]

            item_manufacturer = None
            item_device_name = None
            item_model = None

            parent = items_by_id.get(item_parent_id)
            if parent:
                item_manufacturer = parent.get("manufacturer")
                item_device_name = parent.get("name")
                item_model = parent.get("model")
        except KeyError:
            _LOGGER.exception(
                "Unknown device properties received from Control4: %s",
                item,
            )
            continue

        item_attributes = await director_get_entry_variables(hass, entry, item_id)

        entity_list.append(
            Control4Cover(
                entry_data,
                entry,
                item_name,
                item_id,
                item_device_name,
                item_manufacturer,
                item_model,
                item_parent_id,
                item_area,
                item_attributes,
            )
        )

    for item in garage_items:
        try:
            item_name = str(item["name"])
            item_id = item["id"]
            item_area = item.get("roomName")
            item_parent_id = item["parentId"]

            # Each garage door is its own HA device (parent is a room, shared by all doors).
            item_manufacturer = item.get("manufacturer") or "Generic"
            item_device_name = item_name
            item_model = item.get("model") or "Garage Door (Sensor)"
        except KeyError:
            _LOGGER.exception(
                "Unknown garage door properties received from Control4: %s",
                item,
            )
            continue

        item_attributes = await director_get_entry_variables(hass, entry, item_id)

        entity_list.append(
            Control4GarageCover(
                entry_data,
                entry,
                item_name,
                item_id,
                item_device_name,
                item_manufacturer,
                item_model,
                item_id,
                item_area,
                item_attributes,
                item_parent_id,
            )
        )

    async_add_entities(entity_list, True)


class Control4Cover(Control4Entity, CoverEntity):  # type: ignore[misc]
    """Control4 cover (blinds/shades) entity."""

    _attr_assumed_state = True
    _attr_supported_features = (
        CoverEntityFeature.OPEN
        | CoverEntityFeature.CLOSE
        | CoverEntityFeature.STOP
    )

    def create_api_object(self) -> C4Blind:
        """Create a pyControl4 device object.

        This exists so the director token used is always the latest one,
        without needing to re-init the entire entity.
        """
        return C4Blind(self.entry_data[CONF_DIRECTOR], self._idx)

    async def async_added_to_hass(self):
        await super().async_added_to_hass()

    @property
    def current_cover_position(self) -> int | None:  # type: ignore[override]
        """Unknown in stateless mode to keep both buttons enabled."""
        return None

    @property
    def is_closed(self) -> bool | None:  # type: ignore[override]
        """Unknown in stateless mode to keep both buttons enabled."""
        return None

    async def async_open_cover(self, **kwargs: Any) -> None:
        """Open the cover."""
        c4_blind = self.create_api_object()
        await c4_blind.open()

    async def async_close_cover(self, **kwargs: Any) -> None:
        """Close the cover."""
        c4_blind = self.create_api_object()
        await c4_blind.close()

    async def async_set_cover_position(self, **kwargs: Any) -> None:
        """No-op in stateless mode (no position slider)."""
        return

    async def async_stop_cover(self, **kwargs: Any) -> None:
        """Stop the cover."""
        c4_blind = self.create_api_object()
        await c4_blind.stop()


class Control4GarageCover(Control4Entity, CoverEntity):  # type: ignore[misc]
    """Control4 garage door (relaycontact_garagedoor_c4) cover entity."""

    _attr_device_class = CoverDeviceClass.GARAGE
    _attr_supported_features = CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE

    def __init__(
        self,
        entry_data: dict,
        entry: ConfigEntry,
        name: str,
        idx: int,
        device_name: str | None,
        device_manufacturer: str | None,
        device_model: str | None,
        device_id: int,
        device_area: str | None,
        device_attributes: dict,
        room_parent_id: int | None = None,
    ) -> None:
        """Initialize garage cover and normalize RelayState into ContactState."""
        super().__init__(
            entry_data,
            entry,
            name,
            idx,
            device_name,
            device_manufacturer,
            device_model,
            device_id,
            device_area,
            device_attributes,
        )
        self._room_parent_id = room_parent_id
        self._attr_available = True
        # Keep room id visible even though device_id is the door item itself.
        if room_parent_id is not None:
            self._extra_state_attributes["parent item id"] = room_parent_id
        if "ContactState" in self._extra_state_attributes:
            self._extra_state_attributes["ContactState"] = bool(
                self._extra_state_attributes["ContactState"]
            )
        elif "RelayState" in self._extra_state_attributes:
            # Control4: True/1 = closed for garage relay contact drivers
            self._extra_state_attributes["ContactState"] = bool(
                self._extra_state_attributes["RelayState"]
            )

    async def _send_command(self, command: str) -> None:
        """Send OPEN/CLOSE/TOGGLE to the Control4 director item."""
        director = self.entry_data[CONF_DIRECTOR]
        await director.send_post_request(
            f"/api/v1/items/{self._idx}/commands",
            command,
            {},
        )

    async def _update_callback(self, device, message):
        """Update closed state from websocket relay_state messages."""
        if message is False:
            self._attr_available = False
        elif message["evtName"] == "OnDataToUI":
            self._attr_available = True
            data = message["data"]
            if "relay_state" in data:
                # Use .get — binary_sensor may also handle this item and .pop() the dict.
                relay_state = data["relay_state"]
                current = relay_state.get("current_state")
                if current is not None:
                    self._extra_state_attributes["ContactState"] = bool(
                        current == "CLOSED"
                    )
                    self._extra_state_attributes["RelayState"] = int(
                        current == "CLOSED"
                    )
                verified = relay_state.get("is_verified")
                if verified is not None:
                    self._extra_state_attributes["StateVerified"] = verified
                if "time" in message:
                    self._extra_state_attributes["LastActionTime"] = message["time"]
            else:
                await self._data_to_extra_state_attributes(data)
        self.async_write_ha_state()

    @property
    def is_closed(self) -> bool | None:  # type: ignore[override]
        """Return True when the garage door is closed.

        Matches binary_sensor.garage_door_* mapping: ContactState True = closed.
        """
        if "ContactState" in self._extra_state_attributes:
            return bool(self._extra_state_attributes["ContactState"])
        if "RelayState" in self._extra_state_attributes:
            return bool(self._extra_state_attributes["RelayState"])
        return None

    async def async_open_cover(self, **kwargs: Any) -> None:
        """Open the garage door."""
        await self._send_command("OPEN")

    async def async_close_cover(self, **kwargs: Any) -> None:
        """Close the garage door."""
        await self._send_command("CLOSE")
