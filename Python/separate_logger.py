# ---------------- Import of Libraries ----------------
from paho.mqtt import client as mqtt
from datetime import datetime
import csv
import os
import time
import requests
import pandas as pd
import math
import sqlite3
import json
from pathlib import Path

# ---------------- Settings ----------------
MQTT_BROKER = "pf-c0uudk9ksjw7kkm9chm5.cedalo.cloud" #address of the MQTT broker
MQTT_PORT = 1883 #general port used for MQTT connections
MQTT_TOPIC = "OM-OH/#" #topic to subscribe to for room sensor data

print(os.getcwd()) #prints the current working directory to the console, which can be useful for debugging and ensuring that the script is running in the expected directory

config_path = Path(__file__).resolve().parent / "config.json" #finds the config.json file which is in the same pyhton file, this json has our weather data stored

with open(config_path, "r") as f: #opens the json file in read mode
    config = json.load(f) #loads the contents of the config.json file into a Python dictionary called config, which can then be used to access the weather data and settings stored in the JSON file

# defines the weather api from the config file
WEATHER_URL = config["weather"]["url"]

#defines the parameters required for the weather API request
WEATHER_PARAMS = {
    "latitude": config["weather"]["latitude"],
    "longitude": config["weather"]["longitude"],
    "current": config["weather"]["current"],
    "timezone": config["weather"]["timezone"]
}

WEATHER_CHECK_SECONDS = config["weather"]["check_seconds"] #retrieves the interval for checking the weather data from the config dicstionary that can be changed

room_header = ["timestamp", "temperature", "humidity"] #the data that will be logged from the room sensor (header for CSV file)
weather_header = [ #the data that will be logged from the weather API (header for CSV file)
    "timestamp",            # when we fetched it
    "observation_time",     # time Open-Meteo says the data is from
    "temperature",
    "humidity",
]

processed_header = ["timestamp", "room_temp", "room_abs_hum", "weather_temp", "weather_abs_hum", "difference"] #header for the processed data CSV file

conn = sqlite3.connect("sensor_data.db", check_same_thread = False) #SQlite database is connected if one exists (will be made otherwise) and data can be feteched from other lines of code (eg the MQTT client)
cursor = conn.cursor() #establishes a cursor object that will be used to execute SQL commands and queries on the database, allowing for interaction with the database to create tables, insert data, and retrieve information

#creates the tables in the database if they don't already exist, defining the structure of the tables and their columns, including data types and primary keys
cursor.execute("""
    CREATE TABLE IF NOT EXISTS processed_data(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exp_id REAL,
    timestamp TEXT,
    room_temperature REAL,
    room_abs REAL,
    weather_temperature REAL,
    weather_abs REAL,
    difference REAL
)
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS room_data(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exp_id REAL,
    timestamp TEXT,
    temperature REAL,
    relative_humidity REAL
)
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS weather_data(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exp_id REAL,
    timestamp TEXT,
    temperature REAL,
    relative_humidity REAL
)
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS experiment_metadata(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exp_id REAL,
    weather_url TEXT,
    latitude REAL,
    longitude REAL,
    weather_parameters TEXT,
    timezone TEXT,
    weather_check_seconds INTEGER
)
""")
#retrieves the max eperiment id from the experiment_metadata table (as this is the first table that is filled), however if ther are none (no experiments logged yet) then it will return 0
cursor.execute("""
SELECT COALESCE(MAX(exp_id), 0)    
""")

exp_id = cursor.fetchone()[0] + 1 #this then adds 1 to the number fetched to create a new experiment id

