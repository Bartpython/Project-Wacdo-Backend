import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# 1. Lire le fichier .env
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

# 2. Le "moteur" : la connexion à PostgreSQL
engine = create_engine(DATABASE_URL)

# 3. La "fabrique de sessions" : une session = une conversation avec la base
SessionLocal = sessionmaker(bind=engine, autoflush=False)


# 4. La classe mère de toutes nos tables (Category, Product, Order...)
class Base(DeclarativeBase):
    pass


# 5. Donne une session à une route, puis la ferme toujours à la fin
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()