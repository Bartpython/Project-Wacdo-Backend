from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.menu_option import MenuOption


class MenuOptionChoice(Base):
    __tablename__ = "menu_option_choices"
    # Une ligne = UNE RÉPONSE possible à une question.
    # Exemple : "Coca-Cola" pour la question "Boisson ?" du Menu Big Mac.

    __table_args__ = (
        CheckConstraint("extra_price >= 0", name="menu_option_choices_extra_price_check"),
        # Le supplément peut valoir 0 (gratuit), mais jamais être négatif.

        CheckConstraint(
            "product_id IS NOT NULL OR label IS NOT NULL",
            name="menu_option_choices_product_or_label_check",
        ),
        # Il faut AU MOINS un produit OU un texte. Une réponse vide n'a pas de sens.

        UniqueConstraint(
            "menu_option_id", "product_id",
            name="menu_option_choices_menu_option_id_product_id_key",
        ),
        # UNIQUE (menu_option_id, product_id) : pas deux fois le Coca dans la même question.
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # SERIAL PRIMARY KEY

    menu_option_id: Mapped[int] = mapped_column(
        ForeignKey("menu_options.id", ondelete="CASCADE")
    )
    # INTEGER NOT NULL REFERENCES menu_options(id) ON DELETE CASCADE
    # La réponse appartient à UNE question. Si la question est supprimée, ses réponses aussi.

    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))
    # INTEGER REFERENCES products(id), FACULTATIVE (| None)
    # Le produit choisi (Coca, Potatoes…). Vide pour "Best Of" / "Maxi Best Of".
    # Pas de CASCADE : on ne peut pas supprimer un produit utilisé dans un menu.

    label: Mapped[str | None] = mapped_column(String(50))
    # VARCHAR(50), facultatif. Le texte affiché sur la borne.

    extra_price: Mapped[Decimal] = mapped_column(
        Numeric(6, 2), default=Decimal(0), server_default="0"
    )
    # NUMERIC(6,2) NOT NULL DEFAULT 0 : le supplément (ex. +2,00 € pour Maxi Best Of)
    # Decimal(0) : un zéro EXACT (un entier n'a pas besoin de guillemets).

    option: Mapped["MenuOption"] = relationship(back_populates="choices")
    # Le chemin RETOUR : depuis une réponse, on remonte à SA question.