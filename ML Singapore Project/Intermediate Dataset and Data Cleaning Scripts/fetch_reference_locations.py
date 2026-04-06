import requests
import pandas as pd
import time

# ── CONFIG ───────────────────────────────────────────────────────────────
ONEMAP_EMAIL    = "dantonyap@u.nus.edu"
ONEMAP_PASSWORD = ""
OUTPUT_FILE     = "reference_locations.xlsx"
# ─────────────────────────────────────────────────────────────────────────


TOP_PRIMARY_SCHOOLS = [
    # D9/10/11 — Prime District
    "Nanyang Primary School",
    "Raffles Girls Primary School",
    "Anglo-Chinese School Primary",
    "Anglo-Chinese School Junior",
    "Henry Park Primary School",
    "Methodist Girls School Primary",
    "St Margaret Primary School",
    "River Valley Primary School",
    # Central / RCR
    "Queenstown Primary School",
    "Nan Hua Primary School",
    "Fairfield Methodist School Primary",
    "New Town Primary School",
    # North / Bishan / AMK
    "Ai Tong School",
    "Catholic High School Primary",
    "CHIJ St Nicholas Girls School",
    "Chongfu School",
    "Kuo Chuan Presbyterian Primary School",
    "Teck Ghee Primary School",
    # East
    "Tao Nan School",
    "Poi Ching School",
    "St Hilda Primary School",
    "Maha Bodhi School",
    "Haig Girls School",
    "Opera Estate Primary School",
    "Red Swastika School",
    # West
    "Rulang Primary School",
    "Pei Hwa Presbyterian Primary School",
    "Lianhua Primary School",
    "Princess Elizabeth Primary School",
    "Jurong Primary School",
    # North-East / Serangoon
    "Rosyth School",
    "Zhonghua Primary School",
    "Paya Lebar Methodist Girls School Primary",
    "Holy Innocents Primary School",
    "Punggol Primary School",
    # North
    "Yishun Primary School",
    "North View Primary School",
    "Sembawang Primary School",
]
 
REGIONAL_MALLS = [
    # CCR / Orchard
    "ION Orchard",
    "Plaza Singapura",
    "Suntec City",
    "Bugis Junction",
    "Marina Square",
    "Raffles City Shopping Centre",
    "313 Somerset",
    # RCR
    "VivoCity",
    "Parkway Parade",
    "PLQ Mall",
    "Kallang Wave Mall",
    "Great World City",
    "Novena Square",
    # OCR West
    "Jurong Point",
    "Westgate",
    "IMM Building",
    "Clementi Mall",
    "The Star Vista",
    "Lot One Shoppers Mall",
    # OCR North
    "Causeway Point",
    "Northpoint City",
    "Sembawang Shopping Centre",
    "Sun Plaza",
    "Canberra Plaza",
    # OCR North-East
    "NEX Mall",
    "Compass One",
    "Hougang Mall",
    "Heartland Mall Kovan",
    # OCR East
    "Tampines Mall",
    "Century Square",
    "Bedok Mall",
    "White Sands",
    "Changi City Point",
    "Eastpoint Mall",
    # OCR Central-North
    "AMK Hub",
    "Junction 8",
    "Thomson Plaza",
]
 
