# Système de Prélèvement Labo Connecté 

Système connecté d'assistance au prélèvement en laboratoire. Localisation visuelle via LEDs et pesée en direct (balance USB). Stack : Vue.js, FastAPI, MariaDB et Raspberry Pi. Inclut traçabilité et gestion des stocks.

## Fonctionnalités

- **Authentification sécurisée** : Accès protégé par Token JWT.
- **Recherche dynamique** : Filtrage et pagination des produits chimiques.
- **Assistance visuelle** : Allumage automatique d'une LED (Neopixel) correspondant à l'emplacement du produit ciblé.
- **Pesée en temps réel** : Lecture en direct (polling) d'une balance KERN via liaison Série/USB.
- **Traçabilité** : Mise à jour automatique des stocks et historique des prélèvements en base de données MariaDB.

## Matériel Requis

- Raspberry Pi (3 ou 4 recommandée)
- Balance de précision KERN (avec sortie RS232/USB)
- Ruban LED WS2812B (Neopixel) connecté au GPIO 18 (PWM)

## Installation

### 1. Base de données (MariaDB)
Assurez-vous que MariaDB est installé sur votre Raspberry Pi et créez la base de données :
```sql
CREATE DATABASE labo_db;
```

### 2. Backend (FastAPI / Python)
Ouvrez un terminal dans le dossier `back` :
```bash
# Créer et activer l'environnement virtuel
python3 -m venv env_labo
source env_labo/bin/activate

# Installer les dépendances
pip install -r requirements.txt
```

### 3. Frontend (Vue.js)
Aucune installation Node.js n'est requise. Le frontend utilise Vue.js et TailwindCSS via CDN.
Assurez-vous simplement que les fichiers `index.html`, `app.js` et `style.css` sont dans le même dossier (`front`).

## Démarrage

**1. Lancer l'API (Backend)**
Pour avoir accès au contrôle matériel des LEDs (PWM), l'API doit être lancée avec les droits administrateur (`sudo`) :
```bash
cd back
sudo ./env_labo/bin/uvicorn api:app --host 0.0.0.0 --port 8000
```

**2. Lancer l'Interface (Frontend)**
Ouvrez simplement le fichier `index.html` dans un navigateur web (Chromium sur la Raspberry Pi, ou depuis un autre PC connecté au même réseau).
