# ============================================================
# models/menu_option.py : le MODÈLE MenuOption.
# Une ligne = UNE QUESTION posée au client pour un menu.
# Exemple : "Boisson ?" pour le Menu Big Mac.
# Chaque question a plusieurs RÉPONSES possibles (MenuOptionChoice).
# ============================================================

# TYPE_CHECKING vaut False quand le programme tourne, True seulement pour VS Code
from typing import TYPE_CHECKING

# CheckConstraint : une règle vérifiée par la base ; ForeignKey : une clé étrangère
# String : du texte court (VARCHAR)
from sqlalchemy import CheckConstraint, ForeignKey, String

# Mapped : le type Python d'une colonne ; mapped_column : crée la colonne
# relationship : un raccourci Python vers les lignes liées d'une autre table
from sqlalchemy.orm import Mapped, mapped_column, relationship

# On importe la classe mère Base (définie dans database.py)
from app.database import Base

# Imports réservés à VS Code, pour éviter les imports circulaires (voir menu.py)
if TYPE_CHECKING:
    from app.models.menu import Menu
    from app.models.menu_option_choice import MenuOptionChoice


class MenuOption(Base):
    # Le nom de la table dans PostgreSQL
    __tablename__ = "menu_options"

    # Les règles qui concernent toute la table
    __table_args__ = (
        # Au minimum 0 choix (0 = question facultative).
        CheckConstraint("min_choices >= 0", name="menu_options_min_choices_check"),
        # Le maximum ne peut pas être plus petit que le minimum.
        # Cette règle compare DEUX colonnes : elle ne peut s'écrire que pour toute la table.
        CheckConstraint("max_choices >= min_choices", name="menu_options_max_choices_check"),
    )

    # SERIAL PRIMARY KEY
    id: Mapped[int] = mapped_column(primary_key=True)

    # INTEGER NOT NULL REFERENCES menus(id) ON DELETE CASCADE
    # La question appartient à UN menu.
    # ondelete="CASCADE" : si on supprime le menu, ses questions sont supprimées avec lui.
    menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id", ondelete="CASCADE"))

    # VARCHAR(50) NOT NULL. Exemple : "Taille", "Accompagnement", "Boisson"
    label: Mapped[str] = mapped_column(String(50))

    # INTEGER NOT NULL DEFAULT 1 : combien de réponses minimum
    min_choices: Mapped[int] = mapped_column(default=1, server_default="1")

    # INTEGER NOT NULL DEFAULT 1 : combien de réponses maximum
    max_choices: Mapped[int] = mapped_column(default=1, server_default="1")

    # Le chemin RETOUR : depuis une question, on remonte à SON menu (un seul → pas de list).
    menu: Mapped["Menu"] = relationship(back_populates="options")

    # Le chemin ALLER : les réponses possibles de cette question.
    # cascade="all, delete-orphan" : supprimer la question supprime aussi ses réponses.
    # order_by : les réponses arrivent dans l'ordre de création.
    choices: Mapped[list["MenuOptionChoice"]] = relationship(
        back_populates="option",
        cascade="all, delete-orphan",
        order_by="MenuOptionChoice.id",
    )
