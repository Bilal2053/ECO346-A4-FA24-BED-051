"""
Shared data loaders and the core district table for ECO346 Assignment 4.

Every file is read DIRECTLY from the course GitHub repository (no local copies).
CSVs with pandas over HTTPS; the district GeoPackage through GDAL's /vsicurl/.

Food insecurity: a household is food insecure if fies_raw >= 4 (of 8 FIES items).
Households with a missing fies_raw are dropped from every share.
District share is survey-weighted with hhweight.

Focus district (reg. FA24-BED-051): N = 51,
k = ((51 - 1) mod 126) + 1 = 51  ->  51st row of pslm2019_district_codes.csv
= Layyah (dist_code 219).
"""

import geopandas as gpd
import pandas as pd

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"

FOCUS_DIST_CODE = 219
FOCUS_NAME = "Layyah"
FIES_CUTOFF = 4
SMALL_SAMPLE = 50

# Equal-area projection for Pakistan: Lambert Azimuthal Equal-Area centred on the
# country (30 N, 69 E). Stated on every map.
CRS_LAEA_PK = "+proj=laea +lat_0=30 +lon_0=69 +datum=WGS84 +units=m +no_defs"
PROJ_NAME = "Lambert Azimuthal Equal-Area (centred 30\u00b0N, 69\u00b0E)"

PROV_LABELS = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)",
               3: "Sindh", 4: "Balochistan"}


def load_hh():
    """PSLM 2019-20 household subset."""
    return pd.read_csv(BASE + "pslm_hh_subset.csv")


def load_codes():
    """The 126 PSLM district codes, in order (dist_code, pslm_name, n_households)."""
    return pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")


def load_map():
    """Pakistan district map (133 units) matched to PSLM 2019-20, EPSG:4326."""
    return gpd.read_file("/vsicurl/" + BASE + "geo/pak_districts_pslm2019.gpkg")


def district_table():
    """
    One row per PSLM district: survey-weighted food-insecure share (%),
    household count (all rows in the file, = codes.n_households), and the
    effective sample used for the share (valid fies_raw only).
    """
    hh = load_hh()
    codes = load_codes()

    valid = hh.dropna(subset=["fies_raw"]).copy()
    valid["insecure"] = (valid["fies_raw"] >= FIES_CUTOFF).astype(float)

    grp = valid.groupby("dist_code")
    num = grp.apply(lambda d: (d["hhweight"] * d["insecure"]).sum(),
                    include_groups=False)
    den = grp.apply(lambda d: d["hhweight"].sum(), include_groups=False)
    share = (num / den * 100.0).rename("share")
    n_valid = grp.size().rename("n_valid")

    # codes.n_households is the household count in the file (all rows per
    # district); verified identical to hh.groupby('dist_code').size().
    out = (codes.set_index("dist_code")
           .join(share).join(n_valid)
           .reset_index())
    return out
