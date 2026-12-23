"""Synthetic industrial-machine signals for repeatable simulation.

These are simulated values, not measurements from physical equipment.
"""
import numpy as np
from .config import (
    TEMP_WARNING_C, TEMP_CRITICAL_C,
    VIB_WARNING_G, VIB_CRITICAL_G,
    CURRENT_WARNING_A, CURRENT_CRITICAL_A,
)

def generate_signals(n_steps: int, seed: int = 42):
    rng = np.random.default_rng(seed)
    t = np.arange(n_steps)

    # Normal operating baseline with small process variation.
    temperature = 52 + 2.0 * np.sin(2 * np.pi * t / 1800) + rng.normal(0, 0.35, n_steps)
    vibration = 0.16 + 0.025 * np.sin(2 * np.pi * t / 500) + rng.normal(0, 0.012, n_steps)
    current = 1.8 + 0.12 * np.sin(2 * np.pi * t / 900) + rng.normal(0, 0.04, n_steps)

    # Inject three reproducible abnormal operating windows.
    events = [
        (2200, 2550, "temperature_rise"),
        (5700, 6050, "vibration_spike"),
        (9000, 9350, "current_overload"),
    ]
    for start, end, kind in events:
        if kind == "temperature_rise":
            ramp = np.linspace(0, 20, end - start)
            temperature[start:end] += ramp
        elif kind == "vibration_spike":
            vibration[start:end] += 0.55 + 0.08 * np.sin(np.linspace(0, 8*np.pi, end-start))
        elif kind == "current_overload":
            current[start:end] += 2.1

    return {
        "temperature_c": np.clip(temperature, 0, None),
        "vibration_g": np.clip(vibration, 0, None),
        "current_a": np.clip(current, 0, None),
        "true_fault": np.zeros(n_steps, dtype=int),
        "event_windows": events,
    }

def severity_at(data, i):
    """0=normal, 1=warning, 2=critical; thresholds are illustrative."""
    temp = data["temperature_c"][i]
    vib = data["vibration_g"][i]
    cur = data["current_a"][i]

    critical = (
        temp >= TEMP_CRITICAL_C or
        vib >= VIB_CRITICAL_G or
        cur >= CURRENT_CRITICAL_A
    )
    warning = (
        temp >= TEMP_WARNING_C or
        vib >= VIB_WARNING_G or
        cur >= CURRENT_WARNING_A
    )
    return 2 if critical else (1 if warning else 0)

def build_severity_series(data):
    return np.array([severity_at(data, i) for i in range(len(data["temperature_c"]))])
