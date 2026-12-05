import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import os

if os.path.exists("room_data.db"):
    os.remove("room_data.db")

if os.path.exists("weather_data.db"):
    os.remove("weather_data.db")

conn_room = sqlite3.connect("room_data.db")
cursor_room = conn_room.cursor()
conn_weather = sqlite3.connect("weather_data.db")
cursor_weather = conn_weather.cursor()
csv_folder = "data"
experiment_id_room = 1
experiment_id_weather = 1

cursor_room.execute("""
CREATE TABLE IF NOT EXISTS room_readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id_room INTEGER,
    timestamp TEXT,
    temperature REAL,
    humidity REAL
)
""")

conn_room.commit()

for file in os.listdir(csv_folder):
    if file.startswith("room"):
        path = os.path.join(csv_folder, file)

        df = pd.read_csv(path)

        df["experiment_id_room"] = experiment_id_room

        df.to_sql(
            "room_readings",
            conn_room,
            if_exists = "append",
            index = False
        )

        experiment_id_room += 1
        

df_room = pd.read_sql("""
SELECT *
FROM room_readings
""", conn_room)


conn_room.close()
print(df_room)

cursor_weather.execute("""
CREATE TABLE IF NOT EXISTS weather_readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
        experiment_id_weather INTEGER,
        timestamp TEXT,
        temperature REAL,
        observation_time TEXT,
        wind_speed REAL,
        humidity REAL
)
""")

conn_weather.commit()

for file in os.listdir(csv_folder):
    if file.startswith("weather"):
        path = os.path.join(csv_folder, file)

        df = pd.read_csv(path)

        df["experiment_id_weather"] = experiment_id_weather

        df.to_sql(
            "weather_readings",
            conn_weather,
            if_exists = "append",
            index = False
        )

        experiment_id_weather += 1

df_weather = pd.read_sql("""
SELECT *
FROM weather_readings
""", conn_weather)

conn_weather.close()
print(df_weather)