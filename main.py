import time
import json
import uuid
import grovepi
import paho.mqtt.client as mqtt

# Recupere l'adresse MAC pour identifier le noeud de maniere unique
def get_mac():
    return ':'.join(['{:02x}'.format((uuid.getnode() >> ele) & 0xff) for ele in range(0,8*6,8)][::-1])

# Chargement de la configuration externe (IP broker, topics, etc.)
with open('config.json') as f:
    config = json.load(f)

# Definition des ports analogiques selon ton branchement
PIN_SON = 0
PIN_LUM = 1
MAC = get_mac()

# Configuration du client MQTT
client = mqtt.Client()
client.connect(config['broker_address'], config['port'])
client.loop_start()

try:
    while True:
        try:
            # Lecture des donnees brutes des capteurs
            val_son = grovepi.analogRead(PIN_SON)
            val_lum = grovepi.analogRead(PIN_LUM)
            
            # Structuration du message selon la specification commune
            payload = {
                "MAC_ADDRESS": MAC,
                "TIMESTAMP": int(time.time()),
                "METRICS": {
                    "LIGHT": val_lum,
                    "SOUND": val_son
                }
            }
            
            # Envoi des donnees avec le niveau de QoS defini
            client.publish(config['topic'], json.dumps(payload), qos=config['qos'])
            
        except IOError:
            # Gestion des erreurs de communication I2C avec le GrovePi+
            pass
            
        # Frequence d'emission de 10 secondes pour Lumiere et Son
        time.sleep(config['interval'])

except KeyboardInterrupt:
    client.loop_stop()
    client.disconnect()
