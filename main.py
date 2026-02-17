import time
import json
import uuid
import math
import grovepi
import paho.mqtt.client as mqtt
from datetime import datetime

def get_mac():
    return ':'.join(['{:02x}'.format((uuid.getnode() >> ele) & 0xff) for ele in range(0,8*6,8)][::-1])

with open('config.json') as f:
    config = json.load(f)

PIN_SON = 0
PIN_LUM = 1
MAC = get_mac()

grovepi.pinMode(PIN_SON, "INPUT")
grovepi.pinMode(PIN_LUM, "INPUT")

client = mqtt.Client()
client.connect(config['broker_address'], config['port'])
client.loop_start()

try:
    while True:
        try:
            brut_son = grovepi.analogRead(PIN_SON)
            brut_lum = grovepi.analogRead(PIN_LUM)
            
            if brut_lum > 0:
                res_lum = (float)(1023 - brut_lum) * 10 / brut_lum
                val_lux = round((10000 / (res_lum ** 1.3)) * 0.2, 2)
            else:
                val_lux = 0.0

            if brut_son > 0:
                val_db = round((20 * math.log10(brut_son)) + 10, 2)
            else:
                val_db = 0.0

            print(f"--- Rapport d'acquisition ---")
            print(f"Luminosite : {val_lux} Lux")
            print(f"Niveau Son : {val_db} dB")
            print(f"Time (ISO) : {datetime.now().isoformat()}")
            print("-" * 29)

            payload = {
                "MAC_ADDRESS": MAC,
                "TIMESTAMP": datetime.now().isoformat(),
                "METRICS": {
                    "LIGHT": val_lux,
                    "SOUND": val_db
                }
            }
            
            client.publish(config['topic'], json.dumps(payload), qos=config['qos'])
            
        except IOError:
            print("Erreur : Probleme materiel GrovePi+")
            
        time.sleep(config['interval'])

except KeyboardInterrupt:
    client.loop_stop()
    client.disconnect()
