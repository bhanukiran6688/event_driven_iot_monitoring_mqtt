import logging
from time import sleep
from datetime import UTC, datetime

from common.config import setup_logging, SENSOR_TOPIC_PATTERN, TELEMETRY_RAW_TOPIC
from common.mqtt_client import MQTTClient


setup_logging()
logger = logging.getLogger(__name__)


class TelemetryAgent:
    """
    Aggregates individual sensor metrics into a unified telemetry event.
    Sensors publish temperature, humidity, and battery separately. This
    agent collects them per device and emits a normalized message once
    all metrics are available.
    """

    def __init__(self) -> None:
        self.client = MQTTClient(client_id="telemetry_agent")
        self.device_state: dict[str, dict[str, float | None]] = {}

    def start(self) -> None:
        self.client.connect()
        self.client.subscribe(SENSOR_TOPIC_PATTERN, self._handle_sensor_message)

        logger.info("Telemetry agent started")

        while True:
            try:
                sleep(1)
            except KeyboardInterrupt:
                logger.info("Shutting down agent...")
                break

    def _handle_sensor_message(self, topic: str, payload: dict) -> None:
        parts = topic.split("/")

        if len(parts) != 3:
            return

        _, device_id, metric = parts

        device_data = self.device_state.setdefault(
            device_id,
            {"temperature": None, "humidity": None, "battery": None},
        )

        device_data[metric] = payload.get("value")

        if all(value is not None for value in device_data.values()):
            event = {
                "device_id": device_id,
                "temperature": device_data["temperature"],
                "humidity": device_data["humidity"],
                "battery": device_data["battery"],
                "timestamp": datetime.now(UTC).isoformat(),
            }

            self.client.publish(TELEMETRY_RAW_TOPIC, event)

            logger.info("Telemetry event published for %s", device_id)

            self.device_state[device_id] = {
                "temperature": None,
                "humidity": None,
                "battery": None,
            }


def main() -> None:
    agent = TelemetryAgent()
    agent.start()


if __name__ == "__main__":
    main()
    