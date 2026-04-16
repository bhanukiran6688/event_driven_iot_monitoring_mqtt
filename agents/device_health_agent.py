import time
import logging
from datetime import UTC, datetime
from typing import Dict

from common.config import ALERT_TOPIC, TELEMETRY_RAW_TOPIC
from common.mqtt_client import MQTTClient


logger = logging.getLogger(__name__)

OFFLINE_THRESHOLD = 30


class DeviceHealthAgent:
    """
    Monitors device heartbeat by tracking last telemetry timestamp.
    Generates alerts when devices stop sending data.
    """

    def __init__(self) -> None:
        self.client = MQTTClient(client_id="device_health_agent")
        self.last_seen: Dict[str, float] = {}

    def start(self) -> None:
        self.client.connect()

        self.client.subscribe(TELEMETRY_RAW_TOPIC, self._track_device)

        logger.info("Device health agent started")

        while True:
            self._check_devices()
            time.sleep(5)

    def _track_device(self, _topic: str, payload: dict) -> None:
        device_id = payload["device_id"]
        self.last_seen[device_id] = time.time()

    def _check_devices(self) -> None:
        now = time.time()

        for device_id, last_timestamp in list(self.last_seen.items()):
            if now - last_timestamp > OFFLINE_THRESHOLD:
                alert = {
                    "device_id": device_id,
                    "type": "device_offline",
                    "message": "Device stopped sending telemetry",
                    "timestamp": datetime.now(UTC).isoformat(),
                }

                self.client.publish(ALERT_TOPIC, alert)

                logger.warning("Device offline detected: %s", device_id)

                del self.last_seen[device_id]


def main() -> None:
    agent = DeviceHealthAgent()
    agent.start()


if __name__ == "__main__":
    main()
