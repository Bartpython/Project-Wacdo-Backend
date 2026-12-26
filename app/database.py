# ============================================================
# database.py : tout ce qui concerne la CONNEXION à la base PostgreSQL.
# Les autres fichiers importent ce qu'il y a ici (engine, Base, get_db).
# ============================================================

# "os" est un module de Python qui permet de lire les variables d'environnement
import os

# Iterator : le type d'une fonction qui "prête" des valeurs avec yield (comme get_db)
from collections.abc import Iterator

# Annotated permet d'ajouter une information en plus à un type (ici : "fourni par Depends")
from typing import Annotated

# load_dotenv lit le fichier .env et charge son contenu comme variables d'environnement
from dotenv import load_dotenv

# Depends : demande à FastAPI de fournir automatiquement quelque chose (ici, une session)
from fastapi import Depends

# create_engine crée le "moteur", c'est-à-dire l'objet qui sait parler à la base
from sqlalchemy import create_engine

# DeclarativeBase : la classe de base des tables ; sessionmaker : fabrique des sessions
# Session : le type de l'objet "db" (la conversation avec la base)
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# 1. Lire le fichier .env
# On charge le fichier .env (il contient les infos secrètes, il n'est PAS envoyé sur GitHub)
load_dotenv()
# On récupère l'adresse de la base, par exemple : postgresql+psycopg://user:motdepasse@localhost/wacdo
# os.getenv renvoie None si la variable n'existe pas : le type est donc "str | None"
_url = os.getenv("DATABASE_URL")
# Si le .env est absent ou incomplet, on s'arrête tout de suite avec un message clair
# (sinon create_engine planterait plus loin avec une erreur difficile à comprendre)
if _url is None:
    raise RuntimeError("DATABASE_URL est manquante : vérifie le fichier .env")
# Ici, on est sûr que c'est du texte : DATABASE_URL est de type "str" (plus de None possible)
DATABASE_URL: str = _url

# 2. Le "moteur" : la connexion à PostgreSQL
# On crée le moteur à partir de l'adresse de la base
engine = create_engine(DATABASE_URL)

# 3. La "fabrique de sessions" : une session = une conversation avec la base
# bind=engine : les sessions utiliseront notre moteur
# autoflush=False : SQLAlchemy n'envoie pas les changements tout seul, on garde le contrôle
SessionLocal = sessionmaker(bind=engine, autoflush=False)


# 4. La classe mère de toutes nos tables (Category, Product, Order...)
# Chaque modèle (table) héritera de Base, ce qui permet à SQLAlchemy de les connaître toutes
class Base(DeclarativeBase):
    # "pass" veut dire "rien à ajouter" : la classe hérite de tout ce qu'il faut
    pass


# 5. Donne une session à une route, puis la ferme toujours à la fin
# "-> Iterator[Session]" : la fonction prête (yield) une Session
def get_db() -> Iterator[Session]:
    # On ouvre une nouvelle session (une nouvelle conversation avec la base)
    db = SessionLocal()
    # "try" : on essaie d'exécuter le bloc suivant
    try:
        # "yield" prête la session à la route ; la fonction attend que la route ait fini
        yield db
    # "finally" : ce bloc s'exécute TOUJOURS, même s'il y a eu une erreur
    finally:
        # On ferme la session pour libérer la connexion
        db.close()


# 6. Un raccourci pour demander une session dans une route
# Annotated[Session, Depends(get_db)] veut dire :
#   "ce paramètre est de type Session, et FastAPI doit le fournir en appelant get_db()"
# Dans une route, on écrit simplement : db: SessionDep
SessionDep = Annotated[Session, Depends(get_db)]
