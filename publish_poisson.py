import json
import paho.mqtt.client as mqtt
import time
import math
import random
from pandas import read_json

BROKER_ADDRESS = "192.168.235.125"   # ou "127.0.0.1"
TOPIC = "Sensors/Temp2"

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected to broker with result code {reason_code}")

def next_time_interval(lmbda: float) -> float:
    """Retourne un intervalle de temps selon une loi exponentielle (modèle de Poisson)."""
    n = random.random()
    inter_event_time = -math.log(1.0 - n) / lmbda
    return inter_event_time


def generation_pub_messages(client, lmbda: float, dataset: list):
    """Publie des messages sur un topic MQTT à intervalles aléatoires."""
    Time = 0.0
    for i in range(len(dataset)):
        # Générer l'intervalle aléatoire
        tt = next_time_interval(lmbda)
        time.sleep(tt)
        Time += tt

        # Choisir une valeur simulée
        value = float(dataset[i % len(dataset)])

        # Créer le message JSON
        message = {
            "sensor": "temperature",
            "value": value,
            "unit": "celsius",
            "timestamp": time.time()
        }

        # Publier le message
        client.publish(TOPIC, json.dumps(message))
        print(f"[{i}] {round(Time,2)}s Published: {message}")

if __name__ == "__main__":
    # Lecture du dataset
    dataset = read_json("dataset.json").squeeze().tolist()

    # Initialisation du client MQTT
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.connect(BROKER_ADDRESS)
    client.loop_start()
    time.sleep(1)

    print("Starting Poisson-based publication...")
    generation_pub_messages(client, lmbda=10, dataset=dataset)

    client.loop_stop()
    client.disconnect()
    print("Finished publishing and disconnected.")
