# ============================================================
# routes/order_routes.py : les ROUTES des commandes.
# Comme pour les menus : la route reçoit la demande,
# appelle le CONTRÔLEUR (order_controller), puis renvoie la réponse.
# ============================================================

# APIRouter : un "mini-FastAPI" qui regroupe des routes ; status : les codes HTTP lisibles
from fastapi import APIRouter, status

# Le contrôleur des commandes
from app.controllers import order_controller

# SessionDep : le raccourci (défini dans database.py) qui donne une session de base à la route
from app.database import SessionDep

# Les schémas : la forme des données reçues (Create) et renvoyées (Read)
from app.schemas.order import OrderCreate, OrderRead

# Toutes les adresses commencent par /orders ; groupe "Commandes" dans /docs.
router = APIRouter(prefix="/orders", tags=["Commandes"])


# POST /orders + Body JSON (la commande ET ses lignes) → 201
@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def creer(donnees: OrderCreate, db: SessionDep):
    return order_controller.creer_commande(db, donnees)