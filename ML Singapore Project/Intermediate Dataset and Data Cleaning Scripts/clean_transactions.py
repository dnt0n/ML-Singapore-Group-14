import pandas as pd
import numpy as np

INPUT_FILE  = "ResidentialTransactions.xlsx"
OUTPUT_FILE = "ResidentialTransactions_clean.xlsx"

df = pd.read_excel(INPUT_FILE)
print(f"Rows before: {len(df)}")

# Keep only rows where numsold == 1
df = df[df["numsold"] == 1]
print(f"Rows after keeping numsold == 1: {len(df)}")

# Set yearsleft > 99 to NaN (freehold sentinel values)
df["yearsleft"] = df["yearsleft"].apply(lambda x: np.nan if x > 99 else x)
print(f"yearsleft > 99 set to NaN")

df.to_excel(OUTPUT_FILE, index=False)
print(f"\nSaved to: {OUTPUT_FILE}")
