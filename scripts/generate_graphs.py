#!/usr/bin/env python3
"""
Generate publication-quality, labelled benchmark graphs from measured CSV data
for Case Study 61: Range Sum Query Engine.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
CSV_PATH = os.path.join(PROJECT_ROOT, "benchmarks", "benchmark-results.csv")
GRAPHS_DIR = os.path.join(PROJECT_ROOT, "benchmarks", "graphs")

PALETTE = {
    "Prefix Sum": "#D9534F",      # Red-coral
    "Fenwick Tree": "#1B9E77",    # Teal-green
    "Segment Tree": "#2B5B84",    # Deep steel blue
}

MARKERS = {
    "Prefix Sum": "o",
    "Fenwick Tree": "s",
    "Segment Tree": "^",
}

ALGO_ORDER = ["Prefix Sum", "Segment Tree", "Fenwick Tree"]


def setup_style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.labelweight": "bold",
        "legend.fontsize": 9,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "axes.grid": True,
        "grid.linestyle": "--",
        "grid.alpha": 0.35,
        "figure.dpi": 300,
    })


def format_size_ticks(ax):
    ax.set_xscale("log")
    sizes = [1000, 5000, 10000, 50000, 100000, 500000]
    labels = ["1k", "5k", "10k", "50k", "100k", "500k"]
    ax.set_xticks(sizes)
    ax.set_xticklabels(labels)
    ax.xaxis.set_minor_formatter(ticker.NullFormatter())


def plot_1_workload_scaling_panels(df):
    """3-panel log-scale scaling chart for Query-Heavy, Balanced, and Update-Heavy workloads."""
    workloads = [
        ("Query-Heavy (90Q/10U)", "Query-Heavy (90% Q / 10% U)"),
        ("Balanced (50Q/50U)", "Balanced (50% Q / 50% U)"),
        ("Update-Heavy (10Q/90U)", "Update-Heavy (10% Q / 90% U)"),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.6), sharey=True)
    for ax, (w_key, w_title) in zip(axes, workloads):
        sub = df[df["Workload"] == w_key]
        for algo in ALGO_ORDER:
            adf = sub[sub["Algorithm"] == algo].sort_values("Dataset_Size")
            ax.plot(
                adf["Dataset_Size"],
                adf["Mixed_Workload_Time_ms"],
                marker=MARKERS[algo],
                color=PALETTE[algo],
                linewidth=2.2,
                markersize=6,
                label=algo,
            )
            # Annotate final n=500,000 point cleanly
            last_x = adf["Dataset_Size"].iloc[-1]
            last_y = adf["Mixed_Workload_Time_ms"].iloc[-1]
            offset_y = 7 if algo != "Fenwick Tree" else -16
            ax.annotate(
                f"{last_y:.2f} ms" if last_y < 10 else f"{last_y:.1f} ms",
                xy=(last_x, last_y),
                xytext=(-2, offset_y),
                textcoords="offset points",
                ha="right",
                fontsize=8,
                fontweight="bold",
                color=PALETTE[algo],
            )
        ax.set_title(w_title)
        ax.set_xlabel("Dataset Size (n elements)")
        ax.set_yscale("log")
        format_size_ticks(ax)
        ax.set_ylim(0.05, 3500)

    axes[0].set_ylabel("Median Mixed Workload Time (ms, log scale)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 0.99), frameon=True)
    fig.suptitle(
        "Mixed Workload Runtime Scaling Across Dataset Sizes (10,000 Operations per Run)",
        fontsize=13,
        fontweight="bold",
        y=1.06,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    out = os.path.join(GRAPHS_DIR, "graph1_workload_scaling_comparison.png")
    fig.savefig(out, bbox_inches="tight", dpi=300)
    plt.close(fig)


def plot_2_workload_bars_500k(df):
    """Grouped bar chart comparing all algorithms at n = 500,000 across the three workloads."""
    sub = df[df["Dataset_Size"] == 500000].copy()
    workloads = ["Query-Heavy (90Q/10U)", "Balanced (50Q/50U)", "Update-Heavy (10Q/90U)"]
    short_labels = ["Query-Heavy\n(90% Q / 10% U)", "Balanced\n(50% Q / 50% U)", "Update-Heavy\n(10% Q / 90% U)"]

    x = np.arange(len(workloads))
    width = 0.25

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    for i, algo in enumerate(ALGO_ORDER):
        vals = [
            sub[(sub["Workload"] == w) & (sub["Algorithm"] == algo)]["Mixed_Workload_Time_ms"].values[0]
            for w in workloads
        ]
        bars = ax.bar(x + (i - 1) * width, vals, width, label=algo, color=PALETTE[algo], edgecolor="black", linewidth=0.5)
        for bar, v in zip(bars, vals):
            lbl = f"{v:.2f} ms" if v < 10 else f"{v:.1f} ms"
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                v * 1.15,
                lbl,
                ha="center",
                va="bottom",
                fontsize=8,
                fontweight="bold",
                color=PALETTE[algo],
            )

    ax.set_yscale("log")
    ax.set_ylim(0.1, 4500)
    ax.set_xticks(x)
    ax.set_xticklabels(short_labels)
    ax.set_ylabel("Median Mixed Workload Time (ms, log scale)")
    ax.set_xlabel("Workload Profile (10,000 Total Operations)")
    ax.set_title("Runtime Comparison at Maximum Dataset Size (n = 500,000 Readings)")
    ax.legend(loc="upper left", frameon=True)
    fig.tight_layout()
    out = os.path.join(GRAPHS_DIR, "graph2_workload_comparison_500k.png")
    fig.savefig(out, bbox_inches="tight", dpi=300)
    plt.close(fig)


def plot_3_fenwick_vs_segment(df):
    """Linear-scale zoomed comparison between Fenwick Tree and Segment Tree."""
    workloads = [
        ("Query-Heavy (90Q/10U)", "Query-Heavy (90Q/10U)"),
        ("Balanced (50Q/50U)", "Balanced (50Q/50U)"),
        ("Update-Heavy (10Q/90U)", "Update-Heavy (10Q/90U)"),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    linestyles = {"Query-Heavy (90Q/10U)": "-", "Balanced (50Q/50U)": "--", "Update-Heavy (10Q/90U)": ":"}

    for algo in ["Segment Tree", "Fenwick Tree"]:
        for w_key, w_short in workloads:
            sub = df[(df["Algorithm"] == algo) & (df["Workload"] == w_key)].sort_values("Dataset_Size")
            ax.plot(
                sub["Dataset_Size"],
                sub["Mixed_Workload_Time_ms"],
                marker=MARKERS[algo],
                linestyle=linestyles[w_key],
                color=PALETTE[algo],
                linewidth=2.0,
                markersize=5.5,
                label=f"{algo} — {w_short}",
            )

    format_size_ticks(ax)
    ax.set_ylim(0, 2.2)
    ax.set_xlabel("Dataset Size (n elements, log-spaced ticks)")
    ax.set_ylabel("Median Mixed Workload Time (ms, linear scale)")
    ax.set_title("Dynamic Data Structures Zoom-In: Fenwick Tree vs. Segment Tree (10,000 Ops)")
    ax.legend(loc="upper left", ncol=2, fontsize=8.5, frameon=True)
    fig.tight_layout()
    out = os.path.join(GRAPHS_DIR, "graph3_fenwick_vs_segment_zoom.png")
    fig.savefig(out, bbox_inches="tight", dpi=300)
    plt.close(fig)


def plot_4_preprocessing_and_memory(df):
    """Two-panel chart: Preprocessing Time (left) and Auxiliary Structure Memory (right)."""
    # Average preprocessing across the 3 workloads at each n (or take median)
    prep = df.groupby(["Dataset_Size", "Algorithm"], as_index=False).agg({
        "Preprocessing_Time_ms": "median",
        "Aux_Structure_Bytes": "first",
    })

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8))

    for algo in ALGO_ORDER:
        adf = prep[prep["Algorithm"] == algo].sort_values("Dataset_Size")
        ax1.plot(
            adf["Dataset_Size"],
            adf["Preprocessing_Time_ms"],
            marker=MARKERS[algo],
            color=PALETTE[algo],
            linewidth=2.2,
            markersize=6,
            label=algo,
        )
        mem_mb = adf["Aux_Structure_Bytes"] / (1024.0 * 1024.0)
        linestyle = "--" if algo == "Prefix Sum" else "-"
        ax2.plot(
            adf["Dataset_Size"],
            mem_mb,
            marker=MARKERS[algo],
            linestyle=linestyle,
            color=PALETTE[algo],
            linewidth=2.2,
            markersize=6,
            label=f"{algo} ({'4n' if algo == 'Segment Tree' else 'n+1'} longs)",
        )

    ax1.set_title("Preprocessing / Construction Time vs. Dataset Size")
    ax1.set_xlabel("Dataset Size (n elements)")
    ax1.set_ylabel("Median Build Time (ms)")
    format_size_ticks(ax1)
    ax1.legend(loc="upper left", frameon=True)

    ax2.set_title("Auxiliary Structure Memory Footprint vs. Dataset Size")
    ax2.set_xlabel("Dataset Size (n elements)")
    ax2.set_ylabel("Auxiliary Array Memory (MB)")
    format_size_ticks(ax2)
    ax2.legend(loc="upper left", frameon=True)

    # Annotate memory at 500k
    ax2.annotate("15.26 MB (4n)", xy=(500000, 15.2588), xytext=(-10, -14),
                 textcoords="offset points", ha="right", fontsize=8.5,
                 fontweight="bold", color=PALETTE["Segment Tree"])
    ax2.annotate("3.81 MB (n+1)", xy=(500000, 3.8147), xytext=(-10, 8),
                 textcoords="offset points", ha="right", fontsize=8.5,
                 fontweight="bold", color=PALETTE["Fenwick Tree"])

    fig.tight_layout()
    out = os.path.join(GRAPHS_DIR, "graph4_preprocessing_and_memory.png")
    fig.savefig(out, bbox_inches="tight", dpi=300)
    plt.close(fig)


def plot_5_query_vs_update_asymmetry(df):
    """Isolated Query vs Update time breakdown at n = 500,000 Balanced (5000 Q, 5000 U)."""
    sub = df[(df["Dataset_Size"] == 500000) & (df["Workload"] == "Balanced (50Q/50U)")].copy()
    x = np.arange(len(ALGO_ORDER))
    width = 0.34

    q_vals = [sub[sub["Algorithm"] == a]["Query_Time_ms"].values[0] for a in ALGO_ORDER]
    u_vals = [sub[sub["Algorithm"] == a]["Update_Time_ms"].values[0] for a in ALGO_ORDER]

    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    b1 = ax.bar(x - width / 2, q_vals, width, label="5,000 Range-Sum Queries", color="#4C72B0", edgecolor="black", linewidth=0.5)
    b2 = ax.bar(x + width / 2, u_vals, width, label="5,000 Point Updates", color="#DD8452", edgecolor="black", linewidth=0.5)

    for bar, v in zip(b1, q_vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v * 1.15, f"{v:.3f} ms",
                ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#2B4B7C")
    for bar, v in zip(b2, u_vals):
        lbl = f"{v:.3f} ms" if v < 10 else f"{v:.1f} ms"
        ax.text(bar.get_x() + bar.get_width() / 2, v * 1.15, lbl,
                ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#A85324")

    ax.set_yscale("log")
    ax.set_ylim(0.01, 3000)
    ax.set_xticks(x)
    ax.set_xticklabels(ALGO_ORDER)
    ax.set_ylabel("Isolated Operation Batch Time (ms, log scale)")
    ax.set_xlabel("Algorithm")
    ax.set_title("Query vs. Update Cost Asymmetry (n = 500,000, Balanced 5,000 Q / 5,000 U)")
    ax.legend(loc="upper right", frameon=True)
    fig.tight_layout()
    out = os.path.join(GRAPHS_DIR, "graph5_query_vs_update_asymmetry.png")
    fig.savefig(out, bbox_inches="tight", dpi=300)
    plt.close(fig)


def main():
    os.makedirs(GRAPHS_DIR, exist_ok=True)
    setup_style()
    df = pd.read_csv(CSV_PATH)
    plot_1_workload_scaling_panels(df)
    plot_2_workload_bars_500k(df)
    plot_3_fenwick_vs_segment(df)
    plot_4_preprocessing_and_memory(df)
    plot_5_query_vs_update_asymmetry(df)
    print(f"Generated 5 labelled benchmark graphs in {GRAPHS_DIR}")


if __name__ == "__main__":
    main()
