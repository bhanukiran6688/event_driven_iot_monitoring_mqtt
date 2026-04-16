import os
import sqlite3
import time
from pathlib import Path
from typing import Iterable


DATABASE_FILE = Path("iot_data.db")
REFRESH_INTERVAL = 5


class Dashboard:
    """
    CLI dashboard that periodically reads telemetry and alert data
    from SQLite and prints the current system status.
    """

    def __init__(self) -> None:
        self.connection = sqlite3.connect(DATABASE_FILE)
        self.connection.row_factory = sqlite3.Row

    def start(self) -> None:
        while True:
            self._clear_screen()
            self._print_header()
            self._print_latest_telemetry()
            self._print_recent_alerts()
            time.sleep(REFRESH_INTERVAL)

    @staticmethod
    def _clear_screen() -> None:
        os.system("cls" if os.name == "nt" else "clear")

    @staticmethod
    def _print_header() -> None:
        print("=" * 60)
        print(" IoT Monitoring Dashboard")
        print("=" * 60)
        print()

    def _fetch_rows(self, query: str) -> Iterable[sqlite3.Row]:
        cursor = self.connection.cursor()
        cursor.execute(query)
        return cursor.fetchall()

    def _print_latest_telemetry(self) -> None:
        rows = self._fetch_rows(
            """
            SELECT device_id, temperature, humidity, battery, timestamp
            FROM telemetry
            ORDER BY timestamp DESC
            LIMIT 10
            """
        )

        print("Latest Telemetry")
        print("-" * 60)

        for row in rows:
            print(
                f"{row['device_id']:10} | "
                f"T={row['temperature']:5.1f}°C | "
                f"H={row['humidity']:5.1f}% | "
                f"B={row['battery']:5.1f}% | "
                f"{row['timestamp']}"
            )

        print()

    def _print_recent_alerts(self) -> None:
        rows = self._fetch_rows(
            """
            SELECT device_id, alert_type, message, timestamp
            FROM alerts
            ORDER BY timestamp DESC
            LIMIT 10
            """
        )

        print("Recent Alerts")
        print("-" * 60)

        if not rows:
            print("No alerts recorded.")
            print()
            return

        for row in rows:
            print(
                f"[ALERT] {row['device_id']} "
                f"{row['alert_type']} → {row['message']} "
                f"({row['timestamp']})"
            )

        print()


def main() -> None:
    dashboard = Dashboard()
    dashboard.start()


if __name__ == "__main__":
    main()
    