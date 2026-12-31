from datetime import date, datetime

# date = un jour (2026-12-31) ; datetime = un jour + une heure (2026-12-31 16:59)
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Numeric, String, UniqueConstraint, func

# func = les fonctions SQL de PostgreSQL (ici : current_date et now)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.order_item import OrderItem


class Order(Base):
    __tablename__ = "orders"
    # Une ligne = UNE COMMANDE (le ticket).

    __table_args__ = (
        UniqueConstraint("order_date", "order_number", name="orders_order_date_order_number_key"),
        # Un même numéro ne peut exister qu'une fois par jour (le numéro repart à 001 chaque jour).
        CheckConstraint("channel IN ('borne', 'comptoir')", name="orders_channel_check"),
        CheckConstraint("service_mode IN ('sur-place', 'a-emporter')", name="orders_service_mode_check"),
        CheckConstraint("status IN ('en_attente', 'preparee', 'livree')", name="orders_status_check"),
        # IN (...) : la valeur doit être une de celles de la liste.
        CheckConstraint(
            "service_mode = 'a-emporter' OR table_number IS NOT NULL",
            name="orders_table_number_check",
        ),
        # Soit c'est à emporter, soit il y a un numéro de chevalet : sur place SANS chevalet est refusé.
        CheckConstraint("total >= 0", name="orders_total_check"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    order_number: Mapped[str] = mapped_column(String(3))
    # Le numéro du jour : "001", "002"… (du texte, pour garder les zéros devant).
    order_date: Mapped[date] = mapped_column(server_default=func.current_date())
    # Le jour de la commande. Si l'API ne le donne pas, PostgreSQL met la date du jour.
    channel: Mapped[str] = mapped_column(String(10))
    # Venue de : "borne" ou "comptoir".
    service_mode: Mapped[str] = mapped_column(String(12))
    # Service : "sur-place" ou "a-emporter" (les mêmes mots que ta borne).
    table_number: Mapped[str | None] = mapped_column(String(3))
    # Le numéro de chevalet ("259"). Facultatif ici, mais obligatoire sur place (CHECK au-dessus).
    status: Mapped[str] = mapped_column(String(12), server_default="en_attente")
    # Étape : une nouvelle commande est toujours "en_attente".
    total: Mapped[Decimal] = mapped_column(Numeric(8, 2))
    # Le total payé, calculé par l'API (jusqu'à 999 999,99).
    delivery_time: Mapped[datetime]
    # L'heure de livraison (= l'heure de la commande, US25). Pas de | None → obligatoire.
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    # Créée le : PostgreSQL met l'heure actuelle tout seul.
    prepared_at: Mapped[datetime | None]
    # Préparée le : vide tant que la commande n'est pas préparée.
    delivered_at: Mapped[datetime | None]
    # Remise le : vide tant que la commande n'est pas remise.

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderItem.id",
    )
    # Les lignes de la commande (comme menu.options pour les menus).