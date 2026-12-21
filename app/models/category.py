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

    # id : un nombre entier, clé primaire (identifiant unique), qui augmente tout seul (1, 2, 3...)
    id: Mapped[int] = mapped_column(primary_key=True)

    # name : un texte de 50 caractères maximum ; unique=True = deux catégories ne peuvent pas avoir le même nom
    name: Mapped[str] = mapped_column(String(50), unique=True)

    # display_order : un nombre entier qui donne l'ordre d'affichage sur la borne, 0 par défaut
    # "default=0" est la valeur mise par Python,
    # "server_default='0'" est la valeur mise par PostgreSQL lui-même.
    display_order: Mapped[int] = mapped_column(default=0, server_default="0")

    # image_url : l'adresse de l'image de la catégorie, 255 caractères maximum
    # "str | None" = du texte OU rien : la colonne est facultative (elle peut être vide, NULL en SQL)
    image_url: Mapped[str | None] = mapped_column(String(255))

    # À retenir : Mapped[int] ou Mapped[str] SANS "| None" veut dire que la colonne
    # est obligatoire (NOT NULL). AVEC "| None", elle est facultative.

    # En SQL, l'équivalent de cette classe est :
    # CREATE TABLE categories (
    #     id            SERIAL PRIMARY KEY,
    #     name          VARCHAR(50) NOT NULL UNIQUE,
    #     display_order INTEGER NOT NULL DEFAULT 0,
    #     image_url     VARCHAR(255)
    # );
