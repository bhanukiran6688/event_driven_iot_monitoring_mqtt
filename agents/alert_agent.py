import logging
from time import sleep

from common.config import setup_logging, ALERT_TOPIC, TELEMETRY_ANALYZED_TOPIC
from common.mqtt_client import MQTTClient
from db.database import Database


setup_logging()
logger = logging.getLogger(__name__)


class AlertAgent:
    """
    Persists telemetry and alert events into the SQLite database.
    """

    def __init__(self) -> None:
        self.client = MQTTClient(client_id="alert_agent")
        self.database = Database()

    def start(self) -> None:
        self.client.connect()

        self.client.subscribe(TELEMETRY_ANALYZED_TOPIC, self._store_telemetry)
        self.client.subscribe(ALERT_TOPIC, self._store_alert)

        logger.info("Alert agent started")

        while True:
            try:
                sleep(1)
            except KeyboardInterrupt:
                logger.info("Shutting down agent...")
                break

    def _store_telemetry(self, _topic: str, payload: dict) -> None:
        self.database.insert_telemetry(
            device_id=payload["device_id"],
            temperature=payload["temperature"],
            humidity=payload["humidity"],
            battery=payload["battery"],
            timestamp=payload["timestamp"],
        )

        logger.info("Telemetry stored for %s", payload["device_id"])

    def _store_alert(self, _topic: str, payload: dict) -> None:
        self.database.insert_alert(
            device_id=payload["device_id"],
            alert_type=payload["type"],
            message=payload["message"],
            timestamp=payload["timestamp"],
        )

        logger.warning("Alert stored for %s", payload["device_id"])


def main() -> None:
    agent = AlertAgent()
    agent.start()


if __name__ == "__main__":
    main()
    