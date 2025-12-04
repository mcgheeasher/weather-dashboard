from flask import Flask, render_template_string, request
import requests

app = Flask(__name__)

# --- CONFIG: replace OPENWEATHER_API_KEY if you want to use a different one ---
OPENWEATHER_API_KEY = "b34063896b7552583a71d7864215b439"   # your OpenWeatherMap key (keep secret)
PEXELS_API_KEY = "qTzI4ve9or65bHg266qLH0P8WrV8SG0HsONHb9fhk6iKz0YMkldQqQXr"  # your Pexels key (from your message)

# default fallback background (public Unsplash image)
DEFAULT_BG = "https://images.unsplash.com/photo-1502082553048-f009c37129b9?auto=format&fit=crop&w=1350&q=80"

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Weather Dashboard</title>
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <style>
        html,body { height:100%; margin:0; font-family: Arial, Helvetica, sans-serif; }
        body {
            color: #fff;
            text-align: center;
            min-height: 100%;
            position: relative;
            overflow: hidden;
            background-image: url('{{background}}');
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }
        .overlay { position: absolute; inset:0; background: rgba(0,0,0,0.25); z-index:0; }
        header { position: relative; z-index:2; padding: 28px 12px 6px; }
        form { margin-top: 12px; position: relative; z-index:2; }
        input[type="text"] {
            padding: 10px 12px;
            border-radius: 8px;
            border: none;
            width: 220px;
            max-width: 70%;
            font-size: 16px;
        }
        button {
            padding: 10px 14px;
            margin-left:8px;
            border-radius: 8px;
            border: none;
            background: #1e90ff;
            color: #fff;
            font-weight: 600;
            cursor: pointer;
        }
        .weather-box {
            position: relative;
            z-index:2;
            display:inline-block;
            background: rgba(0,0,0,0.55);
            padding: 18px 26px;
            border-radius: 12px;
            margin-top: 18px;
            text-align:center;
            backdrop-filter: blur(4px);
        }
        .city { font-size:20px; margin-bottom:6px; font-weight:600; }
        .temp { font-size:48px; font-weight:700; margin:6px 0; }
        .desc { font-size:18px; margin-bottom:6px; text-transform: capitalize; }
        img.icon { width:96px; height:96px; display:block; margin:0 auto 6px; }

        /* Snow/Rain overlays (z-index above background, below content) */
        .effect-layer { position: absolute; top:0; left:0; width:100%; height:100%; pointer-events:none; z-index:1; }
        .snow .flake, .rain .drop {
            position: absolute; top:-10px; opacity:0.85; will-change: transform;
            animation-name: fall; animation-iteration-count: infinite; animation-timing-function: linear;
        }
        .snow .flake { width:8px; height:8px; background: white; border-radius:50%; }
        .rain .drop { width:2px; height:14px; background: rgba(173,216,230,0.9); border-radius:2px; }

        @keyframes fall {
            0% { transform: translateY(-10vh); }
            100% { transform: translateY(110vh); }
        }

        /* small-screen adjustments */
        @media (max-width:480px) {
          .temp { font-size:36px; }
          img.icon { width:72px; height:72px; }
        }

        /* small attribution */
        .attribution { position: fixed; left:8px; bottom:6px; font-size:12px; color: rgba(255,255,255,0.85); z-index:3; }
    </style>
