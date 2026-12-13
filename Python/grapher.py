import sqlite3
import pandas as pd
from matplotlib import pyplot as plt

# Connect to database
conn = sqlite3.connect("sensor_data.db")

# Read experiment data
query = """
SELECT *
FROM processed_data
WHERE exp_id = 6
"""

df = pd.read_sql_query(query, conn)

conn.close()

# Convert timestamps to datetime objects
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Create ventilation recommendation flag
recommend = (
    (df["difference"] > 3.5)
    & (df["room_abs"] > 9)
)

# Create figure
plt.figure(figsize=(12, 6))

# Normal readings
plt.scatter(
    df.loc[~recommend, "timestamp"],
    df.loc[~recommend, "difference"],
    color="blue",
    s=10,
    label="Normal Conditions"
)

# Readings where ventilation is recommended
plt.scatter(
    df.loc[recommend, "timestamp"],
    df.loc[recommend, "difference"],
    color="red",
    s=20,
    label="Ventilation Recommended"
)

# Difference threshold
plt.axhline(
    y=3.5,
    color="black",
    linestyle="--",
    linewidth=2,
    label="Difference Threshold (3.5 g/m³)"
)

plt.xlabel("Time")
plt.ylabel("Absolute Humidity Difference (g/m³)")
plt.title("Experiment 6: Indoor vs Outdoor Humidity Difference")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()

# Save graph
plt.savefig("experiment_6_difference.png", dpi=300)

plt.show()
