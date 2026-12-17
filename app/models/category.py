from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True) # Un nombre entier, clé primaire, qui augmente tout seul
    name: Mapped[str] = mapped_column(String(50), unique=True) # Un texte de 50 caractères maximum
    display_order: Mapped[int] = mapped_column(default=0, server_default="0") # Un nombre entier, avec une valeur par défaut de 0
    
    # en SQL l'equivalent est CREATE TABLE categories (
    #id            SERIAL PRIMARY KEY,
    #name          VARCHAR(50) NOT NULL UNIQUE,
    #display_order INTEGER NOT NULL DEFAULT 0
    #);