import pandas as pd
import re

# ── CONFIG ───────────────────────────────────────────────────────────────
SHEET1_FILE = "ResidentialTransactions_merged_Mar_2021_onwards.xlsx"   # in and after Mar 2021
SHEET2_FILE = "resale_data_in_and_before_Feb_2021.xlsx"   # in and before Feb 2021  (can also be .csv)
OUTPUT_FILE = "ResidentialTransactions.xlsx"
# ─────────────────────────────────────────────────────────────────────────

# ── HELPER FUNCTIONS ─────────────────────────────────────────────────────
 
def parse_tenure(tenure_str):
    """
    Returns (fh_status, tenure_year, yearfrom, yearsleft) from tenure string.
    e.g. '99 yrs lease commencing from 2011' -> (0, 99, 2011, ?)
         'Freehold'                           -> (1, 1000000, 0, 999999)
    yearsleft is computed at time of transaction using year column later.
    """
    tenure_str = str(tenure_str).strip()
    if tenure_str.lower() == "freehold":
        return 1, 1000000, 0, 999999
    match = re.search(r'(\d+)\s+yrs?\s+lease\s+commencing\s+from\s+(\d{4})', tenure_str, re.IGNORECASE)
    if match:
        tenure_year = int(match.group(1))
        yearfrom    = int(match.group(2))
        return 0, tenure_year, yearfrom, None   # yearsleft filled later
    return None, None, None, None
 
 
def parse_floor(floor_str):
    """
    Extracts lower bound integer from floor range string.
    e.g. '06 to 10' -> 6,  '26 to 30' -> 26
    """
    floor_str = str(floor_str).strip()
    match = re.match(r'(\d+)', floor_str)
    return int(match.group(1)) if match else None
 
 
def parse_market_segment(seg):
    """Maps URA market segment labels to CCR/RCR/OCR."""
    seg = str(seg).strip()
    mapping = {
        "Core Central Region":    "CCR",
        "Rest of Central Region": "RCR",
        "Outside Central Region": "OCR",
    }
    return mapping.get(seg, seg)
 
 
def parse_date_sheet1(date_str):
    """
    Parses 'Mar-26' style dates -> (year 4-digit, month int).
    Assumes years 00-30 = 2000-2030.
    """
    try:
        dt = pd.to_datetime(date_str, format="%b-%y")
        return dt.year, dt.month
    except Exception:
        return None, None
 
 
# ── PROCESS SHEET 1 ──────────────────────────────────────────────────────
print("Loading Sheet 1...")
s1 = pd.read_excel(SHEET1_FILE)
 
rows1 = []
for _, r in s1.iterrows():
    year, month = parse_date_sheet1(r["Date"])
    fh_status, tenure_year, yearfrom, yearsleft = parse_tenure(r["Tenure"])
 
    # Compute yearsleft for leasehold if not freehold
    if fh_status == 0 and yearfrom and year:
        yearsleft = (yearfrom + tenure_year) - year
 
    rows1.append({
        "project":      r["project"],
        "building":     r["building"],
        "type":         r["Property Type"],
        "district":     int(r["Postal District"]),
        "region":       parse_market_segment(r["Market Segment"]),
        "tenure":       r["Tenure"],
        "tenure_year":  tenure_year,
        "yearfrom":     yearfrom,
        "yearsleft":    yearsleft,
        "fh_status":    fh_status,
        "numsold":      r["Number of Units"],
        "price":        r["Transacted Price ($)"],
        "area":         r["area"],
        "floorl":       parse_floor(r["Floor Level"]),
        "psf":          r["psf"],
        "month":        month,
        "year":         year,
    })
 
df1 = pd.DataFrame(rows1)
print(f"Sheet 1 rows: {len(df1)}")
 
 
# ── PROCESS SHEET 2 ──────────────────────────────────────────────────────
print("Loading Sheet 2...")
s2 = pd.read_csv(SHEET2_FILE) if str(SHEET2_FILE).endswith(".csv") else pd.read_excel(SHEET2_FILE)
 
df2 = s2[[
    "project", "building", "type", "district", "region",
    "tenure", "tenure_year", "yearfrom", "yearsleft", "fh_status",
    "numsold", "price", "area", "floorl", "psf", "month", "year"
]].copy()
 
print(f"Sheet 2 rows: {len(df2)}")
 
 
# ── MERGE ────────────────────────────────────────────────────────────────
merged = pd.concat([df1, df2], ignore_index=True)
 
# Ensure consistent dtypes
merged["district"] = merged["district"].astype(int)
merged["floorl"]   = pd.to_numeric(merged["floorl"], errors="coerce").astype("Int64")
merged = merged.dropna(subset=["floorl"]).reset_index(drop=True)
merged["year"]     = merged["year"].astype(int)
merged["month"]    = merged["month"].astype(int)
 
# Sort chronologically
merged = merged.sort_values(["year", "month"]).reset_index(drop=True)
 
print(f"\nTotal rows after merge: {len(merged)}")
print(f"Year range: {merged['year'].min()} – {merged['year'].max()}")
print(f"Columns: {list(merged.columns)}")
 
merged.to_excel(OUTPUT_FILE, index=False)
print(f"\nSaved to: {OUTPUT_FILE}")