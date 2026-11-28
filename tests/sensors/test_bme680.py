from types import SimpleNamespace

import bme680
import pytest

from air2mqtt.metrics import HUMIDITY, PRESSURE, TEMPERATURE
from air2mqtt.sensors import bme680 as bme680_module
from air2mqtt.sensors.base import SensorError
from air2mqtt.sensors.bme680 import BME680Sensor


class FakeDriver:
    """Stands in for ``bme680.BME680`` and records the configuration calls."""

    def __init__(self, address: int, *, ready_after: int = 0, read_error: bool = False) -> None:
        self.address = address
        self.temp_offset: float | None = None
        self.data = SimpleNamespace(temperature=21.4, humidity=48.1, pressure=1013.2)
        self._polls_until_ready = ready_after
        self._read_error = read_error

    def set_humidity_oversample(self, _value: int) -> None: ...
    def set_pressure_oversample(self, _value: int) -> None: ...
    def set_temperature_oversample(self, _value: int) -> None: ...
    def set_filter(self, _value: int) -> None: ...
    def set_gas_status(self, _value: int) -> None: ...

    def set_temp_offset(self, value: float) -> None:
        self.temp_offset = value

    def get_sensor_data(self) -> bool:
        if self._read_error:
            raise OSError("I/O error")
        if self._polls_until_ready > 0:
            self._polls_until_ready -= 1
            return False
        return True


def _install_driver(monkeypatch: pytest.MonkeyPatch, factory) -> None:
    monkeypatch.setattr(bme680_module.bme680, "BME680", factory)


def test_uses_primary_address_when_available(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_driver(monkeypatch, FakeDriver)

    sensor = BME680Sensor()

    assert sensor._sensor.address == bme680.I2C_ADDR_PRIMARY


def test_falls_back_to_secondary_address(monkeypatch: pytest.MonkeyPatch) -> None:
    def driver(address: int) -> FakeDriver:
        if address == bme680.I2C_ADDR_PRIMARY:
            raise OSError("no device")
        return FakeDriver(address)

    _install_driver(monkeypatch, driver)

    sensor = BME680Sensor()

    assert sensor._sensor.address == bme680.I2C_ADDR_SECONDARY


def test_raises_sensor_error_when_no_address_responds(monkeypatch: pytest.MonkeyPatch) -> None:
    def driver(_address: int) -> FakeDriver:
        raise OSError("no device")

    _install_driver(monkeypatch, driver)

    with pytest.raises(SensorError, match="not found"):
        BME680Sensor()


def test_applies_temperature_offset(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_driver(monkeypatch, FakeDriver)

    sensor = BME680Sensor(temperature_offset=-1.5)

    assert sensor._sensor.temp_offset == -1.5


def test_read_waits_until_data_is_ready(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_driver(monkeypatch, lambda address: FakeDriver(address, ready_after=2))
    monkeypatch.setattr(bme680_module.time, "sleep", lambda _seconds: None)

    reading = BME680Sensor().read()

    assert reading == {TEMPERATURE: 21.4, HUMIDITY: 48.1, PRESSURE: 1013.2}


def test_read_times_out_when_no_data_arrives(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_driver(monkeypatch, lambda address: FakeDriver(address, ready_after=1_000))
    monkeypatch.setattr(bme680_module, "_READ_TIMEOUT_SECONDS", 0.0)

    with pytest.raises(SensorError, match="no data"):
        BME680Sensor().read()


def test_read_wraps_io_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_driver(monkeypatch, lambda address: FakeDriver(address, read_error=True))

    with pytest.raises(SensorError, match="read failed"):
        BME680Sensor().read()
