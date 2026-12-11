"""SR-C30A model profile: 0-50 volume, Stereo flag, 3D Movie, Standard and Bluetooth commands."""

import json
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.yamaha_sb_remote.media_player import SOUND_MODE_COMMANDS
from custom_components.yamaha_sb_remote.protocol import PROFILES, parse_status
from tests.conftest import DOMAIN, MAC, setup_integration

# Read from a real SR-C30A: Bluetooth input, volume 38, subwoofer 4/4, Stereo on (the program,
# Game, is remembered), Clear Voice and Bass Extension on, LED bright.
C30A_FRAME = bytes.fromhex("ccaa0e05001105002620202000010c240020")
C30A = PROFILES["SR-C30A"]


def test_parse_real_c30a_frame():
    state = parse_status(C30A_FRAME, C30A)
    assert state.power is True
    assert state.source == "Bluetooth"
    assert state.volume == pytest.approx(38 / 50)
    assert state.sound_mode == "Stereo"
    assert state.clear_voice is True
    assert state.bass_ext is True
    assert state.subwoofer == 4
    assert state.led == "Bright"


def test_c20a_ignores_the_stereo_byte():
    assert parse_status(C30A_FRAME).sound_mode == "Game"


def test_sound_mode_lists():
    assert C30A.sound_mode_list == ["3D Movie", "Game", "Standard", "Stereo"]
    assert PROFILES["SR-C20A"].sound_mode_list == ["Game", "Movie", "Standard"]


@pytest.fixture
async def bar(hass, fake_bar):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Yamaha SR-C30A",
        data={"mac_adress": MAC, "model": "SR-C30A", "name": "Yamaha SR-C30A", "polling_auto": False},
    )
    fake_bar.state.power = True
    fake_bar.state.volume = 38
    fake_bar.state.style = 0x0C
    fake_bar.state.stereo = 1
    fake_bar.entity_id = (await setup_integration(hass, entry))["media_player"]
    return fake_bar


async def call(hass, bar, service, **data):
    await hass.services.async_call(
        "media_player", service, {"entity_id": bar.entity_id, **data}, blocking=True
    )


def attributes(hass, bar):
    return hass.states.get(bar.entity_id).attributes


async def test_initial_read(hass, bar):
    assert attributes(hass, bar)["volume_level"] == pytest.approx(0.76)
    assert attributes(hass, bar)["sound_mode"] == "Stereo"
    assert attributes(hass, bar)["sound_mode_list"] == ["3D Movie", "Game", "Standard", "Stereo"]


async def test_volume_set_uses_the_0_to_50_scale(hass, bar):
    await call(hass, bar, "volume_set", volume_level=1.0)
    assert bar.state.volume == 50
    await call(hass, bar, "volume_set", volume_level=0.76)
    assert bar.state.volume == 38


async def test_volume_up_stops_at_the_maximum(hass, bar):
    bar.state.volume = 48
    await call(hass, bar, "volume_set", volume_level=0.96)
    await call(hass, bar, "volume_up")
    assert bar.state.volume == 50


async def test_select_program_leaves_stereo(hass, bar):
    await call(hass, bar, "select_sound_mode", sound_mode="3D Movie")
    assert bar.state.style == 0x03
    assert attributes(hass, bar)["sound_mode"] == "3D Movie"
    await call(hass, bar, "select_sound_mode", sound_mode="Standard")
    assert bar.state.style == 0x0A
    assert attributes(hass, bar)["sound_mode"] == "Standard"


async def test_select_stereo(hass, bar):
    await call(hass, bar, "select_sound_mode", sound_mode="Game")
    await call(hass, bar, "select_sound_mode", sound_mode="Stereo")
    assert bar.state.stereo == 1
    assert attributes(hass, bar)["sound_mode"] == "Stereo"


async def test_select_bluetooth_source(hass, bar):
    await call(hass, bar, "select_source", source="Optical")
    await call(hass, bar, "select_source", source="Bluetooth")
    assert bar.state.source == 0x05


@pytest.mark.parametrize("model", PROFILES)
def test_every_sound_mode_has_a_command(model):
    """A mode the profile can report must be one the media player can select."""
    assert set(PROFILES[model].sound_mode_list) <= set(SOUND_MODE_COMMANDS)


def test_discovery_matches_the_soundbar_service_uuid():
    """An SR-C30A advertises this service UUID (seen through an ESPHome proxy)."""
    manifest = json.loads(
        (Path(__file__).parents[1] / "custom_components/yamaha_sb_remote/manifest.json").read_text()
    )
    assert {"service_uuid": "945ca2b0-852c-4ab8-b654-354df41c2795"} in manifest["bluetooth"]
