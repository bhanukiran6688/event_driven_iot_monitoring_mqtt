import sqlite3
from pathlib import Path


DATABASE_FILE = Path("iot_data.db")


class Database:

    def __init__(self) -> None:
        self.connection = sqlite3.connect(DATABASE_FILE)
        self.connection.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self) -> None:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                temperature REAL,
                humidity REAL,
                battery REAL,
                timestamp TEXT NOT NULL
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                alert_type TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )

        self.connection.commit()

    def insert_telemetry(
        self,
        device_id: str,
        temperature: float,
        humidity: float,
        battery: float,
        timestamp: str,
    ) -> None:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            INSERT INTO telemetry (device_id, temperature, humidity, battery, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (device_id, temperature, humidity, battery, timestamp),
        )

        self.connection.commit()

    def insert_alert(
        self,
        device_id: str,
        alert_type: str,
        message: str,
        timestamp: str,
    ) -> None:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            INSERT INTO alerts (device_id, alert_type, message, timestamp)
            VALUES (?, ?, ?, ?)
            """,
            (device_id, alert_type, message, timestamp),
        )

        self.connection.commit()

    def close(self) -> None:
        self.connection.close()
    