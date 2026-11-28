# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

### Changed

### Deprecated

### Removed

### Fixed

### Security

### Dependencies

## [v1.0.0](https://github.com/Neluxx/air2mqtt/releases/tag/v1.0.0) - 2026-11-28

### Changed
- **Breaking:** prefix the device identifier, the unique IDs and the discovery topic in Home Assistant with `air2mqtt_`, so they cannot clash with other MQTT devices that use the hostname. After updating, delete the old device in Home Assistant and clear its retained discovery config (`homeassistant/device/<DEVICE_ID>/config`), see [Uninstalling](https://github.com/Neluxx/air2mqtt/blob/main/docs/INSTALLATION.md#uninstalling).
- Recommend setting `DEVICE_ID` explicitly in the documentation and `.env.example`
- Mark the project as stable and define its public interface for Semantic Versioning

## [v0.2.0](https://github.com/Neluxx/air2mqtt/releases/tag/v0.2.0) - 2026-11-24

### Changed
- Use `Type=exec` in the systemd unit so a missing executable makes the service start fail

### Fixed
- Fall back to the default value when an environment variable is set but empty
- Finish the shutdown when the MQTT connection drops before the device is marked offline
- Stop restarting the systemd service in an endless loop when the configuration is invalid

### Security
- Restrict the systemd service further (kernel, clock, hostname, namespaces, address families, system calls)

## [v0.1.0](https://github.com/Neluxx/air2mqtt/releases/tag/v0.1.0) - 2026-11-17

### Added
- Read CO₂ from an MH-Z19 via UART without root privileges
- Read temperature, humidity and pressure from a BME680 via I²C
- Publish all values to Home Assistant via device-based MQTT discovery
- Mark the device as unavailable via MQTT last will and expire stale values
- Reconnect to the MQTT broker automatically and drop measurements while it is unreachable
- Add `TEMPERATURE_OFFSET` to correct BME680 readings affected by heat from the Pi
- Configure everything via environment variables or a `.env` file
- Run as a systemd service
