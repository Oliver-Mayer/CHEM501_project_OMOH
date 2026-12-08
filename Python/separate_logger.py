from paho.mqtt import client as mqtt
from datetime import datetime
import csv
import os
import time
import requests

# ---------------- Settings ----------------
MQTT_BROKER = "pf-c0uudk9ksjw7kkm9chm5.cedalo.cloud" #address of the MQTT broker
MQTT_PORT = 1883 #general port used for MQTT connections
MQTT_TOPIC = "OM-OH/#" #topic to subscribe to for room sensor data

WEATHER_URL = "https://api.open-meteo.com/v1/forecast" #URL for Open-Meteo API to fetch current weather data
WEATHER_PARAMS = {
    "latitude": 53.4084, #coordinates of the location for which to fetch weather data (liverpool in this case)
    "longitude": -2.9916, #^
    "current": ["temperature_2m", "relative_humidity_2m"], #the parameters wanting to be fetched
    "timezone": "Europe/London",
}
WEATHER_CHECK_SECONDS = 60 #checks the weather every 60 seconds, but will only log if the observation time has changed

room_header = ["timestamp", "temperature", "humidity"] #the data that will be logged from the room sensor (header for CSV file)
weather_header = [ #the data that will be logged from the weather API (header for CSV file)
    "timestamp",            # when we fetched it
    "observation_time",     # time Open-Meteo says the data is for
    "temperature",
    "humidity",
]

# ---------------- File setup ----------------
os.makedirs("data", exist_ok=True) #makes a folder called "data" if it doesn't already exist to store the CSV files
stamp = datetime.now().strftime("%Y%m%d_%H%M%S") #generates a timestamp for the CSV filenames

room_filename = os.path.join("data", f"room_data_{stamp}.csv") #creates a filename for the room data CSV file with the timestamp and places it into the data folder
weather_filename = os.path.join("data", f"weather_data_{stamp}.csv") #creates a filename for the weather data CSV file with the timestamp and places it into the data folder

with open(room_filename, "w", newline="") as f:
    csv.writer(f).writerow(room_header) #writes the header row to the room data CSV file

with open(weather_filename, "w", newline="") as f:
    csv.writer(f).writerow(weather_header) #writes the header row to the weather data CSV file

# ---------------- Room sensor (MQTT) ----------------
current_temperature = None #defines the current temperature variable to be used in the on_message function
current_humidity = None #defines the current humidity variable to be used in the on_message function


def on_message(client, userdata, msg): #
    global current_temperature, current_humidity #defines the temp and humidity outside of the function so can be used anywhere without local error

    try:
        value = float(msg.payload.decode())
    except ValueError:
        return  # ignore non-numeric payloads

    if "temperature" in msg.topic:
        current_temperature = value

    elif "humidity" in msg.topic:
        current_humidity = value

        if current_temperature is not None:
            with open(room_filename, "a", newline="") as f:
                csv.writer(f).writerow([
                    datetime.now(),
                    current_temperature,
                    current_humidity,
                ])


# ---------------- Outside weather (Open-Meteo) ----------------
last_observation_time = None


def log_weather():
    """Fetch current weather and append a row only if it is a new observation."""
    global last_observation_time

    try:
        response = requests.get(WEATHER_URL, params=WEATHER_PARAMS, timeout=10)
        response.raise_for_status()
        current = response.json()["current"]
    except (requests.RequestException, KeyError, ValueError) as e:
        print("Weather fetch failed, will retry:", e)
        return

    observation_time = current["time"]
    if observation_time == last_observation_time:
        return  # same data as last time, don't duplicate it

    last_observation_time = observation_time

    with open(weather_filename, "a", newline="") as f:
        csv.writer(f).writerow([
            datetime.now(),
            observation_time,
            current["temperature_2m"],
            current["relative_humidity_2m"],
        ])
    print("Weather logged:", observation_time)


# ---------------- Run ----------------
client = mqtt.Client()
client.on_message = on_message
client.connect(MQTT_BROKER, MQTT_PORT)
client.subscribe(MQTT_TOPIC)

# MQTT runs in a background thread so the weather loop can run independently
client.loop_start()

print(f"Logging room data to    {room_filename}")
print(f"Logging weather data to {weather_filename}")
print("Press Ctrl+C to stop.")

try:
    while True:
        log_weather()
        time.sleep(WEATHER_CHECK_SECONDS)

except KeyboardInterrupt:
    print("Stopping collection...")
    client.loop_stop()
    client.disconnect()


#please send