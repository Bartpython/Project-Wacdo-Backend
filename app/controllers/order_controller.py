# ============================================================
# controllers/order_controller.py : la LOGIQUE des commandes.
# Les actions : lister, obtenir, créer une commande passée à la borne,
# puis la faire avancer : préparer, livrer.
# Les routes (dans routes/order_routes.py) appellent ces fonctions.
#
# Règle d'or : la borne n'envoie AUCUN prix.
# L'API lit les prix dans la base, les COPIE dans la commande et calcule le total.
# ============================================================

# Decimal : un nombre à virgule EXACT (idéal pour l'argent)
from decimal import Decimal

# NoReturn : "cette fonction ne revient jamais" (elle lève toujours une erreur)
from typing import NoReturn

# HTTPException : renvoyer une erreur HTTP (404, 409, 422...) ; status : les codes HTTP lisibles
from fastapi import HTTPException, status

# select : construire une requête de lecture ; func : les fonctions SQL (max, now, current_date)
from sqlalchemy import func, select

# IntegrityError : l'erreur levée quand une règle de la base n'est pas respectée
from sqlalchemy.exc import IntegrityError

# Session : le type de l'objet "db" (la conversation avec la base)
# selectinload : charge les lignes et leurs choix en même temps que les commandes
from sqlalchemy.orm import Session, selectinload

# On RÉUTILISE : renvoie le menu complet (questions + réponses), ou lève 404 "Menu introuvable"
from app.controllers.menu_controller import obtenir_menu

# On RÉUTILISE : renvoie le produit, ou lève 404 "Produit introuvable"
from app.controllers.product_controller import obtenir_produit

# Les modèles (les tables)
from app.models.category import Category
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.order_item_choice import OrderItemChoice
from app.models.product import Product

# Les schémas qui décrivent les données reçues
from app.schemas.order import OrderCreate, OrderItemCreate

# Le supplément pour une boisson en 50 cl (texte de la borne : « +0.50€ pour le format 50 Cl »)
# Modifiable ici, en un seul endroit.
SUPPLEMENT_50CL = Decimal("0.50")

# Le nom de la catégorie des boissons (comparé en minuscules : "Boissons" = "boissons")
CATEGORIE_BOISSONS = "boissons"

# "Quand tu charges des commandes, charge AUSSI leurs lignes, ET les choix de ces lignes."
# Écrit une seule fois, réutilisé dans lister et obtenir (comme dans menu_controller.py).
CHARGER_TOUT = selectinload(Order.items).selectinload(OrderItem.choices)


# ---------------------------------------------------------------------
# Fonctions internes (le _ devant le nom = "réservé à ce fichier")
# ---------------------------------------------------------------------

# Lève une erreur 422 avec un message clair (une règle de composition n'est pas respectée).
def _refuser(message: str) -> NoReturn:
    raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=message)


# Lève une erreur 409 si le produit existe mais n'est pas disponible (rupture).
def _verifier_disponible(produit: Product) -> None:
    if not produit.is_available:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Produit « {produit.name} » indisponible",
        )


# Fabrique UNE ligne "produit seul" (ex. "1 × Coca Cola 50 cl").
def _construire_ligne_produit(db: Session, ligne: OrderItemCreate) -> OrderItem:
    # On sait que product_id n'est pas None : le schéma l'a vérifié.
    produit = obtenir_produit(db, ligne.product_id)
    _verifier_disponible(produit)

    # Est-ce une boisson ? On regarde le nom de SA catégorie.
    categorie = db.get(Category, produit.category_id)
    est_boisson = categorie is not None and categorie.name.lower() == CATEGORIE_BOISSONS

    # Boisson → taille obligatoire ; autre produit → taille interdite
    if est_boisson and ligne.size is None:
        _refuser(f"La taille (30cl ou 50cl) est obligatoire pour « {produit.name} »")
    if not est_boisson and ligne.size is not None:
        _refuser(f"« {produit.name} » n'est pas une boisson : pas de taille")

    # Le prix COPIÉ maintenant : si le prix change demain, cette commande garde l'ancien.
    prix = produit.price
    if ligne.size == "50cl":
        prix = prix + SUPPLEMENT_50CL

    return OrderItem(
        product_id=produit.id,
        size=ligne.size,
        quantity=ligne.quantity,
        unit_price=prix,
    )


