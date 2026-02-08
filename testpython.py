#Git hub ver . please use your own api key thank you ! 

from flask import Flask, request, jsonify, send_file
from datetime import datetime, timedelta, timezone
import requests
import os

app = Flask(__name__)

api_key = os.getenv("OPENWEATHER_API_KEY")

if not api_key:
    raise RuntimeError("OPENWEATHER_API_KEY not set")

@app.route("/")
def home():
    return send_file("frontend.html")

@app.route("/weather")
def main():
    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City required"}), 400

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    data = requests.get(url).json()
    print(data)

    if data.get("cod") != 200:
        return jsonify({"error": data.get("message")}), 400
    
    return jsonify({
        "city": data["name"],
        "temp": data["main"]["temp"],
        "weather": data["weather"][0]["description"]

    })

@app.route("/forecast")
def forecast():
    city = request.args.get("city")

    if not city:
        return jsonify({"error": "City required"}), 400

    # 1. Get lat/lon from city
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={api_key}&units=metric"
    data = requests.get(url).json()

    if data.get("cod") != "200":
        return jsonify({"error": data.get("message")}), 400
    
    timezone_offset = data["city"]["timezone"]
    tz = timezone(timedelta(seconds=timezone_offset))
    
    today = datetime.now(tz).date()
    hourly = []

    for item in data["list"]:
        dt = datetime.fromtimestamp(item["dt"], tz=timezone.utc).astimezone(tz)
        day_name = dt.strftime("%A")
        date_str = dt.strftime("%Y-%m-%d")

        if dt.date() == today:
            hourly.append({
                "day" : dt.strftime("%A"),
                "date" : dt.strftime("%Y-%m-%d"),
                "time": dt.strftime("%H:%M"),
                "temp": item["main"]["temp"],
                "description": item["weather"][0]["description"]
            })

        if len(hourly) == 8:  # 24 hours / 3 = 8 entries
            break
    
    if hourly:
        avg_temp = sum(h["temp"] for h in hourly) / len(hourly)
    else:
        avg_temp = None
        

    return jsonify({
        "city": data["city"]["name"],
        "date": today.isoformat(),
        "timezone_offset": timezone_offset,
        "forecast": hourly,
        "avg_temp": avg_temp
    })



if __name__ == "__main__":
    app.run(debug=True)
