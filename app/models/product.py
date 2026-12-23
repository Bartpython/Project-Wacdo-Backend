from decimal import Decimal

# Decimal = un nombre à virgule EXACT (pour l'argent : pas d'arrondi bizarre).
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, Text

# CheckConstraint = une règle CHECK ; ForeignKey = une clé étrangère ;
# Numeric = un nombre décimal SQL ; String = VARCHAR ; Text = TEXT (texte sans limite).
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Product(Base):
    __tablename__ = "products"

    __table_args__ = (
        CheckConstraint("price > 0", name="products_price_check"),
    )
    # __table_args__ = les règles qui concernent TOUTE la table (pas une seule colonne).
    # CheckConstraint("price > 0") → SQL : CONSTRAINT products_price_check CHECK (price > 0)
    #   = la base REFUSE toute ligne dont le prix est ≤ 0 (IntegrityError).
    # name="products_price_check" : nom de la contrainte (convention : <table>_<colonne>_check).
    #   Il apparaît dans les messages d'erreur et permet à Alembic de la retrouver.
    # La virgule finale est obligatoire : __table_args__ doit être un TUPLE « ( ..., ) ».
    #   Sans elle, (x) n'est qu'une parenthèse autour de x, pas un tuple.
    # Complète la validation Pydantic : même un INSERT SQL direct ne peut pas contourner la règle.

    id: Mapped[int] = mapped_column(primary_key=True)
    # SERIAL PRIMARY KEY

    name: Mapped[str] = mapped_column(String(100))
    # VARCHAR(100) NOT NULL

    description: Mapped[str | None] = mapped_column(Text)
    # TEXT, facultative (| None)

    price: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    # NUMERIC(6,2) NOT NULL : 6 chiffres en tout, dont 2 après la virgule (max 9999.99)

    image_url: Mapped[str | None] = mapped_column(String(255))
    # VARCHAR(255), facultative

    is_available: Mapped[bool] = mapped_column(default=True, server_default="true")
    # BOOLEAN NOT NULL DEFAULT TRUE : disponible par défaut

    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    # INTEGER NOT NULL REFERENCES categories(id) : LA CLÉ ÉTRANGÈRE 🔑