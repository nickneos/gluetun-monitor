"""Button platform for Gluetun Monitor."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import GluetunConfigEntry
from .const import DOMAIN
from .coordinator import GluetunDataUpdateCoordinator


@dataclass(frozen=True, kw_only=True)
class GluetunMonitorButtonEntityDescription(ButtonEntityDescription):
    """Describes a Gluetun Monitor button entity."""

    press_fn: Callable[[GluetunDataUpdateCoordinator], Awaitable[None]]


async def _async_stop_server(coordinator: GluetunDataUpdateCoordinator) -> None:
    """Stop the Gluetun server."""
    current_status = (coordinator.data or {}).get("status", "")
    await coordinator.client.async_stop_server(current_status)


async def _async_start_server(coordinator: GluetunDataUpdateCoordinator) -> None:
    """Start the Gluetun server."""
    current_status = (coordinator.data or {}).get("status", "")
    await coordinator.client.async_start_server(current_status)


BUTTON_DESCRIPTIONS: tuple[GluetunMonitorButtonEntityDescription, ...] = (
    GluetunMonitorButtonEntityDescription(
        key="stop_server", translation_key="stop_server", icon="mdi:stop", press_fn=_async_stop_server
    ),
    GluetunMonitorButtonEntityDescription(
        key="start_server", translation_key="start_server", icon="mdi:play", press_fn=_async_start_server
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: GluetunConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up Gluetun Monitor buttons from a config entry."""
    coordinator = entry.runtime_data.status_coordinator
    async_add_entities(GluetunMonitorButton(coordinator, entry, description) for description in BUTTON_DESCRIPTIONS)


class GluetunMonitorButton(CoordinatorEntity[GluetunDataUpdateCoordinator], ButtonEntity):
    """Representation of a Gluetun Monitor button."""

    _attr_has_entity_name = True
    entity_description: GluetunMonitorButtonEntityDescription

    def __init__(
        self,
        coordinator: GluetunDataUpdateCoordinator,
        entry: GluetunConfigEntry,
        description: GluetunMonitorButtonEntityDescription,
    ) -> None:
        """Initialize the button."""
        super().__init__(coordinator)
        self.entity_description = description
        self._details_coordinator = entry.runtime_data.details_coordinator
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name=entry.title)

    async def async_press(self) -> None:
        """Handle the button press."""
        await self.entity_description.press_fn(self.coordinator)
        await asyncio.gather(
            self.coordinator.async_request_refresh(),
            self._details_coordinator.async_request_refresh(),
        )
