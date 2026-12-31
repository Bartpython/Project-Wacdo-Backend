from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.order_item import OrderItem


class OrderItemChoice(Base):
    __tablename__ = "order_item_choices"
    # Une ligne = UN CHOIX du client dans un menu commandé. Ex. "Maxi Best Of", "Potatoes", "Coca-Cola".

    __table_args__ = (
        CheckConstraint("extra_price >= 0", name="order_item_choices_extra_price_check"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    order_item_id: Mapped[int] = mapped_column(ForeignKey("order_items.id", ondelete="CASCADE"))
    # Le choix appartient à UNE ligne de commande. Ligne supprimée → choix supprimés.

    menu_option_choice_id: Mapped[int] = mapped_column(ForeignKey("menu_option_choices.id"))
    # La réponse choisie parmi celles du menu. Pas de CASCADE : réponse déjà commandée = non supprimable (US20).

    extra_price: Mapped[Decimal] = mapped_column(
        Numeric(6, 2), default=Decimal(0), server_default="0"
    )
    # Le supplément payé, COPIÉ au moment de la commande (ex. +2,00 € pour Maxi Best Of).

    item: Mapped["OrderItem"] = relationship(back_populates="choices")
    # Chemin RETOUR : depuis un choix, on remonte à SA ligne de commande.