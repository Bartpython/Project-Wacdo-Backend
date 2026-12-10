from fastapi import FastAPI

app = FastAPI(
    title="Wacdo Back-office API",
    description="API de la borne de commande et du back-office Wacdo",
    version="0.1.0",
)


@app.get("/")
def accueil():
    return {"message": "Bienvenue sur l'API Wacdo"}


from sqlalchemy import text

from app.database import engine


@app.get("/test-base")
def test_base():
    with engine.connect() as connexion:
        resultat = connexion.execute(text("SELECT current_database()"))
        return {"base_connectee": resultat.scalar()}