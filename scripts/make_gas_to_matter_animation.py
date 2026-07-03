import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json
from matter_sim.model import simulate_gas_to_matter
from matter_sim.visualization import animate_gas_to_matter, save_timeline


def main():
    with open("configs/gas_to_matter.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)

    frames, df = simulate_gas_to_matter(cfg)
    Path("results").mkdir(exist_ok=True)
    df.to_csv("results/gas_to_matter_summary.csv", index=False)
    save_timeline(df, "results/gas_to_matter_timeline.png")

    if cfg.get("animate", True):
        animate_gas_to_matter(frames, df, "results/gas_to_matter_formation.gif", fps=3)

    print("Generated results/gas_to_matter_formation.gif")
    print("Generated results/gas_to_matter_summary.csv")
    print("Generated results/gas_to_matter_timeline.png")
    print("final formation probability =", df["formation_probability"].iloc[-1])


if __name__ == "__main__":
    main()
