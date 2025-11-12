import json
import paho.mqtt.client as mqtt
import time
from collections import deque

# MQTT Topics
SUB_TOPIC = "Sensors/Temp2"
PUB_TOPIC = "Data/Temp"

# Data storage
TempData = deque()  # Using deque for efficient appending/removing
WINDOW_SIZE = 5     # Set your moving average window size here

# MQTT callbacks
def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected to client {client} with result code {reason_code}")

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        data = json.loads(payload)
        if "value" in data:
            TempData.append(float(data["value"]))
            # Keep deque size within WINDOW_SIZE
            if len(TempData) > WINDOW_SIZE:
                TempData.popleft()
        else:
            print("Unknown data format, skipping.")
    except Exception as e:
        print(f"Error processing message: {e}")

# MQTT Publisher
publisher = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
publisher.on_connect = on_connect
publisher.connect("192.168.235.27", 1883, 60)

# MQTT Subscriber
subscriber = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
subscriber.on_connect = on_connect
subscriber.on_message = on_message
subscriber.connect("127.0.0.1", 1883, 60)
subscriber.subscribe(SUB_TOPIC)
subscriber.loop_start()

# Main loop
try:
    while True:
        if TempData:
            moving_avg = round(sum(TempData) / len(TempData), 2)  # Moving average
            data_to_send = {"TemperatureData": moving_avg}
            payload = json.dumps(data_to_send)
            publisher.publish(PUB_TOPIC, payload)
            print(f"Published to {PUB_TOPIC}: {payload}")
        else:
            print("No data yet...")

        time.sleep(2)

except KeyboardInterrupt:
    print("Stopping...")
finally:
    subscriber.loop_stop()
    subscriber.disconnect()
    publisher.disconnect()
