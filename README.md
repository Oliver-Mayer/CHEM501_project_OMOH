# CHEM501_project

CHEM501 Final Project:

-Hardware.
    Nicla Sense ME
    Arduino MKR WIFI 1010

-Software.
    Python
    SQL

-1: Project overview:
    This project aims to demonstrate how the environmental sensors on an Arduino Nicla Sense ME can be used to develop a system for monitoring indoor humidity and identifying when ventilation may be beneficial. The idea is to test the german tradition of Stossluften. This practice involves periodically opening windows fully for short periods during winter, with the aim of reducing indoor humidity while minimising heat loss.

-2: Basic Features:
    The code within this repo will allow for the collection and storage of temperature and humidity data using the Nicla sensors and an arduino MKR 1010 Wi-Fi as a host. It will also pull weather data from an open source website to compare outside and inside values. Indoor and outdoor relative humidty values are converted to absolute humidity to allow for meaningful comparisons between the two environments. The system should also istruct when the room is too humid based upon a given condition by printing a statement recommending that the windows should be opened. The data will be stored as csv files and as tables in an sql database. This should allow for the visualisation of data based on specific requirements by creating graphs from sql queries.

-3: System setup:
    The Nicla Sense ME should be connected to the Arduino MKR WiFi 1010 using an ESLOV cable. The corresponding Arduino sketches must then be uploaded to their respective boards.

    The MKR WiFi 1010 connects to a Wi-Fi network or mobile hotspot and publishes sensor measurements to an MQTT broker.

    Network credentials and MQTT connection details should be configured in an arduino_secrets.h file. To configure the server paste the adress as a comment in a variable labelled SECRET_SERVER. The arduino secrets file should also contain variables SECRET_PASS and SECRET_SSID. These correspond to the password and ssid of the data source (ie. mobile phone personal hotspot) It should be noted that the arduino_secrets.h file is excluded from the github repo for privacy purposes. The file should be placed within the arduino MKR 1010 Wi-Fi folder to ensure compatibility with the arduino IDE script.

    Once the MQTT server is recieving data, the python script seperatecan be started and it will recieve the incoming data and store it all automatically.

-4: Data Processing:
    The incoming outdoor and indoor relative humidities are converted into absolute humidities based on their temperatures. The difference between the two absolute humidities are also calculated and stored. There is a condition within the code that explains when the reccomendation of ventilation should occur. Currently this is set to be when the difference is greater than 3.5 and the inside absolute humidity is greater than 9.

-5: Data storage and visualisation:
    For each run there are raw data csv files which house the datapoints exactly as they are recieved from the cedalo server (one room data and one weather data csv so they are stored seperately), there is a processed data csv containing both temperatures both absolute humidities and the difference between them. All of these datapoints are stored in their respective sql database tables as well. One for room data, one for weather data, one for processed data and also a final one for the storgae of metadata.

    The datapoints within the sql tables are labelled with an experiment id which increases by one every time the python code is run. 

    Grapher.py is a file included for the purposes of the creation of data visualisations. The script should be changed and rewritten to suit the needs of the user and currently contains an example of how it can be used to create a plot by implementing an sql query to assertain the intended dataset.

