# ============================================================
# routes/category_routes.py : les ROUTES des catégories.
# Une route = une adresse de l'API + une méthode HTTP (GET, POST, PATCH, DELETE).
# Exemple : "GET /categories" = "donne-moi la liste des catégories".
#
# Le rôle d'une route est simple : recevoir la demande, appeler le CONTRÔLEUR
# (qui contient la vraie logique), puis renvoyer la réponse.
#
# Le chemin d'une demande :
#   borne -> ROUTE -> CONTRÔLEUR -> MODÈLE -> base PostgreSQL
#   et la réponse repart dans l'autre sens, mise en forme par le SCHÉMA.
# ============================================================

# APIRouter : un "mini-FastAPI" qui regroupe des routes ; il est ensuite branché dans main.py
# Depends : demande à FastAPI de fournir automatiquement quelque chose (ici, une session de base)
# status : contient les codes HTTP avec des noms lisibles (ex : status.HTTP_201_CREATED)
from fastapi import APIRouter, Depends, status

# Session : le type de l'objet "db" (la conversation avec la base)
from sqlalchemy.orm import Session

# Le contrôleur : il contient les fonctions lister, obtenir, créer, modifier, supprimer
from app.controllers import category_controller

# get_db : la fonction qui ouvre une session de base puis la ferme à la fin
from app.database import get_db

# Les schémas : la forme des données reçues (Create, Update) et renvoyées (Read)
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate

# On crée le routeur des catégories
router = APIRouter(
    # prefix : toutes les routes de ce fichier commencent par /categories
    prefix="/categories",
    # tags : le nom du groupe affiché dans la documentation (http://127.0.0.1:8000/docs)
    tags=["Catégories"],
)

# Remarques valables pour toutes les routes ci-dessous :
# - "response_model=..." : le schéma utilisé pour mettre en forme la réponse JSON
#   (FastAPI ne renvoie que les champs prévus dans ce schéma).
# - "db: Session = Depends(get_db)" : FastAPI appelle get_db() tout seul,
#   donne la session à la fonction, puis la ferme quand la route a fini.
# - "{category_id}" dans l'adresse : une partie variable. Dans /categories/3,
#   category_id vaut 3. FastAPI vérifie que c'est bien un nombre (sinon erreur 422).


# GET /categories : la liste de toutes les catégories
# list[CategoryRead] : la réponse est une LISTE de catégories
@router.get("", response_model=list[CategoryRead])
def lister(db: Session = Depends(get_db)):
    # On demande au contrôleur la liste, et on la renvoie
    return category_controller.lister_categories(db)


# GET /categories/3 : une seule catégorie (erreur 404 si elle n'existe pas)
@router.get("/{category_id}", response_model=CategoryRead)
def obtenir(category_id: int, db: Session = Depends(get_db)):
    # On demande au contrôleur la catégorie qui a cet id
    return category_controller.obtenir_categorie(db, category_id)


# POST /categories : créer une catégorie
# status_code=201 : le code HTTP "Créé" renvoyé quand tout s'est bien passé
@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
# "donnees: CategoryCreate" : FastAPI lit le JSON envoyé et le vérifie avec le schéma CategoryCreate
def creer(donnees: CategoryCreate, db: Session = Depends(get_db)):
    # On demande au contrôleur de créer la catégorie, et on renvoie la catégorie créée
    return category_controller.creer_categorie(db, donnees)


# PATCH /categories/3 : modifier une catégorie (seulement les champs envoyés)
@router.patch("/{category_id}", response_model=CategoryRead)
# category_id vient de l'adresse ; donnees vient du JSON envoyé (vérifié par CategoryUpdate)
def modifier(category_id: int, donnees: CategoryUpdate, db: Session = Depends(get_db)):
    # On demande au contrôleur de modifier la catégorie, et on renvoie la version à jour
    return category_controller.modifier_categorie(db, category_id, donnees)


# DELETE /categories/3 : supprimer une catégorie
# status_code=204 : le code HTTP "Pas de contenu" (c'est réussi, mais il n'y a rien à renvoyer)
@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer(category_id: int, db: Session = Depends(get_db)):
    # On demande au contrôleur de supprimer la catégorie. Pas de "return" : la réponse est vide
    category_controller.supprimer_categorie(db, category_id)
