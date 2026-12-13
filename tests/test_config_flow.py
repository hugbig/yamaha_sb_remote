"""Config flow."""

from datetime import timedelta

import pytest
from homeassistant.data_entry_flow import FlowResultType, InvalidData
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.yamaha_sb_remote import DOMAIN
from tests.conftest import MAC, setup_integration

USER_INPUT = {
    "mac_adress": MAC,
    "model": "SR-C20A",
    "name": "Yamaha SR-C20A",
    "polling_auto": False,
    "polling_interval": 30,
}


async def test_user_flow_creates_entry(hass):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Yamaha SR-C20A"
    assert result["data"] == USER_INPUT


async def test_options_flow_changes_the_polling(hass, config_entry, fake_bar):
    await setup_integration(hass, config_entry)

    result = await hass.config_entries.options.async_init(config_entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"polling_auto": True, "polling_interval": 3600}
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert config_entry.options == {
        "model": "SR-C20A",
        "polling_auto": True,
        "polling_interval": 3600,
    }
    assert config_entry.runtime_data.update_interval == timedelta(seconds=3600)


async def test_options_flow_changes_the_model(hass, config_entry, fake_bar):
    await setup_integration(hass, config_entry)
    assert config_entry.runtime_data.profile.name == "SR-C20A"

    result = await hass.config_entries.options.async_init(config_entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"model": "SR-C30A", "polling_auto": False, "polling_interval": 30},
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert config_entry.options["model"] == "SR-C30A"
    # The entry reloaded: the entities now follow the SR-C30A profile.
    assert config_entry.runtime_data.profile.name == "SR-C30A"
    state = hass.states.get("media_player.yamaha_sr_c20a")
    assert state.attributes["sound_mode_list"] == ["3D Movie", "Game", "Standard", "Stereo"]


async def test_options_form_shows_the_current_model(hass, fake_bar):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Yamaha SR-C30A",
        data={**USER_INPUT, "model": "SR-C30A", "name": "Yamaha SR-C30A"},
    )
    await setup_integration(hass, entry)

    result = await hass.config_entries.options.async_init(entry.entry_id)

    model_key = next(key for key in result["data_schema"].schema if key == "model")
    assert model_key.default() == "SR-C30A"


async def test_interval_must_be_in_range(hass):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    with pytest.raises(InvalidData):
        await hass.config_entries.flow.async_configure(
            result["flow_id"], {**USER_INPUT, "polling_interval": 5}
        )
