import json
import paho.mqtt.client as mqtt
import time
import math
import random
from pandas import read_json
import matplotlib.pyplot as plt

# MQTT Configuration
BROKER_ADDRESS = "192.168.235.125"   # or "127.0.0.1"
TOPIC = "Sensors/Temp2"
SUB_TOPIC = "Data/Temp"

# Global lists for plotting
pub_times, pub_values = [], []
sub_times, sub_values = [], []

# Matplotlib setup (interactive mode)
plt.ion()
fig, ax = plt.subplots(figsize=(10, 6))
pub_line, = ax.plot([], [], 'o-', label='Published Data', alpha=0.7)
sub_line, = ax.plot([], [], 's-', label='Subscribed Data', alpha=0.7)

ax.set_title("Live Temperature Data (Published vs Subscribed)")
ax.set_xlabel("Time (s)")
ax.set_ylabel("Temperature (°C)")
ax.legend()
ax.grid(True)

start_time = time.time()


def update_plot():
    """Update the live matplotlib plot."""
    if pub_times or sub_times:
        # Normalize timestamps (start at 0)
        t0 = start_time
        pub_t = [t - t0 for t in pub_times]
        sub_t = [t - t0 for t in sub_times]

        pub_line.set_data(pub_t, pub_values)
        sub_line.set_data(sub_t, sub_values)

        # Adjust axes limits
        all_times = pub_t + sub_t
        all_values = pub_values + sub_values
        if all_times and all_values:
            ax.set_xlim(0, max(all_times) + 1)
            ax.set_ylim(min(all_values) - 1, max(all_values) + 1)

        fig.canvas.draw()
        fig.canvas.flush_events()


def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected to broker with result code {reason_code}")


def on_message(client, userdata, msg):
    """Callback executed when a message is received."""
    try:
        payload = msg.payload.decode()
        data = json.loads(payload)

        if "TemptureData" in data:
            value = float(data["TemptureData"])
            timestamp = time.time()
            sub_values.append(value)
            sub_times.append(timestamp)
            update_plot()  # Update plot live

    except Exception as e:
        print(f"Error processing message: {e}")


def next_time_interval(lmbda: float) -> float:
    """Return an interval according to Poisson (exponential) law."""
    n = random.random()
    return -math.log(1.0 - n) / lmbda


def generation_pub_messages(client, lmbda: float, dataset: list):
    """Publish messages on MQTT topic at random (Poisson) intervals."""
    Time = 0.0
    for i in range(len(dataset)):
        # Random Poisson interval
        tt = next_time_interval(lmbda)
        time.sleep(tt)
        Time += tt

        value = float(dataset[i % len(dataset)])
        message = {
            "sensor": "temperature",
            "value": value,
            "unit": "celsius",
            "timestamp": time.time()
        }

        client.publish(TOPIC, json.dumps(message))
        print(f"[{i}] {round(Time,2)}s Published: {message}")

        pub_times.append(message["timestamp"])
        pub_values.append(value)

        update_plot()  # Update live plot

    print("Publishing finished.")


if __name__ == "__main__":
    # Read dataset
    dataset = read_json("dataset.json").squeeze().tolist()

    # Subscriber setup
    subscriber = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    subscriber.on_connect = on_connect
    subscriber.on_message = on_message
    subscriber.connect("127.0.0.1", 1883, 60)
    subscriber.subscribe(SUB_TOPIC)
    subscriber.loop_start()

    # Publisher setup
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.connect(BROKER_ADDRESS)
    client.loop_start()
    time.sleep(1)

    print("Starting Poisson-based publication...")
    generation_pub_messages(client, lmbda=10, dataset=dataset)

    time.sleep(2)
    client.loop_stop()
    client.disconnect()

    print("Finished publishing and disconnected.")
    print("Close the plot window to end.")
    plt.ioff()
    plt.show()
