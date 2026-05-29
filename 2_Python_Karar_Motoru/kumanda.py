import paho.mqtt.client as mqtt

istemci = mqtt.Client()
istemci.connect("192.168.X.X", 1883, 60) 

istemci.publish("sinan/guvenlik/siren", "KAPAT")
print("🔕 Susturma emri yerel sunucu üzerinden gönderildi!")