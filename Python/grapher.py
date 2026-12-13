import sqlite3
import pandas as pd
from matplotlib import pyplot as plt

# Connect to database
conn = sqlite3.connect("sensor_data.db")

query = """
SELECT *
FROM processed_data
WHERE exp_id = 6
"""

df = pd.read_sql_query(query, conn)

conn.close()

# Convert timestamps
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Normalise temperature
df["temp_norm"] = (
    (df["room_temperature"] - df["room_temperature"].min())
    / (df["room_temperature"].max() - df["room_temperature"].min())
)

# Normalise absolute humidity
df["hum_norm"] = (
    (df["room_abs"] - df["room_abs"].min())
    / (df["room_abs"].max() - df["room_abs"].min())
)

# Create graph
plt.figure(figsize=(12, 6))

plt.plot(
    df["timestamp"],
    df["temp_norm"],
    color="red",
    linewidth=2,
    label="Temperature"
)

plt.plot(
    df["timestamp"],
    df["hum_norm"],
    color="blue",
    linewidth=2,
    label="Absolute Humidity"
)

# Optional scatter points
plt.scatter(
    df["timestamp"],
    df["temp_norm"],
    color="red",
    s=10
)

plt.scatter(
    df["timestamp"],
    df["hum_norm"],
    color="blue",
    s=10
)

plt.xlabel("Time")
plt.ylabel("Normalised Value")
plt.title("Normalised Indoor Temperature and Absolute Humidity")

plt.legend()
plt.grid(False)

plt.xticks(rotation=45)
plt.tight_layout()

# Save figure
plt.savefig("normalised_temp_humidity.png", dpi=300)

plt.show()