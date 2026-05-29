import paho.mqtt.client as mqtt

broker = "127.0.0.1" 
port = 1883 

def on_connect(client, userdata, flags, rc):
    print(">>> Python Mosquitto'ya baglandi!")
    print(">>> Kapi 'ACIK' ve Alarm 'CALIYOR' sinyalleri gonderiliyor...\n")
    
    # 1. Telefondaki kapıyı Kırmızı yap
    client.publish("sensor/kapi", "ACIK")
    
    # 2. Telefondaki devasa alarm butonunu Kırmızı yap
    client.publish("alarm/durum", "CALIYOR")
    
    # 3. Telefondan gelecek cevapları dinlemek için abone ol
    client.subscribe("kullanici/komut")
    print("--- SISTEM DINLEMEDE ---")
    print("Lutfen telefondaki kirmizi 'ALARMI SUSTUR' butonuna bas!")

def on_message(client, userdata, msg):
    gelen_mesaj = msg.payload.decode("utf-8")
    
    if msg.topic == "kullanici/komut" and gelen_mesaj == "SUSTUR":
        print("\n🚨 MOBILDEN KOMUT ALINDI: Alarm susturuldu!")
        print("Sistem normale donduruluyor...")
        
        # Güvenlik donanımına her şeyin yolunda olduğunu bildiriyoruz
        client.publish("sensor/kapi", "KAPALI")
        client.publish("alarm/durum", "BEKLEMEDE")
        
        print("Test basariyla tamamlandi. (Cikmak icin Ctrl+C yapabilirsiniz)")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message

client.connect(broker, port, 60)

# Kapanmaması ve sürekli dinlemesi için loop_forever kullanıyoruz
client.loop_forever()