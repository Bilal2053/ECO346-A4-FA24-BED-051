"""
Question 4 -- Your focus district (Layyah, dist_code 219). [8]

Run:  python code/q4_focus.py
Prints the focus district's share, household count, effective sample, and its
class (1 = lowest) under the quantile and Fisher-Jenks schemes.
"""

import mapclassify

from common import FOCUS_DIST_CODE, FOCUS_NAME, SMALL_SAMPLE, district_table


def main():
    tab = district_table()
    shares = tab["share"].values

    q = mapclassify.Quantiles(shares, k=5)
    fj = mapclassify.FisherJenks(shares, k=5)

    row = tab[tab["dist_code"] == FOCUS_DIST_CODE].iloc[0]
    share = row["share"]
    q_class = int(q.find_bin([share])[0]) + 1   # 1 = lowest
    fj_class = int(fj.find_bin([share])[0]) + 1

    print(f"[4.1] Focus district: {FOCUS_NAME} (dist_code {FOCUS_DIST_CODE})")
    print(f"      Weighted food-insecure share : {share:.1f}%")
    print(f"      Households in file           : {int(row['n_households'])}")
    print(f"      Effective sample (valid FIES): {int(row['n_valid'])}")
    print(f"      Class, Quantile scheme (1=lowest)     : {q_class} of 5")
    print(f"      Class, Fisher\u2013Jenks scheme (1=lowest): {fj_class} of 5")
    print(f"      Below the {SMALL_SAMPLE}-household flag? "
          f"{int(row['n_households']) < SMALL_SAMPLE}")

    # approximate 95% CI (normal approx on the share, effective sample)
    import math
    p = share / 100.0
    n = int(row["n_valid"])
    se = math.sqrt(p * (1 - p) / n) * 100.0
    print(f"      Approx 95% CI on the share   : "
          f"{share - 1.96*se:.1f}% to {share + 1.96*se:.1f}% "
          f"(\u00b1{1.96*se:.1f} pp)")


if __name__ == "__main__":
    main()
