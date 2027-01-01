# ============================================================
# routes/order_routes.py : les ROUTES des commandes.
# Comme pour les menus : la route reçoit la demande,
# appelle le CONTRÔLEUR (order_controller), puis renvoie la réponse.
# ============================================================

# Annotated : ajouter une information à un type (comme pour SessionDep)
# Literal : la valeur doit être EXACTEMENT une de celles de la liste
from typing import Annotated, Literal

# APIRouter : un "mini-FastAPI" qui regroupe des routes ; status : les codes HTTP lisibles
# Query : un réglage pour un paramètre placé dans l'adresse, après le ? (ici : ?status=...)
from fastapi import APIRouter, Query, status

# Le contrôleur des commandes
from app.controllers import order_controller

# SessionDep : le raccourci (défini dans database.py) qui donne une session de base à la route
from app.database import SessionDep

# Les schémas : la forme des données reçues (Create) et renvoyées (Read)
from app.schemas.order import OrderCreate, OrderRead

# Toutes les adresses commencent par /orders ; groupe "Commandes" dans /docs.
router = APIRouter(prefix="/orders", tags=["Commandes"])

# Le statut accepté dans ?status=... (les mêmes valeurs que le CHECK de la base)
Statut = Literal["en_attente", "preparee", "livree"]


# GET /orders → toutes les commandes ; GET /orders?status=en_attente → seulement celles-là
# Triées par heure de livraison.
@router.get("", response_model=list[OrderRead])
def lister(
    db: SessionDep,
    # alias="status" : dans l'adresse, on écrit ?status=... ;
    # dans le code, on l'appelle "statut" pour ne pas cacher le "status" importé de FastAPI.
    statut: Annotated[Statut | None, Query(alias="status")] = None,
):
    return order_controller.lister_commandes(db, statut)


# GET /orders/3 → une commande complète (404 si elle n'existe pas)
@router.get("/{order_id}", response_model=OrderRead)
def obtenir(order_id: int, db: SessionDep):
    return order_controller.obtenir_commande(db, order_id)


# POST /orders + Body JSON (la commande ET ses lignes) → 201
@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def creer(donnees: OrderCreate, db: SessionDep):
    return order_controller.creer_commande(db, donnees)


# PATCH /orders/3/prepare → la commande passe de "en_attente" à "preparee" (409 sinon)
@router.patch("/{order_id}/prepare", response_model=OrderRead)
def preparer(order_id: int, db: SessionDep):
    return order_controller.preparer_commande(db, order_id)


# PATCH /orders/3/deliver → la commande passe de "preparee" à "livree" (409 sinon)
@router.patch("/{order_id}/deliver", response_model=OrderRead)
def livrer(order_id: int, db: SessionDep):
    return order_controller.livrer_commande(db, order_id)