cursor.execute("""
    INSERT INTO experiment_metadata (
        exp_id,
        weather_url,
        latitude,
        longitude,
        weather_parameters,
        timezone,
        weather_check_seconds
    )
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", (
    #replaces the placeholder values (question marks) in the SQL query with the values below
    exp_id,
    WEATHER_URL,
    WEATHER_PARAMS["latitude"],
    WEATHER_PARAMS["longitude"],
    json.dumps(WEATHER_PARAMS["current"]),
    WEATHER_PARAMS["timezone"],
    WEATHER_CHECK_SECONDS
))

conn.commit() #save changes to database

# ---------------- File setup ----------------
os.makedirs("data", exist_ok = True) #makes a folder called "data" if it doesn't already exist to store the CSV files
os.makedirs("data/raw_data", exist_ok = True) #makes a folder called "raw_data" inside the "data" folder if it doesn't already exist to store the raw data CSV files
os.makedirs("data/processed_data", exist_ok = True) #makes a folder called "processed_data" inside the "data" folder if it doesn't already exist to store the processed data CSV files
stamp = datetime.now().strftime("%Y%m%d_%H%M%S") #generates a timestamp for the CSV filenames

room_filename = os.path.join("data", "raw_data", f"room_data_{stamp}.csv") #creates a filename for the room data CSV file with the timestamp and places it into the data folder
weather_filename = os.path.join("data", "raw_data", f"weather_data_{stamp}.csv") #creates a filename for the weather data CSV file with the timestamp and places it into the data folder
filename_p = os.path.join("data", "processed_data", f"processed_Data{stamp}.csv") #creates a filename for the processed data CSV file with the timestamp and places it into the data folder

with open(room_filename, "w", newline = "") as f:
    csv.writer(f).writerow(room_header) #writes the header row to the room data CSV file

with open(weather_filename, "w", newline = "") as f:
    csv.writer(f).writerow(weather_header) #writes the header row to the weather data CSV file

with open(filename_p, "w", newline = "") as f:
    csv.writer(f).writerow(processed_header) #writes the header row to the processed data CSV file

room_temperature = None #defines the current temperature variable to be used in the on_message function
room_humidity = None #defines the current humidity variable to be used in the on_message function
weather_temperature = None #defines the current weather temperature variable to be used in the on_message function
weather_humidity = None #defines the current weather humidity variable to be used in the on_message function

def calculate_absolute_humudity(temp, rh):
    """Function to calculate absolute humidity from temperature and relative humidity."""
    return (216.7 * ((rh / 100) 
            * 6.112 * math.exp((17.67 * temp) 
            / (temp + 243.5))) / (temp + 273.15))

def on_message(client, userdata, msg): 
    """Function to handle incoming MQTT messages and log room data."""
    global room_temperature, room_humidity #defines the temp and humidity outside of the function so can be used anywhere without local error

    try:
        value = float(msg.payload.decode()) #turns the message into a float so that the values can then be turned to numbers
    except ValueError:
        return  # ignore non-numeric payloads

    if "temperature" in msg.topic:
        room_temperature = value #the temperature in the message is assigned to the current_temperature variable

    elif "humidity" in msg.topic:
        room_humidity = value #the humidity in the message is assigned to the current_humidity variable

        #if the temperature has a value, then the following code will run
        if room_temperature is not None: 
            #this writes the current time, temperature and humidity to the room data CSV file
            with open(room_filename, "a", newline = "") as f: 
                csv.writer(f).writerow([
                    datetime.now(),
                    room_temperature,
                    room_humidity,
                ])
            #this inserts the experiment id and data into the database
            cursor.execute("""
                INSERT INTO room_data(
                exp_id,
                temperature,
                relative_humidity
            )
            VALUES (?, ?, ?)
            """, (
                exp_id,
                room_temperature,
                room_humidity
            ))        

            conn.commit() #saves the changes to the database

        # Create processed data row if weather data exists
        if weather_temperature is not None and weather_humidity is not None:

            room_abs = calculate_absolute_humudity(room_temperature, room_humidity) #calculates the absolute humidity for the room

            weather_abs = calculate_absolute_humudity(weather_temperature, weather_humidity) #calculates the absolute humidity for the weather

            difference = room_abs - weather_abs #calculates the difference between the room and weather absolute humidity

            if difference > 3.5 and room_abs > 9: 
                print("Open the windows, it's very humid in here") #this message is printed if both the difference and the room absolute humidity reaches a set threshold

            with open(filename_p, "a", newline = "") as f: #the processed data is written to both a CSV and inserted into the database with its experiment id
                csv.writer(f).writerow([
                    datetime.now(),
                    room_temperature,
                    room_abs,
                    weather_temperature,
                    weather_abs,
                    difference
                ])

            # insert values as they are processed into the processed_data table
            cursor.execute("""
            INSERT INTO processed_data (
                exp_id,
                timestamp,
                room_temperature,
                room_abs,
                weather_temperature,
                weather_abs,
                difference
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                exp_id,
                str(datetime.now()),
                room_temperature,
                room_abs,
                weather_temperature,
                weather_abs,
                difference
            ))

            conn.commit() #saves the changes to the database

