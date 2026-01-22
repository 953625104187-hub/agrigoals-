from flask import Flask, render_template, request, jsonify
import pandas as pd
from dotenv import load_dotenv
import os
from openai import OpenAI
# ========================= # LOAD ENV & OPENAI # =========================
load_dotenv()
client = OpenAI(api_key="abcd1234")
OPENWEATHER_API_KEY = "abcd1234"

# =========================
# FLASK APP
# =========================
app = Flask(__name__)

# =========================
# LOAD DATASETS
# =========================
df_crop = pd.read_csv("reccomand.csv")            # Crop / Pincode dataset
df_emotion = pd.read_csv("augmented_plants.csv")  # Emotion → Plant dataset

# =========================
# BASIC ROUTES
# =========================
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/read')
def explore():
    return render_template('read.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/chatbot')
def chatbot():
    return render_template('chatbot.html')

@app.route('/location')
def location():
    return render_template('location.html')

@app.route('/emotion')
def emotion_page():
    return render_template('emotion.html')

@app.route('/temperature')
def temperature():
    return render_template('temperature.html')

# =========================
# PINCODE → CROP LOGIC
# =========================
@app.route('/get_result', methods=['POST'])
def get_result():
    pincode = request.form.get('pincode')

    if not (pincode and pincode.isdigit() and len(pincode) == 6 and pincode.startswith('6')):
        return jsonify({
            "soil": "⚠️ Please enter a valid Tamil Nadu Pincode!",
            "crop": "N/A",
            "intercrop": "N/A",
            "rainfall": "N/A",
            "temperature": "N/A"
        })

    pincode = int(pincode)
    data = df_crop[df_crop['Pincode'] == pincode]

    climate_info = {
        "Black Soil": {"Rainfall": "500–1000 mm", "Temperature": "25–35 °C"},
        "Red Soil": {"Rainfall": "600–800 mm", "Temperature": "27–33 °C"},
        "Alluvial": {"Rainfall": "1000–2000 mm", "Temperature": "20–30 °C"},
        "Laterite": {"Rainfall": "2000–3000 mm", "Temperature": "24–31 °C"},
        "Coastal Sandy": {"Rainfall": "400–700 mm", "Temperature": "30–38 °C"},
        "Clayey": {"Rainfall": "800–1200 mm", "Temperature": "25–32 °C"},
    }

    if not data.empty:
        soil = data.iloc[0]['SoilType']
        crop = data.iloc[0]['MainCrop']
        intercrop = data.iloc[0]['RecommendedIntercrop']
        rainfall = climate_info.get(soil, {}).get("Rainfall", "Unknown")
        temperature = climate_info.get(soil, {}).get("Temperature", "Unknown")
    else:
        soil = "Location not found"
        crop = intercrop = rainfall = temperature = "N/A"

    return jsonify({
        "soil": soil,
        "crop": crop,
        "intercrop": intercrop,
        "rainfall": rainfall,
        "temperature": temperature
    })

# =========================
# EMOTION → PLANT LOGIC
# =========================
@app.route('/get_emotion_result', methods=['POST'])
def get_emotion_result():
    mood = request.form.get("Mood")
    data = df_emotion[df_emotion['Emotion'].str.lower() == mood.lower()]

    if data.empty:
        return jsonify({
            "emotion": mood,
            "plant": "No plant found",
            "benefit": "N/A",
            "sunlight": "N/A",
            "watering": "N/A"
        })

    row = data.iloc[0]
    return jsonify({
        "emotion": mood,
        "plant": row['Plant Name'],
        "benefit": row['Benefit'],
        "sunlight": row['Sunlight'],
        "watering": row['Watering']
    })

# =========================
# AI AGRICULTURE CHATBOT
# =========================
@app.route('/ai_agri_chatbot', methods=['POST'])
def ai_agri_chatbot():
    user_msg = request.json.get("message", "").strip()
    if not user_msg:
        return jsonify({"reply": "Please ask an agriculture-related question 🌱"})

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=f"You are an agriculture expert. Answer only agriculture-related questions.\n\nQuestion: {user_msg}",
            temperature=0.4
        )
        return jsonify({"reply": response.output_text})
    except Exception:
        return jsonify({"reply": "⚠️ Unable to process now. Try again later."})

# =========================
# WEATHER LOGIC
# =========================
def temp_emoji(temp_c):
    if temp_c <= 0: return "❄️"
    elif temp_c <= 15: return "🧥"
    elif temp_c <= 25: return "🌤️"
    elif temp_c <= 35: return "☀️"
    else: return "🔥"

@app.route('/weather', methods=['POST'])
def get_weather():
    city = request.form.get("city")
    if not city:
        return jsonify({"error": "Please enter a city name"})

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
    response = requests.get(url)
    if response.status_code != 200:
        return jsonify({"error": "City not found or API error"})

    data = response.json()
    if "main" not in data or "weather" not in data:
        return jsonify({"error": "Weather data not found"})

    temp = data["main"]["temp"]
    return jsonify({
        "city": city,
        "temperature": temp,
        "description": data["weather"][0]["description"],
        "humidity": data["main"]["humidity"],
        "emoji": temp_emoji(temp),
        "icon": data["weather"][0]["icon"]
    })


# =========================
# RUN APP
# =========================
if __name__ == '__main__':
    app.run(debug=True)
