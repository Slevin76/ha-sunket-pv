
"""Sunket PV Home Assistant integration."""

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SunketApi
from .const import DOMAIN
from .coordinator import SunketDataUpdateCoordinator


PLATFORMS: list[str] = ["sensor", "binary_sensor"]


async def async_setup(
    hass: HomeAssistant,
    config: dict[str, Any],
) -> bool:
    """Set up the Sunket PV integration."""

    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Set up Sunket PV from a config entry."""

    hass.data.setdefault(DOMAIN, {})

    session = async_get_clientsession(hass)

    api = SunketApi(
        session,
        entry.data["username"],
        entry.data["password"],
    )

    # Clear authentication data if setup fails or the entry is unloaded.
    entry.async_on_unload(api.clear_authentication)

    coordinator = SunketDataUpdateCoordinator(
        hass,
        api,
        entry.data["serial"],
        entry,
    )

    # Fetch the first data before setting up the platforms.
    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = {
        "api": api,
        "coordinator": coordinator,
    }

    try:
        await hass.config_entries.async_forward_entry_setups(
            entry,
            PLATFORMS,
        )

    except Exception:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        raise

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Unload Sunket PV from a config entry."""

    unload_ok = await hass.config_entries.async_unload_platforms(
        entry,
        PLATFORMS,
    )

    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)

    return unload_ok


async def async_migrate_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Migrate entity unique IDs to include the inverter serial number."""

    serial = entry.data["serial"]
    old_prefix = f"{DOMAIN}_"
    new_prefix = f"{DOMAIN}_{serial}_"

    def migrate_entity(entity_entry):
        """Add the inverter serial number to an existing unique ID."""

        if not entity_entry.unique_id.startswith(old_prefix):
            return None

        suffix = entity_entry.unique_id[len(old_prefix):]
        if suffix.startswith(f"{serial}_"):
            return None

        return {"new_unique_id": f"{new_prefix}{suffix}"}

    er.async_migrate_entries(hass, entry.entry_id, migrate_entity)
    return True
