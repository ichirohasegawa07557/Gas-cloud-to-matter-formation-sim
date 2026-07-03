import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json
from matter_sim.model import run_counterfactuals
from matter_sim.visualization import plot_counterfactuals


def main():
    with open("configs/gas_to_matter.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)

    cf = run_counterfactuals(cfg)
    Path("results").mkdir(exist_ok=True)
    cf.to_csv("results/gas_to_matter_counterfactuals.csv", index=False)
    plot_counterfactuals(cf, "results/gas_to_matter_counterfactuals.png")
    print("Generated results/gas_to_matter_counterfactuals.csv")
    print("Generated results/gas_to_matter_counterfactuals.png")
    print(cf)


if __name__ == "__main__":
    main()
