"""Binary sensors for the Sunket PV integration."""

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorDeviceClass,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN, DEVICE_NAME, MANUFACTURER, MODEL
from .coordinator import SunketDataUpdateCoordinator


class SunketApiConnectionSensor(CoordinatorEntity, BinarySensorEntity):
    """Show whether the PV Pro API is connected."""

    _attr_has_entity_name = False
    _attr_name = "Sunket API Connection"
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_icon = "mdi:cloud-check"

    def __init__(self, coordinator):
        """Initialize the API connection sensor."""

        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_{coordinator.serial}_api_connection"

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device information."""

        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.serial)},
            name=DEVICE_NAME,
            manufacturer=MANUFACTURER,
            model=MODEL,
        )

    @property
    def available(self) -> bool:
        """Keep the connection sensor available during connection failures."""

        return True

    @property
    def is_on(self) -> bool:
        """Return whether the API is connected."""

        return self.coordinator.api_status in (
            "Verbunden",
            "Teilweise verbunden",
        )


class SunketFlowBinarySensor(CoordinatorEntity, BinarySensorEntity):
    """Represent an energy flow status."""

    _attr_has_entity_name = False

    def __init__(self, coordinator, key, name, icon):
        """Initialize the flow sensor."""

        super().__init__(coordinator)
        self._key = key
        self._attr_name = name
        self._attr_icon = icon
        self._attr_unique_id = f"{DOMAIN}_{coordinator.serial}_flow_{key}"

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device information."""

        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.serial)},
            name=DEVICE_NAME,
            manufacturer=MANUFACTURER,
            model=MODEL,
        )

    @property
    def available(self) -> bool:
        """Return whether the flow data is available."""

        if not super().available:
            return False

        data = self.coordinator.data

        return (
            isinstance(data, dict)
            and isinstance(data.get("flow"), dict)
            and self._key in data["flow"]
        )

    @property
    def is_on(self) -> bool:
        """Return whether this energy flow is active."""

        data = self.coordinator.data

        if not isinstance(data, dict):
            return False

        flow = data.get("flow")

        if not isinstance(flow, dict):
            return False

        return flow.get(self._key) is True


FLOW_SENSORS = (
    ("pvTo", "PV Energiefluss", "mdi:solar-power"),
    ("toLoad", "Energiefluss zum Haus", "mdi:home-lightning-bolt"),
    ("toBat", "Energiefluss zur Batterie", "mdi:battery-charging"),
    ("toGrid", "Energiefluss ins Netz", "mdi:transmission-tower-export"),
    ("batTo", "Energiefluss aus Batterie", "mdi:battery-arrow-down"),
    ("gridTo", "Energiefluss aus Netz", "mdi:transmission-tower-import"),
)


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up Sunket binary sensors."""

    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]

    entities = [
        SunketApiConnectionSensor(coordinator),
    ]

    entities.extend(
        SunketFlowBinarySensor(coordinator, key, name, icon)
        for key, name, icon in FLOW_SENSORS
    )

    async_add_entities(entities)