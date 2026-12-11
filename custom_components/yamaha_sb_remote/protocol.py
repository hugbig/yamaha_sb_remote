"""Decoding of the soundbar's status frame."""

from dataclasses import dataclass
import logging

from .utils import checksum_byte

_LOGGER = logging.getLogger(__name__)

STATUS_HEADER = bytes([0xCC, 0xAA, 0x0E, 0x05])
STATUS_LENGTH = 18

SOURCES = {0x05: "Bluetooth", 0x07: "TV", 0x0A: "Optical", 0x0C: "Analog"}
SUBWOOFER = {code: level for level, code in zip(range(-4, 5), range(0, 33, 4))}
LEDS = {0: "Bright", 1: "Dim", 2: "Off"}



@dataclass(frozen=True)
class ModelProfile:
    """What differs between soundbar models that speak the same protocol."""

    name: str
    # Volume as a fraction of full scale, per raw step (the raw volume goes from 0 to 1/factor).
    volume_factor: float
    # Program code in the status frame -> sound mode name.
    sound_modes: dict[int, str]
    # True if the status frame has a Stereo flag that overrides the program.
    has_stereo: bool = False

    @property
    def volume_max(self) -> int:
        """The raw volume at 100 %."""
        return round(1 / self.volume_factor)

    @property
    def sound_mode_list(self) -> list[str]:
        """Every sound mode the model can show, sorted."""
        modes = list(self.sound_modes.values())
        if self.has_stereo:
            modes.append("Stereo")
        return sorted(modes)


MODEL_SR_C20A = "SR-C20A"
MODEL_SR_C30A = "SR-C30A"
PROFILES = {
    MODEL_SR_C20A: ModelProfile(
        MODEL_SR_C20A, 1.666 / 100, {0x03: "Movie", 0x0A: "Standard", 0x0C: "Game"}
    ),
    MODEL_SR_C30A: ModelProfile(
        MODEL_SR_C30A,
        1 / 50,
        {0x03: "3D Movie", 0x0A: "Standard", 0x0C: "Game"},
        has_stereo=True,
    ),
}
DEFAULT_MODEL = MODEL_SR_C20A


@dataclass(frozen=True)
class SoundbarState:
    """The soundbar state, as reported by its status frame."""

    power: bool
    source: str | None
    muted: bool
    volume: float
    sound_mode: str | None
    clear_voice: bool
    bass_ext: bool
    subwoofer: int | None
    led: str | None


def is_status_frame(frame: bytes) -> bool:
    """True for an 18-byte frame that starts like a status frame."""
    return len(frame) == STATUS_LENGTH and frame[:4] == STATUS_HEADER


def _lookup(table: dict, value: int, field: str):
    if value not in table:
        _LOGGER.warning("Unknown %s value 0x%02x in status frame", field, value)
        return None
    return table[value]


def parse_status(frame: bytes, profile: ModelProfile = PROFILES[DEFAULT_MODEL]) -> SoundbarState:
    """Decode a status frame. Raise ValueError if it is not a valid status frame."""
    frame = bytes(frame)
    if not is_status_frame(frame):
        raise ValueError(f"Not a status frame: {frame.hex()}")
    if not checksum_byte(frame):
        raise ValueError(f"Bad checksum in status frame: {frame.hex()}")
    if profile.has_stereo and frame[13] & 1:
        sound_mode = "Stereo"
    else:
        sound_mode = _lookup(profile.sound_modes, frame[14], "sound mode")
    return SoundbarState(
        power=bool(frame[5] & 1),
        source=_lookup(SOURCES, frame[6], "source"),
        muted=bool(frame[7] & 1),
        volume=frame[8] * profile.volume_factor,
        sound_mode=sound_mode,
        clear_voice=bool(frame[15] & 0x04),
        bass_ext=bool(frame[15] & 0x20),
        subwoofer=_lookup(SUBWOOFER, frame[9], "subwoofer"),
        led=_lookup(LEDS, frame[16] & 0x03, "LED"),
    )
