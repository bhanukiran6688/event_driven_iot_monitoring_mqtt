import logging
from collections import deque
from datetime import UTC, datetime
from typing import Deque, Dict

from common.config import AGGREGATED_TOPIC, TELEMETRY_ANALYZED_TOPIC
from common.mqtt_client import MQTTClient


logger = logging.getLogger(__name__)

WINDOW_SIZE = 10


class AggregationAgent:
    """
    Maintains rolling telemetry statistics per device.
    """

    def __init__(self) -> None:
        self.client = MQTTClient(client_id="aggregation_agent")

        self.temperature_windows: Dict[str, Deque[float]] = {}
        self.humidity_windows: Dict[str, Deque[float]] = {}
        self.battery_windows: Dict[str, Deque[float]] = {}

    def start(self) -> None:
        self.client.connect()

        self.client.subscribe(TELEMETRY_ANALYZED_TOPIC, self._process_telemetry)

        logger.info("Aggregation agent started")

        import time

        while True:
            time.sleep(1)

    def _process_telemetry(self, _topic: str, payload: dict) -> None:
        device_id = payload["device_id"]

        temp_window = self._get_window(self.temperature_windows, device_id)
        hum_window = self._get_window(self.humidity_windows, device_id)
        bat_window = self._get_window(self.battery_windows, device_id)

        temp_window.append(payload["temperature"])
        hum_window.append(payload["humidity"])
        bat_window.append(payload["battery"])

        avg_temp = sum(temp_window) / len(temp_window)
        avg_hum = sum(hum_window) / len(hum_window)
        avg_bat = sum(bat_window) / len(bat_window)

        aggregated_event = {
            "device_id": device_id,
            "avg_temperature": round(avg_temp, 2),
            "avg_humidity": round(avg_hum, 2),
            "avg_battery": round(avg_bat, 2),
            "window_size": len(temp_window),
            "timestamp": datetime.now(UTC).isoformat(),
        }

        self.client.publish(AGGREGATED_TOPIC, aggregated_event)

    def _get_window(
        self,
        storage: Dict[str, Deque[float]],
        device_id: str,
    ) -> Deque[float]:
        if device_id not in storage:
            storage[device_id] = deque(maxlen=WINDOW_SIZE)

        return storage[device_id]


def main() -> None:
    agent = AggregationAgent()
    agent.start()


if __name__ == "__main__":
    main()
