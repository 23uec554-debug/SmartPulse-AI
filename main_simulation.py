"""SmartPulse-AI: industrial equipment telemetry simulation.

Run from repository root:
    python main_simulation.py
"""
from pathlib import Path
import csv
import json
import numpy as np
import matplotlib.pyplot as plt

from simulation.config import SIM_TIME, TRAIN_STEPS, RANDOM_SEED
from simulation.industrial_sensor_model import generate_signals, build_severity_series
from simulation.policies import (
    train_agent, fixed_rate_policy, aoi_threshold_policy,
    event_triggered_policy, q_learning_policy,
)
from simulation.evaluation import evaluate_policy

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

def main():
    data = generate_signals(SIM_TIME, RANDOM_SEED)
    severity = build_severity_series(data)

    agent = train_agent(severity, TRAIN_STEPS, RANDOM_SEED)
    policies = {
        "Fixed-rate": fixed_rate_policy(SIM_TIME, rate=0.08),
        "AoI-threshold": aoi_threshold_policy(SIM_TIME, threshold=20),
        "Event-triggered": event_triggered_policy(severity, threshold=20),
        "Q-learning": q_learning_policy(agent, severity),
    }

    results = [
        evaluate_policy(name, data, severity, decisions)
        for name, decisions in policies.items()
    ]

    with (RESULTS / "policy_metrics.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    (RESULTS / "policy_metrics.json").write_text(json.dumps(results, indent=2))

    # Sensor profile and abnormal operating windows.
    t = np.arange(SIM_TIME)
    fig, axes = plt.subplots(3, 1, figsize=(12, 8), sharex=True)
    for ax, key, label in zip(
        axes,
        ("temperature_c", "vibration_g", "current_a"),
        ("Temperature (°C)", "Vibration (g)", "Current (A)")
    ):
        ax.plot(t, data[key], linewidth=0.8)
        ax.set_ylabel(label)
        ax.grid(True, alpha=0.3)
        for start, end, _ in data["event_windows"]:
            ax.axvspan(start, end, alpha=0.12)
    axes[-1].set_xlabel("Simulation step")
    fig.suptitle("Simulated Industrial Equipment Signals")
    fig.tight_layout()
    fig.savefig(RESULTS / "industrial_sensor_signals.png", dpi=180)
    plt.close(fig)

    # Policy comparison plots.
    names = [r["policy"] for r in results]
    for metric, ylabel, filename in [
        ("transmissions", "Number of transmissions", "transmission_comparison.png"),
        ("avg_aoi_steps", "Average AoI (steps)", "aoi_comparison.png"),
        ("monitoring_mse", "Monitoring reconstruction MSE", "monitoring_mse.png"),
        ("fault_step_detection_rate_3step", "Fault-step detection rate (3-step window)", "fault_detection_rate.png"),
    ]:
        vals = [r[metric] for r in results]
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.bar(names, vals)
        ax.set_ylabel(ylabel)
        ax.set_title(ylabel + " by policy")
        ax.tick_params(axis="x", rotation=15)
        ax.grid(axis="y", alpha=0.25)
        fig.tight_layout()
        fig.savefig(RESULTS / filename, dpi=180)
        plt.close(fig)

    print("\nSmartPulse-AI | Industrial telemetry simulation")
    print("Synthetic data only; thresholds are illustrative, not safety limits.")
    for row in results:
        print(
            f"{row['policy']:16s} | tx={row['transmissions']:5d} "
            f"| AoI={row['avg_aoi_steps']:.2f} "
            f"| MSE={row['monitoring_mse']:.4f} "
            f"| detection={row['fault_step_detection_rate_3step']:.3f} "
            f"| missed events={row['missed_events']}"
        )
    print(f"\nResults written to: {RESULTS}")

if __name__ == "__main__":
    main()
