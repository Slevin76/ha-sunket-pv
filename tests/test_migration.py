"""Tests for Sunket PV config-entry migrations."""

import pytest
from pytest_homeassistant.common import MockConfigEntry

from homeassistant.helpers import entity_registry as er

from custom_components.sunket_pv import async_migrate_entry
from custom_components.sunket_pv.const import DOMAIN


@pytest.fixture
def config_entry(hass):
    """Create a Sunket PV config entry for migration tests."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            "serial": "SN123456",
            "username": "test-user",
            "password": "test-password",
        },
        version=1,
    )
    entry.add_to_hass(hass)
    return entry


def _add_entity(registry, entry, unique_id, *, entity_domain="sensor"):
    """Register an entity belonging to a config entry."""
    return registry.async_get_or_create(
        entity_domain,
        DOMAIN,
        unique_id,
        config_entry=entry,
    )


@pytest.mark.asyncio
async def test_migration_adds_serial_to_all_unique_ids(hass, config_entry):
    """Old unique IDs are migrated and their entity IDs are retained."""
    registry = er.async_get(hass)
    power = _add_entity(registry, config_entry, "sunket_pv_power")
    energy = _add_entity(registry, config_entry, "sunket_pv_energy_total")

    assert await async_migrate_entry(hass, config_entry) is True

    assert registry.async_get(power.entity_id).unique_id == (
        "sunket_pv_SN123456_power"
    )
    assert registry.async_get(energy.entity_id).unique_id == (
        "sunket_pv_SN123456_energy_total"
    )
    assert registry.async_get_entity_id(
        "sensor", DOMAIN, "sunket_pv_SN123456_power"
    ) == power.entity_id


@pytest.mark.asyncio
async def test_migration_skips_already_migrated_entities(hass, config_entry):
    """A second migration pass leaves serial-qualified IDs unchanged."""
    registry = er.async_get(hass)
    entity = _add_entity(
        registry,
        config_entry,
        "sunket_pv_SN123456_power",
    )

    assert await async_migrate_entry(hass, config_entry) is True

    assert registry.async_get(entity.entity_id).unique_id == (
        "sunket_pv_SN123456_power"
    )


@pytest.mark.asyncio
async def test_migration_aborts_before_changes_on_collision(
    hass,
    config_entry,
):
    """A target ID owned by another entry prevents all migration changes."""
    registry = er.async_get(hass)
    old_entity = _add_entity(registry, config_entry, "sunket_pv_power")

    other_entry = MockConfigEntry(
        domain=DOMAIN,
        data={"serial": "OTHER123"},
    )
    other_entry.add_to_hass(hass)
    conflicting_entity = _add_entity(
        registry,
        other_entry,
        "sunket_pv_SN123456_power",
    )

    with pytest.raises(ValueError, match="already used"):
        await async_migrate_entry(hass, config_entry)

    assert registry.async_get(old_entity.entity_id).unique_id == (
        "sunket_pv_power"
    )
    assert registry.async_get(conflicting_entity.entity_id).unique_id == (
        "sunket_pv_SN123456_power"
    )


@pytest.mark.asyncio
async def test_migration_rolls_back_after_unexpected_update_error(
    hass,
    config_entry,
    monkeypatch,
):
    """Previously changed IDs are restored if a later update fails."""
    registry = er.async_get(hass)
    first = _add_entity(registry, config_entry, "sunket_pv_power")
    second = _add_entity(registry, config_entry, "sunket_pv_energy")

    original_update = registry.async_update_entity
    update_calls = 0

    def update_with_failure(entity_id, **kwargs):
        nonlocal update_calls
        update_calls += 1
        if update_calls == 2:
            raise RuntimeError("simulated registry failure")
        return original_update(entity_id, **kwargs)

    monkeypatch.setattr(registry, "async_update_entity", update_with_failure)

    with pytest.raises(RuntimeError, match="simulated registry failure"):
        await async_migrate_entry(hass, config_entry)

    assert registry.async_get(first.entity_id).unique_id == "sunket_pv_power"
    assert registry.async_get(second.entity_id).unique_id == "sunket_pv_energy"
    assert update_calls == 3  # first update, failing update, rollback


@pytest.mark.asyncio
async def test_migration_does_not_touch_other_platform_entities(
    hass,
    config_entry,
):
    """Registry entries from another integration are ignored."""
    registry = er.async_get(hass)
    foreign = registry.async_get_or_create(
        "sensor",
        "another_integration",
        "sunket_pv_power",
        config_entry=config_entry,
    )

    assert await async_migrate_entry(hass, config_entry) is True

    assert registry.async_get(foreign.entity_id).unique_id == "sunket_pv_power"


@pytest.mark.asyncio
async def test_migration_keeps_two_inverters_separate(hass, config_entry):
    """Entities belonging to separate inverter entries get distinct IDs."""
    registry = er.async_get(hass)
    first = _add_entity(registry, config_entry, "sunket_pv_power")

    second_entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            "serial": "SN654321",
            "username": "other-user",
            "password": "other-password",
        },
        version=1,
    )
    second_entry.add_to_hass(hass)
    second = _add_entity(registry, second_entry, "sunket_pv_power_backup")

    assert await async_migrate_entry(hass, config_entry) is True
    assert await async_migrate_entry(hass, second_entry) is True

    assert registry.async_get(first.entity_id).unique_id == (
        "sunket_pv_SN123456_power"
    )
    assert registry.async_get(second.entity_id).unique_id == (
        "sunket_pv_SN654321_power_backup"
    )
    assert first.entity_id != second.entity_id

