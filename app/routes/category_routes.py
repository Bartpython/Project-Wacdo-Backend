from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers import category_controller
from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["Catégories"])


# GET /categories : la liste
@router.get("", response_model=list[CategoryRead])
def lister(db: Session = Depends(get_db)):
    return category_controller.lister_categories(db)


# GET /categories/3 : une seule
@router.get("/{category_id}", response_model=CategoryRead)
def obtenir(category_id: int, db: Session = Depends(get_db)):
    return category_controller.obtenir_categorie(db, category_id)


# POST /categories : créer
@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def creer(donnees: CategoryCreate, db: Session = Depends(get_db)):
    return category_controller.creer_categorie(db, donnees)


# PATCH /categories/3 : modifier
@router.patch("/{category_id}", response_model=CategoryRead)
def modifier(category_id: int, donnees: CategoryUpdate, db: Session = Depends(get_db)):
    return category_controller.modifier_categorie(db, category_id, donnees)


# DELETE /categories/3 : supprimer
@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer(category_id: int, db: Session = Depends(get_db)):
    category_controller.supprimer_categorie(db, category_id)