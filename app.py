import paho.mqtt.client as mqtt
import time
import json

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Publisher connected with result code {reason_code}")

# Create publisher client
publisher = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
publisher.on_connect = on_connect

try:
    publisher.connect("127.0.0.1", 1883, 60)
    publisher.loop_start()
    

    print(" Starting to publish messages...")
    
    # Publish simple text message
    publisher.publish("test", "Hello from publisher!")
    print("Published: Hello from publisher!")
    time.sleep(2)
    
    # Publish JSON message
    message = {
        "sensor": "temperature",
        "value": 25.5,
        "unit": "celsius",
        "timestamp": time.time()
    }
    publisher.publish("test", json.dumps(message))
    print("Published JSON message")
    time.sleep(2)
    
    # Publish multiple messages
    for i in range(5):
        msg = f"Message #{i+1} at {time.ctime()}"
        publisher.publish("test", msg)
        print(f"Published: {msg}")
        time.sleep(1)
        
except Exception as e:
    print(f"Publisher error: {e}")
finally:
    publisher.loop_stop()
    publisher.disconnect()