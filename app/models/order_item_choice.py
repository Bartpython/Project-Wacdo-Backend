# ============================================================
# models/order_item_choice.py : le MODÈLE OrderItemChoice.
# Une ligne = UN CHOIX du client dans un menu commandé.
# Exemple : "Maxi Best Of", "Potatoes", "Coca-Cola" pour une ligne "Menu Big Mac".
# ============================================================

# Decimal : un nombre à virgule EXACT (idéal pour l'argent)
from decimal import Decimal

# TYPE_CHECKING vaut False quand le programme tourne, True seulement pour VS Code
from typing import TYPE_CHECKING

# CheckConstraint : une règle vérifiée par la base ; ForeignKey : une clé étrangère
# Numeric : un nombre décimal
from sqlalchemy import CheckConstraint, ForeignKey, Numeric

# Mapped : le type Python d'une colonne ; mapped_column : crée la colonne
# relationship : un raccourci Python vers les lignes liées d'une autre table
from sqlalchemy.orm import Mapped, mapped_column, relationship

# On importe la classe mère Base (définie dans database.py)
from app.database import Base

# Import réservé à VS Code, pour éviter les imports circulaires (voir menu.py)
if TYPE_CHECKING:
    from app.models.order_item import OrderItem


class OrderItemChoice(Base):
    # Le nom de la table dans PostgreSQL
    __tablename__ = "order_item_choices"

    # Les règles qui concernent toute la table
    __table_args__ = (
        # Le supplément peut valoir 0 (gratuit), mais jamais être négatif.
        CheckConstraint("extra_price >= 0", name="order_item_choices_extra_price_check"),
    )

    # SERIAL PRIMARY KEY
    id: Mapped[int] = mapped_column(primary_key=True)

    # INTEGER NOT NULL REFERENCES order_items(id) ON DELETE CASCADE
    # Le choix appartient à UNE ligne de commande. Ligne supprimée → choix supprimés.
    order_item_id: Mapped[int] = mapped_column(ForeignKey("order_items.id", ondelete="CASCADE"))

    # INTEGER NOT NULL REFERENCES menu_option_choices(id)
    # La réponse choisie parmi celles du menu.
    # Pas de CASCADE : réponse déjà commandée = non supprimable (US20).
    menu_option_choice_id: Mapped[int] = mapped_column(ForeignKey("menu_option_choices.id"))

    # NUMERIC(6,2) NOT NULL DEFAULT 0 : le supplément payé, COPIÉ au moment de la commande
    # (ex. +2,00 € pour Maxi Best Of)
    extra_price: Mapped[Decimal] = mapped_column(
        Numeric(6, 2), default=Decimal(0), server_default="0"
    )

    # Le chemin RETOUR : depuis un choix, on remonte à SA ligne de commande.
    item: Mapped["OrderItem"] = relationship(back_populates="choices")
