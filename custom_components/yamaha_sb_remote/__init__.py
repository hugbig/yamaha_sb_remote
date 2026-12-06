"""Yamaha soundbar (Bluetooth) integration."""

from .const import DOMAIN, SUPPORTED_DOMAINS
from .coordinator import YamahaSoundbarCoordinator

__all__ = ["DOMAIN"]


async def async_setup_entry(hass, entry):
    """Set up the soundbar: read its state once, then the platforms."""
    if entry.unique_id is None:
        # Entries made before discovery existed have no unique ID, so discovery would offer
        # the same soundbar again.
        hass.config_entries.async_update_entry(
            entry, unique_id=entry.data["mac_adress"].upper()
        )
    coordinator = YamahaSoundbarCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_reload_on_options_change))
    await hass.config_entries.async_forward_entry_setups(entry, SUPPORTED_DOMAINS)
    return True


async def async_unload_entry(hass, entry):
    """Unload the platforms; the coordinator stops with the entry."""
    return await hass.config_entries.async_unload_platforms(entry, SUPPORTED_DOMAINS)


async def _async_reload_on_options_change(hass, entry):
    """Apply new options, such as the polling interval."""
    await hass.config_entries.async_reload(entry.entry_id)
