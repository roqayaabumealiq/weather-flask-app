from flask import Flask, render_template, request, redirect, url_for, flash, Response
from datetime import datetime
from database import init_db, insert_weather, fetch_recent, fetch_all
import requests, json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret'  # غيّريه لاحقًا
DB_PATH = 'weather.db'

# تهيئة قاعدة البيانات (Flask 3 بدون before_first_request)
with app.app_context():
    init_db(DB_PATH)

WTTR_BASE = "https://wttr.in"

def _is_float(s: str) -> bool:
    try:
        float(s)
        return True
    except:
        return False

def fetch_weather(city: str = "", lat: str = "", lon: str = ""):
    """ترجع (label, temp_c, humidity, wind_kmph, observed_at)"""
    if city:
        url = f"{WTTR_BASE}/{city}"
    elif lat and lon and _is_float(lat) and _is_float(lon):
        url = f"{WTTR_BASE}/{lat},{lon}"
    else:
        raise ValueError("Please provide a city or valid coordinates.")
    url += "?format=j1"

    r = requests.get(url, timeout=15)
    r.raise_for_status()
    data = r.json()
    cc = data["current_condition"][0]

    temp_c = float(cc["temp_C"])
    humidity = int(cc["humidity"])
    wind_kmph = float(cc["windspeedKmph"])
    observed_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    label = city if city else f"{float(lat):.4f},{float(lon):.4f}"
    return label, temp_c, humidity, wind_kmph, observed_at

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        mode = request.form.get('mode', 'city')
        try:
            if mode == 'city':
                city = (request.form.get('city') or '').strip()
                if not city:
                    raise ValueError('Please enter a city name.')
                label, temp, hum, wind, observed = fetch_weather(city=city)
            else:
                lat = (request.form.get('lat') or '').strip()
                lon = (request.form.get('lon') or '').strip()
                if not lat or not lon:
                    raise ValueError('Please enter both latitude and longitude.')
                label, temp, hum, wind, observed = fetch_weather(lat=lat, lon=lon)

            insert_weather(DB_PATH, label, temp, hum, wind, observed,
                           datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            flash('✓ Saved successfully', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            flash(f'✖ {str(e)}', 'danger')

    recent = fetch_recent(DB_PATH, limit=20)
    chart_labels = [row[5] for row in reversed(recent)]  # inserted_at
    chart_temps  = [row[1] for row in reversed(recent)]  # temperature_c
    return render_template('index.html',
                           recent=recent,
                           chart_labels=json.dumps(chart_labels, ensure_ascii=False),
                           chart_temps=json.dumps(chart_temps))

@app.get('/export.csv')
def export_csv():
    rows = fetch_all(DB_PATH)
    headers = ['city', 'temperature_c', 'humidity', 'wind_kmph', 'observed_at', 'inserted_at']
    lines = [",".join(headers)]
    for row in rows:
        lines.append(",".join(str(x) for x in row))
    csv_data = "\n".join(lines)
    return Response(csv_data, mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=weather_history.csv'})

if __name__ == '__main__':
    app.run(debug=True)
