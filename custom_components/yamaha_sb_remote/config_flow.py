"""Config Flow."""

import voluptuous as vol

from homeassistant.components.bluetooth import BluetoothServiceInfoBleak
from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_NAME
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import config_validation as cv

from .const import CONF_MODEL, DEFAULT_NAME, DOMAIN as SOUNDBAR_DOMAIN
from .protocol import DEFAULT_MODEL, PROFILES


class ConfigFlow(ConfigFlow, domain=SOUNDBAR_DOMAIN):
    """Config flow implementation."""

    VERSION = 1

    def __init__(self) -> None:
        self._address = "XX:XX:XX:XX"
        self._name = DEFAULT_NAME

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> FlowResult:
        """A soundbar was seen by an adapter or proxy: offer to set it up."""
        await self.async_set_unique_id(discovery_info.address.upper())
        self._abort_if_unique_id_configured()
        self._address = discovery_info.address.upper()
        self._name = discovery_info.name or DEFAULT_NAME
        self.context["title_placeholders"] = {"name": self._name}
        return await self.async_step_user()

    async def async_step_user(self, user_input: dict | None = None) -> FlowResult:
        """User Step."""
        user_form = vol.Schema(
            {
                vol.Required("mac_adress", default=self._address): cv.string,
                vol.Required(CONF_MODEL, default=DEFAULT_MODEL): vol.In(list(PROFILES)),
                vol.Optional(CONF_NAME, default=self._name): cv.string,
                vol.Optional("polling_auto", default=False): cv.boolean,
            }
        )

        if user_input is None:
            return self.async_show_form(step_id="user", data_schema=user_form)

        await self.async_set_unique_id(user_input["mac_adress"].upper())
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title=user_input[CONF_NAME], data=dict(user_input))
