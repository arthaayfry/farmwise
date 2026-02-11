import requests
import numpy as np
from datetime import datetime
from collections import defaultdict


# =====================================================
# 1. LOCATION INPUT
# =====================================================
use_custom = input("Do you want to enter a custom location? (y/n): ").strip().lower()

if use_custom == 'y':
    latitude = float(input("Enter latitude: "))
    longitude = float(input("Enter longitude: "))
else:
    try:
        response = requests.get("https://ipinfo.io/json", timeout=5)
        data = response.json()
        loc = data['loc'].split(',')
        latitude = float(loc[0])
        longitude = float(loc[1])
    except Exception:
        latitude, longitude = 19.0728, 72.8826  # Mumbai fallback

print(f"\n🌍 Location: {latitude}, {longitude}")


# =====================================================
# 2. OPENWEATHER CONFIG
# =====================================================
API_KEY = "730132547bca70ccefd9e33345572aab"   # <-- Put your key here
URL = "https://api.openweathermap.org/data/2.5/forecast"

params = {
    "lat": latitude,
    "lon": longitude,
    "appid": API_KEY,
    "units": "metric"
}

response = requests.get(URL, params=params, timeout=10)

if response.status_code != 200:
    raise Exception("OpenWeather API failed")

data = response.json()["list"]


# =====================================================
# 3. GROUP DATA BY DATE
# =====================================================
daily_data = defaultdict(lambda: {
    "temp": [],
    "humidity": [],
    "rain": []
})

for entry in data:

    date = datetime.fromtimestamp(entry["dt"]).date()

    daily_data[date]["temp"].append(entry["main"]["temp"])
    daily_data[date]["humidity"].append(entry["main"]["humidity"])
    daily_data[date]["rain"].append(
        entry.get("rain", {}).get("3h", 0)
    )


# =====================================================
# 4. EXTENDED AGRICULTURAL RULES
# =====================================================
def get_advisory(avg_temp, avg_humidity, total_rain):

    advice = []

    # -----------------------
    # TEMPERATURE RULES
    # -----------------------
    if avg_temp > 38:
        advice.append("Extreme heat: Avoid field work and daytime irrigation")
    elif avg_temp > 35:
        advice.append("High temperature: Perform field activities in early morning/evening")
    elif avg_temp < 15:
        advice.append("Low temperature: Risk of cold stress, avoid sowing sensitive crops")
    elif 20 <= avg_temp <= 30:
        advice.append("Optimal temperature: Suitable for most farming activities")

    # -----------------------
    # RAINFALL RULES
    # -----------------------
    if total_rain == 0:
        advice.append("No rainfall: Irrigation is necessary")
    elif total_rain < 5:
        advice.append("Very low rainfall: Light irrigation recommended")
    elif 5 <= total_rain <= 20:
        advice.append("Moderate rainfall: Reduce irrigation and monitor soil moisture")
    elif 20 < total_rain <= 40:
        advice.append("Heavy rainfall: Avoid fertilizer and pesticide application")
    elif total_rain > 40:
        advice.append("Excessive rainfall: Risk of waterlogging, delay sowing and field work")

    # -----------------------
    # HUMIDITY RULES
    # -----------------------
    if avg_humidity > 85:
        advice.append("Very high humidity: High risk of fungal diseases")
    elif 70 <= avg_humidity <= 85:
        advice.append("High humidity: Increased pest and disease risk, monitor crops")
    elif avg_humidity < 40:
        advice.append("Low humidity: Risk of moisture stress, ensure adequate irrigation")
    elif 50 <= avg_humidity <= 70:
        advice.append("Ideal humidity: Favorable for crop growth")

    # -----------------------
    # FARM OPERATION RULES
    # -----------------------
    if total_rain < 10 and avg_humidity < 70:
        advice.append("Suitable conditions for spraying and fertilizer application")

    if total_rain > 25 or avg_humidity > 80:
        advice.append("Avoid spraying operations due to poor effectiveness")

    if avg_temp > 32 and total_rain < 5:
        advice.append("Mulching recommended to reduce soil moisture loss")

    if total_rain > 30 and avg_humidity > 75:
        advice.append("Improve field drainage to prevent root damage")

    # -----------------------
    # FALLBACK
    # -----------------------
    if not advice:
        advice.append("Normal conditions: Continue regular farming practices")

    return list(set(advice))


# =====================================================
# 5. DAILY AGGREGATION + ADVISORY
# =====================================================
print("\n🌾 DAILY WEATHER-BASED FARMING ADVISORY\n")

for day, values in daily_data.items():

    avg_temp = round(np.mean(values["temp"]), 2)
    avg_humidity = round(np.mean(values["humidity"]), 2)
    total_rain = round(np.sum(values["rain"]), 2)

    advisory = get_advisory(
        avg_temp,
        avg_humidity,
        total_rain
    )

    print(f"📅 Date: {day}")
    print(f"   Avg Temp     : {avg_temp} °C")
    print(f"   Avg Humidity : {avg_humidity} %")
    print(f"   Rainfall     : {total_rain} mm")

    print("   Recommendation:")
    for a in advisory:
        print(f"   - {a}")

    print("-" * 50)
