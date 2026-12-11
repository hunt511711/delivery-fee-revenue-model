"""Charts for the README. Run after run_model.py."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter, PercentFormatter
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, IMG = ROOT / "output", ROOT / "images"
INK, INK2, GRID, GRAY = "#191919", "#666666", "#e6e6e6", "#9c9c9c"
BLUE, ORANGE, GREEN = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "text.parse_math": False})
K = FuncFormatter(lambda v, _: f"${v / 1000:,.0f}k")


def scenarios() -> None:
    s = pd.read_csv(OUT / "scenarios.csv")
    pols = s.policy.unique()
    resp = ["No change", "Expected", "Strong"]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    width, gap = 0.26, 0.04
    for i, pol in enumerate(pols):
        for j, r in enumerate(resp):
            row = s[(s.policy == pol) & (s.response == r)].iloc[0]
            x = i + (j - 1) * (width + gap)
            ax.bar(x, row.fee_revenue, width, color=BLUE, label="Fee revenue" if i == j == 0 else None)
            ax.bar(x, row.stop_cost_saved, width, bottom=row.fee_revenue, color=GREEN,
                   label="Delivery cost saved" if i == j == 0 else None, edgecolor="white", lw=1.5)
            ax.text(x, row.total_benefit + 12000, f"${row.total_benefit / 1000:,.0f}k", ha="center", fontsize=8, color=INK)
            ax.text(x, -38000, r, ha="center", fontsize=8, color=INK2)
    ax.set_xticks(range(len(pols)))
    ax.set_xticklabels(pols)
    ax.tick_params(axis="x", pad=18, length=0)
    ax.yaxis.set_major_formatter(K)
    ax.set_ylim(0, 1_050_000)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper left", ncol=2)
    ax.set_title("Fee revenue falls when stores change how they order, but saved stops make up most of it",
                 loc="left", color=INK)
    fig.tight_layout()
    fig.savefig(IMG / "scenarios.png", dpi=150)
    plt.close(fig)


def burden() -> None:
    b = pd.read_csv(OUT / "fee_by_store_size.csv")
    bands = list(dict.fromkeys(b.band))
    pols = list(dict.fromkeys(b.policy))
    colors = [BLUE, ORANGE, "#6a4ce2"]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    w = 0.26
    for k, (pol, c) in enumerate(zip(pols, colors)):
        v = b[b.policy == pol].set_index("band").loc[bands, "fee_pct_of_purchases"]
        xs = np.arange(len(bands)) + (k - 1) * (w + 0.02)
        ax.bar(xs, v, w, color=c, label=pol)
    ax.set_xticks(range(len(bands)))
    ax.set_xticklabels([f"{x}\n({int(b[(b.band == x)].stores.iloc[0])} stores)" for x in bands])
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=1))
    ax.set_ylabel("Fees as a share of purchases")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False)
    ax.set_title("Small stores carry the fee: annual purchases under $100k", loc="left", color=INK)
    fig.tight_layout()
    fig.savefig(IMG / "fee_burden.png", dpi=150)
    plt.close(fig)


def sensitivity() -> None:
    g = pd.read_csv(OUT / "sensitivity.csv")
    t = g.pivot(index="min_order", columns="small_order_fee", values="total_benefit")
    hot = g.pivot(index="min_order", columns="small_order_fee", values="stores_over_2pct")
    cmap = LinearSegmentedColormap.from_list("blues", ["#e8f1fc", "#257de0", "#0b3d78"])
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    im = ax.imshow(t.values, cmap=cmap, aspect="auto")
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = t.values[i, j]
            dark = v > t.values.min() + 0.55 * (t.values.max() - t.values.min())
            ax.text(j, i, f"${v / 1000:,.0f}k\n{int(hot.values[i, j])} stores", ha="center", va="center",
                    fontsize=8, color="white" if dark else INK)
    ax.set_xticks(range(t.shape[1]), [f"${c}" for c in t.columns])
    ax.set_yticks(range(t.shape[0]), [f"${r:,}" for r in t.index])
    ax.set_xlabel("Small-order fee")
    ax.set_ylabel("Minimum order")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("Expected total benefit, and stores paying over 2% of purchases", loc="left", color=INK)
    fig.tight_layout()
    fig.savefig(IMG / "sensitivity.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    scenarios(); burden(); sensitivity()
    print("charts written to images/")
