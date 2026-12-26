# ============================================================
# schemas/menu.py : les SCHÉMAS Pydantic des menus.
# Un schéma décrit la FORME du JSON qui entre dans l'API ou qui en sort.
#
# Un menu est envoyé en UNE SEULE FOIS, avec ses questions et leurs réponses imbriquées :
#   menu → options (les questions) → choices (les réponses)
# D'où 3 familles de schémas : les réponses, les questions, les menus.
# ============================================================

# Decimal : le même type de nombre exact que dans les modèles, pour les prix
from decimal import Decimal

# Self : "le type de la classe elle-même" (sert pour ce que renvoient les validateurs)
from typing import Self

# BaseModel : la classe mère des schémas ; ConfigDict : les options du schéma
# Field : des règles sur un champ (longueur, minimum...)
# model_validator : une vérification qui regarde PLUSIEURS champs à la fois
# field_validator : une vérification sur un ou plusieurs champs, pris un par un
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

# =====================================================================
# 1. LES RÉPONSES (menu_option_choices)
# =====================================================================


# Ce qu'on reçoit pour UNE réponse (à l'intérieur d'une question)
class MenuOptionChoiceCreate(BaseModel):
    product_id: int | None = None
    label: str | None = Field(default=None, min_length=1, max_length=50)
    # ge=0 : le supplément peut être 0 (gratuit), comme le CHECK (extra_price >= 0).
    extra_price: Decimal = Field(default=Decimal(0), ge=0, max_digits=6, decimal_places=2)

    # mode="after" : on vérifie APRÈS que chaque champ a été validé seul.
    # "-> Self" : un model_validator "after" doit toujours renvoyer self (l'objet vérifié).
    @model_validator(mode="after")
    def verifier_produit_ou_label(self) -> Self:
        if self.product_id is None and self.label is None:
            # → réponse 422 avec ce message, AVANT d'arriver à la base.
            raise ValueError("Il faut au moins un product_id ou un label")
        return self


# Ce que l'API RENVOIE pour une réponse
class MenuOptionChoiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int | None
    label: str | None
    extra_price: Decimal


# =====================================================================
# 2. LES QUESTIONS (menu_options)
# =====================================================================


# Ce qu'on reçoit pour UNE question (à l'intérieur d'un menu)
class MenuOptionCreate(BaseModel):
    label: str = Field(min_length=1, max_length=50)
    min_choices: int = Field(default=1, ge=0)
    max_choices: int = Field(default=1, ge=1)
    # UNE LISTE DE SCHÉMAS : les réponses sont envoyées DANS la question.
    # min_length=1 : une question sans aucune réponse est refusée.
    choices: list[MenuOptionChoiceCreate] = Field(min_length=1)

    # Le même contrôle que le CHECK (max_choices >= min_choices), mais avec un 422 clair.
    @model_validator(mode="after")
    def verifier_min_max(self) -> Self:
        if self.max_choices < self.min_choices:
            raise ValueError("max_choices doit être supérieur ou égal à min_choices")
        return self


# Ce que l'API RENVOIE pour une question
class MenuOptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: str
    min_choices: int
    max_choices: int
    # Pydantic lit option.choices (la RELATION) et transforme chaque réponse.
    choices: list[MenuOptionChoiceRead]


# =====================================================================
# 3. LES MENUS (menus)
# =====================================================================


# Ce que le back-office envoie pour CRÉER un menu (POST)
class MenuCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    price: Decimal = Field(gt=0, max_digits=6, decimal_places=2)
    image_url: str | None = Field(default=None, max_length=255)
    is_available: bool = True
    main_product_id: int
    # Les questions sont envoyées DANS le menu. Liste vide par défaut.
    # default_factory=list : Pydantic FABRIQUE une liste vide neuve pour chaque menu.
    options: list[MenuOptionCreate] = Field(default_factory=list)


# Ce que le back-office envoie pour MODIFIER un menu (PATCH) : tout est facultatif
# Champ pas envoyé = on n'y touche pas ; champ facultatif envoyé à null = on l'EFFACE.
class MenuUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    # null = on efface la description
    description: str | None = None
    price: Decimal | None = Field(default=None, gt=0, max_digits=6, decimal_places=2)
    # null = on enlève l'image
    image_url: str | None = Field(default=None, max_length=255)
    is_available: bool | None = None
    main_product_id: int | None = None
    # Pas envoyé = on ne touche pas aux questions.
    # Une liste = on REMPLACE toutes les questions par celles-ci ([] = plus aucune question).
    options: list[MenuOptionCreate] | None = None

    # Ces champs ne peuvent pas être mis à null (NOT NULL en base, ou pas de sens pour options) → 422.
    # Le validateur ne tourne QUE si le champ a été envoyé.
    @field_validator("name", "price", "is_available", "main_product_id", "options")
    @classmethod
    def refuser_null(cls, valeur: object) -> object:
        if valeur is None:
            raise ValueError("ce champ ne peut pas être null")
        return valeur


# Ce que l'API RENVOIE pour un menu (GET, et réponse de POST / PATCH)
class MenuRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    price: Decimal
    image_url: str | None
    is_available: bool
    main_product_id: int
    # Pydantic lit menu.options (la RELATION) et transforme chaque question.
    # Pas de valeur par défaut : la relation donne toujours une liste (vide si aucune question).
    options: list[MenuOptionRead]
