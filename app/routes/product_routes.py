# ============================================================
# routes/product_routes.py : les ROUTES des produits.
# Une route = une adresse de l'API + une méthode HTTP (GET, POST, PATCH, DELETE).
# Exemple : "GET /products" = "donne-moi la liste des produits".
#
# Le rôle d'une route est simple : recevoir la demande, appeler le CONTRÔLEUR
# (qui contient la vraie logique), puis renvoyer la réponse.
#
# Le chemin d'une demande :
#   borne -> ROUTE -> CONTRÔLEUR -> MODÈLE -> base PostgreSQL
#   et la réponse repart dans l'autre sens, mise en forme par le SCHÉMA.
# ============================================================

# APIRouter : un "mini-FastAPI" qui regroupe des routes ; il est ensuite branché dans main.py
# status : contient les codes HTTP avec des noms lisibles (ex : status.HTTP_201_CREATED)
from fastapi import APIRouter, status

# Le contrôleur : il contient les fonctions lister, obtenir, créer, modifier, supprimer
from app.controllers import product_controller

# SessionDep : le raccourci (défini dans database.py) qui donne une session de base à la route
from app.database import SessionDep

# Les schémas : la forme des données reçues (Create, Update) et renvoyées (Read)
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate

# On crée le routeur des produits
router = APIRouter(
    # prefix : toutes les routes de ce fichier commencent par /products
    prefix="/products",
    # tags : le nom du groupe affiché dans la documentation (http://127.0.0.1:8000/docs)
    tags=["Produits"],
)

# Les mêmes remarques que dans category_routes.py s'appliquent ici :
# - "response_model=..." : le schéma utilisé pour mettre en forme la réponse JSON
# - "db: SessionDep" : FastAPI ouvre une session pour la route, puis la ferme à la fin
# - "{product_id}" dans l'adresse : une partie variable. Dans /products/5, product_id vaut 5.


# GET /products : la liste des produits
# GET /products?category_id=2 : seulement les produits de la catégorie 2
@router.get("", response_model=list[ProductRead])
# ⚠️ db est EN PREMIER : en Python, un paramètre SANS valeur par défaut (db)
# doit venir AVANT un paramètre AVEC valeur par défaut (category_id = None).
def lister(db: SessionDep, category_id: int | None = None):
    # On demande la liste au contrôleur, et on la renvoie
    return product_controller.lister_produits(db, category_id)


# GET /products/5 : un seul produit (erreur 404 s'il n'existe pas)
@router.get("/{product_id}", response_model=ProductRead)
def obtenir(product_id: int, db: SessionDep):
    # On demande au contrôleur le produit qui a cet id
    return product_controller.obtenir_produit(db, product_id)


# POST /products : créer un produit
# status_code=201 : le code HTTP "Créé" renvoyé quand tout s'est bien passé
@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
# "donnees: ProductCreate" : FastAPI lit le JSON envoyé et le vérifie avec le schéma ProductCreate
def creer(donnees: ProductCreate, db: SessionDep):
    # On demande au contrôleur de créer le produit, et on renvoie le produit créé
    return product_controller.creer_produit(db, donnees)


# PATCH /products/5 : modifier un produit (seulement les champs envoyés)
@router.patch("/{product_id}", response_model=ProductRead)
# product_id vient de l'adresse ; donnees vient du JSON envoyé (vérifié par ProductUpdate)
def modifier(product_id: int, donnees: ProductUpdate, db: SessionDep):
    # On demande au contrôleur de modifier le produit, et on renvoie la version à jour
    return product_controller.modifier_produit(db, product_id, donnees)


# DELETE /products/5 : supprimer un produit
# status_code=204 : le code HTTP "Pas de contenu" (c'est réussi, mais il n'y a rien à renvoyer)
@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer(product_id: int, db: SessionDep):
    # On demande au contrôleur de supprimer le produit. Pas de "return" : la réponse est vide
    product_controller.supprimer_produit(db, product_id)
