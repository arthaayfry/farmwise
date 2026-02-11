import requests
import pandas as pd
import numpy as np
import pickle
import xgboost as xgb
from datetime import datetime
from collections import defaultdict
import sys

NASA_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/forecast"

OPENWEATHER_API_KEY = "730132547bca70ccefd9e33345572aab"

START_DATE = "19840101"
END_DATE = "20231231"

CROP_FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

FERT_FEATURES = [
    "N", "P", "K",
    "temperature", "humidity",
    "ph", "rainfall",
    "crop_enc"
]

def load_models():

    try:
        crop_model = xgb.XGBClassifier()
        crop_model.load_model("models/xgboost_model.json")

        with open("models/label_encoder.pkl", "rb") as f:
            crop_encoder = pickle.load(f)

        with open("fertilizer_recommender_model.pkl", "rb") as f:
            fert_model = pickle.load(f)

        with open("fertilizer_crop_encoder.pkl", "rb") as f:
            fert_crop_encoder = pickle.load(f)

        with open("fertilizer_label_encoder.pkl", "rb") as f:
            fert_label_encoder = pickle.load(f)

    except Exception as e:
        print("❌ Model loading failed:", e)
        sys.exit(1)

    return crop_model, crop_encoder, fert_model, fert_crop_encoder, fert_label_encoder

def get_location():

    use_custom = input("Do you want to enter a custom location? (y/n): ").strip().lower()

    if use_custom == "y":
        lat = float(input("Latitude: "))
        lon = float(input("Longitude: "))
    else:
        try:
            r = requests.get("https://ipinfo.io/json", timeout=5)
            loc = r.json()["loc"].split(",")
            lat, lon = float(loc[0]), float(loc[1])
        except:
            lat, lon = 19.0728, 72.8826

    print(f"\n🌍 Location: {lat}, {lon}")
    return lat, lon

def get_soil():

    print("\n🌱 Enter Soil Details")

    try:
        soil = {
            "N": float(input("Nitrogen (N): ")),
            "P": float(input("Phosphorus (P): ")),
            "K": float(input("Potassium (K): ")),
            "ph": float(input("Soil pH: "))
        }
    except:
        print("❌ Invalid soil input")
        sys.exit(1)

    return soil

def get_climate(lat, lon):

    params = {
        "parameters": "T2M,PRECTOTCORR",
        "community": "AG",
        "latitude": lat,
        "longitude": lon,
        "start": START_DATE,
        "end": END_DATE,
        "format": "JSON"
    }

    try:
        r = requests.get(NASA_URL, params=params, timeout=20)
        data = r.json()["properties"]["parameter"]

        temp = list(data["T2M"].values())
        rain = list(data["PRECTOTCORR"].values())

        return {
            "temperature": float(np.mean(temp)),
            "rainfall": float(np.sum(rain) / 40)
        }

    except:
        print("⚠️ NASA POWER failed, using default climate")

        return {
            "temperature": 26.0,
            "rainfall": 800.0
        }

def get_forecast_and_advisory(lat, lon):

    params = {
        "lat": lat,
        "lon": lon,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric"
    }

    try:
        r = requests.get(OPENWEATHER_URL, params=params, timeout=10)
        data = r.json()["list"]

    except:
        print("⚠️ OpenWeather failed, using default forecast")

        return [], 65.0


    daily = defaultdict(lambda: {"temp": [], "humidity": [], "rain": []})

    for d in data:
        day = datetime.fromtimestamp(d["dt"]).date()

        daily[day]["temp"].append(d["main"]["temp"])
        daily[day]["humidity"].append(d["main"]["humidity"])
        daily[day]["rain"].append(d.get("rain", {}).get("3h", 0))


    advisories = []
    humid_vals = []


    for day, v in daily.items():

        avg_temp = np.mean(v["temp"])
        avg_hum = np.mean(v["humidity"])
        rain = np.sum(v["rain"])

        humid_vals.append(avg_hum)

        msg = []

        if avg_temp > 35:
            msg.append("High heat – avoid midday field work")

        if rain < 5:
            msg.append("Low rainfall – irrigation needed")

        if rain > 30:
            msg.append("Heavy rain – delay sowing/spraying")

        if avg_hum > 80:
            msg.append("High humidity – disease risk")

        advisories.append({
            "date": str(day),
            "advice": msg if msg else ["Normal conditions"]
        })


    return advisories, float(np.mean(humid_vals))

def run():

    crop_model, crop_enc, fert_model, fert_crop_enc, fert_label_enc = load_models()

    lat, lon = get_location()
    soil = get_soil()

    climate = get_climate(lat, lon)
    advisory, avg_humidity = get_forecast_and_advisory(lat, lon)

    crop_input = np.array([[
        soil["N"],
        soil["P"],
        soil["K"],
        climate["temperature"],
        avg_humidity,
        soil["ph"],
        climate["rainfall"]
    ]], dtype=float)

    X_crop = pd.DataFrame(crop_input, columns=CROP_FEATURES)

    crop_idx = int(
        crop_model.predict(X_crop, validate_features=False)[0]
    )

    crop = crop_enc.inverse_transform([crop_idx])[0]

    try:
        crop_code = fert_crop_enc.transform([crop])[0]
    except:
        crop_code = 0


    fert_input = np.array([[
        soil["N"],
        soil["P"],
        soil["K"],
        climate["temperature"],
        avg_humidity,
        soil["ph"],
        climate["rainfall"],
        crop_code
    ]], dtype=float)

    X_fert = pd.DataFrame(fert_input, columns=FERT_FEATURES)

    fert_idx = int(fert_model.predict(X_fert)[0])

    fertilizer = fert_label_enc.inverse_transform([fert_idx])[0]

    print("\n===============================")
    print("🌾 FINAL RECOMMENDATION")
    print("===============================")

    print("Recommended Crop      :", crop)
    print("Recommended Fertilizer:", fertilizer)

    print("\n📅 5-Day Advisory")

    if not advisory:
        print("No forecast available")

    for d in advisory:
        print(f"{d['date']} → {', '.join(d['advice'])}")

    print("\n✅ System executed successfully")


if __name__ == "__main__":
    run()
