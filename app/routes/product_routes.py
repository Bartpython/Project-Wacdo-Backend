from fastapi import APIRouter, status

from app.controllers import product_controller
from app.database import SessionDep
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(prefix="/products", tags=["Produits"])


@router.get("", response_model=list[ProductRead])
def lister(db: SessionDep, category_id: int | None = None):
    # ⚠️ db est maintenant EN PREMIER : en Python, un paramètre SANS valeur par défaut
    # (db) doit venir AVANT un paramètre AVEC valeur par défaut (category_id = None).
    return product_controller.lister_produits(db, category_id)


@router.get("/{product_id}", response_model=ProductRead)
def obtenir(product_id: int, db: SessionDep):
    return product_controller.obtenir_produit(db, product_id)


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def creer(donnees: ProductCreate, db: SessionDep):
    return product_controller.creer_produit(db, donnees)


@router.patch("/{product_id}", response_model=ProductRead)
def modifier(product_id: int, donnees: ProductUpdate, db: SessionDep):
    return product_controller.modifier_produit(db, product_id, donnees)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer(product_id: int, db: SessionDep):
    product_controller.supprimer_produit(db, product_id)