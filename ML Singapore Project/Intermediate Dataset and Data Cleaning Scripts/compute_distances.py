import pandas as pd
import math

# ── CONFIG ───────────────────────────────────────────────────────────────
PROJECT_REF_FILE   = "project_reference.xlsx"
REF_LOCATIONS_FILE = "reference_locations.xlsx"
OUTPUT_FILE        = "project_distances.xlsx"

CBD = {"lat": 1.2830, "lng": 103.8513}  # Raffles Place MRT
# ─────────────────────────────────────────────────────────────────────────


def haversine_km(lat1, lng1, lat2, lng2):
    R    = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a    = (math.sin(dlat/2)**2 +
            math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
            math.sin(dlng/2)**2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def min_distance(lat, lng, ref_df):
    """Returns (min_distance_km, name_of_closest) from (lat, lng) to all rows in ref_df."""
    best_dist = float("inf")
    best_name = ""
    for _, row in ref_df.iterrows():
        if pd.isna(row["latitude"]) or pd.isna(row["longitude"]):
            continue
        d = haversine_km(lat, lng, row["latitude"], row["longitude"])
        if d < best_dist:
            best_dist = d
            best_name = row["name"]
    return round(best_dist, 4), best_name


# ── LOAD DATA ─────────────────────────────────────────────────────────────
print("Loading project reference...")
projects = pd.read_excel(PROJECT_REF_FILE)
print(f"  Projects loaded:            {len(projects)}")
print(f"  Projects with coordinates:  {projects['latitude'].notna().sum()}")

print("\nLoading reference locations...")
mrt_df    = pd.read_excel(REF_LOCATIONS_FILE, sheet_name="MRT Stations")
school_df = pd.read_excel(REF_LOCATIONS_FILE, sheet_name="Top Schools")
mall_df   = pd.read_excel(REF_LOCATIONS_FILE, sheet_name="Regional Malls")

mrt_df    = mrt_df.dropna(subset=["latitude", "longitude"])
school_df = school_df.dropna(subset=["latitude", "longitude"])
mall_df   = mall_df.dropna(subset=["latitude", "longitude"])

print(f"  MRT stations loaded:   {len(mrt_df)}")
print(f"  Top schools loaded:    {len(school_df)}")
print(f"  Regional malls loaded: {len(mall_df)}")


# ── COMPUTE DISTANCE FEATURES ─────────────────────────────────────────────
print("\nComputing distance features...")

dist_mrt, closest_mrt         = [], []
dist_cbd                       = []
dist_school, closest_school    = [], []
within_1km                     = []
dist_mall, closest_mall        = [], []

for i, row in projects.iterrows():
    lat = row["latitude"]
    lng = row["longitude"]

    if pd.isna(lat) or pd.isna(lng):
        dist_mrt.append(None);    closest_mrt.append(None)
        dist_cbd.append(None)
        dist_school.append(None); closest_school.append(None)
        within_1km.append(None)
        dist_mall.append(None);   closest_mall.append(None)
        continue

    d_mrt,    name_mrt    = min_distance(lat, lng, mrt_df)
    d_cbd                 = round(haversine_km(lat, lng, CBD["lat"], CBD["lng"]), 4)
    d_school, name_school = min_distance(lat, lng, school_df)
    d_mall,   name_mall   = min_distance(lat, lng, mall_df)

    dist_mrt.append(d_mrt);       closest_mrt.append(name_mrt)
    dist_cbd.append(d_cbd)
    dist_school.append(d_school); closest_school.append(name_school)
    within_1km.append(1 if d_school < 1.0 else 0)
    dist_mall.append(d_mall);     closest_mall.append(name_mall)

    if (i + 1) % 200 == 0:
        print(f"  Processed {i + 1} / {len(projects)}")

projects["dist_mrt_km"]           = dist_mrt
projects["closest_mrt"]           = closest_mrt
projects["dist_cbd_km"]           = dist_cbd
projects["dist_top_school_km"]    = dist_school
projects["closest_school"]        = closest_school
projects["within_1km_top_school"] = within_1km
projects["dist_regional_mall_km"] = dist_mall
projects["closest_mall"]          = closest_mall

# ── SUMMARY ───────────────────────────────────────────────────────────────
print(f"\nSample output:")
print(projects[[
    "project", "dist_mrt_km", "closest_mrt",
    "dist_cbd_km", "dist_top_school_km", "closest_school",
    "within_1km_top_school", "dist_regional_mall_km", "closest_mall"
]].head(10).to_string())

print(f"\nStats:")
print(f"  dist_mrt_km    — mean: {pd.Series(dist_mrt).mean():.2f} km, min: {pd.Series(dist_mrt).min():.2f} km, max: {pd.Series(dist_mrt).max():.2f} km")
print(f"  dist_cbd_km    — mean: {pd.Series(dist_cbd).mean():.2f} km, min: {pd.Series(dist_cbd).min():.2f} km, max: {pd.Series(dist_cbd).max():.2f} km")
print(f"  dist_school_km — mean: {pd.Series(dist_school).mean():.2f} km, min: {pd.Series(dist_school).min():.2f} km, max: {pd.Series(dist_school).max():.2f} km")
print(f"  dist_mall_km   — mean: {pd.Series(dist_mall).mean():.2f} km, min: {pd.Series(dist_mall).min():.2f} km, max: {pd.Series(dist_mall).max():.2f} km")
print(f"  within_1km_top_school — {sum(x == 1 for x in within_1km if x is not None)} projects within 1km of a top school")

projects.to_excel(OUTPUT_FILE, index=False)
print(f"\nSaved to: {OUTPUT_FILE}")
print("Next step: merge project_distances.xlsx into your main transaction dataset on 'project' column.")
