import pandas as pd

# ── CONFIG ───────────────────────────────────────────────────────────────
TRANSACTIONS_FILE = "ResidentialTransactions_clean.xlsx"
DISTANCES_FILE    = "project_distances.xlsx"
OUTPUT_FILE       = "residential_transactions_with_location_data.xlsx"
# ─────────────────────────────────────────────────────────────────────────

# ── LOAD ──────────────────────────────────────────────────────────────────
transactions = pd.read_excel(TRANSACTIONS_FILE)
distances    = pd.read_excel(DISTANCES_FILE)

print(f"Transactions: {len(transactions)} rows")
print(f"Distances:    {len(distances)} rows (unique projects)")

# ── KEEP ONLY RELEVANT DISTANCE COLUMNS ──────────────────────────────────
dist_cols = ["project", "dist_mrt_km", "dist_cbd_km",
             "dist_top_school_km", "within_1km_top_school", "dist_regional_mall_km"]
distances = distances[dist_cols].drop_duplicates(subset=["project"])

# ── MERGE ON PROJECT ──────────────────────────────────────────────────────
merged = transactions.merge(distances, on="project", how="left")

# ── REPORT ────────────────────────────────────────────────────────────────
print(f"\nAfter merge: {len(merged)} rows")
print(f"dist_mrt_km filled:           {merged['dist_mrt_km'].notna().sum()} / {len(merged)}")
print(f"dist_cbd_km filled:           {merged['dist_cbd_km'].notna().sum()} / {len(merged)}")
print(f"dist_top_school_km filled:    {merged['dist_top_school_km'].notna().sum()} / {len(merged)}")
print(f"within_1km_top_school filled: {merged['within_1km_top_school'].notna().sum()} / {len(merged)}")
print(f"dist_regional_mall_km filled: {merged['dist_regional_mall_km'].notna().sum()} / {len(merged)}")

unmatched = merged[merged["dist_mrt_km"].isna()]["project"].unique()
if len(unmatched) > 0:
    print(f"\nProjects with no distance data ({len(unmatched)}):")
    for p in unmatched[:20]:
        print(f"  {p}")
    if len(unmatched) > 20:
        print(f"  ... and {len(unmatched) - 20} more")

# ── SAVE ──────────────────────────────────────────────────────────────────
merged.to_excel(OUTPUT_FILE, index=False)
print(f"\nSaved to: {OUTPUT_FILE}")
