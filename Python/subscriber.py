from paho.mqtt import client as mqtt
from datetime import datetime
import csv
import os
import grapher

current_humidity = None
current_temperature = None

# list of column/data-type names to be written into files
header = ["timestamp", "temperature", "humidity"]

# Create folder if it doesn't exist
os.makedirs("data", exist_ok = True)


# define the file name for data to be stored as. Adding date and time at creation to distinguish between files.
filename = os.path.join(
    "data",
    f"sensor_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
)

# if the file does not already exist create the file and write tha data into it 
if not os.path.exists(filename):
    with open(filename, "w", newline = "") as f:
        #write a row of column names into the first line of the file
        writer = csv.writer(f)
        writer.writerow(header)

def on_message(client, userdata, msg):
    global current_temperature
    global current_humidity

    # decode the incoming data 
    value = float(msg.payload.decode())

    # if the data incoming is of the temperature type the current temperature is set to its value
    if "temperature" in msg.topic:
        current_temperature = value

    # if the incoming data is of the humidity type tghe current humidity is set to its value
    elif "humidity" in msg.topic:
        current_humidity = value

        # only write the data to the csv file if there is a temperature value and as the humidity value comes through.
        # avoids the data being written twice at the same time
        if current_temperature is not None:
            with open(filename, "a", newline="") as f:
                writer = csv.writer(f)

                writer.writerow([datetime.now(),current_temperature,current_humidity])

client = mqtt.Client()

# connect to the designated cedalo server 
client.connect("pf-c0uudk9ksjw7kkm9chm5.cedalo.cloud",1883)

# only collect data from the intended source
client.subscribe("OM-OH/#")

client.on_message = on_message

try:
    client.loop_forever()

except KeyboardInterrupt:
    print("Stopping collection...")