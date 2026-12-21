# ============================================================
# schemas/category.py : les SCHÉMAS Pydantic de Category.
# Un schéma décrit la FORME des données qui entrent dans l'API ou qui en sortent (en JSON).
# Pydantic vérifie automatiquement que les données respectent ces règles.
# (Différence avec le modèle : le modèle = la table en base ; le schéma = le JSON échangé)
# ============================================================

# BaseModel : la classe mère de tous les schémas
# ConfigDict : sert à régler des options du schéma
# Field : sert à ajouter des règles sur un champ (longueur, valeur minimum...)
from pydantic import BaseModel, ConfigDict, Field


# Ce que la borne envoie pour CRÉER une catégorie (POST)
class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50) # Field comme VarChar en SQL entre 1 et 50 caractères
    display_order: int = Field(default=0, ge=0) # ge=0 veut dire « plus grand ou égal à 0 » (greater or equal)
    image_url: str | None = Field(default=None, max_length=255) # URL de l'image, facultative, max 255 caractères

# Ce que la borne envoie pour MODIFIER une catégorie (PATCH)
class CategoryUpdate(BaseModel):
    # "str | None" veut dire : du texte OU rien du tout. default=None : le champ est facultatif
    name: str | None = Field(default=None, min_length=1, max_length=50)
    # Pareil : un nombre OU rien. Avec PATCH, on n'envoie que les champs à changer
    display_order: int | None = Field(default=None, ge=0)
    image_url: str | None = Field(default=None, max_length=255) # URL de l'image, facultative, max 255 caractères

# Ce que l'API RENVOIE (GET, et réponse après POST ou PATCH)
class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True) # Permet à Pydantic de lire un objet SQLAlchemy (Category) et de le transformer en JSON

    # L'identifiant de la catégorie (un nombre entier)
    id: int
    # Le nom de la catégorie (du texte)
    name: str
    # L'ordre d'affichage sur la borne (un nombre entier)
    display_order: int
    image_url: str | None
# Exemples de ce que Pydantic fera
# La borne envoie ces données à l'API,
# et Pydantic valide et transforme ces données selon les règles définies dans les modèles ci-dessus.
# {"name": "Burgers", "display_order": 1}	✅ Accepté
# {"name": "Burgers"}	✅ Accepté, display_order vaut 0
# {"display_order": 1}	❌ 422 : name manquant
# {"name": "Burgers", "display_order": "un"}	❌ 422 : display_order doit être un nombre
# {"name": ""}	❌ 422 : nom trop court
# {"name": "Burgers", "display_order": -1}	❌ 422 : display_order doit être plus grand ou égal à 0
