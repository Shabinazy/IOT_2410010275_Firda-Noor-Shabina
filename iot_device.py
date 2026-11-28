"""
Tugas Individu Materi 10 - Simulasi perangkat IoT (pengganti ESP32)
- Publish suhu setiap 3 detik
- Relay (GPIO 26): menerima "ON"/"OFF"
- PWM LED (GPIO 2): menerima nilai 0-255
"""
import time
import random
import threading
import paho.mqtt.client as mqtt

# ============ KONFIGURASI ============
NIM = "2410010275"          
MQTT_BROKER = "localhost"
MQTT_PORT = 1883

TOPIC_SUHU  = f"iot/{NIM}/sensor/suhu"
TOPIC_RELAY = f"iot/{NIM}/aktuator/relay"
TOPIC_PWM   = f"iot/{NIM}/aktuator/pwm"

PIN_RELAY = 26
PIN_LED   = 2
INTERVAL_PUBLISH = 3        # detik

relay_state = "OFF"
pwm_value = 0

# ============ CALLBACK MQTT ============
def on_connect(client, userdata, flags, rc, *args):
    if rc == 0:
        print("[MQTT] Terhubung ke broker")
        client.subscribe([(TOPIC_RELAY, 0), (TOPIC_PWM, 0)])
        print(f"[MQTT] Subscribe: {TOPIC_RELAY} dan {TOPIC_PWM}")
    else:
        print(f"[MQTT] Gagal terhubung, kode: {rc}")

def on_message(client, userdata, msg):
    global relay_state, pwm_value
    payload = msg.payload.decode("utf-8").strip()
    print(f"[MQTT] Masuk [{msg.topic}]: {payload}")

    if msg.topic == TOPIC_RELAY:
        if payload.upper() == "ON":
            relay_state = "ON"
            print(f"[RELAY] GPIO {PIN_RELAY} -> HIGH (MENYALA)")
        elif payload.upper() == "OFF":
            relay_state = "OFF"
            print(f"[RELAY] GPIO {PIN_RELAY} -> LOW (MATI)")
        else:
            print(f"[RELAY] Perintah tidak dikenal: {payload}")

    elif msg.topic == TOPIC_PWM:
        try:
            nilai = int(float(payload))
            nilai = max(0, min(255, nilai))   # batasi 0-255
            pwm_value = nilai
            persen = round(nilai / 255 * 100)
            print(f"[PWM] GPIO {PIN_LED} -> duty {nilai}/255 ({persen}%)")
        except ValueError:
            print(f"[PWM] Nilai tidak valid: {payload}")

# ============ SENSOR ============
def baca_suhu():
    # Simulasi DHT22. Jika pakai sensor asli, ganti di sini.
    return round(27.0 + random.uniform(-1.5, 1.5), 2)

def publish_loop(client):
    while True:
        suhu = baca_suhu()
        client.publish(TOPIC_SUHU, str(suhu), qos=0)
        print(f"[SENSOR] {TOPIC_SUHU} -> {suhu} °C")
        time.sleep(INTERVAL_PUBLISH)

# ============ MAIN ============
def main():
    # Kompatibel dengan paho-mqtt versi 1.x maupun 2.x
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1,
                             client_id=f"Python-{NIM}")
    except AttributeError:
        client = mqtt.Client(client_id=f"Python-{NIM}")

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    client.loop_start()
    time.sleep(1)

    threading.Thread(target=publish_loop, args=(client,), daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[MAIN] Berhenti")
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()