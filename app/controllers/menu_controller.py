# ============================================================
# controllers/menu_controller.py : la LOGIQUE des menus.
# Les actions : lister, obtenir, créer, modifier, supprimer (le CRUD).
# Un menu est créé ou modifié EN UNE FOIS, avec ses questions et leurs réponses.
# Les routes (dans routes/menu_routes.py) appellent ces fonctions.
# ============================================================

# HTTPException : renvoyer une erreur HTTP (404, 409...) ; status : les codes HTTP lisibles
from fastapi import HTTPException, status

# select : construire une requête de lecture (comme SELECT en SQL)
from sqlalchemy import select

# IntegrityError : l'erreur levée quand une règle de la base n'est pas respectée
from sqlalchemy.exc import IntegrityError

# Session : le type de l'objet "db" (la conversation avec la base)
# selectinload : charge les questions et les réponses en même temps que les menus
from sqlalchemy.orm import Session, selectinload

# On RÉUTILISE : renvoie le produit, ou lève 404 "Produit introuvable"
from app.controllers.product_controller import obtenir_produit

# Les modèles (les tables)
from app.models.menu import Menu
from app.models.menu_option import MenuOption
from app.models.menu_option_choice import MenuOptionChoice
from app.models.order_item import OrderItem

# Les schémas qui décrivent les données reçues
from app.schemas.menu import MenuCreate, MenuOptionCreate, MenuUpdate

# "Quand tu charges des menus, charge AUSSI leurs questions, ET les réponses de ces questions."
# Écrit une seule fois, réutilisé dans lister et obtenir.
CHARGER_TOUT = selectinload(Menu.options).selectinload(MenuOption.choices)


# ---------------------------------------------------------------------
# Fonctions internes (le _ devant le nom = "réservé à ce fichier")
# ---------------------------------------------------------------------

# Transforme les questions reçues (schémas Pydantic) en objets SQLAlchemy.
def _construire_options(db: Session, options_data: list[MenuOptionCreate]) -> list[MenuOption]:
    options: list[MenuOption] = []
    for option_data in options_data:
        option = MenuOption(
            label=option_data.label,
            min_choices=option_data.min_choices,
            max_choices=option_data.max_choices,
        )
        for choix_data in option_data.choices:
            # Si la réponse est un produit, il doit exister (sinon 404)
            if choix_data.product_id is not None:
                obtenir_produit(db, choix_data.product_id)
            # option.choices = la RELATION : on range la réponse dans sa question.
            # Pas besoin de remplir menu_option_id : SQLAlchemy le fera au commit.
            option.choices.append(
                MenuOptionChoice(
                    product_id=choix_data.product_id,
                    label=choix_data.label,
                    extra_price=choix_data.extra_price,
                )
            )
        options.append(option)
    return options


# commit + traduction de l'erreur "doublon" en 409.
def _enregistrer(db: Session) -> None:
    try:
        db.commit()
    # Le seul cas possible ici : UNIQUE (menu_option_id, product_id).
    # Les autres règles sont déjà vérifiées par Pydantic ou par obtenir_produit.
    except IntegrityError:
        db.rollback()
        # "from None" : on remplace l'erreur de la base par la nôtre
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Un même produit apparaît deux fois dans une question",
        ) from None


# Vrai si le menu est dans au moins une commande.
def _menu_deja_commande(db: Session, menu_id: int) -> bool:
    # SELECT id FROM order_items WHERE menu_id = ... LIMIT 1
    # .limit(1) : une seule ligne suffit pour savoir s'il y en a au moins une.
    requete = select(OrderItem.id).where(OrderItem.menu_id == menu_id).limit(1)
    # db.scalar renvoie la valeur trouvée, ou None s'il n'y a aucune ligne.
    return db.scalar(requete) is not None


# ---------------------------------------------------------------------
# Les 5 actions
# ---------------------------------------------------------------------

# LISTER : tous les menus (avec questions et réponses), par ordre alphabétique
def lister_menus(db: Session) -> list[Menu]:
    requete = select(Menu).options(CHARGER_TOUT).order_by(Menu.name)
    return list(db.scalars(requete).all())


# OBTENIR : un menu complet par son id (sinon 404)
def obtenir_menu(db: Session, menu_id: int) -> Menu:
    menu = db.get(Menu, menu_id, options=[CHARGER_TOUT])
    if menu is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu introuvable")
    return menu


# CRÉER : le menu ET ses questions ET leurs réponses, en une fois
def creer_menu(db: Session, donnees: MenuCreate) -> Menu:
    # 1. Le produit principal doit exister (sinon 404)
    obtenir_produit(db, donnees.main_product_id)
    # 2. On fabrique le menu avec ses questions et leurs réponses
    menu = Menu(
        name=donnees.name,
        description=donnees.description,
        price=donnees.price,
        image_url=donnees.image_url,
        is_available=donnees.is_available,
        main_product_id=donnees.main_product_id,
        options=_construire_options(db, donnees.options),
    )
    # 3. UN SEUL add : la cascade ajoute tout le reste
    db.add(menu)
    _enregistrer(db)
    db.refresh(menu)
    return menu


# MODIFIER : changer seulement les champs envoyés
def modifier_menu(db: Session, menu_id: int, donnees: MenuUpdate) -> Menu:
    menu = obtenir_menu(db, menu_id)

    # Un dictionnaire avec SEULEMENT les champs envoyés (voir category_controller.py)
    # Exemple : {"image_url": null} → {"image_url": None} : on enlève l'image
    changements = donnees.model_dump(exclude_unset=True)

    # Les questions sont traitées à part : model_dump les a transformées en dictionnaires,
    # alors que _construire_options attend les schémas. On les retire donc du dictionnaire
    # (.pop enlève la clé, sans erreur si elle n'y était pas) et on utilise donnees.options.
    changements.pop("options", None)
    # null est refusé par le schéma : "pas None" veut donc dire "envoyé" ([] compris)
    if donnees.options is not None:
        # US20 : un menu déjà commandé garde ses questions et ses réponses,
        # car les commandes pointent vers ces réponses (ex. "Maxi Best Of").
        if _menu_deja_commande(db, menu.id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Impossible de modifier les questions de ce menu : il a déjà été commandé",
            )
        # On REMPLACE la liste : les anciennes questions deviennent "orphelines"
        # → delete-orphan les supprime (avec leurs réponses).
        menu.options = _construire_options(db, donnees.options)

    # Si un nouveau produit principal a été envoyé, il doit exister (sinon 404)
    if "main_product_id" in changements:
        obtenir_produit(db, changements["main_product_id"])

    # Pour chaque autre champ envoyé, on met la nouvelle valeur dans l'objet
    for champ, valeur in changements.items():
        setattr(menu, champ, valeur)

    _enregistrer(db)
    db.refresh(menu)
    return menu


# SUPPRIMER : la cascade supprime aussi les questions et les réponses
def supprimer_menu(db: Session, menu_id: int) -> None:
    menu = obtenir_menu(db, menu_id)
    db.delete(menu)
    try:
        db.commit()
    # Si le menu (ou une de ses réponses) est dans une commande,
    # PostgreSQL refuse à cause de la clé étrangère (US21) : une commande garde son menu.
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de supprimer ce menu : il a déjà été commandé",
        ) from None
