import pandas as pd

INPUT_FILE  = "residential_transactions_engineered.xlsx"
OUTPUT_FILE = "residential_transactions_engineered.xlsx"

df = pd.read_excel(INPUT_FILE)

before = df["lease_below_70"].isna().sum()

# If freehold (fh_status == 1), set lease_below_70 to 0
df.loc[df["fh_status"] == 1, "lease_below_70"] = 0

after = df["lease_below_70"].isna().sum()

print(f"lease_below_70 NaN before: {before}")
print(f"lease_below_70 NaN after:  {after}")
print(f"Fixed {before - after} freehold rows")

df.to_excel(OUTPUT_FILE, index=False)
print(f"\nSaved to: {OUTPUT_FILE}")
