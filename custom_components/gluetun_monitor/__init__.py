"""The Gluetun Monitor integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import GluetunApiClient
from .const import CONF_API_KEY, CONF_HOST
from .coordinator import GluetunDataUpdateCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BUTTON]

type GluetunConfigEntry = ConfigEntry[GluetunDataUpdateCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: GluetunConfigEntry) -> bool:
    """Set up Gluetun Monitor from a config entry."""
    session = async_get_clientsession(hass)
    client = GluetunApiClient(
        host=entry.data[CONF_HOST],
        api_key=entry.data[CONF_API_KEY],
        session=session,
    )

    coordinator = GluetunDataUpdateCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: GluetunConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
