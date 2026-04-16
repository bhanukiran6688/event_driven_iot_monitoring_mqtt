import sys
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent


class AgentRunner:
    """
    Starts all system components as separate processes so the
    entire monitoring pipeline can be launched with one command.
    """

    def __init__(self) -> None:
        self.processes: list[subprocess.Popen] = []

    def start(self) -> None:
        services = [
			("Telemetry Agent", "agents/telemetry_agent.py"),
			("Anomaly Agent", "agents/anomaly_agent.py"),
			("Alert Agent", "agents/alert_agent.py"),
			("Aggregation Agent", "agents/aggregation_agent.py"),
			("Device Health Agent", "agents/device_health_agent.py")
        ]

        for name, script in services:
            process = subprocess.Popen(
                [sys.executable, str(PROJECT_ROOT / script)]
            )
            self.processes.append(process)
            print(f"{name} started (PID={process.pid})")

        try:
            for process in self.processes:
                process.wait()
        except KeyboardInterrupt:
            print("\nStopping all agents...")
            self.stop()

    def stop(self) -> None:
        for process in self.processes:
            process.terminate()


def main() -> None:
    runner = AgentRunner()
    runner.start()


if __name__ == "__main__":
    main()
    