# ---------------- Outside weather (Open-Meteo) ----------------
last_observation_time = None #sets the last_observation_time variable to None so that it can be used in the log_weather function

def log_weather():
    """Fetch current weather and append a row only if it is a new observation."""
    #defines variables outside of the function so can be used anywhere without local error
    global last_observation_time 
    global weather_temperature
    global weather_humidity

    try:
        #fetch the weather data via HTTP GET request, and to set a timeout of 10 seconds for the request
        response = requests.get(WEATHER_URL, params = WEATHER_PARAMS, timeout = 10)
        #checks if the request was successful (status code 200). If not, it raises an HTTPError exception
        response.raise_for_status() 
        #turns the JSON response into a Python dictionary and extracts the "current" weather data
        current = response.json()["current"] 
        
        weather_temperature = current["temperature_2m"] #extracts the temperature from the current weather data
        weather_humidity = current["relative_humidity_2m"] #extracts the relative humidity from the current weather data

    except (requests.RequestException, KeyError, ValueError) as e: #stops the program from crashing if there is an error with the request, or if the response is not in the expected format
        print("Weather fetch failed:", e) # prints the error message to the console
        return #returns from the function without logging any data if there was an error

    observation_time = current["time"] #extracts the observation time from the current weather data
    if observation_time == last_observation_time: #it compares it to the last_observation_time to see if it has changed since the last fetch. If it hasn't changed, it means that the weather data is not new and should not be logged again
        return  # stops the function from logging duplicate data

    last_observation_time = observation_time  #updates last_observation_time to the new observation time so that it can be compared in the next fetch

    with open(weather_filename, "a", newline = "") as f: #writes the data fetched into the weather data CSV file
        csv.writer(f).writerow([
            datetime.now(),
            observation_time,
            current["temperature_2m"],
            current["relative_humidity_2m"],
        ])
    #inserts the data into the database with the current experiment id
    cursor.execute("""
        INSERT INTO weather_data(
        exp_id,
        temperature,
        relative_humidity
    )
    VALUES (?, ?, ?)
    """, (
        exp_id,
        weather_temperature,
        weather_humidity
    ))

    conn.commit() #saves the changes to the database
    
    print("Weather logged:", observation_time) #prints this messahe to the console

# ---------------- Run ----------------
client = mqtt.Client() #holds the MQTT client object that will be used to connect to the broker and subscribe to the topic
client.on_message = on_message #assigns the on_message function to the MQTT client so that it will be called whenever a message is received on the subscribed topic
client.connect(MQTT_BROKER, MQTT_PORT) #connects the MQTT client to the broker using the specified address and port
client.subscribe(MQTT_TOPIC) #subscribes the MQTT client to the specified topic so that it will receive messages published to that topic

client.loop_start() # MQTT runs in a background thread so the weather loop can run independently

#prints messages to the console to inform the user that it is all set up and running, and where the data is being logged to
print(f"Logging room data to {room_filename}") 
print(f"Logging weather data to {weather_filename}")
print("Press Ctrl+C to stop.")

try:
    while True: #infinite loop that will run until the user interrupts it with Ctrl+C. It will continuously log weather data at the specified interval
        log_weather() #calls the log_weather function to fetch and log weather data
        time.sleep(WEATHER_CHECK_SECONDS) #pauses the execution of the loop for the specified number of seconds before the next iteration, allowing for periodic weather data logging

#this block will be executed when the user interrupts the program with Ctrl+C. It will stop the MQTT client loop and disconnect from the broker, ensuring a clean exit from the program  print("Stopping collection...")
except KeyboardInterrupt:
    print("Stopping collection...")
    client.loop_stop()
    client.disconnect()