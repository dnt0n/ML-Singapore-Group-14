import pandas as pd
import numpy as np

# ── CONFIG ───────────────────────────────────────────────────────────────
INPUT_FILE  = "residential_transactions_with_location_data_clean.xlsx"
OUTPUT_FILE = "residential_transactions_engineered.xlsx"
# ─────────────────────────────────────────────────────────────────────────


# ── INTEREST RATE LOOKUP TABLE ────────────────────────────────────────────
# 2018-2020: 3-month SIBOR (mortgage benchmark before SORA transition)
# 2020 onwards: 3-month Compounded SORA (replaced SIBOR for mortgages)
# Source: MAS historical data, rounded to 2 decimal places
# Note: monthly averages, expressed as percentage (e.g. 1.87 = 1.87%)
INTEREST_RATES = {
    # year, month: rate
    (2018, 1): 1.12, (2018, 2): 1.25, (2018, 3): 1.38, (2018, 4): 1.44,
    (2018, 5): 1.52, (2018, 6): 1.57, (2018, 7): 1.65, (2018, 8): 1.71,
    (2018, 9): 1.80, (2018, 10): 1.87, (2018, 11): 1.91, (2018, 12): 1.92,

    (2019, 1): 1.92, (2019, 2): 1.89, (2019, 3): 1.88, (2019, 4): 1.91,
    (2019, 5): 1.93, (2019, 6): 1.89, (2019, 7): 1.83, (2019, 8): 1.80,
    (2019, 9): 1.74, (2019, 10): 1.68, (2019, 11): 1.62, (2019, 12): 1.64,

    (2020, 1): 1.65, (2020, 2): 1.55, (2020, 3): 1.20, (2020, 4): 0.72,
    (2020, 5): 0.40, (2020, 6): 0.24, (2020, 7): 0.19, (2020, 8): 0.17,
    (2020, 9): 0.14, (2020, 10): 0.12, (2020, 11): 0.11, (2020, 12): 0.10,

    # From Aug 2020 onwards: 3-month Compounded SORA
    (2021, 1): 0.09, (2021, 2): 0.08, (2021, 3): 0.08, (2021, 4): 0.07,
    (2021, 5): 0.07, (2021, 6): 0.07, (2021, 7): 0.07, (2021, 8): 0.07,
    (2021, 9): 0.07, (2021, 10): 0.08, (2021, 11): 0.09, (2021, 12): 0.11,

    (2022, 1): 0.15, (2022, 2): 0.21, (2022, 3): 0.33, (2022, 4): 0.58,
    (2022, 5): 0.86, (2022, 6): 1.22, (2022, 7): 1.62, (2022, 8): 2.01,
    (2022, 9): 2.44, (2022, 10): 2.81, (2022, 11): 3.10, (2022, 12): 3.26,

    (2023, 1): 3.41, (2023, 2): 3.52, (2023, 3): 3.58, (2023, 4): 3.60,
    (2023, 5): 3.62, (2023, 6): 3.64, (2023, 7): 3.65, (2023, 8): 3.66,
    (2023, 9): 3.67, (2023, 10): 3.68, (2023, 11): 3.68, (2023, 12): 3.66,

    (2024, 1): 3.64, (2024, 2): 3.63, (2024, 3): 3.62, (2024, 4): 3.61,
    (2024, 5): 3.58, (2024, 6): 3.53, (2024, 7): 3.45, (2024, 8): 3.35,
    (2024, 9): 3.20, (2024, 10): 3.05, (2024, 11): 2.85, (2024, 12): 2.62,

    (2025, 1): 2.50, (2025, 2): 2.42, (2025, 3): 2.35, (2025, 4): 2.30,
    (2025, 5): 2.35, (2025, 6): 2.26, (2025, 7): 2.05, (2025, 8): 1.82,
    (2025, 9): 1.55, (2025, 10): 1.45, (2025, 11): 1.31, (2025, 12): 1.26,

    (2026, 1): 1.18, (2026, 2): 1.15, (2026, 3): 1.12,
}


def floor_tier(f):
    if pd.isna(f):   return None
    f = int(f)
    if f <= 5:       return "low"
    elif f <= 15:    return "mid"
    elif f <= 25:    return "high"
    else:            return "top"


# ── LOAD ──────────────────────────────────────────────────────────────────
df = pd.read_excel(INPUT_FILE)
print(f"Rows loaded: {len(df)}")
print(f"Columns: {list(df.columns)}")


