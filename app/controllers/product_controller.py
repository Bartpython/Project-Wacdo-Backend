# ============================================================
# controllers/product_controller.py : la LOGIQUE des produits.
# Le contrôleur contient les actions : lister, obtenir, créer, modifier, supprimer
# (on appelle ça le CRUD : Create, Read, Update, Delete).
# Les routes (dans routes/product_routes.py) appellent ces fonctions.
# ============================================================

# HTTPException : permet de renvoyer une erreur HTTP (404, 409...)
# status : contient les codes HTTP avec des noms lisibles (ex : status.HTTP_404_NOT_FOUND)
from fastapi import HTTPException, status

# select : sert à construire une requête de lecture (comme SELECT en SQL)
from sqlalchemy import select

# IntegrityError : l'erreur levée quand une règle de la base n'est pas respectée
# (ici : supprimer un produit encore utilisé par un menu)
from sqlalchemy.exc import IntegrityError

# Session : le type de l'objet "db" (la conversation avec la base)
from sqlalchemy.orm import Session

# On réutilise la fonction du contrôleur des catégories :
# elle renvoie la catégorie, ou une erreur 404 "Catégorie introuvable"
from app.controllers.category_controller import obtenir_categorie

# Le modèle Product (la table)
from app.models.product import Product

# Les schémas qui décrivent les données reçues pour créer et modifier
from app.schemas.product import ProductCreate, ProductUpdate


# LISTER : tous les produits, ou seulement ceux d'une catégorie
# category_id est facultatif : None par défaut = "pas de filtre, on veut tout"
def lister_produits(db: Session, category_id: int | None = None) -> list[Product]:
    # On prépare la requête : SELECT * FROM products ORDER BY name
    requete = select(Product).order_by(Product.name)

    # Si une catégorie est demandée...
    if category_id is not None:
        # ...on ajoute un filtre : WHERE category_id = ...
        # Attention : "==" (deux signes) sert à COMPARER, "=" (un seul) sert à RANGER une valeur
        requete = requete.where(Product.category_id == category_id)

    # On exécute la requête et on renvoie tous les produits trouvés
    return list(db.scalars(requete).all())


# OBTENIR : un seul produit par son id (sinon erreur 404)
def obtenir_produit(db: Session, product_id: int) -> Product:
    # db.get cherche une ligne grâce à sa clé primaire (l'id). Renvoie None si elle n'existe pas
    produit = db.get(Product, product_id)
    # Si on n'a rien trouvé...
    if produit is None:
        # ...on lève une erreur 404 = "pas trouvé"
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produit introuvable",
        )
    # Sinon, on renvoie le produit trouvé
    return produit


# CRÉER : ajouter un produit, dans une catégorie qui existe
def creer_produit(db: Session, donnees: ProductCreate) -> Product:
    # 1. On vérifie que la catégorie existe. Si non : erreur 404, et la fonction s'arrête ici.
    #    On n'a pas besoin du résultat : on veut juste la vérification.
    obtenir_categorie(db, donnees.category_id)

    # 2. On crée un objet Product en Python avec les données reçues (pas encore en base)
    produit = Product(
        name=donnees.name,
        description=donnees.description,
        price=donnees.price,
        image_url=donnees.image_url,
        is_available=donnees.is_available,
        category_id=donnees.category_id,
    )

    # 3. On prépare l'ajout du produit dans la session
    db.add(produit)
    # 4. commit = on enregistre VRAIMENT dans la base (INSERT INTO products ...)
    db.commit()
    # 5. On recharge l'objet depuis la base pour récupérer l'id créé automatiquement
    db.refresh(produit)

    # On renvoie le produit créé
    return produit


# MODIFIER : changer seulement les champs envoyés
def modifier_produit(db: Session, product_id: int, donnees: ProductUpdate) -> Product:
    # On récupère le produit (renvoie une 404 s'il n'existe pas)
    produit = obtenir_produit(db, product_id)

    # Un dictionnaire avec SEULEMENT les champs envoyés par le client (voir category_controller.py)
    # Exemple : {"description": null} → {"description": None} : on efface la description
    changements = donnees.model_dump(exclude_unset=True)

    # Si une nouvelle catégorie a été envoyée, on vérifie qu'elle existe (sinon 404)
    # ("in" : est-ce que la clé "category_id" est dans le dictionnaire ?)
    if "category_id" in changements:
        obtenir_categorie(db, changements["category_id"])

    # Pour chaque champ envoyé, on met la nouvelle valeur dans l'objet
    # (ça marche aussi pour {"is_available": false} : rend le produit indisponible)
    for champ, valeur in changements.items():
        setattr(produit, champ, valeur)

    # On enregistre les changements dans la base
    db.commit()
    # On recharge l'objet pour avoir les valeurs à jour
    db.refresh(produit)
    # On renvoie le produit modifié
    return produit


# SUPPRIMER : enlever un produit (seulement s'il n'est utilisé dans aucun menu)
def supprimer_produit(db: Session, product_id: int) -> None:
    # On récupère le produit (renvoie une 404 s'il n'existe pas)
    produit = obtenir_produit(db, product_id)
    # On prépare la suppression du produit
    db.delete(produit)
    # On essaie de valider : DELETE FROM products WHERE id = ...
    try:
        db.commit()
    # Si un menu utilise encore ce produit (produit principal ou réponse d'une question),
    # PostgreSQL refuse à cause de la clé étrangère (code d'erreur 23503)...
    except IntegrityError:
        # ...on annule, puis on renvoie une erreur 409 "conflit" avec un message clair
        # ("from None" : on remplace l'erreur de la base par la nôtre, sans la mélanger)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de supprimer ce produit : il est utilisé dans un menu",
        ) from None
