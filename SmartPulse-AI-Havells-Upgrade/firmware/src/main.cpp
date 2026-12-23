/*
 * SmartPulse-AI ESP32 embedded prototype starter
 *
 * Reads:
 *   - DS18B20 temperature sensor
 *   - MPU6050 accelerometer (I2C) for a simple vibration RMS proxy
 *   - ACS712 analog current sensor (requires calibration)
 *
 * Publishes JSON telemetry over MQTT. This is a prototype starter, not
 * a certified machine-protection controller. Thresholds are illustrative.
 *
 * Wiring defaults:
 *   MPU6050 SDA -> GPIO 21, SCL -> GPIO 22
 *   DS18B20 DATA -> GPIO 4 (use a 4.7k pull-up to 3.3V)
 *   ACS712 OUT -> GPIO 34 (ensure output never exceeds ESP32 ADC range)
 *
 * Review sensor voltage ranges, isolation, grounding, and calibration
 * before connecting anything to real machinery.
 */
#include <Arduino.h>
#include <WiFi.h>
#include <PubSubClient.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <OneWire.h>
#include <DallasTemperature.h>

#include "secrets.h"

#ifndef WIFI_SSID
#error "Create firmware/include/secrets.h from secrets.example.h"
#endif

static constexpr uint8_t ONE_WIRE_PIN = 4;
static constexpr uint8_t CURRENT_ADC_PIN = 34;
static constexpr uint32_t NORMAL_INTERVAL_MS = 5000;
static constexpr uint32_t ALERT_INTERVAL_MS = 1000;
static constexpr uint32_t VIBRATION_SAMPLE_INTERVAL_MS = 10;
static constexpr size_t VIBRATION_SAMPLES = 100;

// Example thresholds only: determine valid limits for the specific motor.
static constexpr float TEMP_WARNING_C = 65.0f;
static constexpr float TEMP_CRITICAL_C = 75.0f;
static constexpr float VIB_WARNING_G = 0.35f;
static constexpr float VIB_CRITICAL_G = 0.65f;
static constexpr float CURRENT_WARNING_A = 2.5f;
static constexpr float CURRENT_CRITICAL_A = 3.5f;

// ACS712 calibration placeholders. Calibrate for the exact module variant,
// supply voltage, ADC characteristics and sensor installation.
static constexpr float ADC_REFERENCE_V = 3.3f;
static constexpr float ADC_MAX_COUNT = 4095.0f;
static constexpr float ACS_ZERO_CURRENT_V = 1.65f;
static constexpr float ACS_SENSITIVITY_V_PER_A = 0.100f; // example 20A module

Adafruit_MPU6050 mpu;
OneWire oneWire(ONE_WIRE_PIN);
DallasTemperature tempSensor(&oneWire);
WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

uint32_t lastPublishMs = 0;

enum Severity : uint8_t { NORMAL = 0, WARNING = 1, CRITICAL = 2 };

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(400);
    Serial.print(".");
  }
  Serial.println("\nWi-Fi connected");
}

void connectMqtt() {
  while (!mqtt.connected()) {
    String clientId = "SmartPulse-" + String((uint32_t)ESP.getEfuseMac(), HEX);
    if (mqtt.connect(clientId.c_str())) {
      Serial.println("MQTT connected");
    } else {
      Serial.printf("MQTT connection failed, state=%d; retrying\n", mqtt.state());
      delay(2000);
    }
  }
}

float readTemperatureC() {
  tempSensor.requestTemperatures();
  return tempSensor.getTempCByIndex(0);
}

float readCurrentA() {
  // Average a short batch to reduce ADC noise. This is not a calibrated
  // true-RMS AC current measurement; it is a simple DC-offset proxy.
  constexpr int samples = 100;
  double sum = 0.0;
  for (int i = 0; i < samples; ++i) {
    sum += analogRead(CURRENT_ADC_PIN);
    delayMicroseconds(200);
  }
  const float adc = static_cast<float>(sum / samples);
  const float volts = adc * ADC_REFERENCE_V / ADC_MAX_COUNT;
  return fabsf(volts - ACS_ZERO_CURRENT_V) / ACS_SENSITIVITY_V_PER_A;
}

