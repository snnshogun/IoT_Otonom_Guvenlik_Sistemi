import paho.mqtt.client as mqtt
import json
import time

MQTT_BROKER = "192.168.X.X" # Mosquitto'nun çalıştığı makinenin IP adresi
MQTT_PORT = 1883
MQTT_TOPIC_DINLE = "sinan/guvenlik/durum"
MQTT_TOPIC_SIREN = "sinan/guvenlik/siren"

kapi_acildi_mi = False
cikis_kontrol_ediliyor = False
kapi_kapanma_zamani = 0

ev_bos_bekci_modu = False 
giris_bekleme_modu = False
kapi_acilma_zamani = 0

def on_connect(client, userdata, flags, rc):
    print("MQTT Sunucusuna Bağlanıldı! Profesyonel Güvenlik Mimarisi Aktif...\n" + "-"*40)
    client.subscribe(MQTT_TOPIC_DINLE)
    # YENİ: Python artık kumandadan (telefondan) gelen KAPAT emirlerini de dinliyor!
    client.subscribe(MQTT_TOPIC_SIREN) 

def on_message(client, userdata, msg):
    global kapi_acildi_mi, cikis_kontrol_ediliyor, kapi_kapanma_zamani
    global ev_bos_bekci_modu, giris_bekleme_modu, kapi_acilma_zamani
    
    # -------------------------------------------------------------
    # 1. KUMANDA EMRİ KONTROLÜ (Sistemi Silahsızlandırma)
    # -------------------------------------------------------------
    if msg.topic == MQTT_TOPIC_SIREN:
        emir = msg.payload.decode('utf-8')
        if emir == "KAPAT":
            # Sistem durumuna göre akıllı bildirimler
            if giris_bekleme_modu:
                print("\n📱 Zamanında müdahale! Sistem devredışı bırakıldı. Evinize hoş geldiniz!")
            elif ev_bos_bekci_modu:
                print("\n📱 Bekçi modu uzaktan kapatıldı. Sistem güvenli/uyku moduna alındı.")
            else:
                print("\n📱 Çalan alarm uzaktan SUSTURULDU ve sistem sıfırlandı!")
                
            # Tüm durumları sıfırla
            ev_bos_bekci_modu = False
            giris_bekleme_modu = False
            cikis_kontrol_ediliyor = False
        return 
        
    # -------------------------------------------------------------
    # 2. SENSÖR VERİSİ İŞLEME
    # -------------------------------------------------------------
    if msg.topic == MQTT_TOPIC_DINLE:
        try:
            veri = json.loads(msg.payload.decode('utf-8'))
            hareket = veri.get("hareket")
            kapi = veri.get("kapi")
            pencere = veri.get("pencere")
            
            # --- YENİ: EVE GİRİŞ SÜRESİ (GERİ SAYIM) KONTROLÜ ---
            if giris_bekleme_modu:
                kalan_sure = 10 - int(time.time() - kapi_acilma_zamani)
                
                if kalan_sure <= 0:
                    print("\n🚨🚨🚨 SÜRE DOLDU! SİSTEM KAPATILMADI! ALARM TETİKLENİYOR! 🚨🚨🚨\n")
                    client.publish("sinan/guvenlik/sebep", "GİRİŞ SÜRESİ DOLDU!") # <--- YENİ EKLENEN SATIR
                    client.publish(MQTT_TOPIC_SIREN, "AC")
                    giris_bekleme_modu = False
                    ev_bos_bekci_modu = False
                else:
                    # NodeMCU 2 saniyede bir veri gönderdiği için her veri gelişinde geri sayımı ekrana basarız
                    print(f"⏳ Alarmın çalmasına {kalan_sure} saniye kaldı. Lütfen sistemi kapatın!")
                return 
            
            # --- BEKÇİ MODU AKTİFKEN YAPILACAKLAR ---
            if ev_bos_bekci_modu:
                if pencere == 1:
                    print("\n🚨🚨🚨 İHLAL! Hırsız pencereden girdi! ALARM TETİKLENİYOR! 🚨🚨🚨")
                    client.publish("sinan/guvenlik/sebep", "PENCERE ZORLANDI!") # <--- YENİ EKLENEN SATIR
                    client.publish(MQTT_TOPIC_SIREN, "AC")
                    ev_bos_bekci_modu = False 
                elif kapi == 1:
                    print("\n🔑 Kapı açıldı. Eve giriş yapılıyor. Sistemi kapatmak için 10 saniyeniz var!")
                    giris_bekleme_modu = True
                    kapi_acilma_zamani = time.time()
                elif hareket == 1:
                    print("\n🚨🚨🚨 İHLAL! İçeride izinsiz hareket var! ALARM TETİKLENİYOR! 🚨🚨🚨")
                    client.publish("sinan/guvenlik/sebep", "İÇERİDE HAREKET VAR!") # <--- YENİ EKLENEN SATIR
                    client.publish(MQTT_TOPIC_SIREN, "AC")
                    ev_bos_bekci_modu = False
                return 
            
            # --- NORMAL EVDEN ÇIKIŞ KONTROLLERİ ---
            if kapi == 1:
                if not kapi_acildi_mi:
                    print("🚪 Kapı açıldı!")
                kapi_acildi_mi = True
                cikis_kontrol_ediliyor = False 
                
            elif kapi == 0 and kapi_acildi_mi:
                print("🚪 Kapı kapandı. 10 saniyelik oda taraması başladı...")
                kapi_acildi_mi = False
                cikis_kontrol_ediliyor = True
                kapi_kapanma_zamani = time.time()
                
            if cikis_kontrol_ediliyor:
                if hareket == 1:
                    print("🚶 İçeride hareket var! Çıkış senaryosu iptal edildi.")
                    cikis_kontrol_ediliyor = False 
                    
                elif time.time() - kapi_kapanma_zamani > 10:
                    print("⏱️ Süre bitti. İçeride hareket yok, ev boşaltıldı.")
                    cikis_kontrol_ediliyor = False 
                    
                    if pencere == 1:
                        print("\n🚨🚨🚨 TEHLİKE! PENCERE AÇIK UNUTULDU! 🚨🚨🚨\n")
                        client.publish("sinan/guvenlik/sebep", "PENCERE AÇIK UNUTULDU!") # <--- YENİ EKLENEN SATIR
                        client.publish(MQTT_TOPIC_SIREN, "AC")
                    else:
                        print("🔒 Tüm pencereler kapalı. BEKÇİ MODU AKTİF EDİLDİ! Sistem tetikte.")
                        ev_bos_bekci_modu = True 

        except json.JSONDecodeError:
            print("Hatalı veri paketi!")

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

print("Sistem MQTT sunucusuna bağlanıyor...")
client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_forever()