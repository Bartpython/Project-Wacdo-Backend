from pydantic import BaseModel, ConfigDict, Field


# Ce que la borne envoie pour CRÉER une catégorie (POST)
class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50) # Field comme VarChar en SQL entre 1 et 50 caractères
    display_order: int = Field(default=0, ge=0) # ge=0 veut dire « plus grand ou égal à 0 » (greater or equal)


# Ce que la borne envoie pour MODIFIER une catégorie (PATCH)
class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    display_order: int | None = Field(default=None, ge=0)


# Ce que l'API RENVOIE (GET, et réponse après POST ou PATCH)
class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True) # Permet à Pydantic de lire un objet SQLAlchemy (Category) et de le transformer en JSON

    id: int
    name: str
    display_order: int

# Exemples de ce que Pydantic fera
# La borne envoie ces données à l'API, 
# et Pydantic valide et transforme ces données selon les règles définies dans les modèles ci-dessus.
# {"name": "Burgers", "display_order": 1}	✅ Accepté
# {"name": "Burgers"}	✅ Accepté, display_order vaut 0
# {"display_order": 1}	❌ 422 : name manquant
# {"name": "Burgers", "display_order": "un"}	❌ 422 : display_order doit être un nombre
# {"name": ""}	❌ 422 : nom trop court
# {"name": "Burgers", "display_order": -1}	❌ 422 : display_order doit être plus grand ou égal à 0