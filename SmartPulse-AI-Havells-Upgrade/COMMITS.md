# Suggested commit sequence

Apply these as separate commits so the repository history reflects meaningful development steps.

## Commit 1
`feat: model industrial temperature vibration and current signals`

Files:
- `simulation/config.py`
- `simulation/industrial_sensor_model.py`
- `simulation/__init__.py`

## Commit 2
`feat: add condition-aware Q-learning telemetry policy`

Files:
- `simulation/q_learning_agent.py`
- `simulation/policies.py`

## Commit 3
`feat: compare adaptive and event-triggered monitoring policies`

Files:
- `simulation/evaluation.py`
- `main_simulation.py`

## Commit 4
`feat: add industrial monitoring dashboard and MQTT example`

Files:
- `dashboard/monitoring_dashboard.py`
- `communication/mqtt_publisher_example.py`
- `requirements-dashboard.txt`

## Commit 5
`docs: document industrial use case architecture and limitations`

Files:
- `README.md`
- `.gitignore`
- `COMMITS.md`

Do not create commits claiming hardware integration unless you have actually connected and tested the hardware.

## Commit 6
`feat: add ESP32 sensor acquisition and MQTT firmware prototype`

Files:
- `firmware/platformio.ini`
- `firmware/include/secrets.example.h`
- `firmware/src/main.cpp`
- `firmware/README.md`
- `.gitignore`
- `README.md`

Only claim physical hardware testing after you build, upload and verify it on
your actual ESP32 and sensors.
