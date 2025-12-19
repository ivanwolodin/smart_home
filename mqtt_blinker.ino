#include <WiFi.h>
#include <PubSubClient.h>

const char* ssid = "";
const char* password = "";

const char* mqtt_server = "raspberrypi2.local";
const int   mqtt_port   = 1883;
const char* mqtt_user   = "lamp";
const char* mqtt_pass   = "Lamp123";
const char* mqtt_topic  = "lapm/brightness";

// ===== LED =====
const int ledPin = 2;
const int pwmChannel = 0;
const int pwmFreq = 5000;
const int pwmResolution = 8; 

WiFiClient espClient;
PubSubClient client(espClient);

void callback(char* topic, byte* payload, unsigned int length) {
  String message;
  for (unsigned int i = 0; i < length; i++) {
    message += (char)payload[i];
  }

  Serial.print("Сообщение из топика: ");
  Serial.println(message);

  int brightness = message.toInt();
  if (brightness > 50)
    digitalWrite(ledPin, HIGH);
  else
    digitalWrite(ledPin, LOW);

  Serial.print("LED установлен: ");
  Serial.println(brightness);
}

void setup_wifi() {
  delay(100);
  Serial.println();
  Serial.print("Подключение к Wi-Fi: ");
  Serial.println(ssid);

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWi-Fi подключен");
  Serial.print("IP адрес: ");
  Serial.println(WiFi.localIP());
}

// ===== ПЕРЕПОДКЛЮЧЕНИЕ MQTT =====
void reconnect() {
  while (!client.connected()) {
    Serial.print("Подключение к MQTT... ");

    String clientId = "ESP32Client-";
    clientId += String(random(0xffff), HEX);

    if (client.connect(clientId.c_str(), mqtt_user, mqtt_pass)) {
      Serial.println("успешно");
      client.subscribe(mqtt_topic);
      Serial.print("Подписка на топик: ");
      Serial.println(mqtt_topic);
    } else {
      Serial.print("ошибка, rc=");
      Serial.print(client.state());
      Serial.println(" → повтор через 5 сек");
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);

  pinMode(ledPin, OUTPUT);
  digitalWrite(ledPin, LOW);

  setup_wifi();

  client.setServer(mqtt_server, mqtt_port);
  client.setCallback(callback);
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();
}
