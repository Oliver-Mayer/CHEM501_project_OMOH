import sqlite3
import pandas as pd
from matplotlib import pyplot as plt

conn = sqlite3.connect("sensor_data.db")

query = """
SELECT *
FROM processed_data"""

df = pd.read_sql_query(query, conn)

conn.close()

print(df)