MRT_STATION_NAMES = [
    # ── NORTH-SOUTH LINE (NSL) ────────────────────────────────────────────
    "Jurong East MRT",
    "Bukit Batok MRT",
    "Bukit Gombak MRT",
    "Choa Chu Kang MRT",
    "Yew Tee MRT",
    "Kranji MRT",
    "Marsiling MRT",
    "Woodlands MRT",
    "Admiralty MRT",
    "Sembawang MRT",
    "Canberra MRT",
    "Yishun MRT",
    "Khatib MRT",
    "Yio Chu Kang MRT",
    "Ang Mo Kio MRT",
    "Bishan MRT",
    "Braddell MRT",
    "Toa Payoh MRT",
    "Novena MRT",
    "Newton MRT",
    "Orchard MRT",
    "Somerset MRT",
    "Dhoby Ghaut MRT",
    "City Hall MRT",
    "Raffles Place MRT",
    "Marina Bay MRT",
    "Marina South Pier MRT",
 
    # ── EAST-WEST LINE (EWL) ─────────────────────────────────────────────
    "Pasir Ris MRT",
    "Tampines MRT",
    "Simei MRT",
    "Tanah Merah MRT",
    "Bedok MRT",
    "Kembangan MRT",
    "Eunos MRT",
    "Paya Lebar MRT",
    "Aljunied MRT",
    "Kallang MRT",
    "Lavender MRT",
    "Bugis MRT",
    "City Hall MRT",
    "Raffles Place MRT",
    "Tanjong Pagar MRT",
    "Outram Park MRT",
    "Tiong Bahru MRT",
    "Redhill MRT",
    "Queenstown MRT",
    "Commonwealth MRT",
    "Buona Vista MRT",
    "Dover MRT",
    "Clementi MRT",
    "Jurong East MRT",
    "Chinese Garden MRT",
    "Lakeside MRT",
    "Boon Lay MRT",
    "Pioneer MRT",
    "Joo Koon MRT",
    "Gul Circle MRT",
    "Tuas Crescent MRT",
    "Tuas West Road MRT",
    "Tuas Link MRT",
    "Expo MRT",
    "Changi Airport MRT",
 
    # ── CIRCLE LINE (CCL) ────────────────────────────────────────────────
    "Dhoby Ghaut MRT",
    "Bras Basah MRT",
    "Esplanade MRT",
    "Promenade MRT",
    "Nicoll Highway MRT",
    "Stadium MRT",
    "Mountbatten MRT",
    "Dakota MRT",
    "Paya Lebar MRT",
    "MacPherson MRT",
    "Tai Seng MRT",
    "Bartley MRT",
    "Serangoon MRT",
    "Lorong Chuan MRT",
    "Bishan MRT",
    "Marymount MRT",
    "Caldecott MRT",
    "Botanic Gardens MRT",
    "Farrer Road MRT",
    "Holland Village MRT",
    "one-north MRT",
    "Kent Ridge MRT",
    "Haw Par Villa MRT",
    "Pasir Panjang MRT",
    "Labrador Park MRT",
    "Telok Blangah MRT",
    "Harbourfront MRT",
    "Bayfront MRT",
    "Marina Bay MRT",
 
    # ── DOWNTOWN LINE (DTL) ──────────────────────────────────────────────
    "Bukit Panjang MRT",
    "Cashew MRT",
    "Hillview MRT",
    "Beauty World MRT",
    "King Albert Park MRT",
    "Sixth Avenue MRT",
    "Tan Kah Kee MRT",
    "Botanic Gardens MRT",
    "Stevens MRT",
    "Newton MRT",
    "Little India MRT",
    "Rochor MRT",
    "Bugis MRT",
    "Promenade MRT",
    "Bayfront MRT",
    "Downtown MRT",
    "Telok Ayer MRT",
    "Chinatown MRT",
    "Fort Canning MRT",
    "Bendemeer MRT",
    "Geylang Bahru MRT",
    "Mattar MRT",
    "MacPherson MRT",
    "Ubi MRT",
    "Kaki Bukit MRT",
    "Bedok North MRT",
    "Bedok Reservoir MRT",
    "Tampines West MRT",
    "Tampines MRT",
    "Tampines East MRT",
    "Upper Changi MRT",
    "Expo MRT",
 
    # ── THOMSON-EAST COAST LINE (TEL) ────────────────────────────────────
    "Woodlands North MRT",
    "Woodlands MRT",
    "Woodlands South MRT",
    "Springleaf MRT",
    "Lentor MRT",
    "Mayflower MRT",
    "Bright Hill MRT",
    "Upper Thomson MRT",
    "Caldecott MRT",
    "Stevens MRT",
    "Napier MRT",
    "Orchard Boulevard MRT",
    "Orchard MRT",
    "Great World MRT",
    "Havelock MRT",
    "Outram Park MRT",
    "Maxwell MRT",
    "Shenton Way MRT",
    "Marina Bay MRT",
    "Gardens by the Bay MRT",
    "Tanjong Rhu MRT",
    "Katong Park MRT",
    "Tanjong Katong MRT",
    "Marine Parade MRT",
    "Marine Terrace MRT",
    "Siglap MRT",
    "Bayshore MRT",
 
    # ── NORTH-EAST LINE (NEL) ────────────────────────────────────────────
    "Harbourfront MRT",
    "Outram Park MRT",
    "Chinatown MRT",
    "Clarke Quay MRT",
    "Dhoby Ghaut MRT",
    "Little India MRT",
    "Farrer Park MRT",
    "Boon Keng MRT",
    "Potong Pasir MRT",
    "Woodleigh MRT",
    "Serangoon MRT",
    "Kovan MRT",
    "Hougang MRT",
    "Buangkok MRT",
    "Sengkang MRT",
    "Punggol MRT",
    "Punggol Coast MRT",
 
    # ── SENGKANG LRT (SKLRT) ─────────────────────────────────────────────
    "Cheng Lim LRT",
    "Farmway LRT",
    "Kupang LRT",
    "Thanggam LRT",
    "Fernvale LRT",
    "Layar LRT",
    "Tongkang LRT",
    "Renjong LRT",
    "Sengkang MRT",
    "Compassvale LRT",
    "Rumbia LRT",
    "Bakau LRT",
    "Kangkar LRT",
    "Ranggung LRT",
 
    # ── PUNGGOL LRT (PGLRT) ──────────────────────────────────────────────
    "Cove LRT",
    "Meridian LRT",
    "Coral Edge LRT",
    "Riviera LRT",
    "Kadalur LRT",
    "Nibong LRT",
    "Sumang LRT",
    "Soo Teck LRT",
    "Punggol MRT",
    "Sam Kee LRT",
    "Teck Lee LRT",
    "Treasure LRT",
    "Samudera LRT",
    "Nibong LRT",
    "Damai LRT",
 
    # ── BUKIT PANJANG LRT (BPLRT) ────────────────────────────────────────
    "Bukit Panjang MRT",
    "Senja LRT",
    "Jelapang LRT",
    "Segar LRT",
    "Fajar LRT",
    "Bangkit LRT",
    "Pending LRT",
    "Petir LRT",
    "Senja LRT",
    "Ten Mile Junction LRT",
    "Phoenix LRT",
    "Choa Chu Kang MRT",
]
 
 
def get_onemap_token(email, password):
    r    = requests.post("https://www.onemap.gov.sg/api/auth/post/getToken",
                         json={"email": email, "password": password})
    data = r.json()
    if "access_token" not in data:
        raise Exception(f"OneMap login failed: {data}")
    print("OneMap token obtained")
    return data["access_token"]
 
 
