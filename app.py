from pathlib import Path
import subprocess
import sys
import base64

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Gas Cloud to Matter Formation", layout="wide")

st.title("Gas Cloud to Matter Formation")
st.write("gas cloud / gravitational collapse / star ignition / nucleosynthesis / supernova enrichment / dust / matter aggregation")

def show_gif_html(path, width=1050, height=760):
    gif_path = Path(path)
    if gif_path.exists():
        encoded = base64.b64encode(gif_path.read_bytes()).decode()
        components.html(
            f"""
            <div style="display:flex; justify-content:center;">
              <img src="data:image/gif;base64,{encoded}" width="{width}">
            </div>
            """,
            height=height,
        )
    else:
        st.warning(f"{path} is not generated yet.")

tab1, tab2, tab3 = st.tabs(["Formation animation", "Counterfactuals", "Reference data"])

with tab1:
    st.subheader("Gas cloud to matter formation animation")
    if st.button("Generate animation"):
        with st.spinner("Generating gas-to-matter animation..."):
            subprocess.run([sys.executable, "scripts/make_gas_to_matter_animation.py"], check=True)
        st.success("Animation generated.")

    show_gif_html("results/gas_to_matter_formation.gif", width=1050, height=760)

    if Path("results/gas_to_matter_timeline.png").exists():
        st.image("results/gas_to_matter_timeline.png")

    if Path("results/gas_to_matter_summary.csv").exists():
        df = pd.read_csv("results/gas_to_matter_summary.csv")
        st.write("Key values")
        st.write({
            "final formation probability": float(df["formation_probability"].iloc[-1]),
            "final metallicity": float(df["metallicity"].iloc[-1]),
            "final dust fraction": float(df["dust_fraction"].iloc[-1]),
            "final matter fraction": float(df["matter_fraction"].iloc[-1]),
        })

with tab2:
    st.subheader("Counterfactual causal analysis")
    if st.button("Run counterfactuals"):
        with st.spinner("Running counterfactuals..."):
            subprocess.run([sys.executable, "scripts/run_counterfactuals.py"], check=True)
        st.success("Counterfactuals complete.")

    if Path("results/gas_to_matter_counterfactuals.png").exists():
        st.image("results/gas_to_matter_counterfactuals.png")
    if Path("results/gas_to_matter_counterfactuals.csv").exists():
        st.dataframe(pd.read_csv("results/gas_to_matter_counterfactuals.csv"), use_container_width=True)

with tab3:
    st.subheader("Reference anchors")
    ref = Path("data/reference/formation_reference.csv")
    if ref.exists():
        st.dataframe(pd.read_csv(ref), use_container_width=True)
