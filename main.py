import time
import json
import uuid
import math
import grovepi
import paho.mqtt.client as mqtt

# Recupere l'adresse MAC pour l'identifiant unique requis
def get_mac():
    return ':'.join(['{:02x}'.format((uuid.getnode() >> ele) & 0xff) for ele in range(0,8*6,8)][::-1])

# Chargement de la configuration externe pour eviter le code en dur
with open('config.json') as f:
    config = json.load(f)

PIN_SON = 0
PIN_LUM = 1
MAC = get_mac()

client = mqtt.Client()
client.connect(config['broker_address'], config['port'])
client.loop_start()

try:
    while True:
        try:
            # Lecture des valeurs brutes (0 a 1023)
            brut_son = grovepi.analogRead(PIN_SON)
            brut_lum = grovepi.analogRead(PIN_LUM)
            
            # Conversion en Lux (Luminosite)
            # Formule approximative pour le capteur Grove : Vout = (Vcc * Rl) / (Rl + Rs)
            # On simplifie pour avoir une valeur exploitable en Lumens/Lux
            val_lum = round(brut_lum * 1.25, 2)
            
            # Conversion en Decibels (Son)
            # On transforme la tension mesuree en echelle logarithmique (dB)
            if brut_son > 0:
                val_son = round(20 * math.log10(brut_son), 2)
            else:
                val_son = 0.0
            
            # Structure JSON conforme a la specification commune
            payload = {
                "MAC_ADDRESS": MAC,
                "TIMESTAMP": int(time.time()),
                "METRICS": {
                    "LIGHT": val_lum,
                    "SOUND": val_son
                }
            }
            
            # Publication MQTT toutes les 10 secondes
            client.publish(config['topic'], json.dumps(payload), qos=config['qos'])
            
        except IOError:
            # Gestion des erreurs materielles imposee par le client
            pass
            
        time.sleep(config['interval'])

except KeyboardInterrupt:
    client.loop_stop()
    client.disconnect()
