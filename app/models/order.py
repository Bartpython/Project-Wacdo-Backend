# ============================================================
# models/order.py : le MODÈLE Order.
# Une ligne = UNE COMMANDE (le ticket).
# Une commande a plusieurs LIGNES (OrderItem) : "2 × Menu Big Mac", "1 × Coca Cola 50 cl"...
# ============================================================

# date = un jour (2026-12-31) ; datetime = un jour + une heure (2026-12-31 16:59)
from datetime import date, datetime

# Decimal : un nombre à virgule EXACT (idéal pour l'argent)
from decimal import Decimal

# TYPE_CHECKING vaut False quand le programme tourne, True seulement pour VS Code
from typing import TYPE_CHECKING

# CheckConstraint : une règle vérifiée par la base ; Numeric : un nombre décimal
# String : du texte court (VARCHAR) ; UniqueConstraint : interdit les doublons sur plusieurs colonnes
# func = les fonctions SQL de PostgreSQL (ici : current_date et now)
from sqlalchemy import CheckConstraint, Numeric, String, UniqueConstraint, func

# Mapped : le type Python d'une colonne ; mapped_column : crée la colonne
# relationship : un raccourci Python vers les lignes liées d'une autre table
from sqlalchemy.orm import Mapped, mapped_column, relationship

# On importe la classe mère Base (définie dans database.py)
from app.database import Base

# Import réservé à VS Code, pour éviter les imports circulaires (voir menu.py)
if TYPE_CHECKING:
    from app.models.order_item import OrderItem


class Order(Base):
    # Le nom de la table dans PostgreSQL
    __tablename__ = "orders"

    # Les règles qui concernent toute la table
    __table_args__ = (
        # Un même numéro ne peut exister qu'une fois par jour (le numéro repart à 001 chaque jour).
        UniqueConstraint("order_date", "order_number", name="orders_order_date_order_number_key"),
        # IN (...) : la valeur doit être une de celles de la liste.
        CheckConstraint("channel IN ('borne', 'comptoir')", name="orders_channel_check"),
        CheckConstraint("service_mode IN ('sur-place', 'a-emporter')", name="orders_service_mode_check"),
        CheckConstraint("status IN ('en_attente', 'preparee', 'livree')", name="orders_status_check"),
        # Soit c'est à emporter, soit il y a un numéro de chevalet : sur place SANS chevalet est refusé.
        CheckConstraint(
            "service_mode = 'a-emporter' OR table_number IS NOT NULL",
            name="orders_table_number_check",
        ),
        # Le total ne peut pas être négatif.
        CheckConstraint("total >= 0", name="orders_total_check"),
    )

    # SERIAL PRIMARY KEY
    id: Mapped[int] = mapped_column(primary_key=True)

    # VARCHAR(3) NOT NULL : le numéro du jour, "001", "002"… (du texte, pour garder les zéros devant)
    order_number: Mapped[str] = mapped_column(String(3))

    # DATE NOT NULL DEFAULT CURRENT_DATE : le jour de la commande.
    # Si l'API ne le donne pas, PostgreSQL met la date du jour.
    order_date: Mapped[date] = mapped_column(server_default=func.current_date())

    # VARCHAR(10) NOT NULL : venue de "borne" ou "comptoir"
    channel: Mapped[str] = mapped_column(String(10))

    # VARCHAR(12) NOT NULL : "sur-place" ou "a-emporter" (les mêmes mots que la borne)
    service_mode: Mapped[str] = mapped_column(String(12))

    # VARCHAR(3), facultatif : le numéro de chevalet ("259").
    # Facultatif ici, mais obligatoire sur place (CHECK au-dessus).
    table_number: Mapped[str | None] = mapped_column(String(3))

    # VARCHAR(12) NOT NULL DEFAULT 'en_attente' : une nouvelle commande est toujours "en_attente"
    status: Mapped[str] = mapped_column(String(12), server_default="en_attente")

    # NUMERIC(8,2) NOT NULL : le total payé, calculé par l'API (jusqu'à 999 999,99)
    total: Mapped[Decimal] = mapped_column(Numeric(8, 2))

    # TIMESTAMP NOT NULL : l'heure de livraison (= l'heure de la commande, US25).
    # Pas de | None → obligatoire.
    delivery_time: Mapped[datetime]

    # TIMESTAMP NOT NULL DEFAULT now() : créée le, PostgreSQL met l'heure actuelle tout seul
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    # TIMESTAMP, facultatif : préparée le (vide tant que la commande n'est pas préparée)
    prepared_at: Mapped[datetime | None]

    # TIMESTAMP, facultatif : remise le (vide tant que la commande n'est pas remise)
    delivered_at: Mapped[datetime | None]

    # Le chemin ALLER : les lignes de la commande (comme menu.options pour les menus).
    # cascade="all, delete-orphan" : supprimer la commande supprime aussi ses lignes.
    # order_by : les lignes arrivent dans l'ordre de création.
    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderItem.id",
    )
