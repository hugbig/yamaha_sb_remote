"""Config Flow."""

import voluptuous as vol

from homeassistant.components.bluetooth import BluetoothServiceInfoBleak
from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import config_validation as cv

from .const import (
    CONF_MODEL,
    CONF_POLLING_AUTO,
    CONF_POLLING_INTERVAL,
    DEFAULT_NAME,
    DEFAULT_POLLING_INTERVAL,
    DOMAIN as SOUNDBAR_DOMAIN,
    MAX_POLLING_INTERVAL,
    MIN_POLLING_INTERVAL,
)
from .protocol import DEFAULT_MODEL, PROFILES


def _polling_schema(auto: bool, interval: int) -> dict:
    return {
        vol.Optional(CONF_POLLING_AUTO, default=auto): cv.boolean,
        vol.Optional(CONF_POLLING_INTERVAL, default=interval): vol.All(
            vol.Coerce(int), vol.Range(min=MIN_POLLING_INTERVAL, max=MAX_POLLING_INTERVAL)
        ),
    }


class ConfigFlow(ConfigFlow, domain=SOUNDBAR_DOMAIN):
    """Config flow implementation."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Let the user change the model and how often the soundbar is read."""
        return YamahaOptionsFlow()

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
                **_polling_schema(False, DEFAULT_POLLING_INTERVAL),
            }
        )

        if user_input is None:
            return self.async_show_form(step_id="user", data_schema=user_form)

        await self.async_set_unique_id(user_input["mac_adress"].upper())
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title=user_input[CONF_NAME], data=dict(user_input))


class YamahaOptionsFlow(OptionsFlow):
    """Change the model and the polling options of an existing soundbar."""

    async def async_step_init(self, user_input: dict | None = None) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_MODEL, default=current.get(CONF_MODEL, DEFAULT_MODEL)): vol.In(
                        list(PROFILES)
                    ),
                    **_polling_schema(
                        current.get(CONF_POLLING_AUTO, False),
                        current.get(CONF_POLLING_INTERVAL, DEFAULT_POLLING_INTERVAL),
                    ),
                }
            ),
        )
