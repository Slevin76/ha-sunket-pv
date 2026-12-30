"""Sensors for the Sunket PV integration."""

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.const import (
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfPower,
    UnitOfTemperature,
    UnitOfEnergy,
    PERCENTAGE,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN, DEVICE_NAME, MANUFACTURER, MODEL
from .coordinator import SunketDataUpdateCoordinator


def SunketSensorDescription(
    key: str,
    name: str,
    unit: str | None = None,
    device_class: SensorDeviceClass | None = None,
    state_class: SensorStateClass | None = None,
    entity_category: EntityCategory | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorEntityDescription:
    """Create a Home Assistant sensor description."""

    return SensorEntityDescription(
        key=key,
        name=name,
        native_unit_of_measurement=unit,
        device_class=device_class,
        state_class=state_class,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


SENSORS = (
    SunketSensorDescription(
        "pv.pac", "PV Leistung",
        UnitOfPower.WATT,
        SensorDeviceClass.POWER,
        SensorStateClass.MEASUREMENT,
    ),
    SunketSensorDescription(
        "pv.etoday", "PV Energie heute",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "pv.etotal", "PV Gesamtenergie",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "battery.soc", "Batterie Ladezustand",
        PERCENTAGE,
        SensorDeviceClass.BATTERY,
        SensorStateClass.MEASUREMENT,
    ),
    SunketSensorDescription(
        "battery.power", "Batterie Leistung",
        UnitOfPower.WATT,
        SensorDeviceClass.POWER,
        SensorStateClass.MEASUREMENT,
    ),
    SunketSensorDescription(
        "battery.voltage", "Batterie Spannung",
        UnitOfElectricPotential.VOLT,
        SensorDeviceClass.VOLTAGE,
        SensorStateClass.MEASUREMENT,
    ),
    SunketSensorDescription(
        "battery.current", "Batterie Strom",
        UnitOfElectricCurrent.AMPERE,
        SensorDeviceClass.CURRENT,
        SensorStateClass.MEASUREMENT,
    ),
    SunketSensorDescription(
        "battery.temp", "Batterie Temperatur",
        UnitOfTemperature.CELSIUS,
        SensorDeviceClass.TEMPERATURE,
        SensorStateClass.MEASUREMENT,
    ),
    SunketSensorDescription(
        "grid.pac", "Netz Leistung",
        UnitOfPower.WATT,
        SensorDeviceClass.POWER,
        SensorStateClass.MEASUREMENT,
    ),
    SunketSensorDescription(
        "grid.etodayFrom", "Netzbezug heute",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "grid.etodayTo", "Netzeinspeisung heute",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "home.totalPower", "Hausleistung",
        UnitOfPower.WATT,
        SensorDeviceClass.POWER,
        SensorStateClass.MEASUREMENT,
    ),
    SunketSensorDescription(
        "home.dailyUsed", "Hausverbrauch heute",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),

    # Battery energy counters
    SunketSensorDescription(
        "battery.etodayChg", "Batterie heute geladen",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "battery.etodayDischg", "Batterie heute entladen",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "battery.emonthChg", "Batterie diesen Monat geladen",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "battery.emonthDischg", "Batterie diesen Monat entladen",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "battery.eyearChg", "Batterie dieses Jahr geladen",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "battery.eyearDischg", "Batterie dieses Jahr entladen",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "battery.etotalChg", "Batterie insgesamt geladen",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "battery.etotalDischg", "Batterie insgesamt entladen",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),

    # Grid energy counters
    SunketSensorDescription(
        "grid.etotalFrom", "Netzbezug insgesamt",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),
    SunketSensorDescription(
        "grid.etotalTo", "Netzeinspeisung insgesamt",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),

    # Home energy counter
    SunketSensorDescription(
        "home.totalUsed", "Hausverbrauch insgesamt",
        UnitOfEnergy.KILO_WATT_HOUR,
        SensorDeviceClass.ENERGY,
        SensorStateClass.TOTAL_INCREASING,
    ),

    # Diagnostic sensors (disabled by default)
    SunketSensorDescription(
        "flow.time", "Energiefluss Zeitstempel",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
    ),
    SunketSensorDescription(
        "flow.mpptPower", "MPPT Leistung",
        UnitOfPower.WATT,
        SensorDeviceClass.POWER,
        SensorStateClass.MEASUREMENT,
        EntityCategory.DIAGNOSTIC,
        False,
    ),
    SunketSensorDescription(
        "battery.bmsSoc", "BMS Ladezustand",
        PERCENTAGE,
        SensorDeviceClass.BATTERY,
        SensorStateClass.MEASUREMENT,
        EntityCategory.DIAGNOSTIC,
        False,
    ),
    SunketSensorDescription(
        "battery.bmsVolt", "BMS Spannung",
        UnitOfElectricPotential.VOLT,
        SensorDeviceClass.VOLTAGE,
        SensorStateClass.MEASUREMENT,
        EntityCategory.DIAGNOSTIC,
        False,
    ),
    SunketSensorDescription(
        "battery.bmsCurrent", "BMS Strom",
        UnitOfElectricCurrent.AMPERE,
        SensorDeviceClass.CURRENT,
        SensorStateClass.MEASUREMENT,
        EntityCategory.DIAGNOSTIC,
        False,
    ),
    SunketSensorDescription(
        "battery.bmsTemp", "BMS Temperatur",
        UnitOfTemperature.CELSIUS,
        SensorDeviceClass.TEMPERATURE,
        SensorStateClass.MEASUREMENT,
        EntityCategory.DIAGNOSTIC,
        False,
    ),
)


# Additional sensors for the three PV inputs.
SENSORS += tuple(
    SunketSensorDescription(
        f"pv.pvIV.{index}.{field}",
        f"{phase} {name}",
        unit,
        device_class,
        SensorStateClass.MEASUREMENT,
    )
    for index, phase in enumerate(("PV1", "PV2", "PV3"))
    for field, name, unit, device_class in (
        (
            "vpv", "Spannung",
            UnitOfElectricPotential.VOLT,
            SensorDeviceClass.VOLTAGE,
        ),
        (
            "ipv", "Strom",
            UnitOfElectricCurrent.AMPERE,
            SensorDeviceClass.CURRENT,
        ),
        (
            "ppv", "Leistung",
            UnitOfPower.WATT,
            SensorDeviceClass.POWER,
        ),
    )
)


# Additional sensors for grid and home phases.
for area, phases in (
    ("grid", ("Netz L1", "Netz L2", "Netz L3")),
    ("home", ("Haus L1", "Haus L2", "Haus L3")),
):
    SENSORS += tuple(
        SunketSensorDescription(
            f"{area}.vip.{index}.{field}",
            f"{phase} {name}",
            unit,
            device_class,
            SensorStateClass.MEASUREMENT,
        )
        for index, phase in enumerate(phases)
        for field, name, unit, device_class in (
            (
                "volt", "Spannung",
                UnitOfElectricPotential.VOLT,
                SensorDeviceClass.VOLTAGE,
            ),
            (
                "current", "Strom",
                UnitOfElectricCurrent.AMPERE,
                SensorDeviceClass.CURRENT,
            ),
            (
                "power", "Leistung",
                UnitOfPower.WATT,
                SensorDeviceClass.POWER,
            ),
        )
    )


class SunketSensor(CoordinatorEntity, SensorEntity):
    """Representation of a Sunket sensor."""

    entity_description: SensorEntityDescription

    def __init__(
        self,
        coordinator: SunketDataUpdateCoordinator,
        description: SensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""

        super().__init__(coordinator)

        self.entity_description = description
        self._description = description

        self._attr_unique_id = (
            f"{DOMAIN}_{self.coordinator.serial}_{description.key.replace('.', '_')}"
        )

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
        """Return whether the data area for this sensor is available."""

        if not super().available:
            return False

        data = self.coordinator.data

        if not isinstance(data, dict):
            return False

        area = self._description.key.split(".", 1)[0]

        return data.get(area) is not None

    @property
    def native_value(self):
        """Return the sensor value from nested API data."""

        data = self.coordinator.data

        if not isinstance(data, dict):
            return None

        parts = self._description.key.split(".")
        value = data.get(parts[0])

        for part in parts[1:]:
            if isinstance(value, list):
                try:
                    value = value[int(part)]
                except (ValueError, IndexError):
                    return None

            elif isinstance(value, dict):
                value = value.get(part)

            else:
                return None

        return value


class SunketApiStatusSensor(CoordinatorEntity, SensorEntity):
    """Show the PV Pro API connection status."""

    _attr_has_entity_name = False
    _attr_name = "Sunket PV API Status"
    _attr_icon = "mdi:cloud-check"

    def __init__(
        self,
        coordinator: SunketDataUpdateCoordinator,
    ) -> None:
        """Initialize the API status sensor."""

        super().__init__(coordinator)

        self._attr_unique_id = f"{DOMAIN}_{self.coordinator.serial}_api_status"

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
        """Keep the API status sensor available during connection failures."""

        return True

    @property
    def native_value(self):
        """Return the current API status."""

        return self.coordinator.api_status


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up Sunket sensors."""

    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]

    entities = [
        SunketSensor(coordinator, description)
        for description in SENSORS
    ]

    entities.append(SunketApiStatusSensor(coordinator))

    async_add_entities(entities)