"""Common evaluation metrics for industrial telemetry policies."""
import numpy as np

def evaluate_policy(name, data, severity, decisions):
    n = len(severity)
    tx_indices = np.flatnonzero(decisions)
    tx_count = len(tx_indices)
    energy = float(tx_count)  # normalized transmission-energy units
    aoi = np.zeros(n, dtype=float)
    age = 0
    last_tx = -1
    for i, send in enumerate(decisions):
        age += 1
        if send:
            age = 0
            last_tx = i
        aoi[i] = age

    # Receiver holds the most recently transmitted sensor vector.
    keys = ("temperature_c", "vibration_g", "current_a")
    errors = []
    last = {k: data[k][0] for k in keys}
    for i, send in enumerate(decisions):
        if send:
            last = {k: data[k][i] for k in keys}
        errors.append(sum((data[k][i] - last[k]) ** 2 for k in keys) / len(keys))
    mse = float(np.mean(errors))

    # Event detection delay: first transmission inside/after each event window.
    delays = []
    missed = 0
    for start, end, _ in data["event_windows"]:
        hits = np.flatnonzero(decisions[start:end])
        if len(hits):
            delays.append(int(hits[0]))
        else:
            later = np.flatnonzero(decisions[end:])
            if len(later):
                delays.append(int((end + later[0]) - start))
            else:
                missed += 1
                delays.append(None)
    valid_delays = [x for x in delays if x is not None]

    fault_steps = np.flatnonzero(severity > 0)
    detected_fault_steps = sum(bool(decisions[i:min(i+3, n)].any()) for i in fault_steps)
    detection_rate = detected_fault_steps / max(1, len(fault_steps))

    return {
        "policy": name,
        "transmissions": tx_count,
        "energy_units": energy,
        "avg_aoi_steps": float(np.mean(aoi)),
        "monitoring_mse": mse,
        "avg_event_detection_delay_steps": (
            float(np.mean(valid_delays)) if valid_delays else None
        ),
        "missed_events": missed,
        "fault_step_detection_rate_3step": float(detection_rate),
    }
