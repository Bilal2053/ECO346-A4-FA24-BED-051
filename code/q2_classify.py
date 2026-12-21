"""
Question 2 -- Two classifications, two stories. [14]

Run:  python code/q2_classify.py
Outputs: figures/q2_quantile_vs_fisherjenks.svg
and prints the break values for both schemes.
"""

import os

import mapclassify
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from common import (CRS_LAEA_PK, PROJ_NAME, SMALL_SAMPLE, district_table,
                    load_map)

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")
CMAP = plt.cm.YlOrRd
COLORS = [CMAP(x) for x in np.linspace(0.1, 0.95, 5)]   # one 5-class palette
GRAY = "#d9d9d9"


def class_colors(values, classifier):
    """Map each value to one of the 5 palette colours using the classifier."""
    cls = classifier.yb  # 0..4 class id per value
    return [COLORS[c] for c in cls], cls


def draw(ax, gdf, valued, nodata, small, classifier, title):
    nodata.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.2)
    cols, _ = class_colors(valued["share"].values, classifier)
    valued.plot(ax=ax, color=cols, edgecolor="white", linewidth=0.2)
    # mark small-sample districts with a dot at their centroid
    cent = small.geometry.representative_point()
    ax.scatter(cent.x, cent.y, s=12, c="black", marker="o", zorder=5,
               linewidths=0)
    ax.set_title(title, fontsize=10)
    ax.axis("off")


def legend_handles(bins, small_n):
    edges = [0] + list(np.round(bins, 1))
    hs = [Patch(facecolor=COLORS[i], edgecolor="white",
                label=f"{edges[i]:.1f}\u2013{edges[i+1]:.1f}%")
          for i in range(5)]
    hs.append(Patch(facecolor=GRAY, edgecolor="white", label="not surveyed"))
    hs.append(Line2D([0], [0], marker="o", color="none",
                     markerfacecolor="black", markersize=5,
                     label=f"< {SMALL_SAMPLE} households (n={small_n})"))
    return hs


def main():
    tab = district_table()
    shares = tab["share"].values

    q = mapclassify.Quantiles(shares, k=5)
    fj = mapclassify.FisherJenks(shares, k=5)
    print("[2.1] Break values (upper edge of each class), share of food-insecure (%):")
    print("      Quantile     :", [round(b, 1) for b in q.bins])
    print("      Fisher\u2013Jenks :", [round(b, 1) for b in fj.bins])

    g = load_map().to_crs(CRS_LAEA_PK)
    g = g.assign(dist_code=g["dist_code"].astype("Int64"))
    g = g.merge(tab[["dist_code", "share", "n_households", "pslm_name"]],
                on="dist_code", how="left")
    valued = g[g["share"].notna()].copy()
    nodata = g[g["share"].isna()].copy()
    small = valued[valued["n_households"] < SMALL_SAMPLE].copy()

    # recompute classifiers on the geo-ordered valued frame so colours align
    qv = mapclassify.Quantiles(valued["share"].values, k=5)
    fjv = mapclassify.FisherJenks(valued["share"].values, k=5)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6.4))
    draw(axes[0], g, valued, nodata, small, qv, "Quantile breaks (5 classes)")
    draw(axes[1], g, valued, nodata, small, fjv,
         "Fisher\u2013Jenks breaks (5 classes)")

    axes[0].legend(handles=legend_handles(q.bins, len(small)),
                   loc="lower left", fontsize=7, frameon=False,
                   title="Quantile classes")
    axes[1].legend(handles=legend_handles(fj.bins, len(small)),
                   loc="lower left", fontsize=7, frameon=False,
                   title="Fisher\u2013Jenks classes")

    fig.suptitle(
        "Food-insecure households by district, Pakistan, PSLM 2019\u201320\n"
        f"Share with FIES \u2265 4 (%). Projection: {PROJ_NAME}. "
        "Gray = not surveyed.", fontsize=11)
    fig.tight_layout()

    out = os.path.join(FIG_DIR, "q2_quantile_vs_fisherjenks.svg")
    fig.savefig(out, format="svg", bbox_inches="tight")
    print(f"\n[2.1] Saved map -> {os.path.normpath(out)}")
    plt.close(fig)


if __name__ == "__main__":
    main()