# Fabrique UNE ligne "menu" avec les choix du client (ex. "2 × Menu Big Mac").
def _construire_ligne_menu(db: Session, ligne: OrderItemCreate) -> OrderItem:
    # Le menu complet, avec ses questions et leurs réponses (sinon 404)
    menu = obtenir_menu(db, ligne.menu_id)
    if not menu.is_available:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Menu « {menu.name} » indisponible",
        )

    # Un DICTIONNAIRE de toutes les réponses possibles de CE menu : {id de la réponse: réponse}
    # Deux boucles dans une seule ligne : pour chaque question, pour chaque réponse de la question.
    reponses_du_menu = {
        reponse.id: reponse for option in menu.options for reponse in option.choices
    }

    # Les numéros des réponses choisies par le client
    ids_choisis = [choix.menu_option_choice_id for choix in ligne.choices]

    # set() enlève les doublons : si la taille change, un numéro était là deux fois.
    if len(ids_choisis) != len(set(ids_choisis)):
        _refuser("Un même choix est envoyé deux fois")

    # Chaque réponse choisie doit appartenir à CE menu
    for id_choisi in ids_choisis:
        if id_choisi not in reponses_du_menu:
            _refuser(f"Le choix {id_choisi} n'appartient pas au menu « {menu.name} »")

    # Chaque question doit avoir entre min_choices et max_choices réponses
    for option in menu.options:
        nombre = 0
        for id_choisi in ids_choisis:
            if reponses_du_menu[id_choisi].menu_option_id == option.id:
                nombre = nombre + 1
        if nombre < option.min_choices or nombre > option.max_choices:
            _refuser(
                f"Question « {option.label} » du menu « {menu.name} » : "
                f"entre {option.min_choices} et {option.max_choices} réponse(s) attendue(s), "
                f"{nombre} reçue(s)"
            )

    # On fabrique les choix, en COPIANT le supplément de chaque réponse
    prix = menu.price
    choix_copies: list[OrderItemChoice] = []
    for id_choisi in ids_choisis:
        reponse = reponses_du_menu[id_choisi]
        # Si la réponse est un produit (Coca, Potatoes…), il doit être disponible
        if reponse.product_id is not None:
            _verifier_disponible(obtenir_produit(db, reponse.product_id))
        prix = prix + reponse.extra_price
        choix_copies.append(
            OrderItemChoice(menu_option_choice_id=reponse.id, extra_price=reponse.extra_price)
        )

    # unit_price = le prix COMPLET d'un menu : prix du menu + suppléments (Maxi Best Of…)
    return OrderItem(
        menu_id=menu.id,
        quantity=ligne.quantity,
        unit_price=prix,
        choices=choix_copies,
    )


# Le prochain numéro du jour : "001", "002"…
def _prochain_numero(db: Session) -> str:
    # SELECT max(order_number) FROM orders WHERE order_date = CURRENT_DATE
    # Les numéros ont toujours 3 chiffres, donc le plus grand TEXTE est aussi le plus grand nombre.
    requete = select(func.max(Order.order_number)).where(Order.order_date == func.current_date())
    dernier = db.scalar(requete)
    # Aucune commande aujourd'hui → None → on commence à 1
    suivant = 1 if dernier is None else int(dernier) + 1
    if suivant > 999:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Plus aucun numéro de commande disponible aujourd'hui",
        )
    # :03d = un nombre entier écrit sur 3 chiffres, avec des zéros devant (7 → "007")
    return f"{suivant:03d}"


