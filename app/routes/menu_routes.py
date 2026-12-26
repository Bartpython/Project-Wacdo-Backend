# ============================================================
# routes/menu_routes.py : les ROUTES des menus.
# Comme pour les catégories et les produits : la route reçoit la demande,
# appelle le CONTRÔLEUR (menu_controller), puis renvoie la réponse.
# ============================================================

# APIRouter : un "mini-FastAPI" qui regroupe des routes ; status : les codes HTTP lisibles
from fastapi import APIRouter, status

# Le contrôleur : il contient les fonctions lister, obtenir, créer, modifier, supprimer
from app.controllers import menu_controller

# SessionDep : le raccourci (défini dans database.py) qui donne une session de base à la route
from app.database import SessionDep

# Les schémas : la forme des données reçues (Create, Update) et renvoyées (Read)
from app.schemas.menu import MenuCreate, MenuRead, MenuUpdate

# Toutes les adresses commencent par /menus ; groupe "Menus" dans /docs.
router = APIRouter(prefix="/menus", tags=["Menus"])


# GET /menus → tous les menus, avec questions et réponses imbriquées
@router.get("", response_model=list[MenuRead])
def lister(db: SessionDep):
    return menu_controller.lister_menus(db)


# GET /menus/3 → un menu complet (404 s'il n'existe pas)
@router.get("/{menu_id}", response_model=MenuRead)
def obtenir(menu_id: int, db: SessionDep):
    return menu_controller.obtenir_menu(db, menu_id)


# POST /menus + Body JSON (le menu ET ses options) → 201
@router.post("", response_model=MenuRead, status_code=status.HTTP_201_CREATED)
def creer(donnees: MenuCreate, db: SessionDep):
    return menu_controller.creer_menu(db, donnees)


# PATCH /menus/3 + seulement les champs à changer
@router.patch("/{menu_id}", response_model=MenuRead)
def modifier(menu_id: int, donnees: MenuUpdate, db: SessionDep):
    return menu_controller.modifier_menu(db, menu_id, donnees)


# DELETE /menus/3 → 204, le menu et ses questions/réponses disparaissent
@router.delete("/{menu_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer(menu_id: int, db: SessionDep):
    menu_controller.supprimer_menu(db, menu_id)
