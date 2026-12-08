"""用 ASHRAE 城市座標下載區域地形，保留 Esri 空間查詢結果。"""

import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://services1.arcgis.com/pf6KDbd8NVL1IUHa/arcgis/rest/services/Named_Landforms_of_the_World_v2/FeatureServer/14"
CACHE = ROOT / "data/raw/geography/murphy_city_intersections.json"
FIELDS = "OBJECTID,BridNam,Province,Section,Topog,MoistDry"
# 地區名或未提供城市者不套用代表點；Hampshire 和 Midland 共用英國代表座標。
# Beverly Hills 的座標為馬來西亞代表點（Data Commons MYS），Gabes 為省代表點。
REGIONAL_NAMES = {"texas", "south wales", "hampshire", "midland", "merseyside", "na", "beverly hills", "gabes"}
VERIFIED = CACHE.parent / "verified_survey_locations.json"
VERIFIED_CACHE = CACHE.parent / "verified_survey_intersections.json"
# 缺座標、省代表點或沿岸落空的城市：改用 GeoNames 城市點，必要時以緩衝距離查詢（見 JSON 的 note）。
SUPPLEMENT = CACHE.parent / "supplement_city_locations.json"
SUPPLEMENT_CACHE = CACHE.parent / "supplement_city_intersections.json"
DARWIN_LGA = ("https://services1.arcgis.com/v8Kimc579yljmjSP/ArcGIS/rest/services/"
              "ABS_Land_and_environment_by_2021_LGA_Beta/FeatureServer/0/query")


def download_json(url):
    with urlopen(url, timeout=60) as response:
        result = json.load(response)
    if "error" in result:
        raise ValueError(result["error"])
    return result


def intersect(location):
    country, city, lat, lon = location
    query = urlencode(dict(f="json", geometry=f"{lon},{lat}", inSR=4326,
                           geometryType="esriGeometryPoint", spatialRel="esriSpatialRelIntersects",
                           outFields=FIELDS, returnGeometry="false"))
    url = f"{SOURCE}/query?{query}"
    features = download_json(url)["features"] if lat not in ("NA", "") and lon not in ("NA", "") else []
    return dict(country=country, city=city, latitude=lat, longitude=lon, query=url,
                features=[feature["attributes"] for feature in features])


def fetch_verified_intersections(places):
    records = {}
    for place in places:
        name = place["name"]
        r = intersect(("", name, str(place["latitude"]), str(place["longitude"])))
        r["method"] = "Verified town point"
        if name == "Darwin" and not r["features"]:
            # 沿岸點落在圖層空隙，使用整個市界外接範圍，保留原始零交集與行政界來源。
            bounds_url = DARWIN_LGA + "?" + urlencode(
                dict(f="json", where="LGA_CODE_2021='71000'", returnExtentOnly="true", outSR=4326))
            extent = download_json(bounds_url)["extent"]
            bounds = ",".join(str(extent[k]) for k in ("xmin", "ymin", "xmax", "ymax"))
            if not (extent["xmin"] < place["longitude"] < extent["xmax"] and
                    extent["ymin"] < place["latitude"] < extent["ymax"]):
                raise ValueError("Darwin 的城市代表點不在官方市界外框內。")
            query = urlencode(dict(f="json", geometry=bounds, inSR=4326, geometryType="esriGeometryEnvelope",
                                   spatialRel="esriSpatialRelIntersects", outFields=FIELDS, returnGeometry="false"))
            url = f"{SOURCE}/query?{query}"
            hits = download_json(url)
            if hits.get("exceededTransferLimit"):
                raise ValueError("Darwin 市界的地形交集回傳遭截斷。")
            r.update(point_query=r["query"], point_features=r["features"], boundary_source=bounds_url,
                     extent=extent, query=url, features=[f["attributes"] for f in hits["features"]],
                     method="Sole mapped land class within the ABS Darwin LGA 2021 bounding rectangle")
        records[name] = r
    return records


def supplement_rows(codes):
    """回傳 {(country, city): row}，覆寫 geography.csv 中對應城市的座標與地形。"""
    config = json.loads(SUPPLEMENT.read_text(encoding="utf-8"))
    if not SUPPLEMENT_CACHE.exists():
        results = {}
        for p in config["locations"]:
            r = intersect((p["country"], p["city"], str(p["latitude"]), str(p["longitude"])))
            r["method"] = "City point"
            if not r["features"]:
                buffered = r["query"] + "&" + urlencode(dict(distance=config["buffer_m"], units="esriSRUnit_Meter"))
                r.update(point_query=r["query"], query=buffered, features=download_json(buffered)["features"],
                         method=f"City point buffered {config['buffer_m']} m")
                r["features"] = [f["attributes"] for f in r["features"]]
            results[f"{p['country']}|{p['city']}"] = r
        SUPPLEMENT_CACHE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    results = json.loads(SUPPLEMENT_CACHE.read_text(encoding="utf-8"))
    rows = {}
    for p in config["locations"]:
        hit = results[f"{p['country']}|{p['city']}"]
        if (float(hit["latitude"]), float(hit["longitude"])) != (p["latitude"], p["longitude"]):
            raise ValueError(f"座標快取已過時：{p['city']}")
        classes = {codes.get(f["Topog"], "Unknown") for f in hit["features"]} - {"Surface Water", "Offshore"}
        terrain = classes.pop() if len(classes) == 1 else "Unknown"
        rows[(p["country"], p["city"])] = dict(
            country=p["country"], city=p["city"], latitude=p["latitude"], longitude=p["longitude"], terrain=terrain,
            coding_note=f"{hit['method']}; {p['reason']}",
            landform_name=" | ".join(sorted({str(f["BridNam"]) for f in hit["features"]})),
            object_ids=" | ".join(str(f["OBJECTID"]) for f in hit["features"]),
            latitude_source=p["coordinate_source"], terrain_source=hit["query"])
    return rows


