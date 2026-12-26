# ============================================================
# controllers/category_controller.py : la LOGIQUE des catégories.
# Le contrôleur contient les actions : lister, obtenir, créer, modifier, supprimer
# (on appelle ça le CRUD : Create, Read, Update, Delete).
# Les routes (dans routes/category_routes.py) appellent ces fonctions.
# ============================================================

# HTTPException : permet de renvoyer une erreur HTTP (404, 409...)
# status : contient les codes HTTP avec des noms lisibles (ex : status.HTTP_404_NOT_FOUND)
from fastapi import HTTPException, status

# select : sert à construire une requête de lecture (comme SELECT en SQL)
from sqlalchemy import select

# IntegrityError : l'erreur levée quand une règle de la base n'est pas respectée (ex : nom en double)
from sqlalchemy.exc import IntegrityError

# Session : le type de l'objet "db" (la conversation avec la base)
from sqlalchemy.orm import Session

# Le modèle Category (la table)
from app.models.category import Category

# Les schémas qui décrivent les données reçues pour créer et modifier
from app.schemas.category import CategoryCreate, CategoryUpdate


# LISTER : toutes les catégories, dans l'ordre d'affichage
# "-> list[Category]" indique que la fonction renvoie une liste de catégories
def lister_categories(db: Session) -> list[Category]:
    # On prépare la requête : SELECT * FROM categories ORDER BY display_order, name
    requete = select(Category).order_by(Category.display_order, Category.name)
    # db.scalars exécute la requête et donne les objets Category ; .all() les récupère tous
    return list(db.scalars(requete).all())


# OBTENIR : une seule catégorie par son id (sinon erreur 404)
def obtenir_categorie(db: Session, category_id: int) -> Category:
    # db.get cherche une ligne grâce à sa clé primaire (l'id). Renvoie None si elle n'existe pas
    categorie = db.get(Category, category_id)
    # Si on n'a rien trouvé...
    if categorie is None:
        # ...on lève (raise) une erreur HTTP, ce qui arrête la fonction
        raise HTTPException(
            # Code 404 = "pas trouvé"
            status_code=status.HTTP_404_NOT_FOUND,
            # Le message d'erreur renvoyé en JSON
            detail="Catégorie introuvable",
        )
    # Sinon, on renvoie la catégorie trouvée
    return categorie


# CRÉER : ajouter une nouvelle catégorie
def creer_categorie(db: Session, donnees: CategoryCreate) -> Category:
    # On crée un objet Category en Python avec les données reçues (pas encore en base)
    categorie = Category(
        # Le nom reçu
        name=donnees.name,
        # L'ordre d'affichage reçu (0 si la borne ne l'a pas envoyé)
        display_order=donnees.display_order,
        # L'URL de l'image reçue (None si la borne ne l'a pas envoyée)
        image_url=donnees.image_url,
    )
    # On dit à la session : "prépare l'ajout de cet objet"
    db.add(categorie)
    # On essaie d'enregistrer
    try:
        # commit = on valide et on enregistre VRAIMENT dans la base
        db.commit()
    # Si la base refuse (ex : une catégorie a déjà ce nom, car name est UNIQUE)...
    except IntegrityError:
        # ...on annule tout ce qui était en cours dans la session
        db.rollback()
        # ...et on renvoie une erreur au client
        # "from None" : on remplace l'erreur de la base par la nôtre, sans les mélanger
        raise HTTPException(
            # Code 409 = "conflit" (la donnée existe déjà)
            status_code=status.HTTP_409_CONFLICT,
            # Le message d'erreur
            detail="Une catégorie porte déjà ce nom",
        ) from None
    # On recharge l'objet depuis la base pour récupérer l'id créé automatiquement
    db.refresh(categorie)
    # On renvoie la catégorie créée
    return categorie


# MODIFIER : changer seulement les champs envoyés
def modifier_categorie(db: Session, category_id: int, donnees: CategoryUpdate) -> Category:
    # On récupère la catégorie (renvoie une 404 si elle n'existe pas)
    categorie = obtenir_categorie(db, category_id)

    # model_dump(exclude_unset=True) : un dictionnaire avec SEULEMENT les champs envoyés par le client.
    #   {}                    → {}                    (rien à changer)
    #   {"image_url": null}   → {"image_url": None}   (on efface l'image)
    #   {"name": "Burgers"}   → {"name": "Burgers"}
    changements = donnees.model_dump(exclude_unset=True)

    # Pour chaque champ envoyé, on met la nouvelle valeur dans l'objet
    for champ, valeur in changements.items():
        # setattr(categorie, "name", "Burgers") revient à écrire : categorie.name = "Burgers"
        setattr(categorie, champ, valeur)

    # On essaie d'enregistrer les changements
    try:
        # On valide les modifications dans la base
        db.commit()
    # Si le nouveau nom existe déjà...
    except IntegrityError:
        # ...on annule les changements
        db.rollback()
        # ...et on renvoie une erreur 409
        raise HTTPException(
            # Code 409 = "conflit"
            status_code=status.HTTP_409_CONFLICT,
            # Le message d'erreur
            detail="Une catégorie porte déjà ce nom",
        ) from None
    # On recharge l'objet pour avoir les valeurs à jour
    db.refresh(categorie)
    # On renvoie la catégorie modifiée
    return categorie


# SUPPRIMER : enlever une catégorie (seulement si elle ne contient plus de produits)
def supprimer_categorie(db: Session, category_id: int) -> None:
    # On récupère la catégorie (renvoie une 404 si elle n'existe pas)
    categorie = obtenir_categorie(db, category_id)

    # On prépare la suppression
    db.delete(categorie)

    # On essaie de valider : DELETE FROM categories WHERE id = ...
    try:
        db.commit()
    # Si PostgreSQL refuse parce que des produits utilisent encore cette catégorie
    # (la clé étrangère de products l'en empêche)...
    except IntegrityError:
        # ...on annule...
        db.rollback()
        # ...et on renvoie une erreur 409 "conflit" avec un message clair
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de supprimer cette catégorie : elle contient encore des produits",
        ) from None
