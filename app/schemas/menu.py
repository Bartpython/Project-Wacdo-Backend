from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

# model_validator : nouveau ! Une vérification qui regarde PLUSIEURS champs à la fois.


# =====================================================================
# 1. LES RÉPONSES (menu_option_choices)
# =====================================================================

class MenuOptionChoiceCreate(BaseModel):
    product_id: int | None = None
    label: str | None = Field(default=None, min_length=1, max_length=50)
    extra_price: Decimal = Field(default=Decimal(0), ge=0, max_digits=6, decimal_places=2)
    # ge=0 : le supplément peut être 0 (gratuit), comme le CHECK (extra_price >= 0).

    @model_validator(mode="after")
    def verifier_produit_ou_label(self):
        # mode="after" : on vérifie APRÈS que chaque champ a été validé seul.
        if self.product_id is None and self.label is None:
            raise ValueError("Il faut au moins un product_id ou un label")
            # → réponse 422 avec ce message, AVANT d'arriver à la base.
        return self
        # Un model_validator "after" doit toujours renvoyer self (l'objet vérifié).


class MenuOptionChoiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int | None
    label: str | None
    extra_price: Decimal


# =====================================================================
# 2. LES QUESTIONS (menu_options)
# =====================================================================

class MenuOptionCreate(BaseModel):
    label: str = Field(min_length=1, max_length=50)
    min_choices: int = Field(default=1, ge=0)
    max_choices: int = Field(default=1, ge=1)
    choices: list[MenuOptionChoiceCreate] = Field(min_length=1)
    # UNE LISTE DE SCHÉMAS : les réponses sont envoyées DANS la question.
    # min_length=1 : une question sans aucune réponse est refusée.

    @model_validator(mode="after")
    def verifier_min_max(self):
        if self.max_choices < self.min_choices:
            raise ValueError("max_choices doit être supérieur ou égal à min_choices")
        return self
        # Le même contrôle que le CHECK (max_choices >= min_choices), mais avec un 422 clair.


class MenuOptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: str
    min_choices: int
    max_choices: int
    choices: list[MenuOptionChoiceRead]
    # Pydantic lit option.choices (la RELATION) et transforme chaque réponse.


# =====================================================================
# 3. LES MENUS (menus)
# =====================================================================

class MenuCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    price: Decimal = Field(gt=0, max_digits=6, decimal_places=2)
    image_url: str | None = Field(default=None, max_length=255)
    is_available: bool = True
    main_product_id: int
    options: list[MenuOptionCreate] = Field(default_factory=list)
    # Les questions sont envoyées DANS le menu. Liste vide par défaut.
    # default_factory=list : Pydantic FABRIQUE une liste vide neuve pour chaque menu.


class MenuUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    price: Decimal | None = Field(default=None, gt=0, max_digits=6, decimal_places=2)
    image_url: str | None = Field(default=None, max_length=255)
    is_available: bool | None = None
    main_product_id: int | None = None
    options: list[MenuOptionCreate] | None = None
    # None (pas envoyé) = on ne touche pas aux questions.
    # Une liste = on REMPLACE toutes les questions par celles-ci.


class MenuRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    price: Decimal
    image_url: str | None
    is_available: bool
    main_product_id: int
    options: list[MenuOptionRead]
    # Pydantic lit menu.options (la RELATION) et transforme chaque question.
    # Pas de valeur par défaut : la relation donne toujours une liste (vide si aucune question).