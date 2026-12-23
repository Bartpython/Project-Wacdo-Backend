from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

# selectinload : nouveau ! Charge les questions et les réponses en même temps que les menus.
from app.controllers.product_controller import obtenir_produit

# On RÉUTILISE : renvoie le produit, ou lève 404 "Produit introuvable".
from app.models.menu import Menu
from app.models.menu_option import MenuOption
from app.models.menu_option_choice import MenuOptionChoice
from app.schemas.menu import MenuCreate, MenuOptionCreate, MenuUpdate

CHARGER_TOUT = selectinload(Menu.options).selectinload(MenuOption.choices)
# "Quand tu charges des menus, charge AUSSI leurs questions, ET les réponses de ces questions."
# Écrit une seule fois, réutilisé dans lister et obtenir.


# ---------------------------------------------------------------------
# Fonctions internes (le _ devant le nom = "réservé à ce fichier")
# ---------------------------------------------------------------------

def _construire_options(db: Session, options_data: list[MenuOptionCreate]) -> list[MenuOption]:
    # Transforme les questions reçues (schémas Pydantic) en objets SQLAlchemy.
    options = []
    for option_data in options_data:
        option = MenuOption(
            label=option_data.label,
            min_choices=option_data.min_choices,
            max_choices=option_data.max_choices,
        )
        for choix_data in option_data.choices:
            if choix_data.product_id is not None:
                obtenir_produit(db, choix_data.product_id)   # le produit doit exister (sinon 404)
            option.choices.append(
                MenuOptionChoice(
                    product_id=choix_data.product_id,
                    label=choix_data.label,
                    extra_price=choix_data.extra_price,
                )
            )
            # option.choices = la RELATION : on range la réponse dans sa question.
            # Pas besoin de remplir menu_option_id : SQLAlchemy le fera au commit.
        options.append(option)
    return options


def _enregistrer(db: Session) -> None:
    # commit + traduction de l'erreur "doublon" en 409.
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Un même produit apparaît deux fois dans une question",
        )
        # Le seul cas possible ici : UNIQUE (menu_option_id, product_id).
        # Les autres règles sont déjà vérifiées par Pydantic ou par obtenir_produit.


# ---------------------------------------------------------------------
# Les 5 actions
# ---------------------------------------------------------------------

def lister_menus(db: Session) -> list[Menu]:
    requete = select(Menu).options(CHARGER_TOUT).order_by(Menu.name)
    return list(db.scalars(requete).all())


def obtenir_menu(db: Session, menu_id: int) -> Menu:
    menu = db.get(Menu, menu_id, options=[CHARGER_TOUT])
    if menu is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu introuvable")
    return menu


def creer_menu(db: Session, donnees: MenuCreate) -> Menu:
    obtenir_produit(db, donnees.main_product_id)      # 1. le produit principal doit exister
    menu = Menu(
        name=donnees.name,
        description=donnees.description,
        price=donnees.price,
        image_url=donnees.image_url,
        is_available=donnees.is_available,
        main_product_id=donnees.main_product_id,
        options=_construire_options(db, donnees.options),
    )                                                  # 2. le menu ET ses questions ET leurs réponses
    db.add(menu)                                       # 3. UN SEUL add : la cascade ajoute tout le reste
    _enregistrer(db)
    db.refresh(menu)
    return menu


def modifier_menu(db: Session, menu_id: int, donnees: MenuUpdate) -> Menu:
    menu = obtenir_menu(db, menu_id)
    if donnees.main_product_id is not None:
        obtenir_produit(db, donnees.main_product_id)
        menu.main_product_id = donnees.main_product_id
    if donnees.name is not None:
        menu.name = donnees.name
    if donnees.description is not None:
        menu.description = donnees.description
    if donnees.price is not None:
        menu.price = donnees.price
    if donnees.image_url is not None:
        menu.image_url = donnees.image_url
    if donnees.is_available is not None:
        menu.is_available = donnees.is_available
    if donnees.options is not None:
        menu.options = _construire_options(db, donnees.options)
        # On REMPLACE la liste : les anciennes questions deviennent "orphelines"
        # → delete-orphan les supprime (avec leurs réponses).
    _enregistrer(db)
    db.refresh(menu)
    return menu


def supprimer_menu(db: Session, menu_id: int) -> None:
    menu = obtenir_menu(db, menu_id)
    db.delete(menu)      # la cascade supprime aussi questions et réponses
    db.commit()