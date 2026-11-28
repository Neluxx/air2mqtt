import pytest

from air2mqtt.sensors import factory
from air2mqtt.sensors.base import SensorError


class WorkingSensor:
    def __init__(self, *args: object) -> None:
        self.args = args


class MissingSensor:
    def __init__(self, *_args: object) -> None:
        raise SensorError("not found")


def test_creates_all_sensors_with_their_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(factory, "BME680Sensor", WorkingSensor)
    monkeypatch.setattr(factory, "MHZ19Sensor", WorkingSensor)

    sensors = factory.create_sensors(temperature_offset=-1.5, mhz19_port="/dev/ttyAMA0")

    assert [sensor.args for sensor in sensors] == [(-1.5,), ("/dev/ttyAMA0",)]


def test_skips_sensors_that_fail_to_initialise(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(factory, "BME680Sensor", MissingSensor)
    monkeypatch.setattr(factory, "MHZ19Sensor", WorkingSensor)

    sensors = factory.create_sensors(temperature_offset=0.0, mhz19_port="/dev/serial0")

    assert len(sensors) == 1
    assert "Skipping BME680: not found" in caplog.text


def test_returns_empty_list_when_no_sensor_is_found(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(factory, "BME680Sensor", MissingSensor)
    monkeypatch.setattr(factory, "MHZ19Sensor", MissingSensor)

    assert factory.create_sensors(temperature_offset=0.0, mhz19_port="/dev/serial0") == []
