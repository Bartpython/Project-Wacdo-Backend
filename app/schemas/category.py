# ============================================================
# schemas/category.py : les SCHÉMAS Pydantic de Category.
# Un schéma décrit la FORME des données qui entrent dans l'API ou qui en sortent (en JSON).
# Pydantic vérifie automatiquement que les données respectent ces règles.
# (Différence avec le modèle : le modèle = la table en base ; le schéma = le JSON échangé)
#
# On a 3 schémas, un par situation :
#   - CategoryCreate : ce qu'on reçoit pour CRÉER   (POST)
#   - CategoryUpdate : ce qu'on reçoit pour MODIFIER (PATCH)
#   - CategoryRead   : ce qu'on RENVOIE             (GET, et réponse de POST / PATCH)
# ============================================================

# BaseModel : la classe mère de tous les schémas
# ConfigDict : sert à régler des options du schéma
# Field : sert à ajouter des règles sur un champ (longueur, valeur minimum...)
# field_validator : une vérification sur un ou plusieurs champs, écrite par nous
from pydantic import BaseModel, ConfigDict, Field, field_validator


# Ce que la borne envoie pour CRÉER une catégorie (POST)
class CategoryCreate(BaseModel):
    # Le nom : obligatoire, entre 1 et 50 caractères (comme le VARCHAR(50) en SQL)
    name: str = Field(min_length=1, max_length=50)
    # L'ordre d'affichage : 0 par défaut ; ge=0 veut dire « plus grand ou égal à 0 » (greater or equal)
    display_order: int = Field(default=0, ge=0)
    # L'URL de l'image : facultative (None par défaut), 255 caractères maximum
    image_url: str | None = Field(default=None, max_length=255)


# Ce que la borne envoie pour MODIFIER une catégorie (PATCH)
# Avec PATCH, on n'envoie QUE les champs à changer : ils sont donc tous facultatifs.
# Le contrôleur distingue "champ pas envoyé" et "champ envoyé à null" (model_dump(exclude_unset=True)) :
#   {}                    → on ne touche à rien
#   {"image_url": null}   → on EFFACE l'image
class CategoryUpdate(BaseModel):
    # "str | None" veut dire : du texte OU rien du tout. default=None : le champ est facultatif
    name: str | None = Field(default=None, min_length=1, max_length=50)
    # Pareil : un nombre OU rien
    display_order: int | None = Field(default=None, ge=0)
    # L'URL de l'image : du texte OU null (null = on enlève l'image), 255 caractères maximum
    image_url: str | None = Field(default=None, max_length=255)

    # name et display_order sont obligatoires en base (NOT NULL) : on refuse qu'on les mette à null.
    # Ce validateur ne tourne QUE si le champ a été envoyé (pas envoyé = pas vérifié = pas touché).
    # @classmethod : la fonction reçoit la classe (cls) et non un objet (self)
    @field_validator("name", "display_order")
    @classmethod
    def refuser_null(cls, valeur: str | int | None) -> str | int:
        if valeur is None:
            # → réponse 422 avec ce message
            raise ValueError("ce champ ne peut pas être null")
        return valeur


# Ce que l'API RENVOIE (GET, et réponse après POST ou PATCH)
class CategoryRead(BaseModel):
    # from_attributes=True : permet à Pydantic de lire un objet SQLAlchemy (Category)
    # et de le transformer en JSON
    model_config = ConfigDict(from_attributes=True)

    # L'identifiant de la catégorie (un nombre entier)
    id: int
    # Le nom de la catégorie (du texte)
    name: str
    # L'ordre d'affichage sur la borne (un nombre entier)
    display_order: int
    # L'URL de l'image (du texte, ou null si la catégorie n'a pas d'image)
    image_url: str | None


# ------------------------------------------------------------
# Exemples de ce que Pydantic fera quand la borne envoie un POST /categories :
# ------------------------------------------------------------
# {"name": "Burgers", "display_order": 1}         ✅ Accepté
# {"name": "Burgers"}                             ✅ Accepté, display_order vaut 0 et image_url vaut null
# {"name": "Burgers", "image_url": "https://..."} ✅ Accepté, avec une image
# {"display_order": 1}                            ❌ 422 : name manquant
# {"name": "Burgers", "display_order": "un"}      ❌ 422 : display_order doit être un nombre
# {"name": ""}                                    ❌ 422 : nom trop court
# {"name": "Burgers", "display_order": -1}        ❌ 422 : display_order doit être plus grand ou égal à 0
