from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.controllers.category_controller import obtenir_categorie

# NOUVEAU : on réutilise la fonction du contrôleur des catégories.
# Elle renvoie la catégorie, ou lève un 404 « Catégorie introuvable ».
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


# LISTER : tous les produits, ou seulement ceux d'une catégorie
def lister_produits(db: Session, category_id: int | None = None) -> list[Product]:
    # category_id est facultatif : None par défaut = « pas de filtre ».
    requete = select(Product).order_by(Product.name)
    # SELECT * FROM products ORDER BY name

    if category_id is not None:
        requete = requete.where(Product.category_id == category_id)
        # Si une catégorie est demandée, on ajoute : WHERE category_id = ...
        # Attention : == (deux signes) pour COMPARER, = (un seul) pour RANGER.

    return list(db.scalars(requete).all())


# OBTENIR : un seul produit par son id (sinon 404)
def obtenir_produit(db: Session, product_id: int) -> Product:
    produit = db.get(Product, product_id)
    if produit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produit introuvable",
        )
    return produit


# CRÉER : ajouter un produit, dans une catégorie qui existe
def creer_produit(db: Session, donnees: ProductCreate) -> Product:
    obtenir_categorie(db, donnees.category_id)
    # 1. On vérifie que la catégorie existe. Si non : 404, et la fonction s'arrête ici.
    #    On n'a pas besoin du résultat : on veut juste la vérification.

    produit = Product(
        name=donnees.name,
        description=donnees.description,
        price=donnees.price,
        image_url=donnees.image_url,
        is_available=donnees.is_available,
        category_id=donnees.category_id,
    )
    # 2. On fabrique l'objet Product avec les données reçues.

    db.add(produit)
    db.commit()
    db.refresh(produit)
    # 3. Panier, caisse, ticket : INSERT, puis on récupère l'id.

    return produit


# MODIFIER : changer seulement les champs envoyés
def modifier_produit(db: Session, product_id: int, donnees: ProductUpdate) -> Product:
    produit = obtenir_produit(db, product_id)
    # Le produit doit exister (sinon 404).

    if donnees.category_id is not None:
        obtenir_categorie(db, donnees.category_id)
        # Si on change de catégorie, la nouvelle doit exister (sinon 404).
        produit.category_id = donnees.category_id

    if donnees.name is not None:
        produit.name = donnees.name
    if donnees.description is not None:
        produit.description = donnees.description
    if donnees.price is not None:
        produit.price = donnees.price
    if donnees.image_url is not None:
        produit.image_url = donnees.image_url
    if donnees.is_available is not None:
        produit.is_available = donnees.is_available
        # Marche aussi pour False : False n'est PAS None.
        # On peut donc rendre un produit indisponible avec {"is_available": false}.

    db.commit()
    db.refresh(produit)
    return produit


# SUPPRIMER : enlever un produit
def supprimer_produit(db: Session, product_id: int) -> None:
    produit = obtenir_produit(db, product_id)
    db.delete(produit)
    db.commit()