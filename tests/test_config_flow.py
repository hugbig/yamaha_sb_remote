"""Config flow."""

from datetime import timedelta

import pytest
from homeassistant.data_entry_flow import FlowResultType, InvalidData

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
    assert config_entry.options == {"polling_auto": True, "polling_interval": 3600}
    assert config_entry.runtime_data.update_interval == timedelta(seconds=3600)


async def test_interval_must_be_in_range(hass):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    with pytest.raises(InvalidData):
        await hass.config_entries.flow.async_configure(
            result["flow_id"], {**USER_INPUT, "polling_interval": 5}
        )
