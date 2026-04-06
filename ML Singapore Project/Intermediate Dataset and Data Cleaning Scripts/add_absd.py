import pandas as pd
import numpy as np

# ── CONFIG ───────────────────────────────────────────────────────────────
FILE = "residential_transactions_engineered.xlsx"
# ─────────────────────────────────────────────────────────────────────────

# ABSD rate for Singapore Citizens purchasing a second private residential property
# Source: IRAS / MAS cooling measure announcements
# Expressed as percentage (e.g. 12 = 12%)
#
# Key policy change dates:
#   Dec 2011: ABSD introduced — SC 2nd property = 3%
#   Jan 2013: SC 2nd property raised to 7%
#   Jul 2018: SC 2nd property raised to 12%
#   Apr 2023: SC 2nd property raised to 20%

def get_absd_rate(year, month):
    if year < 2013:
        return 3
    elif year < 2018:
        return 7
    elif year == 2018 and month < 7:
        return 7
    elif (year == 2018 and month >= 7) or (2019 <= year <= 2022):
        return 12
    elif year == 2023 and month < 4:
        return 12
    else:
        return 20   # Apr 2023 onwards


df = pd.read_excel(FILE)
print(f"Rows loaded: {len(df)}")

df["absd_rate"] = df.apply(
    lambda r: get_absd_rate(int(r["year"]), int(r["month"])),
    axis=1
)

print(f"absd_rate distribution:")
print(df["absd_rate"].value_counts().sort_index())

df.to_excel(FILE, index=False)
print(f"\nSaved to: {FILE}")
