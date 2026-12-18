from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


# LISTER : toutes les catégories, dans l'ordre d'affichage
def lister_categories(db: Session) -> list[Category]:
    requete = select(Category).order_by(Category.display_order, Category.name)
    return list(db.scalars(requete).all())


# OBTENIR : une seule catégorie par son id (sinon erreur 404)
def obtenir_categorie(db: Session, category_id: int) -> Category:
    categorie = db.get(Category, category_id)
    if categorie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Catégorie introuvable",
        )
    return categorie


# CRÉER : ajouter une nouvelle catégorie
def creer_categorie(db: Session, donnees: CategoryCreate) -> Category:
    categorie = Category(name=donnees.name, display_order=donnees.display_order)
    db.add(categorie)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Une catégorie porte déjà ce nom",
        )
    db.refresh(categorie)
    return categorie


# MODIFIER : changer seulement les champs envoyés
def modifier_categorie(db: Session, category_id: int, donnees: CategoryUpdate) -> Category:
    categorie = obtenir_categorie(db, category_id)

    if donnees.name is not None:
        categorie.name = donnees.name
    if donnees.display_order is not None:
        categorie.display_order = donnees.display_order

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Une catégorie porte déjà ce nom",
        )
    db.refresh(categorie)
    return categorie


# SUPPRIMER : enlever une catégorie
def supprimer_categorie(db: Session, category_id: int) -> None:
    categorie = obtenir_categorie(db, category_id)
    db.delete(categorie)
    db.commit()