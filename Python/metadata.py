
import requests

# website to recieve get the data from
url = "https://api.open-meteo.com/v1/forecast"

# parameters sent to the API
params = {
    # latitude and longitude of liverpool
    "latitude": 53.4084,
    "longitude": -2.9916,
    "current": [
        # current temperature and relative humidity 2m above the ground
        "temperature_2m",
        "relative_humidity_2m",
        # wind speed 10m above the ground
        "wind_speed_10m"
    ],
    "timezone": "Europe/London"
}

# send the GET request to the API using the parameters above
response = requests.get(url, params = params)

# check that the request was successful
if response.status_code == 200:
    # converting responce to python
    weather = response.json()
    # print the collected data
    print(weather)

# should it throw an error, output the error code
else:
    print("Error:", response.status_code)