</head>
<body>
    <div class="overlay"></div>

    <header>
        <h1 style="margin:0;font-size:28px;">Weather Dashboard</h1>
        <form method="get" onsubmit="">
            <input type="text" name="city" placeholder="Enter city (e.g., Oak Park, MI)" value="{{request_city|default('')|e}}">
            <button type="submit">Get Weather</button>
        </form>
    </header>

    {% if weather %}
        <!-- effect layer for rain/snow -->
        <div class="effect-layer">
            {% if weather.main == 'Snow' %}
            <div class="snow">
                {% for i in range(40) %}
                    <div class="flake" style="left:{{ (i*3.7)%100 }}%; animation-duration: {{ 4 + (i%5) }}s; opacity: {{0.6 + (i%4)/10}};"></div>
                {% endfor %}
            </div>
            {% elif weather.main == 'Rain' %}
            <div class="rain">
                {% for i in range(60) %}
                    <div class="drop" style="left:{{ (i*1.6)%100 }}%; animation-duration: {{ 0.9 + (i%4)/2 }}s; opacity: {{0.5 + (i%3)/10}};"></div>
                {% endfor %}
            </div>
            {% endif %}
        </div>

        <main style="position:relative; z-index:2;">
            <div class="weather-box" role="region" aria-label="Weather result">
                <div class="city">{{ weather.name }}</div>
                <img class="icon" src="https://openweathermap.org/img/wn/{{ weather.icon }}@2x.png" alt="weather icon">
                <div class="temp">{{ weather.temp }}°F</div>
                <div class="desc">{{ weather.description }}</div>
            </div>
        </main>
    {% else %}
        <main style="position:relative; z-index:2; margin-top: 30px;">
            <p style="color:rgba(255,255,255,0.95)">Type a city and press Get Weather — background images are fetched from Pexels.</p>
        </main>
    {% endif %}

    <div class="attribution">Images via Pexels · Weather icons via OpenWeatherMap</div>
</body>
</html>
"""

# ---- helper: fetch best city image from Pexels ----
def get_city_image_from_pexels(city, weather_main=None):
    # Query Pexels for "city skyline" and weather_main to bias results
    headers = {"Authorization": PEXELS_API_KEY}
    # Build a friendly query: "city skyline" + weather keyword (optional)
    q = f"{city} skyline"
    if weather_main:
        q = f"{city} skyline {weather_main}"
    try:
        resp = requests.get(
            "https://api.pexels.com/v1/search",
            params={"query": q, "per_page": 1, "orientation": "landscape"},
            headers=headers,
            timeout=6,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("photos"):
            # prefer 'landscape' / 'large' depending on response structure
            photo = data["photos"][0]
            # the Pexels photo src object contains multiple sizes; use 'landscape' or 'large'
            src = photo.get("src", {})
            return src.get("landscape") or src.get("large") or src.get("original")
    except Exception as e:
        # don't crash on Pexels failures — fallback to default
        print("Pexels error:", e)
    return DEFAULT_BG

@app.route("/", methods=["GET"])
def home():
    city = request.args.get("city", "").strip()
    weather = None
    background = DEFAULT_BG

    if city:
        # Call OpenWeatherMap API (imperial = Fahrenheit)
        ow_url = f"http://api.openweathermap.org/data/2.5/weather"
        try:
            r = requests.get(ow_url, params={"q": city, "units": "imperial", "appid": OPENWEATHER_API_KEY}, timeout=6)
            r.raise_for_status()
            data = r.json()
        except Exception as e:
            print("OpenWeather error:", e)
            data = {}

        if data.get("main"):
            # extract weather data
            w = data["weather"][0]
            main = w.get("main", "")
            desc = w.get("description", "")
            icon = w.get("icon", "")
            temp = round(data["main"].get("temp", 0))
            name = data.get("name", city)

            weather = {
                "name": name,
                "temp": temp,
                "description": desc,
                "icon": icon,
                "main": main
            }

            # fetch background image from Pexels (server-side)
            # try with city + main weather, fall back to city alone, then default
            bg = get_city_image_from_pexels(city, main)
            if not bg or bg == DEFAULT_BG:
                bg = get_city_image_from_pexels(city, None)
            background = bg or DEFAULT_BG

    return render_template_string(HTML, weather=weather, background=background, request_city=city)


if __name__ == "__main__":
    # Be sure you started this with sudo (or run a reverse proxy) if using port 80
    app.run(host="0.0.0.0", port=80)
