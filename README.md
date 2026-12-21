# ECO346 — Assignment 4 (Fall 2026)

**Data Visualization Techniques for Economists · Section A**

| | |
|---|---|
| **Name** | Muhammad Bilal |
| **Registration** | FA24-BED-051 |
| **Focus district** | **Layyah (dist_code 219)** — N = 51, k = ((51 − 1) mod 126) + 1 = **51** → 51st row of `pslm2019_district_codes.csv` |
| **Language** | Python (geopandas, mapclassify, matplotlib, pyproj) |

A household is **food insecure** if it reports **4 or more of the 8 FIES items**
(`fies_raw ≥ 4`). Households with a missing `fies_raw` are dropped from every
share. District and province shares are **survey-weighted** with `hhweight`.

All files are read **directly** from the course repository at run time
(`https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/`) — no local
copies. See [`code/common.py`](code/common.py). Maps use an equal-area
projection (**Lambert Azimuthal Equal-Area, centred 30°N 69°E**).

### Reproduce

```bash
pip install -r requirements.txt
python code/q1_shares.py     # Q1  + figures/district_shares.csv
python code/q2_classify.py   # Q2  + figures/q2_quantile_vs_fisherjenks.svg
python code/q3_province.py   # Q3  + figures/q3_province_vs_district.svg
python code/q4_focus.py      # Q4  (prints focus-district numbers)
python code/q5_redesign.py   # Q5  + figures/q5_redesign_ranked_intervals.svg
```

---

## Question 1 — District shares and the join [8]

**1.1** For each of the 126 PSLM districts I computed the survey-weighted
food-insecure share (`hhweight`) and the number of households in the file. The
full table is [`figures/district_shares.csv`](figures/district_shares.csv)
(`dist_code, pslm_name, n_households, share, n_valid`). Shares range from
**0.7%** to **58.8%**; household counts range **26–706** (total 19,556).

**1.2** Joined to the district map on `dist_code`:

- **Map units receiving a value: 126** (of 133; the other 7 are not-surveyed —
  Gilgit-Baltistan, Azad Jammu & Kashmir, and 5 Balochistan districts, all with
  no `dist_code`).
- **Districts with fewer than 50 households: 7** — Sherani (26), Duki (37),
  Shaheed Sikandarabad (37), Lasbela (43), Kohlu (44), Awaran (46), Gwadar (49).

---

## Question 2 — Two classifications, two stories [14]

**2.1** Same five-colour palette, two sets of breaks (upper edge of each class,
share of food-insecure households, %):

| Class | Quantile | Fisher–Jenks |
|---|---:|---:|
| 1 | ≤ 6.4 | ≤ 7.5 |
| 2 | ≤ 9.7 | ≤ 14.8 |
| 3 | ≤ 14.3 | ≤ 23.0 |
| 4 | ≤ 21.1 | ≤ 32.0 |
| 5 | ≤ 58.8 | ≤ 58.8 |

Map: [`figures/q2_quantile_vs_fisherjenks.svg`](figures/q2_quantile_vs_fisherjenks.svg)
— Gilgit-Baltistan, AJK and the 5 unsurveyed Balochistan districts in gray
("not surveyed"); the 7 districts with < 50 households marked with a dot.

> **Why the two maps differ, and which to publish (≤ 80 words).**
> The two maps use the same colours but different cut points. Quantile breaks
> force about 25 districts into each class, so the top class runs from 21% all the
> way to 59% and a quarter of the map looks dark even where insecurity is only
> moderate. Fisher–Jenks puts breaks at natural gaps, so its top class (32–59%)
> holds only the genuinely extreme districts. To show where food insecurity is
> truly severe, I would publish the Fisher–Jenks map.

---

## Question 3 — Province against district [10]

**3.1** Weighted provincial shares (districts grouped by `pslm_prov`; Islamabad
with Punjab):

| Province | Food-insecure share (%) |
|---|---:|
| Khyber Pakhtunkhwa | 9.0 |
| Punjab (incl. Islamabad) | 12.7 |
| Sindh | 13.8 |
| Balochistan | 20.9 |

**3.2** Map: [`figures/q3_province_vs_district.svg`](figures/q3_province_vs_district.svg)
— province map beside the district map on one common colour scale.

> **What the province map hides (≤ 80 words).**
> The province map gives each province one colour, so it hides the wide spread
> between districts inside a province. Balochistan averages 20.9%, but that single
> colour buries Awaran at 58.8% and calmer districts near 5%. Punjab looks
> moderate at 12.7%, yet Layyah sits at 41%. A reader sees four smooth blocks and
> misses the local hotspots, which is exactly where food aid would need to go.

---

## Question 4 — Your focus district: Layyah (219) [8]

**4.1**

| | |
|---|---|
| Weighted food-insecure share | **41.0%** |
| Households in the file | **80** |
| Class — Quantile scheme (1 = lowest) | **5 of 5** |
| Class — Fisher–Jenks scheme (1 = lowest) | **5 of 5** |

> **Is its estimate reliable enough, and what should a reader be told (≤ 80 words).**
> Layyah has 80 households, above the 50 cut-off, so it is reliable enough to be
> coloured like every other district. But 80 is still a small sample: its 41%
> share carries a 95% confidence interval of about 30–52% (±11 points), wide
> enough to span two classes. A reader should be told the point estimate is
> uncertain, that Layyah could sit in class 4 or 5, and not read 41% as exact.

---

## Question 5 — Critique and redesign [10]

**Three weaknesses of the Question-2 quantile map (Chapter-7 checklist):**

1. **Classification.** Quantile breaks are equal-count and arbitrary: the top
   class spans 21–59%, lumping a 22% district with Awaran at 59%, so the map
   hides real magnitudes and the long upper tail.
2. **Sample size / uncertainty.** 7 districts have < 50 households and many others
   only ~80 (Layyah's 95% CI is ±11 pp), yet every district is coloured as
   confidently as a 700-household one. No uncertainty is shown.
3. **Area ≠ people.** Huge, near-empty Balochistan districts dominate the map's
   ink while holding few households, so land area outweighs population.

**Redesign** (fixes #1 and #2, the most serious):
[`figures/q5_redesign_ranked_intervals.svg`](figures/q5_redesign_ranked_intervals.svg)
— all 126 districts ranked by share, each a point with an approximate 95% CI,
districts with < 50 households flagged red, Layyah highlighted.

> **What the redesign shows that the original hides, and what it gives up (≤ 150 words).**
> My redesign ranks all 126 districts by their food-insecure share and draws each
> as a point with an approximate 95% confidence interval, colouring districts with
> fewer than 50 households in red. It shows three things the quantile map hides.
> First, the real magnitudes: shares run continuously from under 1% to 59%, and
> the gaps between districts are visible instead of being flattened into five
> classes. Second, uncertainty: each interval shows how precise the estimate is.
> Third, the link to sample size: Awaran, the most food-insecure district on the
> map, is also a tiny, unreliable sample with a very wide interval, so the
> scariest colour is the least trustworthy. What it gives up is geography. The
> reader can no longer see where districts are or spot spatial clusters, so the
> redesign answers "how high and how sure?" but not "where?".

---

### Notes on method
- Food-insecure share per district = Σ(`hhweight` × 1[`fies_raw` ≥ 4]) / Σ(`hhweight`),
  over households with a valid `fies_raw`.
- "Number of households" is the row count per district in the file (equals the
  `n_households` column of `pslm2019_district_codes.csv`).
- Provinces use `pslm_prov` (Islamabad grouped with Punjab); provincial shares are
  weighted from the household file.
- Figures are vector **SVG** in `figures/`; the district table is a **CSV** there.
