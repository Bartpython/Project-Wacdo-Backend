# ============================================================
# models/menu.py : le MODÈLE Menu.
# Un modèle = une classe Python qui représente une TABLE de la base de données.
# Un menu (ex : "Menu Big Mac") a un produit principal (le burger)
# et plusieurs QUESTIONS (MenuOption) : Taille, Accompagnement, Boisson.
# ============================================================

# Decimal : un nombre à virgule EXACT (idéal pour l'argent : pas d'arrondi bizarre)
from decimal import Decimal

# TYPE_CHECKING vaut False quand le programme tourne, True seulement pour VS Code
from typing import TYPE_CHECKING

# CheckConstraint : une règle vérifiée par la base ; ForeignKey : une clé étrangère
# Numeric : un nombre décimal ; String : du texte court (VARCHAR) ; Text : du texte sans limite
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, Text

# Mapped : le type Python d'une colonne ; mapped_column : crée la colonne
# relationship : un raccourci Python vers les lignes liées d'une autre table (pas une colonne)
from sqlalchemy.orm import Mapped, mapped_column, relationship

# On importe la classe mère Base (définie dans database.py)
from app.database import Base

# Import réservé à VS Code (pour l'autocomplétion).
# Sans ce "if", menu.py importerait menu_option.py, qui importerait menu.py…
# une boucle d'imports (import circulaire) qui fait planter Python.
if TYPE_CHECKING:
    from app.models.menu_option import MenuOption


class Menu(Base):
    # Le nom de la table dans PostgreSQL (au pluriel, comme dans le MPD)
    __tablename__ = "menus"

    # CHECK (price > 0) : un menu ne peut pas être gratuit.
    # La virgule finale est obligatoire (c'est un tuple).
    __table_args__ = (
        CheckConstraint("price > 0", name="menus_price_check"),
    )

    # SERIAL PRIMARY KEY
    id: Mapped[int] = mapped_column(primary_key=True)

    # VARCHAR(100) NOT NULL. Exemple : "Menu Big Mac"
    name: Mapped[str] = mapped_column(String(100))

    # TEXT, facultative (| None)
    description: Mapped[str | None] = mapped_column(Text)

    # NUMERIC(6,2) NOT NULL : le prix du menu Best Of
    price: Mapped[Decimal] = mapped_column(Numeric(6, 2))

    # VARCHAR(255), facultative
    image_url: Mapped[str | None] = mapped_column(String(255))

    # BOOLEAN NOT NULL DEFAULT TRUE
    is_available: Mapped[bool] = mapped_column(default=True, server_default="true")

    # LA CLÉ ÉTRANGÈRE : INTEGER NOT NULL REFERENCES products(id)
    # Le burger (ou wrap…) au cœur du menu.
    # "products.id" = nom de la TABLE products, colonne id.
    main_product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))

    # PAS une colonne : un raccourci Python vers les questions du menu.
    # list[...] : un menu a PLUSIEURS questions → une liste.
    # "MenuOption" entre guillemets : la classe est dans un autre fichier.
    # back_populates="menu" : le chemin retour s'appelle option.menu (voir menu_option.py).
    # cascade="all, delete-orphan" : quand on supprime ou enregistre le menu,
    #   SQLAlchemy fait pareil pour ses questions (le pendant Python de ondelete="CASCADE").
    # order_by : les questions arrivent dans l'ordre de création (Taille, Accompagnement, Boisson).
    options: Mapped[list["MenuOption"]] = relationship(
        back_populates="menu",
        cascade="all, delete-orphan",
        order_by="MenuOption.id",
    )
