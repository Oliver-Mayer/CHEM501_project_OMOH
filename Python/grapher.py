# import libraries
import sqlite3
import pandas as pd
from matplotlib import pyplot as plt

# establishes connection to the database made in the separate_logger.py file from which the data is being fetched, processed and stored
conn = sqlite3.connect("sensor_data.db")

# fetches all the data from the processed_data table in the database for a chosen experiment
query = """
SELECT *
FROM processed_data
WHERE exp_id = 6
"""

df = pd.read_sql_query(query, conn) # this executes the query and stores the results in a pandas dataframe named df

conn.close() # closes the connection to the database as the data has been fetched and stored in the dataframe

df["timestamp"] = pd.to_datetime(df["timestamp"]) #converts the timestamp into a pandas datetime object so that it can be used for plotting

# temperature and absolute humidity are normalised to a scale of 0 to 1 for better visualisation
df["temp_norm"] = (
    (df["room_temperature"] - df["room_temperature"].min())
    / (df["room_temperature"].max() - df["room_temperature"].min())
)

df["hum_norm"] = (
    (df["room_abs"] - df["room_abs"].min())
    / (df["room_abs"].max() - df["room_abs"].min())
)

# the graph is plotted with the timestamp on the x-axis and the normalised temperature and absolute humidity on the y-axis. The temperature is plotted in red and the absolute humidity in blue. The graph is saved as a PNG file named "normalised_temp_humidity.png" with a resolution of 300 dpi.
plt.figure(figsize=(12, 6)) #sets the figure size to 12 inches wide and 6 inches tall

# temperature is plotted in red with a linewidth of 2 and a label of "Temperature"
plt.plot(
    df["timestamp"],
    df["temp_norm"],
    color="red",
    linewidth=2,
    label="Temperature"
)

# absolute humidity is plotted in blue with a linewidth of 2 and a label of "Absolute Humidity"
plt.plot(
    df["timestamp"],
    df["hum_norm"],
    color="blue",
    linewidth=2,
    label="Absolute Humidity"
)

# scatter points are also added to the graph for both temperature and absolute humidity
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

# labels for the x and y axes are added with a title
plt.xlabel("Time")
plt.ylabel("Normalised Value")
plt.title("Normalised Indoor Temperature and Absolute Humidity")

plt.legend() # displays the legend for the graph
plt.grid(False) # removes the grid from the graph

plt.xticks(rotation=45) # rotates the x axis labels so they are easier to read
plt.tight_layout() # adjusts spacing automatically so that labels and titles do not overlap

# the figure is saves as a PNG file
plt.savefig("normalised_temp_humidity.png", dpi=300)

plt.show() #it then opens the graph in another window