import numpy as np
import pandas as pd


STAGES = [
    "gas cloud",
    "gravitational collapse",
    "protostar ignition",
    "supernova enrichment",
    "dust condensation",
    "planetesimal growth",
]


def stage_lengths(cfg):
    return [
        cfg["frames_cloud"],
        cfg["frames_collapse"],
        cfg["frames_star"],
        cfg["frames_supernova"],
        cfg["frames_dust"],
        cfg["frames_planetesimal"],
    ]


def total_frames(cfg):
    return sum(stage_lengths(cfg))


def initial_gas_positions(n, radius, rng):
    theta = rng.uniform(0, 2 * np.pi, n)
    r = radius * np.sqrt(rng.uniform(0, 1, n))
    x = r * np.cos(theta)
    y = r * np.sin(theta)
    return np.column_stack([x, y])


def rotate(points, angle):
    c, s = np.cos(angle), np.sin(angle)
    R = np.array([[c, -s], [s, c]])
    return points @ R.T


def make_stage(frame, cfg):
    lengths = stage_lengths(cfg)
    bounds = np.cumsum([0] + lengths)
    for i in range(len(lengths)):
        if bounds[i] <= frame < bounds[i + 1]:
            u = (frame - bounds[i]) / max(lengths[i] - 1, 1)
            return STAGES[i], float(u), i
    return STAGES[-1], 1.0, len(STAGES) - 1


def causal_state(stage_index, u, cfg):
    """
    Finite causal variables:
    density, temperature, metallicity, dust_fraction, matter_fraction.
    """
    if stage_index == 0:
        density = 0.10 + 0.10 * u
        temperature = 0.15
        metallicity = cfg.get("metallicity_initial", 0.0001)
        star_mass = 0.0
        heavy_elements = metallicity
        dust_fraction = 0.0
        matter_fraction = 0.0
        radiation = 0.0
    elif stage_index == 1:
        density = 0.20 + 0.65 * u
        temperature = 0.18 + 0.30 * u
        metallicity = cfg.get("metallicity_initial", 0.0001)
        star_mass = 0.15 * u
        heavy_elements = metallicity
        dust_fraction = 0.0
        matter_fraction = 0.0
        radiation = 0.05 * u
    elif stage_index == 2:
        density = 0.85
        temperature = 0.55 + 0.35 * u
        metallicity = cfg.get("metallicity_initial", 0.0001)
        star_mass = 0.15 + 0.80 * u
        heavy_elements = metallicity + 0.03 * u
        dust_fraction = 0.0
        matter_fraction = 0.0
        radiation = 0.25 + 0.55 * u
    elif stage_index == 3:
        density = 0.70 - 0.30 * u
        temperature = 1.0 - 0.45 * u
        star_mass = 1.0 - 0.45 * u
        heavy_elements = 0.03 + (0.62 * u if cfg.get("enable_supernova_enrichment", True) else 0.0)
        metallicity = heavy_elements
        dust_fraction = 0.03 * u
        matter_fraction = 0.0
        radiation = 1.0 - 0.25 * u
    elif stage_index == 4:
        density = 0.45
        temperature = 0.42 - 0.22 * u
        star_mass = 0.40
        heavy_elements = 0.65 if cfg.get("enable_supernova_enrichment", True) else 0.04
        metallicity = heavy_elements
        dust_fraction = (0.08 + 0.62 * u) if cfg.get("enable_dust_condensation", True) else 0.02
        matter_fraction = 0.12 * u
        radiation = 0.35
    else:
        density = 0.38
        temperature = 0.20
        star_mass = 0.35
        heavy_elements = 0.65 if cfg.get("enable_supernova_enrichment", True) else 0.04
        metallicity = heavy_elements
        dust_fraction = 0.70 if cfg.get("enable_dust_condensation", True) else 0.02
        matter_fraction = (0.12 + 0.78 * u) if cfg.get("enable_planetesimal_growth", True) else 0.08
        radiation = 0.22

    formation_probability = np.clip(
        0.18 * density
        + 0.22 * metallicity
        + 0.25 * dust_fraction
        + 0.35 * matter_fraction,
        0.0,
        1.0,
    )
    return {
        "density": float(density),
        "temperature": float(temperature),
        "metallicity": float(metallicity),
        "star_mass": float(star_mass),
        "heavy_elements": float(heavy_elements),
        "dust_fraction": float(dust_fraction),
        "matter_fraction": float(matter_fraction),
        "radiation": float(radiation),
        "formation_probability": float(formation_probability),
    }


