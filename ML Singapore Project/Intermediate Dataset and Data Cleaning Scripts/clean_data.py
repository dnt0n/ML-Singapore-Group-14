import pandas as pd

INPUT_FILE  = "housing_resale_data.csv"       # change to your file path
OUTPUT_FILE = "resale_data_in_and_before_Feb_2021.xlsx" # change to your desired output path

df = pd.read_csv(INPUT_FILE)
print(f"Rows before: {len(df)}")

# Keep only Resale entries
df = df[df["saletype"] == "Resale"]
print(f"Rows after keeping Resale only: {len(df)}")

# Keep only rows on or before Feb 2021
# year < 21, OR (year == 21 AND month <= 2)
df = df[(df["year"] < 21) | ((df["year"] == 21) & (df["month"] <= 2))]
print(f"Rows after keeping on or before Feb 2021: {len(df)}")

df.to_excel(OUTPUT_FILE, index=False)
print(f"\nSaved to: {OUTPUT_FILE}")
