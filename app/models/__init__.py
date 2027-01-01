# ============================================================
# models/__init__.py : transforme le dossier "models" en "package" Python
# et importe TOUS les modèles (les tables) en un seul endroit.
# Grâce à ces imports, SQLAlchemy et Alembic connaissent toutes les tables
# (Alembic s'en sert pour comparer les modèles à la base et écrire les migrations).
# ============================================================

from app.models.category import Category
from app.models.menu import Menu
from app.models.menu_option import MenuOption
from app.models.menu_option_choice import MenuOptionChoice
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.order_item_choice import OrderItemChoice
from app.models.product import Product

# __all__ : la liste des noms "publics" du package (ce que donne : from app.models import *)
__all__ = [
    "Category",
    "Menu",
    "MenuOption",
    "MenuOptionChoice",
    "Order",
    "OrderItem",
    "OrderItemChoice",
    "Product",
]
