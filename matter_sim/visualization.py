from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation


def save_timeline(df, output="results/gas_to_matter_timeline.png"):
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(9, 9), sharex=True)
    t = df["time_proxy"]

    axes[0].plot(t, df["density"], label="density")
    axes[0].plot(t, df["temperature"], label="temperature")
    axes[0].plot(t, df["radiation"], label="radiation")
    axes[0].legend()
    axes[0].set_ylabel("0-1")

    axes[1].plot(t, df["metallicity"], label="metallicity")
    axes[1].plot(t, df["heavy_elements"], label="heavy elements")
    axes[1].plot(t, df["dust_fraction"], label="dust fraction")
    axes[1].legend()
    axes[1].set_ylabel("0-1")

    axes[2].plot(t, df["matter_fraction"], label="matter fraction")
    axes[2].plot(t, df["formation_probability"], label="formation probability")
    axes[2].legend()
    axes[2].set_ylabel("0-1")
    axes[2].set_xlabel("time proxy")

    fig.suptitle("Gas cloud to matter formation timeline")
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)


def animate_gas_to_matter(frames, df, output="results/gas_to_matter_formation.gif", fps=3):
    Path(output).parent.mkdir(parents=True, exist_ok=True)

    fig = plt.figure(figsize=(8, 4.5))
    gs = fig.add_gridspec(2, 2, height_ratios=[2.0, 1.0])
    ax_scene = fig.add_subplot(gs[0, 0])
    ax_state = fig.add_subplot(gs[0, 1])
    ax_time = fig.add_subplot(gs[1, :])

    ax_scene.set_xlim(-4.1, 4.1)
    ax_scene.set_ylim(-4.1, 4.1)
    ax_scene.set_aspect("equal")
    ax_scene.set_xlabel("x")
    ax_scene.set_ylabel("y")

    gas_scatter = ax_scene.scatter([], [], s=10, c="lightblue", alpha=0.55, label="gas H/He")
    dust_scatter = ax_scene.scatter([], [], s=24, c="orange", alpha=0.8, label="dust / metals")
    matter_scatter = ax_scene.scatter([], [], s=80, c="brown", alpha=0.85, label="planetesimal / matter")
    star_patch = plt.Circle((0, 0), 0.0, color="yellow", alpha=0.8)
    ejecta_ring = plt.Circle((0, 0), 0.0, fill=False, color="red", linewidth=2, alpha=0.0)
    ax_scene.add_patch(star_patch)
    ax_scene.add_patch(ejecta_ring)
    ax_scene.legend(loc="upper right", fontsize=8)

    names = [
        "density",
        "temperature",
        "metallicity",
        "dust",
        "matter",
        "formation"
    ]
    bars = ax_state.barh(names, np.zeros(len(names)))
    ax_state.set_xlim(0, 1.05)
    ax_state.set_title("Causal state")

    t = df["time_proxy"].to_numpy()
    ax_time.plot(t, df["density"], label="density")
    ax_time.plot(t, df["metallicity"], label="metallicity")
    ax_time.plot(t, df["dust_fraction"], label="dust")
    ax_time.plot(t, df["matter_fraction"], label="matter")
    ax_time.plot(t, df["formation_probability"], label="formation")
    marker, = ax_time.plot([], [], marker="o", markersize=8, color="black")
    ax_time.set_ylim(0, 1.08)
    ax_time.set_xlabel("time proxy")
    ax_time.set_title("Gas cloud → star → enrichment → dust → matter")
    ax_time.legend(loc="upper left", ncol=3)

    def update(i):
        f = frames[i]
        gas = f["gas_positions"]
        dust = f["dust_positions"]

        gas_scatter.set_offsets(gas)

        if len(dust) > 0:
            dust_scatter.set_offsets(dust)
        else:
            dust_scatter.set_offsets(np.empty((0, 2)))

        # matter clumps appear only in final stage
        if f["matter_fraction"] > 0.15:
            n_matter = max(1, int(8 * f["matter_fraction"]))
            angles = np.linspace(0, 2*np.pi, n_matter, endpoint=False)
            rad = 0.35 * (1.2 - f["matter_fraction"])
            matter = np.column_stack([rad*np.cos(angles), rad*np.sin(angles)])
            matter_scatter.set_offsets(matter)
            matter_scatter.set_sizes(np.ones(n_matter) * (60 + 180 * f["matter_fraction"]))
        else:
            matter_scatter.set_offsets(np.empty((0, 2)))

        star_patch.set_radius(f["star_radius"])
        star_patch.set_alpha(min(0.9, 0.15 + f["star_mass"]))

        ejecta_ring.set_radius(f["ejecta_radius"])
        ejecta_ring.set_alpha(0.75 if f["ejecta_radius"] > 0.1 and f["stage_index"] in [3, 4] else 0.0)

        ax_scene.set_title(
            f"{f['stage']}\n"
            f"density={f['density']:.2f} | metals={f['metallicity']:.2f} | matter={f['matter_fraction']:.2f}"
        )

        values = [
            f["density"],
            f["temperature"],
            min(f["metallicity"], 1.0),
            f["dust_fraction"],
            f["matter_fraction"],
            f["formation_probability"],
        ]
        for b, v in zip(bars, values):
            b.set_width(v)

        ax_state.set_title(
            "Causal state\n"
            f"star={f['star_mass']:.2f} | radiation={f['radiation']:.2f}"
        )

        marker.set_data([f["time_proxy"]], [f["formation_probability"]])
        return gas_scatter, dust_scatter, matter_scatter, star_patch, ejecta_ring, marker, *bars

    anim = FuncAnimation(fig, update, frames=len(frames), interval=160, blit=False)
    anim.save(output, writer="pillow", fps=fps, dpi=45)
    plt.close(fig)


def plot_counterfactuals(cf, output="results/gas_to_matter_counterfactuals.png"):
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].bar(cf["scenario"], cf["final_formation_probability"])
    axes[0].set_ylabel("final formation probability")
    axes[0].tick_params(axis="x", rotation=35)

    axes[1].bar(cf["scenario"], cf["final_matter_fraction"])
    axes[1].set_ylabel("final matter fraction")
    axes[1].tick_params(axis="x", rotation=35)
    fig.suptitle("Counterfactual effects in gas-to-matter formation")
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)
