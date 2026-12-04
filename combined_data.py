from paho.mqtt import client as mqtt
from datetime import datetime
import csv
import os
import time
import requests

# ---------------- Settings ----------------
MQTT_BROKER = "pf-c0uudk9ksjw7kkm9chm5.cedalo.cloud"
MQTT_PORT = 1883
MQTT_TOPIC = "OM-OH/#"

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_PARAMS = {
    "latitude": 53.4084,
    "longitude": -2.9916,
    "current": ["temperature_2m", "relative_humidity_2m", "wind_speed_10m"],
    "timezone": "Europe/London",
}
# Open-Meteo "current" data only updates every ~15 min, so there is no point
# calling the API on every sensor reading. Refresh every 10 minutes instead.
WEATHER_REFRESH_SECONDS = 600

header = [
    "timestamp",
    "room_temperature",
    "room_humidity",
    "outside_temperature",
    "outside_humidity",
    "outside_wind_speed",
]

# ---------------- State ----------------
current_temperature = None
current_humidity = None

weather_cache = {"temperature": None, "humidity": None, "wind": None}
last_weather_fetch = 0  # epoch seconds


# ---------------- CSV setup ----------------
os.makedirs("data", exist_ok=True)

filename = os.path.join(
    "data",
    f"combined_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
)

with open(filename, "w", newline="") as f:
    csv.writer(f).writerow(header)


# ---------------- Weather ----------------
def get_outside_weather():
    """Return cached Open-Meteo data, refreshing it if it is stale.
    If the request fails, the last good values are kept (or None at the start)."""
    global last_weather_fetch

    if time.time() - last_weather_fetch < WEATHER_REFRESH_SECONDS:
        return weather_cache

    try:
        response = requests.get(WEATHER_URL, params=WEATHER_PARAMS, timeout=10)
        response.raise_for_status()
        current = response.json()["current"]

        weather_cache["temperature"] = current["temperature_2m"]
        weather_cache["humidity"] = current["relative_humidity_2m"]
        weather_cache["wind"] = current["wind_speed_10m"]
        last_weather_fetch = time.time()
        print("Weather updated:", weather_cache)

    except (requests.RequestException, KeyError, ValueError) as e:
        print("Weather fetch failed, using previous values:", e)
        # Wait a minute before retrying so a failing API isn't hit every message
        last_weather_fetch = time.time() - WEATHER_REFRESH_SECONDS + 60

    return weather_cache


# ---------------- MQTT ----------------
def on_message(client, userdata, msg):
    global current_temperature, current_humidity

    try:
        value = float(msg.payload.decode())
    except ValueError:
        return  # ignore non-numeric payloads

    if "temperature" in msg.topic:
        current_temperature = value

    elif "humidity" in msg.topic:
        current_humidity = value

        if current_temperature is not None:
            outside = get_outside_weather()

            with open(filename, "a", newline="") as f:
                csv.writer(f).writerow([
                    datetime.now(),
                    current_temperature,
                    current_humidity,
                    outside["temperature"],
                    outside["humidity"],
                    outside["wind"],
                ])


client = mqtt.Client()
client.on_message = on_message
client.connect(MQTT_BROKER, MQTT_PORT)
client.subscribe(MQTT_TOPIC)

try:
    print(f"Logging to {filename} (Ctrl+C to stop)")
    client.loop_forever()

except KeyboardInterrupt:
    print("Stopping collection...")
    client.disconnect()