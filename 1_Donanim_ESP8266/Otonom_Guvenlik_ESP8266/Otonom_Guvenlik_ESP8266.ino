#include <ESP8266WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// Wi-Fi Ayarları
const char* ssid = "SİZİN_WIFI_ADINIZ";
const char* password = "SİZİN_WIFI_SIFRENIZ";

// MQTT Ayarları
const char* mqtt_server = "192.168.X.X"; // Kendi yerel IP adresinizi girin
const char* topic_durum = "sinan/guvenlik/durum"; // Sensör verilerini fırlattığımız kanal
const char* topic_siren = "sinan/guvenlik/siren"; // Python veya Mobilin emir gönderdiği kanal

// Pin Tanımlamaları
#define PIR_PIN D1
#define KAPI_PIN D2
#define PENCERE_PIN D5
#define BUZZER_PIN D6
#define LED_PIN D7

WiFiClient espClient;
PubSubClient client(espClient);

// Siren Durumu Hafızası
bool sirenAktif = false;

void setup_wifi() {
  delay(10);
  Serial.println();
  Serial.print("Baglaniliyor: ");
  Serial.println(ssid);
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi baglandi!");
}

// Merkezden gelen emirleri (AC / KAPAT) yakalayan fonksiyon
void callback(char* topic, byte* payload, unsigned int length) {
  String emir = "";
  for (unsigned int i = 0; i < length; i++) {
    emir += (char)payload[i];
  }
  
  Serial.print("\n[Merkezden Emir Geldi] Kanal: ");
  Serial.print(topic);
  Serial.print(" -> Emir: ");
  Serial.println(emir);
  
  if (String(topic) == String(topic_siren)) {
    if (emir == "AC") {
      sirenAktif = true;
      Serial.println("🚨 SIREN KİLİTLENDİ: Kapatma emri gelene kadar çalacak!");
    } 
    else if (emir == "KAPAT") {
      sirenAktif = false;
      noTone(BUZZER_PIN);
      digitalWrite(LED_PIN, LOW);
      Serial.println("🔕 SIREN SUSTURULDU: Güvenli moda geçildi.");
    }
  }
}

void reconnect() {
  while (!client.connected()) {
    Serial.print("MQTT sunucusuna baglaniliyor...");
    String clientId = "ESP8266Client-";
    clientId += String(random(0xffff), HEX);
    
    if (client.connect(clientId.c_str())) {
      Serial.println(" Baglandi!");
      // Siren kanalını dinlemeye başla
      client.subscribe(topic_siren);
    } else {
      Serial.print(" Hata kodu = ");
      Serial.print(client.state());
      Serial.println(" 5 saniye icinde tekrar denenecek.");
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  
  pinMode(PIR_PIN, INPUT);
  pinMode(KAPI_PIN, INPUT_PULLUP);
  pinMode(PENCERE_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_PIN, LOW);

  setup_wifi();
  client.setServer(mqtt_server, 1883);
  client.setCallback(callback); 
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop(); // İnternetten gelen kapat emrini milisaniyeler içinde yakalamak için bura hep çalışmalı

  // Kilitlenmeyen Siren Çalma Mantığı
  if (sirenAktif) {
    // Polis sireni efekti oluşturmak için milisaniyeye göre frekans değiştiriyoruz (Blocking delay YOK!)
    int frekans = (millis() % 1000 < 500) ? 1000 : 800; 
    tone(BUZZER_PIN, frekans);
    digitalWrite(LED_PIN, (millis() % 400 < 200) ? HIGH : LOW);
  }

  // Sensör verilerini 2 saniyede bir gönder
  static unsigned long lastMsg = 0;
  unsigned long now = millis();
  
  if (now - lastMsg > 2000) {
    lastMsg = now;
    
    StaticJsonDocument<200> doc;
    doc["hareket"] = digitalRead(PIR_PIN);
    doc["kapi"] = digitalRead(KAPI_PIN);
    doc["pencere"] = digitalRead(PENCERE_PIN);
    
    char jsonBuffer[256];
    serializeJson(doc, jsonBuffer);
    client.publish(topic_durum, jsonBuffer);
  }
}