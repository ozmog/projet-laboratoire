import serial
import time
import logging

class Balance:
    def __init__(self, port='/dev/ttyUSB0', baudrate=9600, timeout=1):
        """
        Initialisation de la balance KERN via liaison série.
        """
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser = None
        self.connect()

    def connect(self):
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS,
                timeout=self.timeout
            )
            logging.info(f"Connecté à la balance sur {self.port}")
        except Exception as e:
            logging.error(f"Erreur de connexion à la balance: {e}")

    def get_poids(self) -> float:
        """
        Lit le poids actuel depuis la balance KERN.
        Typiquement, la balance envoie des trames ASCII se terminant par CR LF.
        Il peut être nécessaire d'envoyer une commande (ex: 'w' ou 'P') pour demander le poids.
        """
        if not self.ser or not self.ser.is_open:
            self.connect()
            
        if not self.ser or not self.ser.is_open:
            return 0.0

        try:
            # Nettoyer le buffer
            self.ser.reset_input_buffer()
            # Selon le modèle KERN, il faut parfois envoyer une commande pour obtenir le poids (ex: "w\r\n")
            # self.ser.write(b"w\r\n") 
            
            # Lecture de la ligne
            ligne = self.ser.readline().decode('ascii', errors='ignore').strip()
            
            # Parsing basique (à adapter selon le format exact de la trame KERN)
            # Exemple de trame: "+    5.234 g" ou similaire
            import re
            match = re.search(r'[-+]?\d*\.\d+|\d+', ligne)
            if match:
                return float(match.group())  
            return 0.0
            
        except Exception as e:
            logging.error(f"Erreur de lecture de la balance: {e}")
            return 0.0

    def fermer(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
