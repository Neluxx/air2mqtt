from air2mqtt.homeassistant import Topics, build_discovery_payload
from air2mqtt.metrics import CARBON_DIOXIDE, TEMPERATURE

TOPICS = Topics(base_topic="air2mqtt", discovery_prefix="homeassistant", device_id="livingroom")


def test_topics() -> None:
    assert TOPICS.node_id == "air2mqtt_livingroom"
    assert TOPICS.availability == "air2mqtt/livingroom/availability"
    assert TOPICS.discovery == "homeassistant/device/air2mqtt_livingroom/config"
    assert TOPICS.homeassistant_status == "homeassistant/status"
    assert TOPICS.state(TEMPERATURE) == "air2mqtt/livingroom/temperature"


def test_discovery_payload_contains_one_component_per_metric() -> None:
    payload = build_discovery_payload(
        TOPICS,
        device_name="Living Room",
        sw_version="1.2.3",
        metrics=[TEMPERATURE, CARBON_DIOXIDE],
        expire_after=180,
    )

    assert payload["device"]["identifiers"] == ["air2mqtt_livingroom"]
    assert payload["device"]["sw_version"] == "1.2.3"
    assert payload["availability_topic"] == TOPICS.availability
    assert set(payload["components"]) == {
        "air2mqtt_livingroom_temperature",
        "air2mqtt_livingroom_carbon_dioxide",
    }

    co2 = payload["components"]["air2mqtt_livingroom_carbon_dioxide"]
    assert co2["platform"] == "sensor"
    assert co2["device_class"] == "carbon_dioxide"
    assert co2["unit_of_measurement"] == "ppm"
    assert co2["state_topic"] == "air2mqtt/livingroom/carbon_dioxide"
    assert co2["expire_after"] == 180
