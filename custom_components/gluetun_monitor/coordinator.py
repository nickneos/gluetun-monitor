"""DataUpdateCoordinator for Gluetun Monitor."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import GluetunApiClient, GluetunApiError, GluetunAuthError
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class GluetunDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage fetching data from the REST API."""

    config_entry: ConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        client: GluetunApiClient,
        name_suffix: str,
        update_interval: timedelta,
        fetch_method: Callable[[], Awaitable[dict[str, Any]]],
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=f"{DOMAIN}_{name_suffix}",
            update_interval=update_interval,
        )
        self.client = client
        self._fetch_method = fetch_method

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from the API."""
        try:
            return await self._fetch_method()
        except GluetunAuthError as err:
            raise ConfigEntryAuthFailed(err) from err
        except GluetunApiError as err:
            raise UpdateFailed(f"Error communicating with API: {err}") from err
