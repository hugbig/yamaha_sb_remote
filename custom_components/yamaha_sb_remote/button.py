"""Refresh button: read the soundbar now."""

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory

from .entity import YamahaEntity


class SoundbarRefresh(YamahaEntity, ButtonEntity):
    """Read the soundbar's state now, without waiting for the next poll."""

    _attr_name = "Refresh"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "refresh")

    @property
    def available(self) -> bool:
        # Pressing it is how an unavailable soundbar is tried again.
        return True

    async def async_press(self) -> None:
        await self.coordinator.async_request_refresh()


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([SoundbarRefresh(entry.runtime_data)])
