"""Optional MQTT publishing example (not used by the simulation).

Install paho-mqtt and configure broker details before running.
This publishes a sample telemetry message; it does not connect to hardware.
"""
import json
import os
import time
from paho.mqtt import client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = os.getenv("MQTT_TOPIC", "smartpulse/demo/machine-01/telemetry")

payload = {
    "machine_id": "machine-01",
    "temperature_c": 62.4,
    "vibration_g": 0.21,
    "current_a": 1.9,
    "severity": "normal",
    "source": "example_payload_not_hardware"
}

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(BROKER, PORT, keepalive=30)
client.loop_start()
client.publish(TOPIC, json.dumps(payload), qos=1)
time.sleep(1)
client.loop_stop()
client.disconnect()
print(f"Published demonstration payload to {TOPIC}")
