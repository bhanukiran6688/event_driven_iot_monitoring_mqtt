# Event-Driven IoT Monitoring Platform using MQTT

A lightweight **IoT telemetry monitoring system** built with **Python 3.12 and MQTT** that demonstrates an **event-driven architecture** with multiple processing agents.

The system simulates IoT devices that publish telemetry (temperature, humidity, battery). Backend agents consume these events, detect anomalies, monitor device health, aggregate telemetry metrics, store data in SQLite, and display system status in a CLI dashboard.

This project demonstrates how **real-world IoT backends process streaming telemetry using publish/subscribe messaging**.

---

# Project Goals

This project demonstrates the following backend engineering concepts:

* Event-driven architecture
* MQTT messaging patterns
* Multi-agent processing pipelines
* Streaming telemetry processing
* Anomaly detection
* Device health monitoring
* Rolling telemetry aggregation
* SQLite persistence
* CLI monitoring dashboards

---

# Technologies Used

| Technology       | Purpose                 |
|------------------|-------------------------|
| Python 3.12      | Backend services        |
| MQTT (Mosquitto) | Messaging broker        |
| paho-mqtt        | Python MQTT client      |
| SQLite           | Local telemetry storage |
| JSON             | Event payload format    |
| CLI Dashboard    | Monitoring interface    |

---

# System Architecture

The system uses **agent-based event processing** connected via MQTT topics.

```
+------------------+
| Sensor Simulator |
+--------+---------+
         |
         v
     MQTT Broker
     (Mosquitto)
         |
         v
+------------------+
| Telemetry Agent  |
| Normalizes data  |
+--------+---------+
         |
         v
+------------------+
| Anomaly Agent    |
| Detects abnormal |
| values           |
+--------+---------+
         |
         v
+------------------+
| Aggregation Agent|
| Rolling averages |
+--------+---------+
         |
         v
+------------------+
| Alert Agent      |
| Stores data      |
+--------+---------+
         |
         v
      SQLite
         |
         v
+------------------+
| CLI Dashboard    |
| System status    |
+------------------+
```

---

# MQTT Topic Design

### Sensor Telemetry

```
sensor/{device_id}/temperature
sensor/{device_id}/humidity
sensor/{device_id}/battery
```

### Internal Processing Topics

```
telemetry/raw
telemetry/analyzed
telemetry/aggregated
alerts/generated
```

---

# Key Features

## 1. Sensor Simulation

Simulates multiple IoT devices sending telemetry.

Each device publishes:

* temperature
* humidity
* battery level

Example message:

```json
{
  "device_id": "device_1",
  "value": 24.3,
  "timestamp": "2026-03-16T14:30:22Z"
}
```

---

## 2. Telemetry Agent

Responsibilities:

* Subscribes to sensor topics
* Aggregates partial telemetry messages
* Publishes normalized telemetry events

Output topic:

```
telemetry/raw
```

---

## 3. Anomaly Detection Agent

Detects abnormal device readings.

Example rules:

| Metric      | Threshold |
|-------------|-----------|
| Temperature | > 35°C    |
| Humidity    | > 75%     |
| Battery     | < 25%     |

Example alert:

```
[ALERT] device_10 temperature exceeded threshold
```

---

## 4. Device Health Monitoring

Detects devices that stop sending telemetry.

If a device does not publish data for **30 seconds**, the system generates:

```
device_offline alert
```

---

## 5. Telemetry Aggregation

Maintains rolling averages of device telemetry.

Example output:

```json
{
  "device_id": "device_4",
  "avg_temperature": 26.8,
  "avg_humidity": 48.2,
  "avg_battery": 82.3
}
```

---

## 6. SQLite Storage

All telemetry and alerts are stored locally.

Tables:

```
telemetry
alerts
```

This allows easy querying and inspection.

---

## 7. CLI Dashboard

Displays system activity in real time.

Example output:

```
============================================================
 IoT Monitoring Dashboard
============================================================

Latest Telemetry
------------------------------------------------------------
device_1 | T=24.3°C | H=41.5% | B=88.2%

Recent Alerts
------------------------------------------------------------
[ALERT] device_10 temperature exceeded threshold
```

---

# Project Structure

```
event-driven-iot-monitoring-mqtt
│
├── agents
│   ├── telemetry_agent.py
│   ├── anomaly_agent.py
│   ├── alert_agent.py
│   ├── device_health_agent.py
│   └── aggregation_agent.py
│
├── common
│   ├── mqtt_client.py
│   ├── config.py
│   └── logging_config.py
│
├── dashboard
│   └── dashboard.py
│
├── db
│   └── database.py
│
├── sensor_simulator
│   └── simulator.py
│
├── run_agents.py
├── requirements.txt
└── README.md
```

---

# Prerequisites

Install the following:

* Python **3.12+**
* Mosquitto MQTT Broker
* pip

Check Python version:

```
python --version
```

---

# Installing Mosquitto on Windows

### Step 1 — Download

Download Mosquitto installer:

https://mosquitto.org/download/

Choose:

```
mosquitto-x.x.x-install-windows-x64.exe
```

---

### Step 2 — Install

Run the installer.

Enable:

* Install service
* Install command line tools

---

### Step 3 — Start Broker

Open **Command Prompt** and run:

```
mosquitto
```

Expected output:

```
mosquitto version 2.x running
Opening ipv4 listen socket on port 1883
```

Leave this terminal running.

---

# Installing Project Dependencies

Navigate to project directory:

```
cd event-driven-iot-monitoring-mqtt
```

Create virtual environment (optional):

```
python -m venv venv
```

Activate it:

```
venv\Scripts\activate
```

Install dependencies:

```
pip install -r requirements.txt
```

---

# Running the System

The system requires **four running components**.

## 1. Start MQTT Broker

Terminal 1

```
mosquitto
```

---

## 2. Start Processing Agents

Terminal 2

```
python run_agents.py
```

Expected:

```
Telemetry agent started
Anomaly detection agent started
Alert agent started
```

---

## 3. Start Sensor Simulator

Terminal 3

```
python sensor_simulator\simulator.py
```

Simulated devices will begin publishing telemetry.

---

## 4. Start Dashboard

Terminal 4

```
python dashboard\dashboard.py
```

The dashboard will display live telemetry and alerts.

---

# Testing the System

### Step 1

Start the MQTT broker.

### Step 2

Run all agents.

### Step 3

Start the sensor simulator.

### Step 4

Launch the dashboard.

### Step 5

Observe telemetry and alerts.

Alerts will appear when values exceed thresholds.

---

# Debugging MQTT Messages

To view all MQTT messages:

```
mosquitto_sub -t "#" -v
```

Example output:

```
sensor/device_1/temperature {...}
telemetry/raw {...}
alerts/generated {...}
```

---

# Database Inspection

A SQLite database will be created:

```
iot_data.db
```

Tables:

```
telemetry
alerts
```

You can inspect it using:

**DB Browser for SQLite**

https://sqlitebrowser.org/

---

# Example Alerts

```
[ALERT] device_4 temperature exceeded threshold
[ALERT] device_8 battery level low
[ALERT] device_3 device_offline
```

---

# License

MIT License
