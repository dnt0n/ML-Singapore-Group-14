import pandas as pd
import numpy as np

# ── CONFIG ───────────────────────────────────────────────────────────────
INPUT_FILE  = "residential_transactions_with_location_data.xlsx"
OUTPUT_FILE = "residential_transactions_with_location_data_clean.xlsx"
# ─────────────────────────────────────────────────────────────────────────

df = pd.read_excel(INPUT_FILE)
print(f"Rows: {len(df)}")
print(f"yearfrom = 0:   {(df['yearfrom'] == 0).sum()}")
print(f"yearfrom = NaN: {df['yearfrom'].isna().sum()}")
print(f"yearfrom valid: {((df['yearfrom'] > 0) & df['yearfrom'].notna()).sum()}")

# ── STEP 1: SET yearfrom = 0 TO NaN ──────────────────────────────────────
df["yearfrom"] = df["yearfrom"].replace(0, np.nan)

# ── STEP 2: FOR EACH PROJECT, USE MOST COMMON VALID yearfrom ─────────────
# Most common handles conflicting values across rows of the same project
project_yearfrom = (
    df[df["yearfrom"].notna()]
    .groupby("project")["yearfrom"]
    .agg(lambda x: x.mode()[0])   # most frequent valid value
    .reset_index()
    .rename(columns={"yearfrom": "yearfrom_filled"})
)

print(f"\nProjects with at least one valid yearfrom: {len(project_yearfrom)}")

# ── STEP 3: FILL MISSING yearfrom USING PROJECT LOOKUP ───────────────────
df = df.merge(project_yearfrom, on="project", how="left")
df["yearfrom"] = df["yearfrom"].fillna(df["yearfrom_filled"])
df = df.drop(columns=["yearfrom_filled"])

# ── REPORT ────────────────────────────────────────────────────────────────
print(f"\nAfter propagation:")
print(f"yearfrom filled: {df['yearfrom'].notna().sum()} / {len(df)}")
print(f"yearfrom NaN:    {df['yearfrom'].isna().sum()} / {len(df)}")

still_missing = df[df["yearfrom"].isna()]["project"].unique()
print(f"\nProjects still missing yearfrom ({len(still_missing)}):")
for p in still_missing[:20]:
    print(f"  {p}")
if len(still_missing) > 20:
    print(f"  ... and {len(still_missing) - 20} more")

# ── SAVE ──────────────────────────────────────────────────────────────────
df.to_excel(OUTPUT_FILE, index=False)
print(f"\nSaved to: {OUTPUT_FILE}")
