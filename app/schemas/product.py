from decimal import Decimal

# Decimal : le même type exact que dans le modèle, pour le prix.
from pydantic import BaseModel, ConfigDict, Field


# Ce que le back-office envoie pour CRÉER un produit (POST)
class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    # Obligatoire : un texte de 1 à 100 caractères (comme VARCHAR(100)).

    description: str | None = None
    # Facultatif : un texte, ou rien. « = None » = la valeur si on n'envoie rien.

    price: Decimal = Field(gt=0, max_digits=6, decimal_places=2)
    # Obligatoire : un prix.
    # gt=0 = « greater than » : STRICTEMENT plus grand que 0 (0 est refusé, comme le CHECK).
    # max_digits=6, decimal_places=2 = comme NUMERIC(6,2) : 9999.99 maximum, 2 chiffres après la virgule.

    image_url: str | None = Field(default=None, max_length=255)
    # Facultatif : le chemin de l'image.

    is_available: bool = True
    # Facultatif : disponible par défaut.

    category_id: int
    # Obligatoire : le numéro de la catégorie du produit (la clé étrangère).


# Ce que le back-office envoie pour MODIFIER un produit (PATCH) : tout est facultatif
class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    price: Decimal | None = Field(default=None, gt=0, max_digits=6, decimal_places=2)
    image_url: str | None = Field(default=None, max_length=255)
    is_available: bool | None = None
    category_id: int | None = None
    # Les mêmes règles que pour la création, mais chaque champ peut être absent.


# Ce que l'API RENVOIE
class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    # Pour savoir lire un objet SQLAlchemy Product.

    id: int
    name: str
    description: str | None
    price: Decimal
    image_url: str | None
    is_available: bool
    category_id: int
    # Les 7 colonnes, toujours présentes dans la réponse.