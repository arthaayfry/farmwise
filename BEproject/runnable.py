from flask import Flask, request, render_template_string
from docx import Document
import requests
import pandas as pd
import numpy as np
import pickle
import xgboost as xgb
from datetime import datetime
from collections import defaultdict
import os

app = Flask(__name__)

# =====================================================
# CONFIG
# =====================================================

NASA_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/forecast"

OPENWEATHER_API_KEY = "730132547bca70ccefd9e33345572aab"   # <-- Put your key here

START_DATE = "19840101"
END_DATE = "20231231"

CROP_FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

FERT_FEATURES = [
    "N", "P", "K",
    "temperature", "humidity",
    "ph", "rainfall",
    "crop_enc"
]


# =====================================================
# LOAD MODELS
# =====================================================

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


# =====================================================
# AUTO LOCATION
# =====================================================

def get_auto_location():

    try:
        r = requests.get("https://ipinfo.io/json", timeout=5)
        loc = r.json()["loc"].split(",")

        return float(loc[0]), float(loc[1])

    except:
        # Maharashtra fallback
        return 19.7515, 75.7139


# =====================================================
# EXTRACT SOIL VALUES
# =====================================================

def extract_soil_values(docx_path):

    doc = Document(docx_path)

    results = {
        "ph": None,
        "N": None,
        "P": None,
        "K": None
    }

    keywords = {
        "ph": ["pH", "पीएच"],
        "N": ["नाइट्रोजन", "(N)"],
        "P": ["फास्फोरस", "(P)"],
        "K": ["पोटैशियम", "(K)"]
    }

    for table in doc.tables:

        for row in table.rows:

            cells = [c.text.strip() for c in row.cells]

            for i, cell in enumerate(cells):

                for key, words in keywords.items():

                    if any(w in cell for w in words):

                        if i + 1 < len(cells):

                            val = cells[i+1].replace("\n", "").strip()

                            if val.replace(".", "").isdigit():

                                results[key] = float(val)

    return results


# =====================================================
# CLIMATE DATA (NASA)
# =====================================================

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

        return {
            "temperature": 26.0,
            "rainfall": 800.0
        }


# =====================================================
# FORECAST + ADVISORY
# =====================================================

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

        return [], 65.0


    daily = defaultdict(lambda: {
        "temp": [],
        "humidity": [],
        "rain": []
    })


    for d in data:

        day = datetime.fromtimestamp(d["dt"]).date()

        daily[day]["temp"].append(d["main"]["temp"])
        daily[day]["humidity"].append(d["main"]["humidity"])
        daily[day]["rain"].append(d.get("rain", {}).get("3h", 0))


    advisories = []
    humid_vals = []


    for day, v in daily.items():

        t = np.mean(v["temp"])
        h = np.mean(v["humidity"])
        r = np.sum(v["rain"])

        humid_vals.append(h)

        msg = []

        if t > 35:
            msg.append("High heat – avoid field work")

        if r < 5:
            msg.append("Low rainfall – irrigation needed")

        if r > 30:
            msg.append("Heavy rain – delay sowing")

        if h > 80:
            msg.append("High humidity – disease risk")


        advisories.append({
            "date": str(day),
            "advice": msg if msg else ["Normal conditions"]
        })


    return advisories, float(np.mean(humid_vals))


# =====================================================
# HTML UI
# =====================================================

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>AI Crop Recommendation</title>
</head>

<body style="font-family:Arial; padding:40px; background:#f4f6f9;">

<h2>🌾 AI Crop Recommendation System</h2>

<form method="POST" action="/predict" enctype="multipart/form-data">

Upload Soil Health Card (DOCX):
<input type="file" name="file" required><br><br>

<button type="submit">Get Recommendation</button>

</form>

<hr>

<div>
{{result}}
</div>

</body>
</html>
"""


# =====================================================
# ROUTES
# =====================================================

@app.route("/")
def home():
    return render_template_string(HTML, result="")


@app.route("/predict", methods=["POST"])
def predict():

    # Location
    lat, lon = get_auto_location()

    # File
    file = request.files["file"]

    if not file.filename.endswith(".docx"):
        return "Please upload DOCX file only."


    temp_path = "temp.docx"
    file.save(temp_path)

    soil = extract_soil_values(temp_path)

    os.remove(temp_path)


    if None in soil.values():
        return "Could not extract all soil values."


    # Climate
    climate = get_climate(lat, lon)

    advisory, avg_humidity = get_forecast_and_advisory(lat, lon)


    # ================= Crop Prediction =================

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

    crop = crop_encoder.inverse_transform([crop_idx])[0]


    # ================= Fertilizer Prediction =================

    try:
        crop_code = fert_crop_encoder.transform([crop])[0]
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

    fertilizer = fert_label_encoder.inverse_transform([fert_idx])[0]


    # ================= OUTPUT =================

    result_html = f"""
    <h2>🌾 AI Crop Recommendation Result</h2>

    <hr>

    <h3>📍 Location</h3>
    <p>Latitude: {lat:.4f} <br> Longitude: {lon:.4f}</p>

    <h3>🌱 Soil Parameters</h3>

    <table border="1" cellpadding="8">
        <tr><th>Parameter</th><th>Value</th></tr>
        <tr><td>pH</td><td>{soil['ph']}</td></tr>
        <tr><td>Nitrogen (N)</td><td>{soil['N']} kg/ha</td></tr>
        <tr><td>Phosphorus (P)</td><td>{soil['P']} kg/ha</td></tr>
        <tr><td>Potassium (K)</td><td>{soil['K']} kg/ha</td></tr>
    </table>

    <h3>🌦 Climate Summary</h3>

    <p>
    Temperature: {climate['temperature']:.1f} °C <br>
    Rainfall: {climate['rainfall']:.1f} mm <br>
    Humidity: {avg_humidity:.1f} %
    </p>

    <h3>✅ Recommendations</h3>

    <p>
    <b>Crop:</b> {crop} 🌾 <br>
    <b>Fertilizer:</b> {fertilizer} 🧪
    </p>

    <h3>📅 5-Day Weather Advisory</h3>

    <table border="1" cellpadding="8">
        <tr>
            <th>Date</th>
            <th>Advice</th>
        </tr>
    """


    for d in advisory:

        result_html += f"""
        <tr>
            <td>{d['date']}</td>
            <td>{', '.join(d['advice'])}</td>
        </tr>
        """


    result_html += """
    </table>

    <hr>

    <p style="color:green;">
    ✅ Generated by AI-based Crop Recommendation System
    </p>
    """


    return render_template_string(HTML, result=result_html)


# =====================================================
# RUN
# =====================================================

if __name__ == "__main__":
    app.run(debug=True)
