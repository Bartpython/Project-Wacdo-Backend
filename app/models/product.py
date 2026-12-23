# ============================================================
# models/product.py : le MODÈLE Product.
# Un modèle = une classe Python qui représente une TABLE de la base de données.
# Chaque attribut de la classe = une COLONNE de la table.
# Chaque produit appartient à UNE catégorie (grâce à la clé étrangère category_id).
# ============================================================

# Decimal : un nombre à virgule EXACT (idéal pour l'argent : pas d'arrondi bizarre)
from decimal import Decimal

# CheckConstraint : une règle que la base vérifie (ex : "le prix doit être > 0")
# ForeignKey : une clé étrangère (un lien vers une autre table)
# Numeric : un nombre décimal en SQL ; String : du texte court (VARCHAR) ; Text : du texte sans limite
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, Text

# Mapped sert à indiquer le type Python d'une colonne ; mapped_column crée la colonne
from sqlalchemy.orm import Mapped, mapped_column

# On importe la classe mère Base (définie dans database.py)
from app.database import Base


# On crée la classe Product, qui hérite de Base : SQLAlchemy sait donc que c'est une table
class Product(Base):
    # Le nom de la table dans PostgreSQL
    __tablename__ = "products"

    # __table_args__ : les règles qui concernent TOUTE la table (pas une seule colonne).
    # Ici : la base REFUSE tout produit dont le prix est inférieur ou égal à 0.
    # name="products_price_check" : le nom de la règle (il apparaît dans les messages d'erreur).
    # La virgule après la parenthèse est OBLIGATOIRE : __table_args__ doit être un tuple.
    __table_args__ = (
        CheckConstraint("price > 0", name="products_price_check"),
    )

    # id : un nombre entier, clé primaire (identifiant unique), qui augmente tout seul (1, 2, 3...)
    id: Mapped[int] = mapped_column(primary_key=True)

    # name : le nom du produit, 100 caractères maximum, obligatoire
    name: Mapped[str] = mapped_column(String(100))

    # description : un texte sans limite de longueur, facultatif ("| None")
    description: Mapped[str | None] = mapped_column(Text)

    # price : le prix. Numeric(6, 2) = 6 chiffres en tout, dont 2 après la virgule (max 9999.99)
    price: Mapped[Decimal] = mapped_column(Numeric(6, 2))

    # image_url : l'adresse de l'image du produit, 255 caractères maximum, facultative
    image_url: Mapped[str | None] = mapped_column(String(255))

    # is_available : le produit est-il disponible ? Vrai (True) par défaut
    # "default=True" est la valeur mise par Python, "server_default='true'" celle mise par PostgreSQL
    is_available: Mapped[bool] = mapped_column(default=True, server_default="true")

    # category_id : LA CLÉ ÉTRANGÈRE. Le numéro (id) de la catégorie du produit.
    # ForeignKey("categories.id") : la valeur doit exister dans la colonne id de la table categories
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))

    # En SQL, l'équivalent de cette classe est :
    # CREATE TABLE products (
    #     id           SERIAL PRIMARY KEY,
    #     name         VARCHAR(100) NOT NULL,
    #     description  TEXT,
    #     price        NUMERIC(6,2) NOT NULL,
    #     image_url    VARCHAR(255),
    #     is_available BOOLEAN NOT NULL DEFAULT TRUE,
    #     category_id  INTEGER NOT NULL REFERENCES categories(id),
    #     CONSTRAINT products_price_check CHECK (price > 0)
    # );
