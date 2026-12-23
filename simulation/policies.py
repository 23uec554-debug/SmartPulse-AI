"""Baseline and adaptive transmission policies."""
import numpy as np
from .config import MAX_AOI, TX_ENERGY_UNITS
from .q_learning_agent import QLearningAgent

def train_agent(severity, train_steps=60000, seed=42):
    agent = QLearningAgent(seed=seed)
    rng = np.random.default_rng(seed)
    aoi = 0
    n = len(severity)
    for step in range(train_steps):
        i = step % n
        sev = int(severity[i])
        state = agent.state(aoi, sev)
        action = agent.act(state, explore=True)

        # Reward balances freshness, communication energy, and urgency.
        urgency_weight = (0.08, 1.5, 5.0)[sev]
        reward = -0.025 * aoi - urgency_weight * (aoi / MAX_AOI)
        if action == 1:
            reward -= TX_ENERGY_UNITS
            if sev > 0:
                reward += 4.0 * sev
            next_aoi = 0
        else:
            next_aoi = min(aoi + 1, MAX_AOI)
            if sev == 2:
                reward -= 3.0
        next_sev = int(severity[(i + 1) % n])
        agent.update(state, action, reward, agent.state(next_aoi, next_sev))
        aoi = next_aoi
    return agent

def fixed_rate_policy(n, rate=0.08):
    rng = np.random.default_rng(123)
    return rng.random(n) < rate

def aoi_threshold_policy(n, threshold=20):
    decisions = np.zeros(n, dtype=bool)
    aoi = 0
    for i in range(n):
        aoi += 1
        if aoi >= threshold:
            decisions[i] = True
            aoi = 0
    return decisions

def event_triggered_policy(severity, threshold=20):
    decisions = np.zeros(len(severity), dtype=bool)
    aoi = 0
    for i, sev in enumerate(severity):
        aoi += 1
        if sev == 2 or (sev == 1 and aoi >= 3) or aoi >= threshold:
            decisions[i] = True
            aoi = 0
    return decisions

def q_learning_policy(agent, severity):
    decisions = np.zeros(len(severity), dtype=bool)
    aoi = 0
    for i, sev in enumerate(severity):
        state = agent.state(aoi, int(sev))
        transmit = agent.act(state, explore=False)
        if transmit:
            decisions[i] = True
            aoi = 0
        else:
            aoi = min(aoi + 1, MAX_AOI)
    return decisions
