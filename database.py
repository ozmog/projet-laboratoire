import pymysql
import logging

class Database:
    def __init__(self, host="localhost", user="labo", password="labo", db_name="labo_db", port=3306):
        """
        Configuration pour MySQL/MariaDB.
        """
        self.host = host
        self.user = user
        self.password = password
        self.db_name = db_name
        self.port = port

    def _get_connection(self):
        return pymysql.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.db_name,
            port=self.port,
            cursorclass=pymysql.cursors.DictCursor
        )
    def get_user(self, nom_utilisateur):
        """
        Récupère la liste des produits depuis la DB.
        """
        try:
            conn = self._get_connection()
            with conn.cursor() as cursor:
                sql = "SELECT nom, mdp FROM user WHERE nom = %s"
                

                
                # LA CORRECTION EST ICI : on ajoute les parenthèses et la virgule !
                cursor.execute(sql, (nom_utilisateur,)) 
                
                resultat = cursor.fetchone()
            conn.close()
            return resultat
        except Exception as e:
            logging.error(f"Erreur DB get_produits: {e}")
            return []

    def get_produits(self):
        """
        Récupère la liste des produits depuis la DB.
        """
        try:
            conn = self._get_connection()
            with conn.cursor() as cursor:
                sql = "SELECT id, nom, quantite_disponible, emplacement, unite FROM produits "                
                cursor.execute(sql)
                resultats = cursor.fetchall()
            conn.close()
            return resultats
        except Exception as e:
            logging.error(f"Erreur DB get_produits: {e}")
            return []

    def enregistrer_prelevement(self, produit_id, quantite_prelevee):
        """
        Enregistre le prélèvement dans l'historique.
        """
        try:
            conn = self._get_connection()
            with conn.cursor() as cursor:
                sql = "INSERT INTO prelevements (produit_id, quantite, date_prelevement) VALUES (%s, %s, NOW())"
                cursor.execute(sql, (produit_id, quantite_prelevee))
            conn.commit()
            conn.close()
        except Exception as e:
            logging.error(f"Erreur DB enregistrer_prelevement: {e}")
            raise e

    def actualisation(self, produit_id, quantite_prelevee):
        """
        Met à jour la quantité disponible dans la table stock/produits.
        """
        try:
            conn = self._get_connection()
            with conn.cursor() as cursor:
                # Diminue la quantité du produit
                sql = "UPDATE produits SET quantite_disponible = quantite_disponible - %s WHERE id = %s"
                cursor.execute(sql, (quantite_prelevee, produit_id))
            conn.commit()
            conn.close()
        except Exception as e:
            logging.error(f"Erreur DB actualisation: {e}")
            raise e

    def init_db(self):
        """
        Helper pour créer les tables de test si elles n'existent pas.
        """
        try:
            conn = self._get_connection()
            with conn.cursor() as cursor:
                # Table produits
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS produits (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nom VARCHAR(255) NOT NULL,
                    quantite_disponible FLOAT NOT NULL,
                    emplacement INT NOT NULL,
                    unite VARCHAR(10) DEFAULT 'g'
                )
                """)
                # Table prelevements
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS prelevements (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    produit_id INT NOT NULL,
                    quantite FLOAT NOT NULL,
                    date_prelevement DATETIME NOT NULL,
                    FOREIGN KEY (produit_id) REFERENCES produits(id)
                )
                """)
                # Insérer quelques données de test, si la table est vide
                cursor.execute("SELECT COUNT(*) as count FROM produits")
                if cursor.fetchone()['count'] == 0:
                    for i in range (50): 
                        nom_produit = f"Réactif de synthèse {i}"
                        quantite = 1000.0 # Quantité par défaut
                        emplacement = i + 3 # On commence à la LED n°4 pour ne pas écraser les 3 premiers
                        
                        sql = "INSERT INTO produits (nom, quantite_disponible, emplacement, unite) VALUES (%s, %s, %s, 'g')"
                        cursor.execute(sql, (nom_produit, quantite, emplacement))
    
            conn.commit()
            conn.close()
            logging.info("Base de données initialisée avec succès.")
        except Exception as e:
            logging.error(f"Erreur DB init_db: {e}")
