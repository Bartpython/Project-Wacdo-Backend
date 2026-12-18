# ============================================================
# database.py : tout ce qui concerne la CONNEXION à la base PostgreSQL.
# Les autres fichiers importent ce qu'il y a ici (engine, Base, get_db).
# ============================================================

# "os" est un module de Python qui permet de lire les variables d'environnement
import os

# load_dotenv lit le fichier .env et charge son contenu comme variables d'environnement
from dotenv import load_dotenv

# create_engine crée le "moteur", c'est-à-dire l'objet qui sait parler à la base
from sqlalchemy import create_engine

# DeclarativeBase : la classe de base des tables ; sessionmaker : fabrique des sessions
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# 1. Lire le fichier .env
# On charge le fichier .env (il contient les infos secrètes, il n'est PAS envoyé sur GitHub)
load_dotenv()
# On récupère l'adresse de la base, par exemple : postgresql+psycopg://user:motdepasse@localhost/wacdo
DATABASE_URL = os.getenv("DATABASE_URL")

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
def get_db():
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
