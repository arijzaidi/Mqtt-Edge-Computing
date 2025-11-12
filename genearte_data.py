import random
import matplotlib.pyplot as plt
import json

class Simulator:
    Factors = [-1, 1]

    def __init__(self, seed, mean, standard_deviation):
        self._random = random.Random(seed)
        self._mean = mean
        self._standard_deviation = abs(standard_deviation)
        self._step_size_factor = self._standard_deviation / 10
        self._value = self._mean - self._random.random()  # valeur initiale

    def calculate_next_value(self):
        # calcul du changement de valeur
        value_change = self._random.random() * self._step_size_factor
        # détermination du facteur (+1 ou -1)
        factor = Simulator.Factors[self._decide_factor()]
        # mise à jour de la valeur
        self._value += value_change * factor
        return self._value

    def _decide_factor(self):
        if self._value > self._mean:
            distance = self._value - self._mean
            continue_direction = 1
            change_direction = 0
        else:
            distance = self._mean - self._value
            continue_direction = 0
            change_direction = 1

        chance = (self._standard_deviation / 2) - (distance / 50)
        random_value = self._random.random() * self._standard_deviation
        return continue_direction if random_value < chance else change_direction


sim = Simulator(seed=12345, mean=20, standard_deviation=5)
data_set = [sim.calculate_next_value() for _ in range(5000)]  # 1000 valeurs pour l'affichage graphique

with open("dataset.json", "w") as f:
    json.dump(data_set, f)

print("Dataset sauvegardé dans dataset.json")

# --- Affichage graphique ---
plt.figure(figsize=(12, 6))
plt.plot(data_set, color='blue', linewidth=1)
plt.title("Simulation du dataset")
plt.xlabel("Index")
plt.ylabel("Valeur simulée")
plt.grid(True)
plt.show()
