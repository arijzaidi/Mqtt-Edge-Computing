import json
import paho.mqtt.client as mqtt
import time
import statistics
# question 2.1:
SUB_TOPIC = "Sensors/Temp2"
PUB_TOPIC = "Data/Temp"
TempData =[]

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"connected To client {client} with result code {reason_code}")

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        data = json.loads(payload)

        if "value" in data:
            value = float(data["value"])
            if not (value != value):  # skip NaN
                TempData.append(value)
        else:
            print("Unknown data format, skipping.")
    except Exception as e:
        print(f"Error processing message: {e}")

# Create publisher client
publisher = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
publisher.on_connect = on_connect
publisher.connect("192.168.235.27", 1883, 60) #Arij

# Create subscriber client
subscriber = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
subscriber.on_connect = on_connect
subscriber.on_message = on_message
subscriber.connect("127.0.0.1", 1883, 60)
subscriber.subscribe(SUB_TOPIC)

subscriber.loop_start()

try:
    while True:
        if TempData:
            avg_temp = statistics.mean(TempData)
            data_to_send = {"TemptureData": avg_temp}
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