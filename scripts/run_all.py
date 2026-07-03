import subprocess
import sys

subprocess.run([sys.executable, "scripts/make_gas_to_matter_animation.py"], check=True)
subprocess.run([sys.executable, "scripts/run_counterfactuals.py"], check=True)
print("All gas-to-matter outputs complete.")
