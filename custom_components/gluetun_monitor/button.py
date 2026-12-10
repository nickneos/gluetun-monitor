"""Button platform for Gluetun Monitor."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import GluetunConfigEntry
from .const import DOMAIN
from .coordinator import GluetunDataUpdateCoordinator

BUTTON_DESCRIPTIONS: tuple[ButtonEntityDescription, ...] = (
    ButtonEntityDescription(
        key="restart",
        translation_key="restart",
        icon="mdi:restart",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GluetunConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Gluetun Monitor buttons from a config entry."""
    coordinator = entry.runtime_data.status_coordinator
    async_add_entities(
        GluetunMonitorButton(coordinator, entry, description)
        for description in BUTTON_DESCRIPTIONS
    )


class GluetunMonitorButton(
    CoordinatorEntity[GluetunDataUpdateCoordinator], ButtonEntity
):
    """Representation of a Gluetun Monitor button."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: GluetunDataUpdateCoordinator,
        entry: GluetunConfigEntry,
        description: ButtonEntityDescription,
    ) -> None:
        """Initialize the button."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
        )

    async def async_press(self) -> None:
        """Handle the button press."""
        current_status = (self.coordinator.data or {}).get("status", "")
        await self.coordinator.client.async_trigger_action(current_status)
        await self.coordinator.async_request_refresh()
