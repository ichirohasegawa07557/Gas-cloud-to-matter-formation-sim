# Gas Cloud to Matter Formation Simulator

This project simulates a simplified causal pathway from a primordial gas cloud to matter formation.

It visualizes:

```text
gas cloud
  -> gravitational collapse
  -> protostar / star ignition
  -> nucleosynthesis
  -> supernova enrichment
  -> dust condensation
  -> planetesimal / material aggregation
```

## Scientific scope

This is not a full cosmological hydrodynamics or N-body simulation.
It is a finite causal visualization model.

It is designed to show the conceptual chain:

- gravity causes collapse,
- density causes star formation,
- stars create heavier elements,
- supernovae enrich gas,
- dust condenses from enriched gas,
- dust and grains aggregate into larger material bodies.

## Outputs

```text
results/gas_to_matter_formation.gif
results/gas_to_matter_summary.csv
results/gas_to_matter_timeline.png
results/gas_to_matter_counterfactuals.csv
results/gas_to_matter_counterfactuals.png
```

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

## Generate animation

```bash
python scripts/make_gas_to_matter_animation.py
```

## Counterfactual analysis

```bash
python scripts/run_counterfactuals.py
```

## Reference / Data Sources

Reference anchors:

- NASA Science: star formation from molecular clouds.
- NASA Science: protostar formation through gravitational collapse.
- NASA Science: planetary systems forming from gas-and-dust disks.
- NASA Science: supernova enrichment of later molecular clouds.