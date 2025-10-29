import requests
from datetime import datetime

def get_weather_by_city(city):
    url = f"https://wttr.in/{city}?format=j1"
    r = requests.get(url)
    data = r.json()["current_condition"][0]
    return {
        "city": city.title(),
        "temp": float(data["temp_C"]),
        "humidity": int(data["humidity"]),
        "wind": float(data["windspeedKmph"]),
        "time": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

def get_weather_by_coords(lat, lon):
    url = f"https://wttr.in/{lat},{lon}?format=j1"
    r = requests.get(url)
    data = r.json()["current_condition"][0]
    return {
        "city": f"({lat}, {lon})",
        "temp": float(data["temp_C"]),
        "humidity": int(data["humidity"]),
        "wind": float(data["windspeedKmph"]),
        "time": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
