import React, { useState, useEffect } from 'react';
import {
  SafeAreaView,
  Text,
  View,
  StyleSheet,
  TouchableOpacity,
} from 'react-native';
import Paho from 'paho-mqtt';

const App = () => {
  const [kapiAcik, setKapiAcik] = useState(false);
  const [pencereAcik, setPencereAcik] = useState(false);
  const [hareketVar, setHareketVar] = useState(false);

  const [alarmAktif, setAlarmAktif] = useState(false);
  const [alarmSebebi, setAlarmSebebi] = useState('');

  const [baglantiDurumu, setBaglantiDurumu] = useState('Bağlanıyor...');
  const [mqttClient, setMqttClient] = useState<any>(null);

  useEffect(() => {
    const MQTT_SERVER = '192.168.X.X';
    const MQTT_PORT = 9001;

    const client = new Paho.Client(
      MQTT_SERVER,
      MQTT_PORT,
      'MobilApp_' + parseInt((Math.random() * 100).toString(), 10).toString(),
    );

    client.onConnectionLost = responseObject => {
      if (responseObject.errorCode !== 0)
        setBaglantiDurumu('Bağlantı Koptu 🔴');
    };

    client.onMessageArrived = message => {
      const kanal = message.destinationName;
      const sifre = message.payloadString;

      if (kanal === 'sinan/guvenlik/durum') {
        try {
          const veri = JSON.parse(sifre);
          setKapiAcik(veri.kapi === 1);
          setPencereAcik(veri.pencere === 1);
          setHareketVar(veri.hareket === 1);
        } catch (e) {
          if (sifre === 'ACIK') setKapiAcik(true);
        }
      }

      if (kanal === 'sinan/guvenlik/siren') {
        setAlarmAktif(sifre === 'AC' || sifre === 'CALIYOR');
      }

      // YENİ EKLENDİ: Python'dan gelen sebep mesajını yakala
      if (kanal === 'sinan/guvenlik/sebep') {
        setAlarmSebebi(sifre);
      }
    };

    client.connect({
      onSuccess: () => {
        setBaglantiDurumu('Sunucuya Bağlı 🟢');
        client.subscribe('sinan/guvenlik/durum');
        client.subscribe('sinan/guvenlik/siren');
        client.subscribe('sinan/guvenlik/sebep');
        setMqttClient(client);
      },
      onFailure: () => {
        setBaglantiDurumu('Bağlantı Hatası 🔴');
      },
    });

    return () => {
      if (client.isConnected()) client.disconnect();
    };
  }, []);

  const alarmSustur = () => {
    if (mqttClient && mqttClient.isConnected()) {
      const message = new Paho.Message('KAPAT');
      message.destinationName = 'sinan/guvenlik/siren';
      mqttClient.send(message);
      setAlarmAktif(false);
      setAlarmSebebi('');
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>IoT Güvenlik Paneli</Text>
        <Text style={styles.connectionText}>{baglantiDurumu}</Text>
      </View>

      {/* TEMİZLENMİŞ SENSÖR DURUMLARI KARTI */}
      <View style={styles.statusCard}>
        <Text style={styles.statusRow}>
          🚪 Kapı:{' '}
          <Text style={kapiAcik ? styles.dangerText : styles.safeText}>
            {kapiAcik ? 'AÇIK (İHLAL!)' : 'KAPALI'}
          </Text>
        </Text>

        <View style={styles.divider} />

        <Text style={styles.statusRow}>
          🪟 Pencere:{' '}
          <Text style={pencereAcik ? styles.dangerText : styles.safeText}>
            {pencereAcik ? 'AÇIK (İHLAL!)' : 'KAPALI'}
          </Text>
        </Text>

        <View style={styles.divider} />

        <Text style={styles.statusRow}>
          🚶 Hareket:{' '}
          <Text style={hareketVar ? styles.warningText : styles.safeText}>
            {hareketVar ? 'ALGILANDI!' : 'YOK'}
          </Text>
        </Text>
      </View>

      <View style={{ width: '100%', alignItems: 'center' }}>
        {/* Tehdit Hafızası Göstergesi (Sadece alarm çalarken ve sebep varsa görünür) */}
        {alarmAktif && alarmSebebi !== '' && (
          <Text
            style={{
              color: '#ff4444',
              fontSize: 18,
              fontWeight: 'bold',
              textAlign: 'center',
              marginBottom: 20,
            }}
          >
            🚨 TESPİT EDİLEN TEHDİT:{'\n'}
            {alarmSebebi}
          </Text>
        )}

        <TouchableOpacity
          style={[
            styles.button,
            alarmAktif ? styles.buttonActive : styles.buttonIdle,
          ]}
          onPress={alarmAktif ? alarmSustur : undefined}
          activeOpacity={alarmAktif ? 0.7 : 1}
        >
          <Text style={styles.buttonText}>
            {alarmAktif ? '🚨 ALARM ÇALIYOR (SUSTUR)' : '🛡️ ALARM BEKLEMEDE'}
          </Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#121212',
    justifyContent: 'space-evenly',
    alignItems: 'center',
    padding: 20,
  },
  header: { alignItems: 'center', width: '100%' },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#ffffff',
    marginBottom: 5,
  },
  connectionText: { fontSize: 14, color: '#aaaaaa' },
  statusCard: {
    backgroundColor: '#1e1e1e',
    padding: 20,
    borderRadius: 15,
    width: '100%',
    borderWidth: 1,
    borderColor: '#333',
  },
  statusRow: {
    fontSize: 20,
    color: '#ffffff',
    fontWeight: 'bold',
    marginVertical: 5,
  },
  divider: { height: 1, backgroundColor: '#333', marginVertical: 10 },
  safeText: { color: '#4caf50' },
  dangerText: { color: '#f44336' },
  warningText: { color: '#ff9800' },
  button: {
    width: '100%',
    paddingVertical: 25,
    borderRadius: 15,
    alignItems: 'center',
    justifyContent: 'center',
    elevation: 5,
  },
  buttonIdle: {
    backgroundColor: '#1e1e1e',
    borderWidth: 2,
    borderColor: '#4caf50',
  },
  buttonActive: { backgroundColor: '#f44336' },
  buttonText: { color: '#ffffff', fontSize: 20, fontWeight: 'bold' },
});

export default App;
