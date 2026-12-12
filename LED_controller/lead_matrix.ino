#include <WiFi.h>
#include <PubSubClient.h>

// ===== НАСТРОЙКИ WIFI =====
const char* ssid = " ";
const char* password = " ";

// ===== НАСТРОЙКИ MQTT =====
const char* mqtt_server = "raspberrypi3.local";
const int   mqtt_port   = 1883;
const char* mqtt_user   = "lamp";
const char* mqtt_pass   = "Lamp123";
const char* matrix_topic = "home/matrix/set";

WiFiClient espClient;
PubSubClient client(espClient);

// ===== ФУНКЦИЯ ОБРАБОТКИ MQTT =====
void callback(char* topic, byte* payload, unsigned int length) {

  // ===== МАТРИЦА =====
  if (strcmp(topic, matrix_topic) == 0) {

    Serial.println("\n========== LED MATRIX ==========");

    // Проверяем длину сообщения
    if (length != 128) {
      Serial.print("Ошибка: ожидалось 128 символов, получено ");
      Serial.println(length);
      return;
    }

    // Проверяем допустимые значения
    for (unsigned int i = 0; i < length; i++) {
      if (payload[i] < '0' || payload[i] > '3') {
        Serial.println("Ошибка: недопустимое значение пикселя");
        return;
      }
    }

    Serial.println("Получена матрица 8x16:");

    // Выводим матрицу в консоль
    for (int row = 0; row < 8; row++) {

      for (int col = 0; col < 16; col++) {

        int index = row * 16 + col;

        char pixel = payload[index];

        char symbol;

        switch (pixel) {
          case '0': symbol = '.'; break;
          case '1': symbol = 'R'; break;
          case '2': symbol = 'G'; break;
          case '3': symbol = 'B'; break;
          default:  symbol = '?'; break;
        }

        Serial.print(symbol);
        Serial.print(' ');
      }

      Serial.println();
    }

    Serial.println("================================\n");

    return;
  }
}

// ===== ПОДКЛЮЧЕНИЕ К WIFI =====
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
      client.subscribe(matrix_topic);

      Serial.println("Подписка на топики:");
      Serial.println(mqtt_topic);
      Serial.println(matrix_topic);
    } else {
      Serial.print("ошибка, rc=");
      Serial.print(client.state());
      Serial.println(" → повтор через 5 сек");
      delay(5000);
    }
  }
}

// ===== SETUP =====
void setup() {
  Serial.begin(115200);
  setup_wifi();
  client.setServer(mqtt_server, mqtt_port);
  client.setCallback(callback);
}

// ===== LOOP =====
void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();
}
