#include "ArduinoMqttClient.h"
#include "Arduino.h"
#include "Arduino_BHY2Host.h"
#include "WiFiNINA.h"
#include "arduino_secrets.h"

Sensor temp(SENSOR_ID_TEMP); //links variable called temp to the ID for the temperature sensor
Sensor hum(SENSOR_ID_HUM); //links variable called hum to the ID for the humidity sensor
unsigned long startMillis = 0; //

///////please enter your sensitive data in the Secret tab/arduino_secrets.h (not included in the github)
char ssid[] = SECRET_SSID;        // your network SSID from aduino_secrets.h
char pass[] = SECRET_PASS;    // your network password from aduino_secrets.h

WiFiClient wifiClient; //provides network connection
MqttClient mqttClient(wifiClient); //uses network connection for the MQTT to communicate over

const char broker[] = SECRET_SERVER; //stores address of MQTT broker (from arduino_secrets.h)
int        port     = 1883; //generic port used for MQTT (not encrypted)
const char topic1[] = "OM-OH/room1/temperature"; //topics that will appear in the message that can be subscribed to in the MQTT
const char topic2[] = "OM-OH/room1/humidity"; //--""--

//set interval for sending messages (milliseconds)
<<<<<<< Updated upstream
const long interval = 30000;
unsigned long previousMillis = 0;
=======
const long interval = 30000; //set at 30 seconds
unsigned long previousMillis = 0; //
>>>>>>> Stashed changes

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
  
  while (WiFi.begin(ssid, pass) != WL_CONNECTED) {
    // failed, retry
    Serial.print(".");
    delay(5000);
  }

  Serial.println("You're connected to the network");
  Serial.println();

  Serial.print("Attempting to connect to the MQTT broker: ");
  Serial.println(broker);

  if (!mqttClient.connect(broker, port)) {
    Serial.print("MQTT connection failed! Error code = ");
    Serial.println(mqttClient.connectError());

    while (1);
  }

  Serial.println("You're connected to the MQTT broker!");
  Serial.println();
}

void loop() {
  // call poll() regularly to allow the library to send MQTT keep alive which
  // avoids being disconnected by the broker
  mqttClient.poll();

  unsigned long currentMillis = millis();

  BHY2Host.update();

  if (currentMillis - previousMillis >= interval) {
    // save the last time a message was sent
    previousMillis = currentMillis;

    //record random value from A0, A1 and A2
    float temperature = temp.value();
    float humidity = hum.value();

    Serial.print("Sending message to topic1: ");
    Serial.println(topic1);
    Serial.println(temperature);

    Serial.print("Sending message to topic2: ");
    Serial.println(topic2);
    Serial.println(humidity);

    // send message, the Print interface can be used to set the message contents
    mqttClient.beginMessage(topic1);
    mqttClient.print(temperature);
    mqttClient.endMessage();

    mqttClient.beginMessage(topic2);
    mqttClient.print(humidity);
    mqttClient.endMessage();

    Serial.println();
  }
}
