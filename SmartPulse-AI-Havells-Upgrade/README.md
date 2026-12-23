# SmartPulse-AI
## Adaptive Industrial Equipment Monitoring and Energy-Aware Telemetry

SmartPulse-AI is a **simulation-first industrial IoT monitoring project**. It studies how an edge device can adapt sensor transmissions based on both information freshness (Age of Information, AoI) and machine operating condition.

The intended use case is monitoring equipment such as motors, pumps, fans, and conveyor drives in a manufacturing environment. The simulation uses synthetic temperature, vibration, and current signals, including injected abnormal operating windows.

> **Scope and safety:** This repository currently contains a software simulation and optional dashboard/MQTT example. It does not read physical sensors, diagnose real faults, or control industrial machinery. Thresholds are illustrative and must not be treated as machine protection limits. Use certified protection systems and validated engineering limits in real installations.

## What it compares

1. **Fixed-rate sensing** — transmits with a fixed probability.
2. **AoI-threshold sensing** — transmits when information becomes old.
3. **Event-triggered sensing** — increases reporting during warning/critical conditions.
4. **Q-learning adaptive sensing** — learns a transmission decision from a state containing AoI and machine severity.

## Industrial signals

| Signal | Simulated meaning | Potential application |
|---|---|---|
| Temperature (°C) | Equipment temperature | Overheating trend monitoring |
| Vibration (g) | Acceleration magnitude proxy | Mechanical condition monitoring |
| Current (A) | Motor current proxy | Load/current anomaly monitoring |

Three deterministic abnormal windows are injected into the synthetic data to make policy comparisons repeatable.

## Q-learning design

**State:** `(AoI bucket, machine severity)` where severity is normal (0), warning (1), or critical (2).

**Actions:**
- `0`: hold transmission
- `1`: transmit telemetry

**Reward:** penalizes stale information and transmission energy; warning/critical states increase the value of transmitting. The design is a demonstration of adaptive telemetry, not a safety controller.

## Metrics

- Number of transmissions and normalized transmission-energy units
- Average AoI
- Monitoring reconstruction MSE
- Fault-step detection rate using a three-step reporting window
- Event detection delay and missed event count

All metrics are simulation outputs. Do not claim measured energy savings or real-world fault prediction without hardware experiments and validated datasets.

## Repository structure

```text
SmartPulse-AI/
├── simulation/
│   ├── config.py
│   ├── industrial_sensor_model.py
│   ├── q_learning_agent.py
│   ├── policies.py
│   └── evaluation.py
├── dashboard/
│   └── monitoring_dashboard.py
├── communication/
│   └── mqtt_publisher_example.py
├── results/                 # generated after running the simulation
├── main_simulation.py
├── requirements.txt
└── requirements-dashboard.txt
```

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python main_simulation.py
```

Generated CSV/JSON metrics and plots are saved in `results/`.

## Optional dashboard

```bash
pip install -r requirements-dashboard.txt
streamlit run dashboard/monitoring_dashboard.py
```

## Optional MQTT demonstration

The MQTT example publishes a static sample payload. It is not connected to the simulator or physical sensors.

```bash
pip install paho-mqtt
# Set MQTT_BROKER / MQTT_PORT if needed
python communication/mqtt_publisher_example.py
```


## Embedded prototype (ESP32)

The `firmware/` folder contains an ESP32 Arduino/PlatformIO starter that reads
DS18B20 temperature, MPU6050 acceleration and ACS712 analog current, applies
illustrative warning/critical thresholds, and publishes telemetry over MQTT.
See [`firmware/README.md`](firmware/README.md) for wiring, setup and limitations.

The firmware currently uses rule-based alert reporting. The Q-learning policy
is implemented in the Python simulation; it has not yet been deployed on the
ESP32. This keeps the embedded scope realistic and makes the boundary between
simulation and hardware explicit.

## Future hardware extension

A future prototype could use an ESP32 with appropriately selected temperature, vibration, and current sensors. The edge device could calculate features locally and publish telemetry using MQTT. Hardware validation, sensor calibration, electrical isolation, and independent safety interlocks would be required before any industrial deployment.

## Limitations

- Synthetic signals and manually injected events
- Tabular Q-learning; no claim of production-grade optimization
- Normalized communication energy, not measured battery power
- Simple threshold-based severity labels
- Dashboard reads simulation output files, not a live industrial data stream
