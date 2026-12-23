# ============================================================
# models/__init__.py : le fichier __init__.py transforme le dossier "models"
# en "package" Python (un dossier que l'on peut importer).
# Ici, il sert aussi à importer TOUS les modèles d'un coup,
# pour qu'Alembic les trouve quand il fait "import app.models".
# ============================================================

# On importe chaque modèle pour qu'il soit enregistré dans Base.metadata
# (Base.metadata = la liste de toutes nos tables, utilisée par Alembic)
from app.models.category import Category
from app.models.menu import Menu
from app.models.menu_option import MenuOption
from app.models.menu_option_choice import MenuOptionChoice
from app.models.product import Product

# __all__ liste ce qui est "public" dans ce package (ce qu'on a le droit d'importer depuis app.models)
__all__ = ["Category", "Menu", "MenuOption", "MenuOptionChoice", "Product"]
