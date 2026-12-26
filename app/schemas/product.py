# ============================================================
# schemas/product.py : les SCHÉMAS Pydantic de Product.
# Un schéma décrit la FORME des données qui entrent dans l'API ou qui en sortent (en JSON).
# Pydantic vérifie automatiquement que les données respectent ces règles.
#
# On a 3 schémas, un par situation :
#   - ProductCreate : ce qu'on reçoit pour CRÉER   (POST)
#   - ProductUpdate : ce qu'on reçoit pour MODIFIER (PATCH)
#   - ProductRead   : ce qu'on RENVOIE             (GET, et réponse de POST / PATCH)
# ============================================================

# Decimal : le même type de nombre exact que dans le modèle, pour le prix
from decimal import Decimal

# BaseModel : la classe mère de tous les schémas
# ConfigDict : sert à régler des options du schéma
# Field : sert à ajouter des règles sur un champ (longueur, valeur minimum...)
# field_validator : une vérification sur un ou plusieurs champs, écrite par nous
from pydantic import BaseModel, ConfigDict, Field, field_validator


# Ce que le back-office envoie pour CRÉER un produit (POST)
class ProductCreate(BaseModel):
    # Le nom : obligatoire, entre 1 et 100 caractères (comme le VARCHAR(100) en SQL)
    name: str = Field(min_length=1, max_length=100)
    # La description : facultative. "= None" = la valeur utilisée si on n'envoie rien
    description: str | None = None
    # Le prix : obligatoire.
    # gt=0 ("greater than") : STRICTEMENT plus grand que 0 (0 est refusé)
    # max_digits=6, decimal_places=2 : comme NUMERIC(6,2), donc 9999.99 maximum
    price: Decimal = Field(gt=0, max_digits=6, decimal_places=2)
    # L'URL de l'image : facultative, 255 caractères maximum
    image_url: str | None = Field(default=None, max_length=255)
    # Disponible ou non : facultatif, vrai (True) par défaut
    is_available: bool = True
    # Le numéro de la catégorie du produit : obligatoire
    category_id: int


# Ce que le back-office envoie pour MODIFIER un produit (PATCH)
# Avec PATCH, on n'envoie QUE les champs à changer : ils sont donc tous facultatifs.
# Les règles sont les mêmes que pour la création.
# Champ pas envoyé = on n'y touche pas ; champ facultatif envoyé à null = on l'EFFACE.
class ProductUpdate(BaseModel):
    # Le nom : du texte OU rien
    name: str | None = Field(default=None, min_length=1, max_length=100)
    # La description : du texte OU null (null = on efface la description)
    description: str | None = None
    # Le prix : un nombre plus grand que 0 OU rien
    price: Decimal | None = Field(default=None, gt=0, max_digits=6, decimal_places=2)
    # L'URL de l'image : du texte OU null (null = on enlève l'image)
    image_url: str | None = Field(default=None, max_length=255)
    # Disponible : vrai, faux OU rien
    is_available: bool | None = None
    # Le numéro de catégorie : un nombre OU rien
    category_id: int | None = None

    # Ces champs sont obligatoires en base (NOT NULL) : on refuse qu'on les mette à null (→ 422).
    # Le validateur ne tourne QUE si le champ a été envoyé.
    @field_validator("name", "price", "is_available", "category_id")
    @classmethod
    def refuser_null(cls, valeur: str | Decimal | bool | int | None) -> str | Decimal | bool | int:
        if valeur is None:
            raise ValueError("ce champ ne peut pas être null")
        return valeur


# Ce que l'API RENVOIE (GET, et réponse après POST ou PATCH)
class ProductRead(BaseModel):
    # from_attributes=True : permet à Pydantic de lire un objet SQLAlchemy (Product)
    # et de le transformer en JSON
    model_config = ConfigDict(from_attributes=True)

    # L'identifiant du produit
    id: int
    # Le nom du produit
    name: str
    # La description (ou null s'il n'y en a pas)
    description: str | None
    # Le prix
    price: Decimal
    # L'URL de l'image (ou null s'il n'y en a pas)
    image_url: str | None
    # Disponible ou non
    is_available: bool
    # Le numéro de la catégorie
    category_id: int


# ------------------------------------------------------------
# Exemples de ce que Pydantic fera quand le back-office envoie un POST /products :
# ------------------------------------------------------------
# {"name": "Big Burger", "price": 8.50, "category_id": 1}   ✅ Accepté
# {"name": "Big Burger", "price": 0, "category_id": 1}      ❌ 422 : le prix doit être > 0
# {"name": "Big Burger", "price": 8.555, "category_id": 1}  ❌ 422 : 2 chiffres max après la virgule
# {"name": "Big Burger", "price": 8.50}                     ❌ 422 : category_id manquant
