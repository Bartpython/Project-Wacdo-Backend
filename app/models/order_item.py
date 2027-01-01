# ============================================================
# models/order_item.py : le MODÈLE OrderItem.
# Une ligne = UNE LIGNE DU TICKET. Ex. "2 × Menu Big Mac" ou "1 × Coca Cola 50 cl".
# Une ligne de menu a plusieurs CHOIX du client (OrderItemChoice).
# ============================================================

# Decimal : un nombre à virgule EXACT (idéal pour l'argent)
from decimal import Decimal

# TYPE_CHECKING vaut False quand le programme tourne, True seulement pour VS Code
from typing import TYPE_CHECKING

# CheckConstraint : une règle vérifiée par la base ; ForeignKey : une clé étrangère
# Numeric : un nombre décimal ; String : du texte court (VARCHAR)
from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String

# Mapped : le type Python d'une colonne ; mapped_column : crée la colonne
# relationship : un raccourci Python vers les lignes liées d'une autre table
from sqlalchemy.orm import Mapped, mapped_column, relationship

# On importe la classe mère Base (définie dans database.py)
from app.database import Base

# Imports réservés à VS Code, pour éviter les imports circulaires (voir menu.py)
if TYPE_CHECKING:
    from app.models.order import Order
    from app.models.order_item_choice import OrderItemChoice


class OrderItem(Base):
    # Le nom de la table dans PostgreSQL
    __tablename__ = "order_items"

    # Les règles qui concernent toute la table
    __table_args__ = (
        # Exactement UN des deux : un produit OU un menu, jamais les deux, jamais aucun.
        CheckConstraint(
            "(product_id IS NULL) <> (menu_id IS NULL)",
            name="order_items_product_or_menu_check",
        ),
        # Si une taille est donnée, c'est 30cl ou 50cl. Une taille vide (NULL) est acceptée.
        CheckConstraint("size IN ('30cl', '50cl')", name="order_items_size_check"),
        # Au moins 1 exemplaire, et un prix jamais gratuit.
        CheckConstraint("quantity > 0", name="order_items_quantity_check"),
        CheckConstraint("unit_price > 0", name="order_items_unit_price_check"),
    )

    # SERIAL PRIMARY KEY
    id: Mapped[int] = mapped_column(primary_key=True)

    # INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE
    # La ligne appartient à UNE commande. Commande supprimée → lignes supprimées.
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"))

    # INTEGER REFERENCES products(id), facultatif : le produit commandé (si c'est un produit seul).
    # Pas de CASCADE : produit commandé = non supprimable (US16).
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))

    # INTEGER REFERENCES menus(id), facultatif : le menu commandé (si c'est un menu).
    # Pas de CASCADE : menu commandé = non supprimable (US21).
    menu_id: Mapped[int | None] = mapped_column(ForeignKey("menus.id"))

    # VARCHAR(4), facultatif : la taille d'une boisson seule, "30cl" ou "50cl". Vide pour le reste.
    size: Mapped[str | None] = mapped_column(String(4))

    # INTEGER NOT NULL : combien (au moins 1)
    quantity: Mapped[int]

    # NUMERIC(6,2) NOT NULL : le prix d'UN exemplaire, COPIÉ au moment de la commande
    # (+0,50 € pour un 50 cl)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(6, 2))

    # Le chemin RETOUR : depuis une ligne, on remonte à SA commande.
    order: Mapped["Order"] = relationship(back_populates="items")

    # Le chemin ALLER : les choix du client pour une ligne de menu (vide pour un produit seul).
    # cascade="all, delete-orphan" : supprimer la ligne supprime aussi ses choix.
    choices: Mapped[list["OrderItemChoice"]] = relationship(
        back_populates="item",
        cascade="all, delete-orphan",
        order_by="OrderItemChoice.id",
    )
