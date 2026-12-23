from fastapi import APIRouter, status

from app.controllers import menu_controller
from app.database import SessionDep
from app.schemas.menu import MenuCreate, MenuRead, MenuUpdate

router = APIRouter(prefix="/menus", tags=["Menus"])
# Toutes les adresses commencent par /menus ; groupe "Menus" dans /docs.


@router.get("", response_model=list[MenuRead])
def lister(db: SessionDep):
    # GET /menus → tous les menus, avec questions et réponses imbriquées
    return menu_controller.lister_menus(db)


@router.get("/{menu_id}", response_model=MenuRead)
def obtenir(menu_id: int, db: SessionDep):
    # GET /menus/3 → un menu complet (404 s'il n'existe pas)
    return menu_controller.obtenir_menu(db, menu_id)


@router.post("", response_model=MenuRead, status_code=status.HTTP_201_CREATED)
def creer(donnees: MenuCreate, db: SessionDep):
    # POST /menus + Body JSON (le menu ET ses options) → 201
    return menu_controller.creer_menu(db, donnees)


@router.patch("/{menu_id}", response_model=MenuRead)
def modifier(menu_id: int, donnees: MenuUpdate, db: SessionDep):
    # PATCH /menus/3 + seulement les champs à changer
    return menu_controller.modifier_menu(db, menu_id, donnees)


@router.delete("/{menu_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer(menu_id: int, db: SessionDep):
    # DELETE /menus/3 → 204, le menu et ses questions/réponses disparaissent
    menu_controller.supprimer_menu(db, menu_id)