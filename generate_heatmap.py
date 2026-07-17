import csv, json

features = []
with open("tuko_pamoja_data.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for r in reader:
        try:
            lat = float(r.get("Lat", ""))
            lon = float(r.get("Lon", ""))
        except:
            continue
        mood = int(r.get("Mood", 3))
        if mood <= 2:
            color = "#FF0000"
        elif mood == 3:
            color = "#FFA500"
        else:
            color = "#00FF00"
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lon, lat]},
            "properties": {
                "mood": mood,
                "cause": r.get("Chanzo", ""),
                "date": r.get("Tarehe", ""),
                "ward": r.get("Eneo", ""),
                "marker-color": color
            }
        })

geojson = {"type": "FeatureCollection", "features": features}
with open("heatmap.geojson", "w", encoding="utf-8") as f:
    json.dump(geojson, f, indent=2)
print(f"GeoJSON created with {len(features)} real points.")