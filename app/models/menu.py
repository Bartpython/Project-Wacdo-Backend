from decimal import Decimal

# Decimal = nombre à virgule exact, pour les prix (comme dans Product).
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Menu(Base):
    __tablename__ = "menus"
    # Le nom de la table dans PostgreSQL (au pluriel, comme dans le MPD).

    __table_args__ = (
        CheckConstraint("price > 0", name="menus_price_check"),
    )
    # CHECK (price > 0) : un menu ne peut pas être gratuit.
    # La virgule finale est obligatoire (c'est un tuple).

    id: Mapped[int] = mapped_column(primary_key=True)
    # SERIAL PRIMARY KEY

    name: Mapped[str] = mapped_column(String(100))
    # VARCHAR(100) NOT NULL. Exemple : "Menu Big Mac"

    description: Mapped[str | None] = mapped_column(Text)
    # TEXT, facultative (| None)

    price: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    # NUMERIC(6,2) NOT NULL : le prix du menu Best Of

    image_url: Mapped[str | None] = mapped_column(String(255))
    # VARCHAR(255), facultative

    is_available: Mapped[bool] = mapped_column(default=True, server_default="true")
    # BOOLEAN NOT NULL DEFAULT TRUE

    main_product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    # LA CLÉ ÉTRANGÈRE : INTEGER NOT NULL REFERENCES products(id)
    # Le burger (ou wrap…) au cœur du menu.
    # "products.id" = nom de la TABLE products, colonne id.