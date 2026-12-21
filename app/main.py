# ============================================================
# main.py : le POINT D'ENTRÉE de l'API.
# C'est ce fichier que l'on lance avec : fastapi dev app/main.py
# ============================================================

# Ligne 1 : on importe la classe FastAPI, qui sert à créer l'application web (l'API)
# Ligne 2 : on importe le "middleware" CORS (un filtre qui décide quels sites ont le droit d'appeler l'API)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.category_routes import router as category_router

# On crée l'application. La variable "app" représente toute notre API.
app = FastAPI(
    # Le titre affiché dans la documentation automatique (http://127.0.0.1:8000/docs)
    title="Wacdo Back-office API",
    # Une petite description affichée sous le titre dans la documentation
    description="API de la borne de commande et du back-office Wacdo",
    # Le numéro de version de notre API (on l'augmentera au fil du projet)
    version="0.1.0",
)

# --- CORS : les sites qui ont le droit d'appeler l'API (US40) ---
# Par sécurité, un navigateur bloque les appels vers un autre site que celui de la page.
# Cette liste dit au navigateur : "ces adresses-là ont le droit de m'appeler".
ORIGINES_AUTORISEES = [
    "https://bartpc.alwaysdata.net",   # la borne en ligne
    "http://127.0.0.1:5500",           # la borne en local (Live Server)
    "http://localhost:5500",           # la même, écrite autrement
]

# On ajoute le filtre CORS à notre application
app.add_middleware(
    # Le type de filtre qu'on ajoute : ici le filtre CORS
    CORSMiddleware,
    # Les sites autorisés (la liste définie juste au-dessus)
    allow_origins=ORIGINES_AUTORISEES,
    # Les méthodes HTTP autorisées : GET = lire, POST = créer, PATCH = modifier, DELETE = supprimer
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    # Les en-têtes autorisés : Authorization = le jeton de connexion, Content-Type = le format (JSON)
    allow_headers=["Authorization", "Content-Type"],
)


# "@app.get('/')" est un DÉCORATEUR : il dit "quand quelqu'un fait un GET sur l'adresse /,
# exécute la fonction juste en dessous"
@app.get("/")
# La fonction qui répond à la route "/"
def accueil():
    # FastAPI transforme automatiquement ce dictionnaire Python en JSON
    return {"message": "Bienvenue sur l'API Wacdo"}

# On ajoute le routeur des catégories à l'application
app.include_router(category_router)


# On importe "text", qui permet d'écrire une requête SQL brute (en texte)
from sqlalchemy import text

# On importe le "moteur" (la connexion à PostgreSQL) défini dans database.py
from app.database import engine


# Route de test : GET sur /test-base pour vérifier que la base de données répond
@app.get("/test-base")
# La fonction qui répond à la route "/test-base"
def test_base():
    # On ouvre une connexion à la base ; le "with" la referme automatiquement à la fin
    with engine.connect() as connexion:
        # On exécute une requête SQL qui demande le nom de la base à laquelle on est connecté
        resultat = connexion.execute(text("SELECT current_database()"))
        # .scalar() récupère la première valeur du résultat (le nom de la base), qu'on renvoie en JSON
        return {"base_connectee": resultat.scalar()}


app.include_router(category_router)