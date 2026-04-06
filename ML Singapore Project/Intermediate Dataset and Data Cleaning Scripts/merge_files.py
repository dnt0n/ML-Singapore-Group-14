import pandas as pd

INPUT_FILES = [f"ResidentialTransaction{i}.xlsx" for i in range(1, 8)]
OUTPUT_FILE = "ResidentialTransactions_merged_Mar_2021_onwards.xlsx"

dfs = []
for file in INPUT_FILES:
    df = pd.read_excel(file)
    print(f"{file}: {len(df)} rows")
    dfs.append(df)

merged = pd.concat(dfs, ignore_index=True)
print(f"\nTotal rows after merge: {len(merged)}")

merged.to_excel(OUTPUT_FILE, index=False)
print(f"Saved to: {OUTPUT_FILE}")
