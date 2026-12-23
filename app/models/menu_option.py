from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.menu import Menu
    from app.models.menu_option_choice import MenuOptionChoice

class MenuOption(Base):
    __tablename__ = "menu_options"
    # Une ligne = UNE QUESTION posée au client pour un menu.
    # Exemple : "Boisson ?" pour le Menu Big Mac.

    __table_args__ = (
        CheckConstraint("min_choices >= 0", name="menu_options_min_choices_check"),
        # Au minimum 0 choix (0 = question facultative).
        CheckConstraint("max_choices >= min_choices", name="menu_options_max_choices_check"),
        # Le maximum ne peut pas être plus petit que le minimum.
        # Cette règle compare DEUX colonnes : elle ne peut s'écrire que pour toute la table.
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # SERIAL PRIMARY KEY

    menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id", ondelete="CASCADE"))
    # INTEGER NOT NULL REFERENCES menus(id) ON DELETE CASCADE
    # La question appartient à UN menu.
    # ondelete="CASCADE" : si on supprime le menu, ses questions sont supprimées avec lui.

    label: Mapped[str] = mapped_column(String(50))
    # VARCHAR(50) NOT NULL. Exemple : "Taille", "Accompagnement", "Boisson"

    min_choices: Mapped[int] = mapped_column(default=1, server_default="1")
    # INTEGER NOT NULL DEFAULT 1 : combien de réponses minimum

    max_choices: Mapped[int] = mapped_column(default=1, server_default="1")
    # INTEGER NOT NULL DEFAULT 1 : combien de réponses maximum

    menu: Mapped["Menu"] = relationship(back_populates="options")
    # Le chemin RETOUR : depuis une question, on remonte à SON menu (un seul → pas de list).

    choices: Mapped[list["MenuOptionChoice"]] = relationship(
        back_populates="option",
        cascade="all, delete-orphan",
        order_by="MenuOptionChoice.id",
    )
    # Le chemin ALLER : les réponses possibles de cette question.