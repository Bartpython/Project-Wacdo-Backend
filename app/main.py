# ============================================================
# main.py : le POINT D'ENTRÉE de l'API.
# C'est ce fichier que l'on lance avec : fastapi dev app/main.py
#
# Organisation du fichier :
#   1. Les imports (toujours en haut du fichier)
#   2. La création de l'application FastAPI
#   3. Le CORS (quels sites ont le droit d'appeler l'API)
#   4. Le branchement des routeurs (les groupes de routes : catégories, produits, menus, commandes)
#   5. Les routes simples (accueil, test de la base)
# ============================================================


# ------------------------------------------------------------
# 1. LES IMPORTS
# ------------------------------------------------------------

# FastAPI : la classe qui sert à créer l'application web (l'API)
from fastapi import FastAPI

# CORSMiddleware : un "filtre" qui décide quels sites ont le droit d'appeler l'API
from fastapi.middleware.cors import CORSMiddleware

# text : permet d'écrire une requête SQL brute (en texte)
from sqlalchemy import text

# engine : le "moteur" (la connexion à PostgreSQL) défini dans database.py
from app.database import engine

# Le routeur des catégories (toutes les routes /categories), renommé category_router
from app.routes.category_routes import router as category_router

# Le routeur des menus (toutes les routes /menus), renommé menu_router
from app.routes.menu_routes import router as menu_router

# Le routeur des commandes (toutes les routes /orders), renommé order_router
from app.routes.order_routes import router as order_router

# Le routeur des produits (toutes les routes /products), renommé product_router
from app.routes.product_routes import router as product_router

# ------------------------------------------------------------
# 2. CRÉATION DE L'APPLICATION
# ------------------------------------------------------------

# On crée l'application. La variable "app" représente toute notre API.
app = FastAPI(
    # Le titre affiché dans la documentation automatique (http://127.0.0.1:8000/docs)
    title="Wacdo Back-office API",
    # Une petite description affichée sous le titre dans la documentation
    description="API de la borne de commande et du back-office Wacdo",
    # Le numéro de version de notre API (on l'augmentera au fil du projet)
    version="0.1.0",
)


# ------------------------------------------------------------
# 3. CORS : les sites qui ont le droit d'appeler l'API (US40)
# ------------------------------------------------------------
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


# ------------------------------------------------------------
# 4. LES ROUTEURS (groupes de routes rangés dans app/routes/)
# ------------------------------------------------------------
# On "branche" chaque routeur sur l'application :
# toutes ses routes (/categories, /categories/{id}...) deviennent disponibles.
# Important : on ne le fait qu'UNE seule fois, sinon les routes seraient enregistrées en double.

# Les routes des catégories : /categories...
app.include_router(category_router)
# Les routes des produits : /products...
app.include_router(product_router)
# Les routes des menus : /menus...
app.include_router(menu_router)
# Les routes des commandes : /orders...
app.include_router(order_router)

# Plus tard, on ajoutera ici les autres routeurs (utilisateurs...)


# ------------------------------------------------------------
# 5. LES ROUTES SIMPLES
# ------------------------------------------------------------

# "@app.get('/')" est un DÉCORATEUR : il dit "quand quelqu'un fait un GET sur l'adresse /,
# exécute la fonction juste en dessous"
@app.get("/")
# La fonction qui répond à la route "/"
def accueil():
    # FastAPI transforme automatiquement ce dictionnaire Python en JSON
    return {"message": "Bienvenue sur l'API Wacdo"}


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
