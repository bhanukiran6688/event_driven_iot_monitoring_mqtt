import json
import logging
from time import sleep
from typing import Dict
from collections.abc import Callable

import paho.mqtt.client as mqtt


logger = logging.getLogger(__name__)


class MQTTClient:
    """
    MQTT wrapper that supports multiple topic subscriptions with
    independent handlers.
    """

    def __init__(
        self,
        client_id: str,
        broker_host: str = "localhost",
        broker_port: int = 1883,
    ) -> None:
        self.client = mqtt.Client(
            client_id=client_id,
            callback_api_version=mqtt.CallbackAPIVersion.VERSION1
        )
        self.broker_host = broker_host
        self.broker_port = broker_port

        # topic -> handler
        self.handlers: Dict[str, Callable[[str, dict], None]] = {}

        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message

    def connect(self) -> None:
        while True:
            try:
                self.client.connect(self.broker_host, self.broker_port)
                break
            except OSError:
                logger.warning("MQTT broker not available, retrying...")
                sleep(3)
        self.client.loop_start()

    def publish(self, topic: str, payload: dict) -> None:
        message = json.dumps(payload)
        self.client.publish(topic, message)

    def subscribe(self, topic: str, handler: Callable[[str, dict], None]) -> None:
        """
        Register handler for topic and subscribe to MQTT broker.
        """
        self.handlers[topic] = handler
        self.client.subscribe(topic)

    def _on_connect(self, _client, _userdata, _flags, rc, properties=None) -> None:
        logger.info("Connected to MQTT broker with result code %s", rc)

    def _on_message(self, _client, _userdata, msg) -> None:
        handler = self._resolve_handler(msg.topic)

        if handler is None:
            return

        try:
            payload = json.loads(msg.payload.decode())
            handler(msg.topic, payload)
        except json.JSONDecodeError:
            logger.warning("Invalid JSON received on topic %s", msg.topic)

    def _resolve_handler(self, topic: str) -> Callable[[str, dict], None] | None:
        """
        Resolves handler for exact or wildcard topic subscriptions.
        """
        if topic in self.handlers:
            return self.handlers[topic]

        for registered_topic, handler in self.handlers.items():
            if registered_topic.endswith("#"):
                prefix = registered_topic[:-1]
                if topic.startswith(prefix):
                    return handler

        return None
