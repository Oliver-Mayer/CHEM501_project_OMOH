import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("QtAgg")
from matplotlib import pyplot as plt

conn = sqlite3.connect("sensor_data.db")

experiment_id = 4

query = """
SELECT timestamp, room_abs
FROM processed_data
WHERE exp_id = ?
ORDER BY timestamp
"""
df = pd.read_sql_query(query, conn, params=(experiment_id,))

print(df.shape)
print(df.head())
print(df.dtypes)
print(pd.read_sql_query("SELECT DISTINCT exp_id FROM processed_data", conn))

conn.close()

df["timestamp"] = pd.to_datetime(df["timestamp"])

# Plot
plt.figure(figsize=(10, 6))
plt.scatter(df["timestamp"], df["room_abs"])
plt.grid()

plt.title("Absolute Humidity Over Time")
plt.xlabel("Time")
plt.ylabel("Absolute Humidity (g/m³)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
