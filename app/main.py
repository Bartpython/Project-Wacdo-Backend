from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Wacdo Back-office API",
    description="API de la borne de commande et du back-office Wacdo",
    version="0.1.0",
)

# --- CORS : les sites qui ont le droit d'appeler l'API (US40) ---
ORIGINES_AUTORISEES = [
    "https://bartpc.alwaysdata.net",   # la borne en ligne
    "http://127.0.0.1:5500",           # la borne en local (Live Server)
    "http://localhost:5500",           # la même, écrite autrement
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINES_AUTORISEES,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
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