#include "ArduinoMqttClient.h"
#include "Arduino.h"
#include "Arduino_BHY2Host.h"
#include "WiFiNINA.h"
#include "arduino_secrets.h"

Sensor temp(SENSOR_ID_TEMP); //links variable called temp to the ID for the temperature sensor
Sensor hum(SENSOR_ID_HUM); //links variable called hum to the ID for the humidity sensor
unsigned long startMillis = 0; //stores the time when the program started running. This is used to determine when to send the next message.

///////please enter your sensitive data in the Secret tab/arduino_secrets.h (not included in the github)
char ssid[] = SECRET_SSID;        // your network SSID from aduino_secrets.h
char pass[] = SECRET_PASS;    // your network password from aduino_secrets.h

WiFiClient wifiClient; //provides network connection
MqttClient mqttClient(wifiClient); //uses network connection for the MQTT to communicate over

const char broker[] = SECRET_SERVER;             //stores address of MQTT broker (from arduino_secrets.h)
int        port     = 1883;                      //generic port used for MQTT (not encrypted)
const char topic1[] = "OM-OH/room1/temperature"; //topics that will appear in the message that can be subscribed to in the MQTT
const char topic2[] = "OM-OH/room1/humidity";    //--""--

//set interval for sending messages (milliseconds)

const long interval = 30000; //set at 30 seconds
unsigned long previousMillis = 0;


int count = 0; //maybe get rid of

void setup() {
  //Initialize serial:
  Serial.begin(9600); //starts serial communication between the arduino and computer at a 9600 baud rate
  BHY2Host.begin(); //starts communication with the bosch sensor hub

  temp.begin(); //starts temp sensor so will be able to provide readings
  hum.begin(); //starts hum sensor so will be able to provide readings

  // attempting to connect to Wifi
  //prints a message into terminal
  Serial.print("Attempting to connect to WPA SSID: "); 
  Serial.println(ssid);
  
  while (WiFi.begin(ssid, pass) != WL_CONNECTED) { //keep trying to connect to Wi-Fi if it doesnt show the 
    // if failed, retry
    Serial.print(".");
    delay(5000); //wait 5 seconds to retry
  }

  Serial.println("You're connected to the network"); //if the Wi-Fi connection is successful, print this message
  Serial.println();

  //then an attempt is made to connect to the MQTT broker using the address and port specified earlier.
  Serial.print("Attempting to connect to the MQTT broker: ");
  Serial.println(broker); //displays the address of the MQTT broker in the serial monitor

  if (!mqttClient.connect(broker, port)) { //attempts to conmect to MQTT and only if it fails is the if statement executed
    Serial.print("MQTT connection failed! Error code = "); //if failed, the error code is ptinted to the serial monitor
    Serial.println(mqttClient.connectError());

    while (1); //1 means true so is in an infinite loop until the connection is successful. This is done to prevent the program from continuing to run if the MQTT connection fails.
  }

  Serial.println("You're connected to the MQTT broker!"); //once connected to the MQTT broker, this message is printed to the serial monitor
  Serial.println();
}

void loop() { //this is the main loop of the program that will run continuously after setup() has completed
  
  mqttClient.poll(); //check and maintain the MQTT connection. This is necessary to keep the connection alive and to receive any incoming messages from the broker.

  unsigned long currentMillis = millis(); //stores the number of milliseconds since the program started running. This is used to determine when to send the next message.

  BHY2Host.update(); //updates the sensor readings. This is necessary to get the latest readings from the sensors before sending them to the MQTT broker.

  if (currentMillis - previousMillis >= interval) {
    //compares the current time with the previous time a message was sent. If the difference is greater than the insterval set (30 seconds) then a new message is sent
    previousMillis = currentMillis; //this then resets the counter

    
    float temperature = temp.value(); //stores the current temperature reading from the sensor in a variable called temperature
    float humidity = hum.value(); //stores the current humidity reading from the sensor in a variable called humidity

    //prints the topic and message to the serial monitor, this is useful to check if the correct data is being sent to the correct topic in the MQTT broker (sometimes the sensor can show zero readings)
    Serial.print("Sending message to topic1: ");
    Serial.println(topic1);
    Serial.println(temperature);

    Serial.print("Sending message to topic2: ");
    Serial.println(topic2);
    Serial.println(humidity);

    //these send the temperature and humidity under the correct topics to the MQTT broker. The broker will then distribute the messages to any clients that are subscribed to those topics.
    mqttClient.beginMessage(topic1);
    mqttClient.print(temperature);
    mqttClient.endMessage();

    mqttClient.beginMessage(topic2);
    mqttClient.print(humidity);
    mqttClient.endMessage();

    Serial.println(); //prints a blank line to the serial monitor to make it easier to read the output
  }
}
