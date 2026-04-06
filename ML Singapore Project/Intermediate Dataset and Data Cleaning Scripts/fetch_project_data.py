import requests
import pandas as pd
import time
import math

# ── CONFIG ───────────────────────────────────────────────────────────────
INPUT_FILE      = "ResidentialTransactions.xlsx"
OUTPUT_FILE     = "project_reference.xlsx"

ONEMAP_EMAIL    = "dantonyap@u.nus.edu"
ONEMAP_PASSWORD = ""
# ─────────────────────────────────────────────────────────────────────────


def get_onemap_token(email, password):
    r = requests.post(
        "https://www.onemap.gov.sg/api/auth/post/getToken",
        json={"email": email, "password": password}
    )
    data = r.json()
    if "access_token" not in data:
        raise Exception(f"OneMap login failed: {data}")
    print("OneMap token obtained")
    return data["access_token"]
 
 
def geocode_onemap(query, token):
    """Returns (lat, lng) for the top OneMap search result, or (None, None)."""
    params = {"searchVal": query, "returnGeom": "Y", "getAddrDetails": "Y", "pageNum": 1}
    try:
        r = requests.get(
            "https://www.onemap.gov.sg/api/common/elastic/search",
            params=params,
            headers={"Authorization": f"Bearer {token}"}
        )
        results = r.json().get("results", [])
        if results:
            return float(results[0]["LATITUDE"]), float(results[0]["LONGITUDE"])
    except Exception as e:
        print(f"  Error geocoding '{query}': {e}")
    return None, None
 
 
# ── LOAD UNIQUE PROJECTS ──────────────────────────────────────────────────
df       = pd.read_excel(INPUT_FILE)
projects = df[["project", "building"]].drop_duplicates().reset_index(drop=True)
print(f"Unique project-building pairs: {len(projects)}")
 
# ── GEOCODE ALL PROJECTS VIA ONEMAP ──────────────────────────────────────
token = get_onemap_token(ONEMAP_EMAIL, ONEMAP_PASSWORD)
 
lats, lngs, matched_by = [], [], []
not_found = []
 
for i, row in projects.iterrows():
    lat, lng = None, None
    source   = None
 
    # Try project name first, then street/building name as fallback
    for query, label in [(row["project"], "project"), (row["building"], "building")]:
        if not query or str(query).strip() == "" or str(query).strip().upper() == "NAN":
            continue
        lat, lng = geocode_onemap(str(query), token)
        if lat is not None:
            source = label
            break
        time.sleep(0.15)
 
    lats.append(lat)
    lngs.append(lng)
    matched_by.append(source)
 
    if lat is None:
        not_found.append(row["project"])
 
    # Progress update every 100 projects
    if (i + 1) % 100 == 0:
        found_so_far = sum(1 for l in lats if l is not None)
        print(f"  Progress: {i + 1} / {len(projects)} — matched: {found_so_far}")
 
    time.sleep(0.15)
 
projects["latitude"]   = lats
projects["longitude"]  = lngs
projects["matched_by"] = matched_by
 
total_matched = projects["latitude"].notna().sum()
print(f"\nTotal matched: {total_matched} / {len(projects)}")
print(f"Not found:     {len(not_found)}")
 
if not_found:
    print("\nProjects with no coordinates found:")
    for p in not_found[:20]:
        print(f"  {p}")
    if len(not_found) > 20:
        print(f"  ... and {len(not_found) - 20} more")
 
# ── SAVE ──────────────────────────────────────────────────────────────────
projects[["project", "building", "latitude", "longitude", "matched_by"]].to_excel(
    OUTPUT_FILE, index=False
)
print(f"\nSaved to: {OUTPUT_FILE}")
print("Columns: project, building, latitude, longitude, matched_by")