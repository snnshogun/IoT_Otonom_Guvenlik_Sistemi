# 🛡️ Otonom ve Çevrimdışı IoT Güvenlik Sistemi

Dış internete ve bulut sunucularına bağımlı olmadan, tamamen kapalı yerel ağ (Offline) üzerinden çalışan otonom bir IoT güvenlik mimarisidir. Proje; gerçek zamanlı tehdit tespiti, otonom karar veren bir zeka ve "tehdit hafızasına" sahip dinamik bir mobil arayüz barındırmaktadır.

## 🚀 Temel Özellikler
* **%100 Çevrimdışı ve Kapalı Ağ:** Yerel bir hotspot ve MQTT aracı (broker) üzerinden haberleşir. Okul veya ev internetinin kesilmesinden etkilenmez.
* **Otonom Karar Motoru (Python):** Sensör kombinasyonlarını analiz ederek evin boş olduğunu (Bekçi Modu) veya eve yasal bir giriş yapıldığını (Giriş Geri Sayımı) kendi kendine algılar ve aksiyon alır.
* **Geçici Tehdit Hafızası (React Native):** Bir hırsız pencereyi açıp anında geri kapatsa bile (Transient Threat), sistem alarmın tetiklenme sebebini hafızasına kazır ve kullanıcı mobil uygulamadan alarmı manuel olarak susturana kadar ekranda gösterir.
* **Yerel Ağ Güvenlik İhlali Çözümü:** Android Release APK'larının yerel IP'lere koyduğu (Cleartext Traffic) engel özel manifest kurallarıyla aşılmıştır.

## 🏗️ Sistem Mimarisi
Sistem 3 ana katmandan oluşmaktadır:
1. **Donanım Katmanı (ESP8266):** PIR (Hareket) ve Manyetik Kontak (Kapı/Pencere) sensörlerinden gelen verileri okur ve JSON formatında MQTT ağına fırlatır.
2. **Karar Mekanizması (Python):** Sistemin beynidir. Sensör verilerini dinler, algoritmaları işletir ve duruma göre donanıma (siren) veya arayüze komut gönderir.
3. **Mobil Arayüz (React Native):** Kullanıcının sensör durumlarını gerçek zamanlı izlediği, tehdit uyarılarını gördüğü ve sistemi silahlandırıp/susturduğu kontrol panelidir.

## 🛠️ Kullanılan Teknolojiler
* **Donanım:** NodeMCU ESP8266, PIR Sensörü, Manyetik Kontak, Buzzer (Siren)
* **Arka Plan:** Mosquitto MQTT, Python (Paho-MQTT)
* **Mobil Uygulama:** React Native, TypeScript

---
<br>

# 🛡️ Autonomous Offline IoT Security System (English)

An autonomous, closed-network IoT security architecture that operates independently of the external internet and cloud servers. This system features real-time threat detection, an autonomous decision-making engine, and a dynamic mobile interface with threat memory capabilities.

## 🚀 Key Features
* **100% Offline & Closed Network:** Operates via a local hotspot and MQTT broker. Unaffected by internet outages.
* **Autonomous Decision Engine (Python):** Analyzes sensor data combinations to intelligently determine if the house is empty (Watchdog Mode) or if a legitimate entry is occurring (Countdown Mode).
* **Transient Threat Memory (React Native):** If an intruder triggers a sensor (e.g., opens and closes a window quickly), the system latches the alarm reason and displays it on the UI until manually disarmed by the user.
* **Cleartext Traffic Bypass:** Specifically configured Android deployment to allow secure local-network communication without HTTPS requirements.

## 🏗️ System Architecture
The system consists of 3 main layers:
1. **Hardware Layer (ESP8266):** Collects data from PIR (Motion) and Magnetic Contact (Door/Window) sensors and publishes it to the MQTT broker in JSON format.
2. **Logic Engine (Python):** Acts as the brain. Subscribes to sensor topics, evaluates logic gates, and publishes trigger commands to the siren and UI.
3. **Mobile UI (React Native):** A real-time dashboard for the user to monitor sensor states, view threat logs, and arm/disarm the system.

## 🛠️ Tech Stack
* **Hardware:** NodeMCU ESP8266, PIR Sensor, Magnetic Contacts, Buzzer
* **Backend / Broker:** Mosquitto MQTT, Python (Paho-MQTT)
* **Frontend (Mobile):** React Native, TypeScript