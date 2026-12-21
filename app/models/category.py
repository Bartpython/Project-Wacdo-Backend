# ============================================================
# models/category.py : le MODÈLE Category.
# Un modèle = une classe Python qui représente une TABLE de la base de données.
# Chaque attribut de la classe = une COLONNE de la table.
# ============================================================

# String permet d'indiquer qu'une colonne contient du texte (VARCHAR en SQL)
from sqlalchemy import String

# Mapped sert à indiquer le type Python d'une colonne ; mapped_column crée la colonne
from sqlalchemy.orm import Mapped, mapped_column

# On importe la classe mère Base (définie dans database.py)
from app.database import Base


# On crée la classe Category, qui hérite de Base : SQLAlchemy sait donc que c'est une table
class Category(Base):
    # Le nom de la table dans PostgreSQL
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True) # Un nombre entier, clé primaire, qui augmente tout seul
    name: Mapped[str] = mapped_column(String(50), unique=True) # Un texte de 50 caractères maximum
    display_order: Mapped[int] = mapped_column(default=0, server_default="0") # Un nombre entier, avec une valeur par défaut de 0
    image_url: Mapped[str | None] = mapped_column(String(255))
    # Remarque : "default=0" est la valeur mise par Python,
    # "server_default='0'" est la valeur mise par PostgreSQL lui-même.
    # Mapped[int] sans "| None" veut dire que la colonne est obligatoire (NOT NULL).

    # en SQL l'equivalent est CREATE TABLE categories (
    #id            SERIAL PRIMARY KEY,
    #name          VARCHAR(50) NOT NULL UNIQUE,
    #display_order INTEGER NOT NULL DEFAULT 0
    #);
