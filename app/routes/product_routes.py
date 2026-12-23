from typing import Annotated

# Annotated = pour ajouter une information à un type.
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers import product_controller
from app.database import get_db
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(prefix="/products", tags=["Produits"])

DbSession = Annotated[Session, Depends(get_db)]
# Un raccourci : « une session de base, fournie par get_db ».
# On l'écrit une fois ici, et on l'utilise dans chaque route.


@router.get("", response_model=list[ProductRead])
def lister(db: DbSession, category_id: int | None = None):
    # ⚠️ db est maintenant EN PREMIER : en Python, un paramètre SANS valeur par défaut
    # (db) doit venir AVANT un paramètre AVEC valeur par défaut (category_id = None).
    return product_controller.lister_produits(db, category_id)


@router.get("/{product_id}", response_model=ProductRead)
def obtenir(product_id: int, db: DbSession):
    return product_controller.obtenir_produit(db, product_id)


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def creer(donnees: ProductCreate, db: DbSession):
    return product_controller.creer_produit(db, donnees)


@router.patch("/{product_id}", response_model=ProductRead)
def modifier(product_id: int, donnees: ProductUpdate, db: DbSession):
    return product_controller.modifier_produit(db, product_id, donnees)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer(product_id: int, db: DbSession):
    product_controller.supprimer_produit(db, product_id)