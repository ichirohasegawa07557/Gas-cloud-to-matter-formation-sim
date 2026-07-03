import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json
import numpy as np
from matter_sim.model import simulate_gas_to_matter, run_counterfactuals


def test_simulation_outputs():
    with open("configs/gas_to_matter.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)
    frames, df = simulate_gas_to_matter(cfg)
    assert len(frames) == len(df)
    assert "formation_probability" in df.columns
    assert np.isfinite(df["formation_probability"]).all()
    assert df["formation_probability"].iloc[-1] > df["formation_probability"].iloc[0]


def test_counterfactuals_outputs():
    with open("configs/gas_to_matter.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)
    cf = run_counterfactuals(cfg)
    assert len(cf) >= 4
    assert "do_no_dust_condensation" in set(cf["scenario"])