def write_verified_buildings(codes, metadata):
    config = json.loads(VERIFIED.read_text(encoding="utf-8"))
    places = {p["name"]: p for p in config["locations"]}
    if not VERIFIED_CACHE.exists():
        results = fetch_verified_intersections(places.values())
        VERIFIED_CACHE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    results = json.loads(VERIFIED_CACHE.read_text(encoding="utf-8"))
    rows = []
    for survey in config["surveys"]:
        for b in survey["buildings"]:
            key = b["building_id"]
            place = places[b["verified_city"]]
            hit = results[place["name"]]
            if (float(hit["latitude"]), float(hit["longitude"])) != (place["latitude"], place["longitude"]):
                raise ValueError(f"座標快取已過時：{place['name']}")
            if metadata[key]["city"] != survey["original_city"]:
                raise ValueError(f"補登地點與 ASHRAE 原始建築不符：{key}")
            classes = {codes.get(f["Topog"], "Unknown") for f in hit["features"]}
            classes -= {"Surface Water", "Offshore"}
            terrain = classes.pop() if len(classes) == 1 else "Unknown"
            rows.append(dict(building_id=key, country=metadata[key]["country"], original_city=survey["original_city"],
                             verified_city=place["name"], latitude=place["latitude"], longitude=place["longitude"],
                             terrain=terrain, method=hit["method"], source_record=b["source_record"],
                             match_note=survey["match_note"], study_source=survey["study_source"],
                             coordinate_source=place["coordinate_source"], terrain_source=hit["query"],
                             boundary_source=hit.get("boundary_source", ""),
                             object_ids=" | ".join(str(f["OBJECTID"]) for f in hit["features"])))
    if len(rows) != len({r["building_id"] for r in rows}):
        raise ValueError("現場查核表含重複建築識別碼")
    with (ROOT / "data/geography_buildings.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    with (ROOT / "data/raw/ashrae/db_metadata.csv").open(encoding="utf-8-sig") as f:
        metadata = {int(r["building_id"]): r for r in csv.DictReader(f)}
        locations = sorted({(r["country"], r["city"], r["lat"], r["lon"]) for r in metadata.values()})
    if not CACHE.exists():
        schema = download_json(f"{SOURCE}?f=json")
        codes = next(f["domain"]["codedValues"] for f in schema["fields"] if f["name"] == "Topog")
        with ThreadPoolExecutor(max_workers=4) as pool:
            records = list(pool.map(intersect, locations))
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(dict(source=SOURCE, codes=codes, records=records),
                                    ensure_ascii=False, indent=2), encoding="utf-8")
    data = json.loads(CACHE.read_text(encoding="utf-8"))
    codes = {r["code"]: r["name"] for r in data["codes"]}
    rows = []
    for r in data["records"]:
        matches = r["features"]
        classes = {codes.get(f["Topog"], "Unknown") for f in matches}
        terrain = classes.pop() if len(classes) == 1 else "Unknown"
        if terrain in ("Surface Water", "Offshore") or r["city"].lower() in REGIONAL_NAMES:
            terrain = "Unknown"
        if r["city"].lower() in REGIONAL_NAMES:
            note = "Missing city or regional reference coordinates"
        elif not matches:
            note = "Missing coordinates" if r["latitude"] in ("", "NA") else "No polygon intersection"
        else:
            note = "Regional topographic shape at the ASHRAE coordinate"
        rows.append(dict(country=r["country"], city=r["city"], latitude=r["latitude"], longitude=r["longitude"],
                         terrain=terrain, coding_note=note, landform_name=" | ".join(str(f["BridNam"]) for f in matches),
                         object_ids=" | ".join(str(f["OBJECTID"]) for f in matches),
                         latitude_source="data/raw/ashrae/db_metadata.csv", terrain_source=r["query"]))
    if sorted((r["country"],r["city"],r["latitude"],r["longitude"]) for r in rows) != locations:
        raise ValueError("地理查詢快取與 ASHRAE 地點不一致")
    if len({(r["country"],r["city"]) for r in rows}) != len(rows):
        raise ValueError("同城市存在多組座標，請改用座標連結")
    supplements = supplement_rows(codes)
    if not set(supplements) <= {(r["country"], r["city"]) for r in rows}:
        raise ValueError("補充座標表含 ASHRAE 沒有的城市")
    rows = [supplements.get((r["country"], r["city"]), r) for r in rows]
    with (ROOT / "data/geography.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    write_verified_buildings(codes, metadata)


if __name__ == "__main__":
    main()
