#include <WiFi.h>
#include "camera.h"

void start_camera_web_service();

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

void setup() {
  Serial.begin(115200);
  Serial.println();

  delay(1000);

  if (config_camera() != ESP_OK) {
    Serial.println("Camera init failed :(");
    pinMode(LED, OUTPUT);
    for(;;){
      digitalWrite(LED, HIGH);
      delay(250);
      digitalWrite(LED, LOW);
      delay(50);
    }
  }

  WiFi.begin(ssid, password);
  WiFi.setSleep(false);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("");
  Serial.println("WiFi connected");

  start_camera_web_service();
  Serial.print("Camera Ready! Use 'http://");
  Serial.print(WiFi.localIP());
  Serial.println("' to connect");
}

void loop() {
  /*
    Nothing to see here, folks
  */
  delay(10000);
}