# Vérifie l'étape actuelle, puis passe à l'étape suivante.
# Sert à préparer ET à livrer (le même code, écrit une seule fois).
def _passer_au_statut(db: Session, order_id: int, statut_attendu: str, nouveau_statut: str) -> Order:
    # La commande complète (sinon 404)
    commande = obtenir_commande(db, order_id)
    # Pas à la bonne étape → 409 (ex. livrer une commande pas encore préparée)
    if commande.status != statut_attendu:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Commande {commande.order_number} : statut « {commande.status} », "
                f"il faut « {statut_attendu} » pour passer à « {nouveau_statut} »"
            ),
        )
    commande.status = nouveau_statut
    return commande


# ---------------------------------------------------------------------
# Les actions
# ---------------------------------------------------------------------

# LISTER : les commandes, filtrées par statut si on en donne un,
# de la plus ancienne heure de livraison à la plus récente
def lister_commandes(db: Session, statut: str | None = None) -> list[Order]:
    requete = select(Order).options(CHARGER_TOUT)
    # Pas de statut → toutes les commandes ; un statut → seulement celles-là
    if statut is not None:
        requete = requete.where(Order.status == statut)
    # Tri par heure de livraison ; à heure égale, par id (ordre d'arrivée)
    requete = requete.order_by(Order.delivery_time, Order.id)
    return list(db.scalars(requete).all())


# OBTENIR : une commande complète par son id (sinon 404)
def obtenir_commande(db: Session, order_id: int) -> Order:
    commande = db.get(Order, order_id, options=[CHARGER_TOUT])
    if commande is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Commande introuvable")
    return commande


# CRÉER : une commande passée à la borne, avec ses lignes et leurs choix, en une fois
def creer_commande(db: Session, donnees: OrderCreate) -> Order:
    # 1. On fabrique chaque ligne (toutes les vérifications sont faites ici)
    lignes: list[OrderItem] = []
    for ligne in donnees.items:
        if ligne.product_id is not None:
            lignes.append(_construire_ligne_produit(db, ligne))
        else:
            lignes.append(_construire_ligne_menu(db, ligne))

    # 2. Le total, calculé par l'API : Σ quantité × prix unitaire
    total = Decimal(0)
    for ligne in lignes:
        total = total + ligne.quantity * ligne.unit_price

    # 3. La commande
    commande = Order(
        order_number=_prochain_numero(db),
        # Pour l'instant, toutes les commandes viennent de la borne (comptoir : séquence 4)
        channel="borne",
        service_mode=donnees.service_mode,
        table_number=donnees.table_number,
        total=total,
        # func.now() : l'heure donnée par PostgreSQL au moment de l'enregistrement,
        # la même que created_at. Heure de livraison = heure de la commande (US25).
        delivery_time=func.now(),
        items=lignes,
    )

    # 4. UN SEUL add : la cascade ajoute aussi les lignes et leurs choix
    db.add(commande)
    try:
        db.commit()
    # Le cas le plus probable : deux bornes ont validé EN MÊME TEMPS et ont calculé
    # le même numéro → UNIQUE (order_date, order_number) refuse la deuxième.
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La commande n'a pas pu être enregistrée, merci de la renvoyer",
        ) from None
    db.refresh(commande)
    return commande


# PRÉPARER : en_attente → preparee, et on note l'heure
def preparer_commande(db: Session, order_id: int) -> Order:
    commande = _passer_au_statut(db, order_id, "en_attente", "preparee")
    # func.now() : l'heure donnée par PostgreSQL au moment de l'enregistrement
    commande.prepared_at = func.now()
    db.commit()
    db.refresh(commande)
    return commande


# LIVRER : preparee → livree, et on note l'heure
def livrer_commande(db: Session, order_id: int) -> Order:
    commande = _passer_au_statut(db, order_id, "preparee", "livree")
    commande.delivered_at = func.now()
    db.commit()
    db.refresh(commande)
    return commande
