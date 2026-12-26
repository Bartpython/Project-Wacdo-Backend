# ============================================================
# models/menu_option_choice.py : le MODÈLE MenuOptionChoice.
# Une ligne = UNE RÉPONSE possible à une question.
# Exemple : "Coca-Cola" pour la question "Boisson ?" du Menu Big Mac.
# ============================================================

# Decimal : un nombre à virgule EXACT (idéal pour l'argent)
from decimal import Decimal

# TYPE_CHECKING vaut False quand le programme tourne, True seulement pour VS Code
from typing import TYPE_CHECKING

# CheckConstraint : une règle vérifiée par la base ; ForeignKey : une clé étrangère
# Numeric : un nombre décimal ; String : du texte court
# UniqueConstraint : interdit les doublons sur une combinaison de colonnes
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, UniqueConstraint

# Mapped : le type Python d'une colonne ; mapped_column : crée la colonne
# relationship : un raccourci Python vers les lignes liées d'une autre table
from sqlalchemy.orm import Mapped, mapped_column, relationship

# On importe la classe mère Base (définie dans database.py)
from app.database import Base

# Import réservé à VS Code, pour éviter les imports circulaires (voir menu.py)
if TYPE_CHECKING:
    from app.models.menu_option import MenuOption


class MenuOptionChoice(Base):
    # Le nom de la table dans PostgreSQL
    __tablename__ = "menu_option_choices"

    # Les règles qui concernent toute la table
    __table_args__ = (
        # Le supplément peut valoir 0 (gratuit), mais jamais être négatif.
        CheckConstraint("extra_price >= 0", name="menu_option_choices_extra_price_check"),
        # Il faut AU MOINS un produit OU un texte. Une réponse vide n'a pas de sens.
        CheckConstraint(
            "product_id IS NOT NULL OR label IS NOT NULL",
            name="menu_option_choices_product_or_label_check",
        ),
        # UNIQUE (menu_option_id, product_id) : pas deux fois le Coca dans la même question.
        UniqueConstraint(
            "menu_option_id", "product_id",
            name="menu_option_choices_menu_option_id_product_id_key",
        ),
    )

    # SERIAL PRIMARY KEY
    id: Mapped[int] = mapped_column(primary_key=True)

    # INTEGER NOT NULL REFERENCES menu_options(id) ON DELETE CASCADE
    # La réponse appartient à UNE question. Si la question est supprimée, ses réponses aussi.
    menu_option_id: Mapped[int] = mapped_column(
        ForeignKey("menu_options.id", ondelete="CASCADE")
    )

    # INTEGER REFERENCES products(id), FACULTATIVE (| None)
    # Le produit choisi (Coca, Potatoes…). Vide pour "Best Of" / "Maxi Best Of".
    # Pas de CASCADE : on ne peut pas supprimer un produit utilisé dans un menu.
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))

    # VARCHAR(50), facultatif. Le texte affiché sur la borne.
    label: Mapped[str | None] = mapped_column(String(50))

    # NUMERIC(6,2) NOT NULL DEFAULT 0 : le supplément (ex. +2,00 € pour Maxi Best Of)
    # Decimal(0) : un zéro EXACT (un entier n'a pas besoin de guillemets).
    extra_price: Mapped[Decimal] = mapped_column(
        Numeric(6, 2), default=Decimal(0), server_default="0"
    )

    # Le chemin RETOUR : depuis une réponse, on remonte à SA question.
    option: Mapped["MenuOption"] = relationship(back_populates="choices")
