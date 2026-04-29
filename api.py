from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
import logging

from balance import Balance
from ruban_led import RubanLed
from database import Database

# Initialisation du logging
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="API Gestion de Pesage Labo Sécurisée")

# Configuration CORS pour autoriser le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instanciation des périphériques et de la base de données
balance = Balance()
ruban = RubanLed()
db = Database()

# --- CONFIGURATION DE LA SÉCURITÉ ---
# Indique à FastAPI quelle URL utiliser pour récupérer le jeton d'accès (Token)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/token")

# --- MODÈLES PYDANTIC ---
class StartPrelevementReq(BaseModel):
    produit_id: int
    emplacement: int

class PrelevementReq(BaseModel):
    produit_id: int  
    quantite: float

# --- ÉVÉNEMENTS ---
@app.on_event("startup")
def on_startup():
    db.init_db()

# ==========================================
# ROUTE D'AUTHENTIFICATION (Publique)
# ==========================================
@app.post("/api/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Vérifie les identifiants et renvoie un Token si c'est correct.
    Dans un projet réel, on vérifierait ça dans une table `utilisateurs` de la BDD.
    """
    
    
    user = db.get_user(form_data.username)

    if user and form_data.password == user["mdp"]:
        return {"access_token": "labo_token_secret_valide", "token_type": "bearer"}
    raise HTTPException(status_code=401, detail="Identifiant ou mot de passe incorrect")


# ==========================================
# ROUTES PROTÉGÉES (Nécessitent le Token) 
# ==========================================
def verifier_token(token: str = Depends(oauth2_scheme)):
    """Fonction utilitaire pour vérifier que le token est le bon"""
    if token != "labo_token_secret_valide":
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")
    return True

@app.get("/api/produits")
def get_produits(token: str = Depends(oauth2_scheme)):
    """Renvoie la liste des produits depuis la DB."""
    verifier_token(token)
    ruban.demarage()
    produits = db.get_produits()
    return {"produits": produits}

@app.post("/api/prelevement/start")
def start_prelevement(req: StartPrelevementReq, token: str = Depends(oauth2_scheme)):
    """Déclenche l'allumage de la LED au début du prélèvement."""
    verifier_token(token)
    ruban.allumer_position(req.emplacement)
    return {"status": "ok", "message": f"LED allumée à l'emplacement {req.emplacement}"}

@app.get("/api/poids")
def lire_poids(token: str = Depends(oauth2_scheme)):
    """Interroge la classe balance pour lire la masse en temps réel."""
    verifier_token(token)
    poids = balance.get_poids()
    return {"poids": poids}

@app.post("/api/prelevement")
def valider_prelevement(req: PrelevementReq, token: str = Depends(oauth2_scheme)):
    """Enregistre le prélèvement, actualise le stock et éteint la LED."""
    verifier_token(token)

    # 1. Mise à jour de la base de données 
    try: 
        if req.quantite > 0:
            db.enregistrer_prelevement(req.produit_id, req.quantite)
            db.actualisation(req.produit_id, req.quantite)
    except Exception as e:
        logging.error(f"Erreur BDD lors de la validation: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur BDD: {str(e)}")

    # 2. Extinction de la LED (Sécurisée)
    try:
        ruban.eteindre()
    except Exception as e:
        # Si la LED plante, on l'écrit dans le terminal mais on NE CRASHE PAS l'API !    ŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒŒ
        logging.error(f"Erreur extinction LED: {e}")
        
    return {"status": "success", "message": "Opération traitée avec succès."}