"""Platform for Control4 pool/spa and custom variable number entities."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .custom_variable import async_setup_custom_variable_numbers
from .pool import async_setup_pool_numbers


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up Control4 pool/spa setpoints and custom variable numbers from a config entry."""
    await async_setup_pool_numbers(hass, entry, async_add_entities)
    await async_setup_custom_variable_numbers(hass, entry, async_add_entities)
