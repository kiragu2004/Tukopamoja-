import urllib.request
import json
import datetime

def fetch_nasa_rain_temp(lat, lon, days=30):
    """Return total rainfall (mm), average temp (°C), average humidity (%) from NASA POWER."""
    end = datetime.date.today().strftime("%Y%m%d")
    start = (datetime.date.today() - datetime.timedelta(days=days)).strftime("%Y%m%d")
    base = "https://power.larc.nasa.gov/api/temporal/daily/point"
    query = f"parameters=PRECTOTCORR,T2M,RH2M&community=AG&longitude={lon}&latitude={lat}&start={start}&end={end}&format=JSON"
    url = f"{base}?{query}"
    with urllib.request.urlopen(url, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    rain = [float(v) for v in data["properties"]["parameter"]["PRECTOTCORR"].values() if v != -999]
    temp = [float(v) for v in data["properties"]["parameter"]["T2M"].values() if v != -999]
    humid = [float(v) for v in data["properties"]["parameter"]["RH2M"].values() if v != -999]
    return sum(rain), sum(temp)/len(temp), sum(humid)/len(humid)

def food_stress_index(rainfall_mm, avg_temp_c, hunger_reports):
    """
    Very simple Food Stress Index (0‑100).
    >70 is considered CRISIS, triggering alerts.
    """
    rain_score = max(0, 100 - rainfall_mm * 1.5)   # 0mm rain = 100, 60mm = 10
    temp_score = max(0, (avg_temp_c - 15) * 10)    # 15°C=0, 25°C=100
    sat_score = (rain_score + temp_score) / 2
    report_bonus = min(40, hunger_reports * 2)     # 20+ reports = max 40
    return min(100, sat_score * 0.6 + report_bonus)