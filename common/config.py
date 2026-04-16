import logging
from dataclasses import dataclass


def setup_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",)


@dataclass(frozen=True)
class MQTTConfig:
    broker_host: str = "localhost"
    broker_port: int = 1883


@dataclass(frozen=True)
class ThresholdConfig:
    max_temperature: float = 35.0
    max_humidity: float = 75.0
    min_battery: float = 25.0


MQTT_SETTINGS = MQTTConfig()
THRESHOLDS = ThresholdConfig()

TELEMETRY_RAW_TOPIC = "telemetry/raw"
TELEMETRY_ANALYZED_TOPIC = "telemetry/analyzed"
AGGREGATED_TOPIC = "telemetry/aggregated"
ALERT_TOPIC = "alerts/generated"

SENSOR_TOPIC_PATTERN = "sensor/#"
