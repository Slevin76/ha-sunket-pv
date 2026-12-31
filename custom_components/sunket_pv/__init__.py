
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

    entity_registry = er.async_get(hass)
    entity_entries = er.async_entries_for_config_entry(
        entity_registry,
        entry.entry_id,
    )

    # Build and validate the complete migration plan before changing anything.
    migration_plan: list[tuple[str, str, str]] = []
    planned_targets: set[tuple[str, str, str]] = set()

    for entity_entry in entity_entries:
        if entity_entry.platform != DOMAIN:
            continue

        old_unique_id = entity_entry.unique_id
        if not old_unique_id.startswith(old_prefix):
            continue

        suffix = old_unique_id[len(old_prefix):]
        if suffix.startswith(f"{serial}_"):
            continue

        new_unique_id = f"{new_prefix}{suffix}"
        target_key = (
            entity_entry.domain,
            entity_entry.platform,
            new_unique_id,
        )

        if target_key in planned_targets:
            raise ValueError(
                "Cannot migrate Sunket PV entity unique IDs: "
                f"multiple entities would use {new_unique_id!r}"
            )

        existing_entity_id = entity_registry.async_get_entity_id(
            entity_entry.domain,
            entity_entry.platform,
            new_unique_id,
        )
        if (
            existing_entity_id is not None
            and existing_entity_id != entity_entry.entity_id
        ):
            raise ValueError(
                "Cannot migrate Sunket PV entity unique IDs: "
                f"{new_unique_id!r} is already used by "
                f"{existing_entity_id!r}"
            )

        planned_targets.add(target_key)
        migration_plan.append(
            (
                entity_entry.entity_id,
                old_unique_id,
                new_unique_id,
            )
        )

    # Apply only after every target has passed the preflight checks.
    migrated_entities: list[tuple[str, str]] = []
    try:
        for entity_id, old_unique_id, new_unique_id in migration_plan:
            entity_registry.async_update_entity(
                entity_id,
                new_unique_id=new_unique_id,
            )
            migrated_entities.append((entity_id, old_unique_id))
    except Exception:
        # Best-effort rollback if an unexpected error occurs during application.
        for entity_id, old_unique_id in reversed(migrated_entities):
            try:
                entity_registry.async_update_entity(
                    entity_id,
                    new_unique_id=old_unique_id,
                )
            except Exception:
                # Preserve the original migration exception.
                pass
        raise

    return True
