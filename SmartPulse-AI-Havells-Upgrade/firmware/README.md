# ESP32 embedded prototype

This folder adds a small embedded-systems layer to SmartPulse-AI. The ESP32
reads a DS18B20 temperature sensor, MPU6050 accelerometer and ACS712 current
sensor, classifies a simple operating condition, and publishes JSON telemetry
over MQTT.

## Build setup

1. Install PlatformIO (VS Code extension or CLI).
2. Copy `include/secrets.example.h` to `include/secrets.h`.
3. Set your Wi-Fi and MQTT broker details in `secrets.h`.
4. Build/upload using PlatformIO.

```bash
cd firmware
pio run
pio run --target upload
pio device monitor
```

`secrets.h` is intentionally ignored by Git. Never commit Wi-Fi passwords.

## Example pin mapping

| Device | ESP32 |
|---|---|
| MPU6050 SDA | GPIO 21 |
| MPU6050 SCL | GPIO 22 |
| DS18B20 DATA | GPIO 4, with 4.7k pull-up to 3.3V |
| ACS712 OUT | GPIO 34 through a suitable signal-conditioning stage |

Check the exact breakout board supply and output voltage. ESP32 GPIOs are not
5V tolerant. Do not connect an ACS712 output directly if it can exceed the
ESP32 ADC input range; use an appropriate divider/conditioning circuit.

## Embedded concepts demonstrated

- GPIO and ADC acquisition
- I2C sensor communication
- OneWire temperature sensing
- Periodic sampling
- RMS feature calculation
- Threshold-based condition classification
- Wi-Fi and MQTT telemetry
- Faster reporting when warning/critical conditions are detected
- Basic sensor-disconnect handling

## Important engineering limitations

- This is starter firmware and has not been validated on your physical board.
- ACS712 conversion constants are placeholders and must be calibrated for the
  exact module, ADC range and measurement method.
- The simple acceleration-magnitude calculation is a vibration indicator,
  not a standards-compliant vibration measurement.
- The sample code does not run Q-learning on the ESP32. The Q-learning agent
  remains in the Python simulation; the firmware currently uses rule-based
  alert reporting.
- No relay, motor shutdown or heater control is implemented.
- Do not use this as a safety system or connect it to production machinery
  without engineering review, isolation, calibration and independent
  certified protection.
