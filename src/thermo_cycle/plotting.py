"""T-s diagrams and sweep plots (matplotlib, headless Agg backend)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .properties import dome_points


def plot_ts(states_in_order: list, path: str, title: str = "Rankine cycle T-s diagram") -> str:
    """Plot the saturation dome plus a cycle path through the given states."""
    sf, sg, ts = dome_points()
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(sf, ts, color="#7f7f7f", lw=1.2)
    ax.plot(sg, ts, color="#7f7f7f", lw=1.2)
    xs = [st.s for st in states_in_order] + [states_in_order[0].s]
    ys = [st.T_K for st in states_in_order] + [states_in_order[0].T_K]
    ax.plot(xs, ys, "-o", color="#1f77b4", lw=1.8, ms=5)
    for st in states_in_order:
        ax.annotate(st.label.split("-")[0], (st.s, st.T_K), textcoords="offset points",
                    xytext=(6, 6), fontsize=9)
    ax.set_xlabel("s (kJ/kg K)")
    ax.set_ylabel("T (K)")
    ax.set_title(title)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_sweep(rows: list[dict], param: str, path: str) -> str:
    """Plot thermal efficiency and turbine-exit quality against a swept parameter."""
    fig, ax1 = plt.subplots(figsize=(8, 5))
    xs = [r[param] for r in rows]
    ax1.plot(xs, [r["thermal_efficiency"] * 100 for r in rows], "-o", color="#1f77b4", label="efficiency %")
    ax1.set_xlabel(param); ax1.set_ylabel("thermal efficiency (%)", color="#1f77b4")
    ax2 = ax1.twinx()
    ax2.plot(xs, [r["turbine_exit_quality"] for r in rows], "-s", color="#d62728", label="exit quality")
    ax2.set_ylabel("turbine exit quality x", color="#d62728")
    ax1.set_title(f"Simple Rankine sweep: {param}")
    ax1.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
