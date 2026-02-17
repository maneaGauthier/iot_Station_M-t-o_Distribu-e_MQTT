import time
import grovepi

PIN_SON = 0
PIN_LUM = 1

while True:
    try:
        valeur_son = grovepi.analogRead(PIN_SON)
        valeur_lum = grovepi.analogRead(PIN_LUM)
        
        print(f"Son (A0): {valeur_son} | Lumiere (A1): {valeur_lum}")
        
        time.sleep(1)
        
    except IOError:
        print("Erreur de lecture matérielle")
    except KeyboardInterrupt:
        break
