# ============================================================
# schemas/order.py : les SCHÉMAS Pydantic des commandes.
# Un schéma décrit la FORME du JSON qui entre dans l'API ou qui en sort.
#
# Une commande est envoyée en UNE SEULE FOIS, avec ses lignes et leurs choix imbriqués :
#   commande → items (les lignes) → choices (les choix du client dans un menu)
#
# La borne n'envoie AUCUN prix : l'API les copie depuis la base et calcule le total.
# ============================================================

# date : un jour ; datetime : un jour + une heure
from datetime import date, datetime

# Decimal : le même type de nombre exact que dans les modèles, pour les prix
from decimal import Decimal

# Literal : la valeur doit être EXACTEMENT une de celles de la liste
# Self : "le type de la classe elle-même" (sert pour ce que renvoient les validateurs)
from typing import Literal, Self

# BaseModel : la classe mère des schémas ; ConfigDict : les options du schéma
# Field : des règles sur un champ (minimum, modèle de texte...)
# model_validator : une vérification qui regarde PLUSIEURS champs à la fois
from pydantic import BaseModel, ConfigDict, Field, model_validator

# =====================================================================
# 1. CE QUE LA BORNE ENVOIE (POST /orders)
# =====================================================================


# UN choix du client dans un menu (ex. "Maxi Best Of", "Potatoes", "Coca-Cola")
class OrderItemChoiceCreate(BaseModel):
    # Le numéro de la réponse choisie (table menu_option_choices)
    menu_option_choice_id: int


# UNE ligne de la commande : un produit seul OU un menu
class OrderItemCreate(BaseModel):
    product_id: int | None = None
    menu_id: int | None = None
    # La taille d'une boisson seule. Literal : seulement "30cl" ou "50cl" (sinon 422).
    size: Literal["30cl", "50cl"] | None = None
    # Combien : au moins 1. Si la borne n'envoie rien, on prend 1.
    quantity: int = Field(default=1, ge=1)
    # Les choix du client : seulement pour un menu. Liste vide par défaut.
    choices: list[OrderItemChoiceCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def verifier_ligne(self) -> Self:
        # Exactement UN des deux (même règle que le CHECK, mais avec un 422 clair)
        if (self.product_id is None) == (self.menu_id is None):
            raise ValueError("Il faut un product_id OU un menu_id (un seul des deux)")
        # Un produit seul n'a pas de choix
        if self.product_id is not None and self.choices:
            raise ValueError("Un produit seul ne peut pas avoir de choix")
        # Un menu n'a pas de taille (la taille de sa boisson vient de ses choix)
        if self.menu_id is not None and self.size is not None:
            raise ValueError("Un menu ne peut pas avoir de taille")
        return self


# La commande complète envoyée par la borne
class OrderCreate(BaseModel):
    # Le service : les mêmes mots que la borne et que le CHECK de la base
    service_mode: Literal["sur-place", "a-emporter"]
    # Le numéro de chevalet : 1 à 3 chiffres (ex. "259")
    # pattern : le texte doit respecter ce MODÈLE (^ = début, [0-9] = un chiffre, {1,3} = 1 à 3 fois, $ = fin)
    table_number: str | None = Field(default=None, pattern=r"^[0-9]{1,3}$")
    # Les lignes : au moins une (une commande vide est refusée)
    items: list[OrderItemCreate] = Field(min_length=1)

    @model_validator(mode="after")
    def verifier_chevalet(self) -> Self:
        # Sur place → chevalet obligatoire (même règle que le CHECK, avec un 422 clair)
        if self.service_mode == "sur-place" and self.table_number is None:
            raise ValueError("Le numéro de chevalet est obligatoire sur place")
        # À emporter → pas de chevalet (il ne servirait à rien)
        if self.service_mode == "a-emporter" and self.table_number is not None:
            raise ValueError("Pas de numéro de chevalet pour une commande à emporter")
        return self


# =====================================================================
# 2. CE QUE L'API RENVOIE (réponse de POST, GET, PATCH)
# =====================================================================


# Ce que l'API RENVOIE pour UN choix du client
class OrderItemChoiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    menu_option_choice_id: int
    # Le supplément COPIÉ au moment de la commande
    extra_price: Decimal


# Ce que l'API RENVOIE pour UNE ligne de la commande
class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int | None
    menu_id: int | None
    size: str | None
    quantity: int
    # Le prix d'UN exemplaire, COPIÉ au moment de la commande
    unit_price: Decimal
    # Pydantic lit item.choices (la RELATION) et transforme chaque choix.
    choices: list[OrderItemChoiceRead]


# Ce que l'API RENVOIE pour une commande complète (avec ses lignes et leurs choix)
class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_number: str
    order_date: date
    channel: str
    service_mode: str
    table_number: str | None
    status: str
    total: Decimal
    delivery_time: datetime
    created_at: datetime
    prepared_at: datetime | None
    delivered_at: datetime | None
    # Pydantic lit order.items (la RELATION) et transforme chaque ligne.
    items: list[OrderItemRead]
