
"""Data coordinator for the Sunket PV integration."""

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
    UpdateFailedUnreachable,
)

from .api import (
    SunketApi,
    SunketApiError,
    SunketAuthError,
    SunketConnectionError,
)
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

DATA_AREAS = ("flow", "pv", "battery", "grid", "home")


class SunketDataUpdateCoordinator(DataUpdateCoordinator):
    """Coordinate PV Pro data updates."""

    def __init__(
        self,
        hass: HomeAssistant,
        api: SunketApi,
        serial: str,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize the coordinator."""

        self.api = api
        self.serial = serial
        self.api_status = "Noch nicht verbunden"

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=config_entry,
            update_interval=timedelta(
                seconds=DEFAULT_SCAN_INTERVAL
            ),
        )

    async def _async_update_data(self) -> dict:
        """Fetch the latest inverter data."""

        try:
            result = await self.api.async_get_all_data(self.serial)

        except SunketAuthError as err:
            self.api_status = "Anmeldung fehlgeschlagen"

            raise ConfigEntryAuthFailed(
                "PV Pro authentication failed."
            ) from err

        except SunketConnectionError as err:
            self.api_status = "Server nicht erreichbar"

            raise UpdateFailedUnreachable(
                "PV Pro server is not reachable."
            ) from err

        except SunketApiError as err:
            self.api_status = "Datenabfrage fehlgeschlagen"

            raise UpdateFailed(
                "PV Pro returned an invalid response."
            ) from err

        if not isinstance(result, dict):
            self.api_status = "Datenabfrage fehlgeschlagen"
            raise UpdateFailed("Invalid result from Sunket API.")

        data = result.get("data", {})
        errors = result.get("errors", {})

        if not isinstance(data, dict):
            data = {}

        if not isinstance(errors, dict):
            errors = {}

        normalized_data = {}

        for area in DATA_AREAS:
            area_data = data.get(area)

            if isinstance(area_data, dict):
                normalized_data[area] = area_data
            else:
                normalized_data[area] = None

        successful_areas = [
            area
            for area, value in normalized_data.items()
            if value is not None
        ]

        failed_areas = [
            area
            for area, value in normalized_data.items()
            if value is None
        ]

        # No data area could be updated.
        if not successful_areas:
            if (
                len(errors) == len(DATA_AREAS)
                and all(
                    errors.get(area) == "SunketConnectionError"
                    for area in DATA_AREAS
                )
            ):
                self.api_status = "Server nicht erreichbar"

                raise UpdateFailedUnreachable(
                    "All Sunket data areas are unavailable."
                )

            self.api_status = "Datenabfrage fehlgeschlagen"

            raise UpdateFailed(
                "No Sunket data areas could be updated."
            )

        # Some data areas are available, others failed.
        if failed_areas or errors:
            self.api_status = "Teilweise verbunden"

            _LOGGER.warning(
                "Some Sunket data areas could not be updated: %s",
                ", ".join(failed_areas),
            )

        else:
            self.api_status = "Verbunden"

        return normalized_data
