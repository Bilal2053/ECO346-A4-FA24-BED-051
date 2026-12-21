"""
Question 1 -- District shares and the join. [8]

Run:  python code/q1_shares.py
Writes figures/district_shares.csv (reused by later questions) and prints the
reported numbers.
"""

import os

from common import SMALL_SAMPLE, district_table, load_map

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")


def main():
    tab = district_table()
    print(f"[1.1] PSLM districts: {len(tab)}")
    print(f"      Weighted food-insecure share computed for all "
          f"{tab['share'].notna().sum()} districts.")
    print(f"      Household counts range {int(tab['n_households'].min())}"
          f"\u2013{int(tab['n_households'].max())}; "
          f"total {int(tab['n_households'].sum())}.")

    # ---- 1.2  join to the district map on dist_code -------------------------
    g = load_map()
    g = g.assign(dist_code=g["dist_code"].astype("Int64"))
    joined = g.merge(tab[["dist_code", "share"]], on="dist_code", how="left")
    n_with_value = int(joined["share"].notna().sum())
    print(f"\n[1.2] Map units receiving a value (join on dist_code): "
          f"{n_with_value} of {len(g)}")

    n_small = int((tab["n_households"] < SMALL_SAMPLE).sum())
    small = tab[tab["n_households"] < SMALL_SAMPLE].sort_values("n_households")
    print(f"      Districts with fewer than {SMALL_SAMPLE} households: {n_small}")
    print("      " + ", ".join(f"{r.pslm_name} ({int(r.n_households)})"
                               for r in small.itertuples()))

    out = os.path.join(FIG_DIR, "district_shares.csv")
    tab.to_csv(out, index=False)
    print(f"\n[1.x] Saved district table -> {os.path.normpath(out)}")


if __name__ == "__main__":
    main()
