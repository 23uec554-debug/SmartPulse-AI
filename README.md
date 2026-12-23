
# SmartPulse-AI
## Adaptive Edge AI for Industrial IoT Monitoring and Energy Optimization

SmartPulse-AI is an intelligent IoT monitoring framework that uses Reinforcement Learning (Q-learning) and Age of Information (AoI) to optimize sensor transmission decisions.

The project is extended towards industrial equipment monitoring, using temperature, vibration and current signals to demonstrate adaptive telemetry for motors, pumps and manufacturing equipment.

## 1. Problem Statement

Traditional IoT sensors often transmit periodically, leading to:

- Unnecessary energy consumption
- Redundant network traffic
- Inefficient monitoring

In industrial environments, monitoring equipment conditions is also important for identifying abnormal operating conditions and supporting maintenance activities.

**Goal:** Maintain useful monitoring information while reducing unnecessary transmissions and prioritizing abnormal machine conditions.

## 2. Proposed Solution

The framework compares four monitoring strategies:

1. Fixed-rate sensing
2. AoI-threshold sensing
3. Event-triggered monitoring
4. Adaptive Q-learning-based sensing

The Q-learning agent considers:

- Age of Information
- Machine operating severity
- Transmission energy cost

## 3. Industrial Monitoring Application

The simulation models three industrial parameters:

| Parameter | Application |
|---|---|
| Temperature | Equipment overheating |
| Vibration | Mechanical condition monitoring |
| Current | Abnormal electrical load |

Machine operating conditions are classified into:

- Normal
- Warning
- Critical

Synthetic abnormal operating windows are introduced to evaluate monitoring policies.

## 4. Q-Learning Methodology

**State:** (AoI bucket, machine severity)

**Actions:**
- 0: Hold transmission
- 1: Transmit sensor information

**Reward function:** Balances information freshness, communication energy and machine-condition urgency.

The agent learns an adaptive transmission policy through repeated simulation.

## 5. Performance Evaluation

The framework evaluates:

- Number of sensor transmissions
- Average Age of Information
- Monitoring reconstruction MSE
- Fault-step detection rate
- Event detection delay
- Missed abnormal events

Results are generated through Python simulation and saved in the results directory.

## 6. Embedded Systems Integration

An ESP32-based prototype starter is included in the firmware directory.

Components:

- ESP32 microcontroller
- MPU6050 accelerometer
- DS18B20 temperature sensor
- ACS712 current sensor

Embedded functionality:

- Sensor acquisition
- ADC-based current measurement
- I2C communication
- OneWire temperature sensing
- Vibration RMS calculation
- Threshold-based condition classification
- MQTT telemetry transmission

**Note:** The ESP32 firmware currently uses rule-based alerts. The Q-learning algorithm runs in the Python simulation and has not yet been deployed on the ESP32.

## 7. System Architecture

Industrial Sensors → ESP32 → MQTT → Monitoring System

Python Simulation → Q-Learning Agent → Adaptive Transmission Policy

## 8. Performance Visualizations

### Original SmartPulse-AI Results

![AoI Fixed](results/aoi_vs_fixed-rate.png)

![AoI Threshold](results/aoi_vs_threshold.png)

![Energy Fidelity](results/energy_vs_fidelity.png)

![Battery Lifetime](results/battery_lifetime.png)

### Industrial Monitoring Results

![Industrial Signals](results/industrial_sensor_signals.png)

![Transmission Comparison](results/transmission_comparison.png)

![AoI Comparison](results/aoi_comparison.png)

![Fault Detection](results/fault_detection_rate.png)

## 9. Technology Stack

- Python
- NumPy
- Matplotlib
- Reinforcement Learning
- Q-learning
- ESP32
- Embedded C/C++
- ADC and sensor interfacing
- I2C and OneWire
- MQTT
- Streamlit

## 10. Running the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the simulation:

```bash
python main_simulation.py
```

Optional dashboard:

```bash
pip install -r requirements-dashboard.txt
streamlit run dashboard/monitoring_dashboard.py
```

For ESP32 setup and firmware instructions, refer to:

[firmware/README.md](firmware/README.md)

## 11. Limitations and Future Scope

- Current industrial sensor signals are simulated.
- Hardware firmware requires physical testing and sensor calibration.
- Q-learning is currently implemented in Python simulation.
- Communication energy is represented using normalized units.
- Threshold-based alerts are not certified industrial safety mechanisms.

Future improvements include physical sensor integration, deployment of adaptive policies on edge hardware, and validation using real industrial operating data.

## 12. Industrial Relevance

Potential applications include:

- Motor condition monitoring
- Manufacturing equipment monitoring
- Energy-aware industrial IoT
- Maintenance support
- Production equipment monitoring
