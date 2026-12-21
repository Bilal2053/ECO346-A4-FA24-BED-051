"""
Question 5 -- Critique and redesign. [10]

The Question-2 quantile choropleth has three weaknesses (Chapter-7 checklist):
  1. Classification: quantile breaks force equal counts, so the top class
     (21.1-58.8%) lumps a 22% district with Awaran at 59% -- the map hides the
     real magnitudes and the long upper tail.
  2. Sample size / uncertainty: 7 districts have < 50 households and many others
     ~80 (Layyah's 95% CI is +/- 11 pp), yet every district is coloured as
     confidently as a 700-household one. The map shows no uncertainty.
  3. Area != people: huge, near-empty Balochistan districts dominate the ink
     while holding few households, so land area outweighs population.

Redesign (fixes #1 and #2, the most serious): a ranked dot-and-interval plot of
all 126 district shares with approximate 95% CIs, small-sample districts flagged.

Run:  python code/q5_redesign.py
Outputs: figures/q5_redesign_ranked_intervals.svg
"""

import math
import os

import matplotlib.pyplot as plt
import numpy as np

from common import FOCUS_DIST_CODE, FOCUS_NAME, SMALL_SAMPLE, district_table

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")


def main():
    tab = district_table().copy()
    p = tab["share"] / 100.0
    tab["se"] = np.sqrt(p * (1 - p) / tab["n_valid"]) * 100.0
    tab["lo"] = (tab["share"] - 1.96 * tab["se"]).clip(lower=0)
    tab["hi"] = (tab["share"] + 1.96 * tab["se"]).clip(upper=100)
    tab = tab.sort_values("share").reset_index(drop=True)
    tab["rank"] = range(1, len(tab) + 1)
    small = tab["n_households"] < SMALL_SAMPLE

    fig, ax = plt.subplots(figsize=(8.5, 13))
    # CI whiskers
    ax.hlines(tab["rank"], tab["lo"], tab["hi"], color="#cccccc",
              linewidth=0.8, zorder=1)
    # points: gray = ok sample, red = small sample
    ax.scatter(tab.loc[~small, "share"], tab.loc[~small, "rank"], s=14,
               color="#4d4d4d", zorder=2, label="\u2265 50 households")
    ax.scatter(tab.loc[small, "share"], tab.loc[small, "rank"], s=26,
               color="#d7301f", zorder=3,
               label=f"< {SMALL_SAMPLE} households (wide, unreliable)")

    # highlight the focus district
    f = tab[tab["dist_code"] == FOCUS_DIST_CODE].iloc[0]
    ax.annotate(f"{FOCUS_NAME} ({f['share']:.0f}%, n={int(f['n_households'])})",
                (f["share"], f["rank"]), xytext=(8, 0),
                textcoords="offset points", va="center", fontsize=8,
                color="#08519c", fontweight="bold")
    ax.scatter([f["share"]], [f["rank"]], s=40, facecolor="none",
               edgecolor="#08519c", linewidth=1.5, zorder=4)

    # label the few most food-insecure districts
    for _, r in tab.tail(4).iterrows():
        if r["dist_code"] != FOCUS_DIST_CODE:
            ax.annotate(r["pslm_name"].title(), (r["hi"], r["rank"]),
                        xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=7, color="#555555")

    ax.set_yticks([])
    ax.set_xlabel("Food-insecure households, FIES \u2265 4 (%)  "
                  "\u2014 point + approximate 95% CI")
    ax.set_ylabel(f"126 PSLM districts, ranked low \u2192 high")
    ax.set_title(
        "Redesign of the Question-2 quantile map:\n"
        "ranked district food-insecurity shares with uncertainty, "
        "PSLM 2019\u201320\nSource: PSLM 2019\u201320 household survey.",
        fontsize=11)
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.margins(y=0.01)
    ax.grid(axis="x", color="#eeeeee", linewidth=0.6)
    fig.tight_layout()

    out = os.path.join(FIG_DIR, "q5_redesign_ranked_intervals.svg")
    fig.savefig(out, format="svg", bbox_inches="tight")
    print(f"[5] Saved redesign -> {os.path.normpath(out)}")
    print(f"    Small-sample districts flagged: {int(small.sum())}")
    print(f"    Share range: {tab['share'].min():.1f}% to {tab['share'].max():.1f}%")
    plt.close(fig)


if __name__ == "__main__":
    main()