float readVibrationRmsG() {
  double sumSquares = 0.0;
  size_t count = 0;
  uint32_t nextSample = millis();

  for (size_t i = 0; i < VIBRATION_SAMPLES; ++i) {
    while (static_cast<int32_t>(millis() - nextSample) < 0) {
      delay(1);
    }
    nextSample += VIBRATION_SAMPLE_INTERVAL_MS;

    sensors_event_t accel, gyro, temperature;
    if (mpu.getEvent(&accel, &gyro, &temperature)) {
      // Convert m/s^2 to g. Remove 1g gravity approximately from magnitude.
      const float ax = accel.acceleration.x / 9.80665f;
      const float ay = accel.acceleration.y / 9.80665f;
      const float az = accel.acceleration.z / 9.80665f;
      const float magnitude = sqrtf(ax * ax + ay * ay + az * az);
      const float dynamicComponent = magnitude - 1.0f;
      sumSquares += dynamicComponent * dynamicComponent;
      ++count;
    }
  }
  return count ? sqrtf(sumSquares / count) : NAN;
}

Severity classify(float tempC, float vibrationG, float currentA) {
  if (tempC >= TEMP_CRITICAL_C || vibrationG >= VIB_CRITICAL_G ||
      currentA >= CURRENT_CRITICAL_A) return CRITICAL;

  if (tempC >= TEMP_WARNING_C || vibrationG >= VIB_WARNING_G ||
      currentA >= CURRENT_WARNING_A) return WARNING;

  return NORMAL;
}

const char* severityName(Severity severity) {
  switch (severity) {
    case CRITICAL: return "critical";
    case WARNING: return "warning";
    default: return "normal";
  }
}

void publishTelemetry(float tempC, float vibrationG, float currentA,
                      Severity severity) {
  char payload[256];
  snprintf(payload, sizeof(payload),
    "{\"machine_id\":\"machine-01\","
    "\"temperature_c\":%.2f,"
    "\"vibration_rms_g\":%.4f,"
    "\"current_a\":%.3f,"
    "\"severity\":\"%s\","
    "\"source\":\"esp32_prototype\"}",
    tempC, vibrationG, currentA, severityName(severity));

  if (mqtt.publish(MQTT_TOPIC, payload)) {
    Serial.println(payload);
  } else {
    Serial.println("MQTT publish failed");
  }
}

void setup() {
  Serial.begin(115200);
  delay(300);

  analogReadResolution(12);
  Wire.begin(21, 22);
  tempSensor.begin();

  if (!mpu.begin()) {
    Serial.println("ERROR: MPU6050 not found. Check I2C wiring.");
    while (true) delay(1000);
  }
  mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

  connectWiFi();
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  connectMqtt();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) connectWiFi();
  if (!mqtt.connected()) connectMqtt();
  mqtt.loop();

  const float tempC = readTemperatureC();
  const float vibrationG = readVibrationRmsG();
  const float currentA = readCurrentA();

  // Treat invalid sensor readings as a warning rather than silently normal.
  const bool invalid = tempC == DEVICE_DISCONNECTED_C ||
                       isnan(vibrationG) || isnan(currentA);
  const Severity severity = invalid ? WARNING :
      classify(tempC, vibrationG, currentA);

  const uint32_t interval =
      severity == NORMAL ? NORMAL_INTERVAL_MS : ALERT_INTERVAL_MS;

  if (millis() - lastPublishMs >= interval) {
    if (invalid) {
      mqtt.publish(MQTT_TOPIC,
        "{\"machine_id\":\"machine-01\",\"severity\":\"sensor_error\","
        "\"source\":\"esp32_prototype\"}");
    } else {
      publishTelemetry(tempC, vibrationG, currentA, severity);
    }
    lastPublishMs = millis();
  }
}
