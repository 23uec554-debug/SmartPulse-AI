"""Optional local dashboard for the latest simulation results.

Install: pip install -r requirements-dashboard.txt
Run after main_simulation.py:
    streamlit run dashboard/monitoring_dashboard.py
"""
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
metrics_path = ROOT / "results" / "policy_metrics.csv"

st.set_page_config(page_title="SmartPulse-AI Industrial Monitor", layout="wide")
st.title("SmartPulse-AI | Industrial Equipment Monitoring")
st.caption("Simulation dashboard — values are synthetic, not live plant telemetry.")

if not metrics_path.exists():
    st.warning("Run `python main_simulation.py` first to generate results/policy_metrics.csv.")
    st.stop()

df = pd.read_csv(metrics_path)
st.subheader("Policy comparison")
st.dataframe(df, use_container_width=True, hide_index=True)

c1, c2, c3 = st.columns(3)
best_detection = df.loc[df["fault_step_detection_rate_3step"].idxmax()]
lowest_energy = df.loc[df["energy_units"].idxmin()]
lowest_aoi = df.loc[df["avg_aoi_steps"].idxmin()]
c1.metric("Best fault-step detection", best_detection["policy"],
          f'{best_detection["fault_step_detection_rate_3step"]:.1%}')
c2.metric("Lowest transmission energy", lowest_energy["policy"],
          f'{lowest_energy["energy_units"]:.0f} units')
c3.metric("Lowest average AoI", lowest_aoi["policy"],
          f'{lowest_aoi["avg_aoi_steps"]:.1f} steps')

st.subheader("Generated plots")
for image in [
    "industrial_sensor_signals.png",
    "transmission_comparison.png",
    "aoi_comparison.png",
    "monitoring_mse.png",
    "fault_detection_rate.png",
]:
    path = ROOT / "results" / image
    if path.exists():
        st.image(str(path), caption=image.replace("_", " ").replace(".png", "").title())