# ── 1. FLOOR TIER ─────────────────────────────────────────────────────────
df["floor_tier"] = df["floorl"].apply(floor_tier)


# ── 2. BUILDING AGE AT PURCHASE ───────────────────────────────────────────
# Requires yearfrom — rows where yearfrom is NaN will produce NaN building_age
df["building_age"] = df.apply(
    lambda r: r["year"] - r["yearfrom"]
    if pd.notna(r["yearfrom"]) and r["yearfrom"] > 0 else np.nan,
    axis=1
)
building_age_filled = df["building_age"].notna().sum()
print(f"\nbuilding_age filled: {building_age_filled} / {len(df)}")


# ── 3. LEASE AGE AT PURCHASE ──────────────────────────────────────────────
# Requires yearfrom — freehold rows (fh_status=1) get NaN as lease age is irrelevant
df["lease_age_at_purchase"] = df.apply(
    lambda r: r["year"] - r["yearfrom"]
    if pd.notna(r["yearfrom"]) and r["yearfrom"] > 0 and r["fh_status"] == 0
    else np.nan,
    axis=1
)


# ── 4. LEASE BELOW 70 ─────────────────────────────────────────────────────
# 1 if leasehold AND yearsleft < 70, else 0; NaN for freehold
df["lease_below_70"] = df.apply(
    lambda r: 1 if (r["fh_status"] == 0 and pd.notna(r["yearsleft"]) and r["yearsleft"] < 70)
              else (0 if r["fh_status"] == 0 else np.nan),
    axis=1
)


# ── 5. PSF TIER ───────────────────────────────────────────────────────────
df["psf_tier"] = pd.qcut(
    df["psf"], q=4,
    labels=["budget", "mid", "premium", "luxury"],
    duplicates="drop"
)


# ── 6. PROJECT TARGET ENCODING ───────────────────────────────────────────
# NOTE: in production, fit target encoding on training set only to avoid leakage
# Here we compute on full dataset as a starting point
# years_gap is NOT available yet (requires t2) — placeholder left as NaN
# CAGR target encoding will be done after repeat-sale pairs are constructed
# For now we encode project by mean PSF as a proxy
project_mean_psf = df.groupby("project")["psf"].mean()
df["project_avg_psf"] = df["project"].map(project_mean_psf)

# Project target encoding placeholder — will be replaced with mean CAGR after pair construction
# For now use mean PSF as a stand-in
df["project_target_encoded"] = df["project"].map(project_mean_psf)
print("NOTE: project_target_encoded currently uses mean PSF as proxy.")
print("      Replace with mean CAGR after repeat-sale pair construction.")


# ── 7. INTEREST RATE ──────────────────────────────────────────────────────
df["interest_rate"] = df.apply(
    lambda r: INTEREST_RATES.get((int(r["year"]), int(r["month"])), np.nan),
    axis=1
)
ir_filled = df["interest_rate"].notna().sum()
print(f"interest_rate filled: {ir_filled} / {len(df)}")
missing_periods = df[df["interest_rate"].isna()][["year", "month"]].drop_duplicates()
if len(missing_periods) > 0:
    print(f"Missing interest rate for periods:")
    print(missing_periods.to_string())


# ── 8. YEARSLEFT — SET FREEHOLD TO NaN ───────────────────────────────────
df["yearsleft"] = df["yearsleft"].apply(lambda x: np.nan if pd.notna(x) and x > 900 else x)


# ── SUMMARY ───────────────────────────────────────────────────────────────
engineered_cols = [
    "floor_tier", "building_age", "lease_age_at_purchase",
    "lease_below_70", "psf_tier", "project_avg_psf",
    "project_target_encoded", "interest_rate"
]

print("\n── Feature Engineering Summary ──────────────────────────────")
for col in engineered_cols:
    filled = df[col].notna().sum()
    print(f"  {col:<30} filled: {filled} / {len(df)}")

print("\n── Cannot Engineer (requires t2 transaction data) ───────────")
print("  years_gap         → needs future resale date (t2)")
print("  project_target_encoded (final) → needs CAGR from repeat-sale pairs")

print("\n── Final columns ─────────────────────────────────────────────")
print(list(df.columns))


# ── SAVE ──────────────────────────────────────────────────────────────────
df.to_excel(OUTPUT_FILE, index=False)
print(f"\nSaved to: {OUTPUT_FILE}")
