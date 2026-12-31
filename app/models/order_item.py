from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.order import Order
    from app.models.order_item_choice import OrderItemChoice


class OrderItem(Base):
    __tablename__ = "order_items"
    # Une ligne = UNE LIGNE DU TICKET. Ex. "2 × Menu Big Mac" ou "1 × Coca Cola 50 cl".

    __table_args__ = (
        CheckConstraint(
            "(product_id IS NULL) <> (menu_id IS NULL)",
            name="order_items_product_or_menu_check",
        ),
        # Exactement UN des deux : un produit OU un menu, jamais les deux, jamais aucun.
        CheckConstraint("size IN ('30cl', '50cl')", name="order_items_size_check"),
        # Si une taille est donnée, c'est 30cl ou 50cl. Une taille vide (NULL) est acceptée.
        CheckConstraint("quantity > 0", name="order_items_quantity_check"),
        CheckConstraint("unit_price > 0", name="order_items_unit_price_check"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"))
    # La ligne appartient à UNE commande. Commande supprimée → lignes supprimées.

    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))
    # Le produit commandé (si c'est un produit seul). Pas de CASCADE : produit commandé = non supprimable (US16).
    menu_id: Mapped[int | None] = mapped_column(ForeignKey("menus.id"))
    # Le menu commandé (si c'est un menu). Pas de CASCADE : menu commandé = non supprimable (US21).

    size: Mapped[str | None] = mapped_column(String(4))
    # La taille d'une boisson seule : "30cl" ou "50cl". Vide pour le reste.
    quantity: Mapped[int]
    # Combien (au moins 1).
    unit_price: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    # Le prix d'UN exemplaire, COPIÉ au moment de la commande (+0,50 € pour un 50 cl).

    order: Mapped["Order"] = relationship(back_populates="items")
    # Chemin RETOUR : depuis une ligne, on remonte à SA commande.

    choices: Mapped[list["OrderItemChoice"]] = relationship(
        back_populates="item",
        cascade="all, delete-orphan",
        order_by="OrderItemChoice.id",
    )
    # Les choix du client pour une ligne de menu (vide pour un produit seul).