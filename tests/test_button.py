"""Refresh button."""

from homeassistant.const import STATE_UNAVAILABLE

from tests.conftest import setup_integration


async def press(hass, entity_id):
    await hass.services.async_call("button", "press", {"entity_id": entity_id}, blocking=True)
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_press_reads_the_soundbar(hass, config_entry, fake_bar):
    ids = await setup_integration(hass, config_entry)
    fake_bar.state.led = 2  # changed with the Yamaha remote; polling is off
    assert hass.states.get(ids["led"]).state == "Bright"

    await press(hass, ids["refresh"])

    assert hass.states.get(ids["led"]).state == "Off"


async def test_press_recovers_an_unavailable_soundbar(hass, config_entry, fake_bar):
    ids = await setup_integration(hass, config_entry)
    fake_bar.answer_status = False
    await config_entry.runtime_data.async_refresh()
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hass.states.get(ids["media_player"]).state == STATE_UNAVAILABLE
    assert hass.states.get(ids["refresh"]).state != STATE_UNAVAILABLE  # still pressable

    fake_bar.answer_status = True
    await press(hass, ids["refresh"])

    assert hass.states.get(ids["media_player"]).state != STATE_UNAVAILABLE
