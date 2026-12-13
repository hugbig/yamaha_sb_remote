# Changelog

All notable changes to this project are documented in this file. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.4.0] - 2026-12-13

### Added

- **Update interval.** When *Auto polling* is on, the soundbar is read every *Update interval*
  seconds (10 to 86400, default 30, as before). Both settings can be changed later from the
  integration's *Configure* dialog, without removing the integration.
- **Change the model later.** *Configure* on the integration page now also has the *Model* choice
  (SR-C20A or SR-C30A), so the model can be corrected without removing the integration.
- **Refresh button** (a diagnostic entity): reads the soundbar now. It also works while the
  soundbar is unavailable, which makes it a one-tap retry. Thanks @KL2001 (#11).

## [1.3.0] - 2026-12-11

### Added

- **Yamaha SR-C30A support** through a new *Model* choice in the setup form (SR-C20A or SR-C30A).
  The SR-C30A volume goes from 0 to 50 (the SR-C20A: 0 to 60), the program *Movie* is called
  *3D Movie*, and there is a *Stereo* sound mode, read from the Stereo flag in the status frame.
  Thanks @KL2001 (#9).
- The soundbar is discovered automatically when a Bluetooth adapter or proxy sees a device that
  advertises the soundbar's Bluetooth service (`945ca2b0-852c-4ab8-b654-354df41c2795`). The SR-C20A
  and the SR-C30A both advertise it, under the name *YamahaAV*.
- Setting the same MAC address twice is refused. Entries made before discovery existed get their
  MAC address as unique ID when they load, so the soundbar is not offered a second time.

### Fixed

- Selecting the *Bluetooth* source or the *Standard* sound mode sent a status request instead of
  the command.
- Volume up, volume down and volume set can no longer go past the model's maximum.
- Setting the subwoofer level could stop one step short on an SR-C30A, which ignores a command that
  comes right after another. Commands in one connection are now 150 ms apart, and the level is
  read back and corrected, up to three times. If the level is still wrong after that, the service
  call now fails with an error instead of ending silently.

## [1.2.0] - 2026-11-23

### Changed

- One Bluetooth connection per update for all five entities, instead of one per entity. The state
  is read once at startup, then every 30 seconds when *Auto polling for update* is on. Thanks
  @SuperTux88 for the idea (#6).
- Commands read the state back in the same connection, so every entity shows it at once. A
  subwoofer change sends all its steps in one connection.
- When the soundbar does not answer twice in a row, the entities become unavailable and the
  integration tries again every 60 seconds. At startup, the integration shows "retrying setup"
  until the soundbar answers.
- A command that cannot reach the soundbar now shows an error instead of failing silently.
- Entity names no longer repeat the device name, for example *Yamaha SR-C20A LED* instead of
  *Yamaha SR-C20A Yamaha SR-C20A_led*. Existing entity ids are kept.
- Home Assistant 2024.11 or later is required.

### Fixed

- Commands and status frames whose checksum is 0x00: building such a command crashed, and such a
  frame was rejected as a bad checksum.
- An unknown value in the status frame no longer raises an error; that value is shown as unknown.
- The integration can be reloaded or removed without restarting Home Assistant.

## [1.1.0] - 2026-11-23

First tagged release. Earlier versions were installed from `main` and all reported 1.0.0.

### Fixed

- The media player platform failed to load (`async_setup_entry` was not a coroutine).
  Thanks @SuperTux88 (#6).
- BLE calls no longer block: a soundbar that Home Assistant cannot see is skipped with a warning,
  and the wait for the status notification gives up after 5 seconds. Thanks @SuperTux88 (#6).
- Connections go through `bleak_retry_connector.establish_connection`, which retries transient
  errors such as those seen through ESPHome proxies, and are always released after an error.
  Thanks @SuperTux88 (#6).

### Changed

- README rewritten, code owner corrected to @hugbig.