def positions_for_frame(base_gas, base_dust, frame, cfg):
    stage, u, idx = make_stage(frame, cfg)
    cloud_r = cfg.get("initial_cloud_radius", 3.8)
    collapse_r = cfg.get("collapse_radius", 0.55)

    if idx == 0:
        scale = 1.00 - 0.10 * u
        gas = rotate(base_gas * scale, 0.08 * u)
        dust = np.empty((0, 2))
        star_radius = 0.0
        ejecta_radius = 0.0
    elif idx == 1:
        scale = 0.90 - 0.72 * u
        gas = rotate(base_gas * scale, 0.45 * u)
        dust = np.empty((0, 2))
        star_radius = 0.08 + 0.25 * u
        ejecta_radius = 0.0
    elif idx == 2:
        scale = 0.18 + 0.05 * np.sin(6 * np.pi * u)
        gas = rotate(base_gas * scale, 1.0 + 0.7 * u)
        dust = np.empty((0, 2))
        star_radius = 0.35 + 0.10 * u
        ejecta_radius = 0.0
    elif idx == 3:
        # supernova shell expands
        shell_scale = 0.25 + 0.95 * u
        gas = rotate(base_gas * shell_scale, 1.7 + 0.5 * u)
        dust = np.empty((0, 2))
        star_radius = 0.45 * (1 - u)
        ejecta_radius = 0.4 + 2.4 * u
    elif idx == 4:
        # dust appears in enriched shell and cools inward
        gas = rotate(base_gas * (1.15 - 0.25 * u), 2.0)
        dust = rotate(base_dust * (1.60 - 0.55 * u), 0.8 * u)
        star_radius = 0.12
        ejecta_radius = 2.8 - 0.4 * u
    else:
        gas = rotate(base_gas * 0.85, 2.2 + 0.6 * u)
        dust = rotate(base_dust * (1.05 - 0.70 * u), 1.4 * u)
        star_radius = 0.12
        ejecta_radius = 1.6 - 0.8 * u

    state = causal_state(idx, u, cfg)
    return {
        "stage": stage,
        "stage_index": idx,
        "u": u,
        "gas_positions": gas,
        "dust_positions": dust,
        "star_radius": star_radius,
        "ejecta_radius": ejecta_radius,
        **state,
    }


def simulate_gas_to_matter(cfg):
    rng = np.random.default_rng(cfg.get("seed", 42))
    n_gas = int(cfg.get("n_gas", 260))
    n_dust = int(cfg.get("n_dust", 90))
    base_gas = initial_gas_positions(n_gas, cfg.get("initial_cloud_radius", 3.8), rng)
    base_dust = initial_gas_positions(n_dust, 2.2, rng)

    frames = []
    rows = []
    for frame in range(total_frames(cfg)):
        f = positions_for_frame(base_gas, base_dust, frame, cfg)
        f["frame"] = frame
        f["time_proxy"] = frame / 10.0
        frames.append(f)
        rows.append({
            "frame": frame,
            "time_proxy": frame / 10.0,
            "stage": f["stage"],
            "density": f["density"],
            "temperature": f["temperature"],
            "metallicity": f["metallicity"],
            "star_mass": f["star_mass"],
            "heavy_elements": f["heavy_elements"],
            "dust_fraction": f["dust_fraction"],
            "matter_fraction": f["matter_fraction"],
            "radiation": f["radiation"],
            "formation_probability": f["formation_probability"],
        })
    return frames, pd.DataFrame(rows)


def run_counterfactuals(base_cfg):
    scenarios = {
        "factual": {},
        "do_no_supernova_enrichment": {"enable_supernova_enrichment": False},
        "do_no_dust_condensation": {"enable_dust_condensation": False},
        "do_no_planetesimal_growth": {"enable_planetesimal_growth": False},
        "do_low_initial_metallicity": {"metallicity_initial": 0.0},
        "do_high_density": {"density_scale": 1.8},
    }

    rows = []
    for name, changes in scenarios.items():
        cfg = dict(base_cfg)
        cfg.update(changes)
        _, df = simulate_gas_to_matter(cfg)
        rows.append({
            "scenario": name,
            "max_formation_probability": float(df["formation_probability"].max()),
            "final_formation_probability": float(df["formation_probability"].iloc[-1]),
            "final_metallicity": float(df["metallicity"].iloc[-1]),
            "final_dust_fraction": float(df["dust_fraction"].iloc[-1]),
            "final_matter_fraction": float(df["matter_fraction"].iloc[-1]),
            "max_radiation": float(df["radiation"].max()),
        })
    return pd.DataFrame(rows)
