import logging
import board
import neopixel

class RubanLed:
    def __init__(self, led_count=500):
        """
        Initialisation du contrôle de ruban LED WS281x sur Raspberry Pi.
        """
        self.led_count = led_count
        self.pixels = neopixel.NeoPixel(board.D18,led_count)

    def allumer_position(self, emplacement: int, couleur=(255, 255, 0)):
        """
        Allume la LED correspondant à l'emplacement du produit.
        L'emplacement peut être l'index de la LED [0, led_count-1].
        """
        try:
            r, g, b = couleur
            self.demarage()
            self.pixels[emplacement] = (r,g,b)
            self.pixels.show()
            logging.info(f"LED à la position {emplacement} allumée en {couleur}.")
            
        except Exception as e:
            logging.error(f"Erreur d'allumage de la LED: {e}")

    def demarage(self):
        self.pixels.fill((0,0,255))
        self.pixels.show
    
    def eteindre(self):
        self.pixels.fill((0,0,0))
        self.pixels.show




