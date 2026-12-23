"""Tabular Q-learning policy for adaptive industrial telemetry."""
import numpy as np
import random
from .config import MAX_AOI

class QLearningAgent:
    # State = (binned AoI, machine severity). Actions: 0=hold, 1=transmit.
    def __init__(self, max_aoi=MAX_AOI, learning_rate=0.12, gamma=0.95,
                 epsilon=0.15, seed=42):
        self.max_aoi = max_aoi
        self.learning_rate = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.q = np.zeros((max_aoi + 1, 3, 2), dtype=float)
        self.rng = random.Random(seed)

    def act(self, state, explore=False):
        aoi_bin, severity = state
        if explore and self.rng.random() < self.epsilon:
            return self.rng.choice([0, 1])
        return int(np.argmax(self.q[aoi_bin, severity]))

    def update(self, state, action, reward, next_state):
        s_aoi, s_sev = state
        n_aoi, n_sev = next_state
        target = reward + self.gamma * np.max(self.q[n_aoi, n_sev])
        self.q[s_aoi, s_sev, action] += self.learning_rate * (
            target - self.q[s_aoi, s_sev, action]
        )

    def state(self, aoi, severity):
        return (min(int(aoi), self.max_aoi), int(severity))
