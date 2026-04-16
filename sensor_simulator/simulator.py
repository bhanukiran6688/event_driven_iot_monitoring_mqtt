import random
import time
from datetime import UTC, datetime

from common.mqtt_client import MQTTClient


DEVICE_COUNT = 10
PUBLISH_INTERVAL = 2


class SensorSimulator:

    def __init__(self) -> None:
        self.client = MQTTClient(client_id="sensor_simulator")

    def start(self) -> None:
        self.client.connect()

        while True:
            for device_id in range(1, DEVICE_COUNT + 1):
                self._publish_device_data(f"device_{device_id}")

            time.sleep(PUBLISH_INTERVAL)

    def _publish_device_data(self, device_id: str) -> None:
        temperature = round(random.uniform(18, 40), 2)
        humidity = round(random.uniform(30, 80), 2)
        battery = round(random.uniform(20, 100), 2)

        timestamp = datetime.now(UTC).isoformat()

        self.client.publish(
            f"sensor/{device_id}/temperature",
            {"device_id": device_id, "value": temperature, "timestamp": timestamp},
        )

        self.client.publish(
            f"sensor/{device_id}/humidity",
            {"device_id": device_id, "value": humidity, "timestamp": timestamp},
        )

        self.client.publish(
            f"sensor/{device_id}/battery",
            {"device_id": device_id, "value": battery, "timestamp": timestamp},
        )


def main() -> None:
    simulator = SensorSimulator()
    simulator.start()


if __name__ == "__main__":
    main()
    