import json
import paho.mqtt.client as mqtt
import time
from pandas import read_json
# question 1: sans poisson 

TOPIC = "Sensor/Temp1"

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Publisher connected with result code {reason_code}")

# Create publisher client
publisher = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
publisher.on_connect = on_connect

data_set = read_json("dataset.json").squeeze().tolist()
try:
    publisher.connect("192.168.235.125", 1883, 60)
    publisher.loop_start()
    

    print(" Starting to publish messages...")

    
    # Publish multiple messages
    for i, value in enumerate(data_set):
        message = {
            "sensor": "temperature",
            "value": float(value),
            "unit": "celsius",
            "timestamp": time.time()
        }

        # Conversion en JSON + envoi
        publisher.publish("test", json.dumps(message))
        print(f"[{i}] Published: {message}")
        time.sleep(0.2)
        
except Exception as e:
    print(f"Publisher error: {e}")
finally:
    publisher.loop_stop()
    publisher.disconnect()