def geocode(query, token):
    params = {"searchVal": query, "returnGeom": "Y", "getAddrDetails": "Y", "pageNum": 1}
    try:
        r       = requests.get("https://www.onemap.gov.sg/api/common/elastic/search",
                               params=params,
                               headers={"Authorization": f"Bearer {token}"})
        results = r.json().get("results", [])
        if results:
            top = results[0]
            return {
                "name":      query,
                "address":   top.get("ADDRESS", ""),
                "latitude":  float(top["LATITUDE"]),
                "longitude": float(top["LONGITUDE"]),
                "matched":   top.get("SEARCHVAL", "")
            }
    except Exception as e:
        print(f"  Error geocoding '{query}': {e}")
    return {"name": query, "address": "", "latitude": None, "longitude": None, "matched": "NOT FOUND"}
 
 
# ── MAIN ──────────────────────────────────────────────────────────────────
token = get_onemap_token(ONEMAP_EMAIL, ONEMAP_PASSWORD)
 
# 1. MRT Stations — geocode individually
print(f"\nGeocoding {len(MRT_STATION_NAMES)} MRT stations...")
mrt_records = []
seen = set()
for name in MRT_STATION_NAMES:
    if name in seen:
        continue
    seen.add(name)
    result             = geocode(name, token)
    result["category"] = "MRT Station"
    mrt_records.append(result)
    time.sleep(0.15)
mrt_df      = pd.DataFrame(mrt_records)
found_mrt   = mrt_df["latitude"].notna().sum()
print(f"MRT stations found: {found_mrt} / {len(mrt_df)}")
 
# 2. Top Primary Schools
print(f"\nGeocoding {len(TOP_PRIMARY_SCHOOLS)} top primary schools...")
school_records = []
for school in TOP_PRIMARY_SCHOOLS:
    result             = geocode(school, token)
    result["category"] = "Top Primary School"
    school_records.append(result)
    status = result["address"] if result["latitude"] else "NOT FOUND"
    print(f"  {school} → {status}")
    time.sleep(0.2)
school_df     = pd.DataFrame(school_records)
found_schools = school_df["latitude"].notna().sum()
print(f"Schools found: {found_schools} / {len(TOP_PRIMARY_SCHOOLS)}")
 
# 3. Regional Malls
print(f"\nGeocoding {len(REGIONAL_MALLS)} regional malls...")
mall_records = []
for mall in REGIONAL_MALLS:
    result             = geocode(mall, token)
    result["category"] = "Regional Mall"
    mall_records.append(result)
    status = result["address"] if result["latitude"] else "NOT FOUND"
    print(f"  {mall} → {status}")
    time.sleep(0.2)
mall_df     = pd.DataFrame(mall_records)
found_malls = mall_df["latitude"].notna().sum()
print(f"Malls found: {found_malls} / {len(REGIONAL_MALLS)}")
 
# 4. Save
print(f"\nSaving to {OUTPUT_FILE}...")
with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
    mrt_df.to_excel(writer,    sheet_name="MRT Stations",   index=False)
    school_df.to_excel(writer, sheet_name="Top Schools",    index=False)
    mall_df.to_excel(writer,   sheet_name="Regional Malls", index=False)
 
print(f"Saved: {OUTPUT_FILE}")
print(f"  MRT Stations:   {len(mrt_df)} ({found_mrt} found)")
print(f"  Top Schools:    {len(school_df)} ({found_schools} found)")
print(f"  Regional Malls: {len(mall_df)} ({found_malls} found)")
print("\nIMPORTANT: Verify all coordinates in Excel before using for distance computation.")
 