"""Sensor platform for Gluetun Monitor."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import GluetunConfigEntry
from .const import DOMAIN
from .coordinator import GluetunDataUpdateCoordinator

SENSOR_DESCRIPTIONS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(key="status", translation_key="status", icon="mdi:vpn"),
    SensorEntityDescription(key="public_ip", translation_key="public_ip", icon="mdi:ip-network"),
    SensorEntityDescription(key="region", translation_key="region", icon="mdi:map-marker"),
    SensorEntityDescription(key="country", translation_key="country", icon="mdi:flag"),
    SensorEntityDescription(key="city", translation_key="city", icon="mdi:city"),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: GluetunConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up Gluetun Monitor sensors from a config entry."""
    runtime_data = entry.runtime_data
    async_add_entities(
        GluetunMonitorSensor(
            runtime_data.status_coordinator if description.key == "status" else runtime_data.details_coordinator,
            entry,
            description,
        )
        for description in SENSOR_DESCRIPTIONS
    )


class GluetunMonitorSensor(CoordinatorEntity[GluetunDataUpdateCoordinator], SensorEntity):
    """Representation of a Gluetun Monitor sensor."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: GluetunDataUpdateCoordinator, entry: GluetunConfigEntry, description: SensorEntityDescription
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
        )

    @property
    def native_value(self) -> str | int | float | None:
        """Return the state of the sensor."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(self.entity_description.key)
