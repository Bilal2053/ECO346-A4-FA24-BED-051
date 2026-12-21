"""
Question 3 -- Province against district. [10]

Run:  python code/q3_province.py
Outputs: figures/q3_province_vs_district.svg
and prints the four provincial shares + a district the province average hides.
"""

import os

import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np

from common import (CRS_LAEA_PK, PROJ_NAME, PROV_LABELS, district_table,
                    load_hh, load_map)

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")
CMAP = "YlOrRd"
GRAY = "#d9d9d9"


def province_shares(prov_of_dist):
    """Weighted food-insecure share per pslm_prov, from the household file."""
    hh = load_hh().dropna(subset=["fies_raw"]).copy()
    hh["insecure"] = (hh["fies_raw"] >= 4).astype(float)
    hh["pslm_prov"] = hh["dist_code"].map(prov_of_dist)
    grp = hh.groupby("pslm_prov")
    num = grp.apply(lambda d: (d["hhweight"] * d["insecure"]).sum(),
                    include_groups=False)
    den = grp.apply(lambda d: d["hhweight"].sum(), include_groups=False)
    return (num / den * 100.0)


def main():
    g = load_map().to_crs(CRS_LAEA_PK)
    g = g.assign(dist_code=g["dist_code"].astype("Int64"))
    prov_of_dist = (g.dropna(subset=["dist_code"])
                    .set_index("dist_code")["pslm_prov"].to_dict())

    # ---- 3.1  four provincial shares ----------------------------------------
    ps = province_shares(prov_of_dist)
    print("[3.1] Weighted provincial food-insecure shares (%):")
    for code in sorted(ps.index):
        print(f"      {PROV_LABELS[int(code)]:26s}: {ps[code]:.1f}")

    # ---- district table + province average onto the map ---------------------
    tab = district_table()
    g = g.merge(tab[["dist_code", "share", "n_households", "pslm_name"]],
                on="dist_code", how="left")
    g["prov_share"] = g["pslm_prov"].map(ps)

    # a district the province average misrepresents (largest gap)
    v = g[g["share"].notna()].copy()
    v["gap"] = v["share"] - v["prov_share"]
    worst = v.reindex(v["gap"].abs().sort_values(ascending=False).index).iloc[0]
    print(f"\n[3.3] Largest district-vs-province gap: {worst['pslm_name'].title()}"
          f" (pslm_prov {int(worst['pslm_prov'])}) district share "
          f"{worst['share']:.1f}% vs province {worst['prov_share']:.1f}% "
          f"(gap {worst['gap']:+.1f} pp)")
    top5 = v.reindex(v["gap"].abs().sort_values(ascending=False).index).head(5)
    for _, r in top5.iterrows():
        print(f"        {r['pslm_name'].title():20s} {r['share']:5.1f}%  "
              f"prov {r['prov_share']:4.1f}%  gap {r['gap']:+.1f}")

    # ---- 3.2  province map beside district map, common scale ----------------
    valued = g[g["share"].notna()]
    nodata = g[g["share"].isna()]
    prov = (g[g["pslm_prov"].notna() & g["share"].notna()]
            .dissolve(by="pslm_prov"))
    prov["prov_share"] = prov.index.map(ps)

    vmin, vmax = 0.0, float(valued["share"].max())
    norm = mcolors.Normalize(vmin=vmin, vmax=vmax)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6.4))

    nodata.plot(ax=axes[0], color=GRAY, edgecolor="white", linewidth=0.2)
    valued.plot(ax=axes[0], column="share", cmap=CMAP, norm=norm,
                edgecolor="white", linewidth=0.2)
    axes[0].set_title("District share", fontsize=10)
    axes[0].axis("off")

    nodata.plot(ax=axes[1], color=GRAY, edgecolor="white", linewidth=0.2)
    prov.plot(ax=axes[1], column="prov_share", cmap=CMAP, norm=norm,
              edgecolor="white", linewidth=0.6)
    axes[1].set_title("Province share (PSLM provinces)", fontsize=10)
    axes[1].axis("off")

    sm = plt.cm.ScalarMappable(cmap=CMAP, norm=norm)
    cbar = fig.colorbar(sm, ax=axes, shrink=0.55, orientation="vertical",
                        pad=0.01)
    cbar.set_label("Food-insecure households, FIES \u2265 4 (%)")
    fig.suptitle(
        "Food insecurity by district vs by province, Pakistan, PSLM 2019\u201320\n"
        f"Projection: {PROJ_NAME}. Common colour scale. Gray = not surveyed.",
        fontsize=11)

    out = os.path.join(FIG_DIR, "q3_province_vs_district.svg")
    fig.savefig(out, format="svg", bbox_inches="tight")
    print(f"\n[3.2] Saved map -> {os.path.normpath(out)}")
    plt.close(fig)


if __name__ == "__main__":
    main()
