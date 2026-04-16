import logging
from time import sleep
from datetime import UTC, datetime

from common.config import setup_logging, ALERT_TOPIC, TELEMETRY_ANALYZED_TOPIC, TELEMETRY_RAW_TOPIC, THRESHOLDS
from common.mqtt_client import MQTTClient


setup_logging()
logger = logging.getLogger(__name__)


class AnomalyAgent:
    """
    Detects abnormal telemetry readings using predefined thresholds
    and emits alert events when limits are exceeded.
    """

    def __init__(self) -> None:
        self.client = MQTTClient(client_id="anomaly_agent")

    def start(self) -> None:
        self.client.connect()
        self.client.subscribe(TELEMETRY_RAW_TOPIC, self._process_telemetry)

        logger.info("Anomaly detection agent started")

        while True:
            try:
                sleep(1)
            except KeyboardInterrupt:
                logger.info("Shutting down agent...")
                break

    def _process_telemetry(self, _topic: str, payload: dict) -> None:
        device_id = payload["device_id"]
        temperature = payload["temperature"]
        humidity = payload["humidity"]
        battery = payload["battery"]

        alerts: list[dict] = []

        if temperature > THRESHOLDS.max_temperature:
            alerts.append(
                {
                    "device_id": device_id,
                    "type": "temperature",
                    "message": f"Temperature exceeded threshold: {temperature}",
                }
            )

        if humidity > THRESHOLDS.max_humidity:
            alerts.append(
                {
                    "device_id": device_id,
                    "type": "humidity",
                    "message": f"Humidity exceeded threshold: {humidity}",
                }
            )

        if battery < THRESHOLDS.min_battery:
            alerts.append(
                {
                    "device_id": device_id,
                    "type": "battery",
                    "message": f"Battery level low: {battery}",
                }
            )

        analyzed_event = payload | {"processed_at": datetime.now(UTC).isoformat()}

        self.client.publish(TELEMETRY_ANALYZED_TOPIC, analyzed_event)

        for alert in alerts:
            alert["timestamp"] = datetime.now(UTC).isoformat()
            self.client.publish(ALERT_TOPIC, alert)

            logger.warning("Alert generated for %s: %s", device_id, alert["type"])


def main() -> None:
    agent = AnomalyAgent()
    agent.start()


if __name__ == "__main__":
    main()
    