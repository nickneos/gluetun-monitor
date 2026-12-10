"""The Gluetun Monitor integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import GluetunApiClient
from .const import CONF_API_KEY, CONF_HOST, DETAILS_SCAN_INTERVAL, STATUS_SCAN_INTERVAL
from .coordinator import GluetunDataUpdateCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BUTTON]


@dataclass
class GluetunRuntimeData:
    """Runtime data for Gluetun Monitor."""

    status_coordinator: GluetunDataUpdateCoordinator
    details_coordinator: GluetunDataUpdateCoordinator


type GluetunConfigEntry = ConfigEntry[GluetunRuntimeData]


async def async_setup_entry(hass: HomeAssistant, entry: GluetunConfigEntry) -> bool:
    """Set up Gluetun Monitor from a config entry."""
    session = async_get_clientsession(hass)
    client = GluetunApiClient(
        host=entry.data[CONF_HOST],
        api_key=entry.data[CONF_API_KEY],
        session=session,
    )

    status_coordinator = GluetunDataUpdateCoordinator(
        hass,
        entry,
        client,
        name_suffix="status",
        update_interval=STATUS_SCAN_INTERVAL,
        fetch_method=client.async_get_status,
    )
    details_coordinator = GluetunDataUpdateCoordinator(
        hass,
        entry,
        client,
        name_suffix="details",
        update_interval=DETAILS_SCAN_INTERVAL,
        fetch_method=client.async_get_details,
    )

    await status_coordinator.async_config_entry_first_refresh()
    await details_coordinator.async_config_entry_first_refresh()

    entry.runtime_data = GluetunRuntimeData(
        status_coordinator=status_coordinator,
        details_coordinator=details_coordinator,
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: GluetunConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
