# ============================================================
# alembic/env.py : la CONFIGURATION d'Alembic.
# Alembic est l'outil qui crée et modifie les tables dans PostgreSQL
# à partir de nos modèles (on appelle ça des "migrations").
# Ce fichier est lu à chaque commande "alembic ...".
# ============================================================

# fileConfig permet de configurer les messages (logs) affichés dans le terminal
from logging.config import fileConfig

# engine_from_config crée un moteur à partir de la config ; pool gère les connexions
from sqlalchemy import engine_from_config, pool

# context donne accès à la configuration et à l'exécution des migrations
from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
# (= l'objet qui contient les réglages du fichier alembic.ini)
config = context.config

# --- Wacdo : relier Alembic au projet ---
# On récupère l'adresse de la base et la classe Base depuis notre projet
from app.database import DATABASE_URL, Base

# On donne à Alembic la vraie adresse de la base (lue dans le fichier .env)
config.set_main_option("sqlalchemy.url", DATABASE_URL)

import app.models  # noqa: F401  (charge tous les modèles dans Base.metadata)

# Interpret the config file for Python logging.
# This line sets up loggers basically.
# (= si un fichier alembic.ini existe, on l'utilise pour régler les messages affichés)
if config.config_file_name is not None:
    # On applique la configuration des logs
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
# (= on donne à Alembic la liste de nos tables, pour qu'il compare avec la base
#    et génère automatiquement les migrations avec "alembic revision --autogenerate")
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


# Mode "hors ligne" : Alembic écrit le SQL sans se connecter à la base
def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    # On récupère l'adresse de la base
    url = config.get_main_option("sqlalchemy.url")
    # On configure Alembic
    context.configure(
        # L'adresse de la base
        url=url,
        # La liste de nos tables
        target_metadata=target_metadata,
        # Écrit les valeurs directement dans le SQL généré
        literal_binds=True,
        # Le style des paramètres dans le SQL
        dialect_opts={"paramstyle": "named"},
    )

    # On ouvre une transaction (tout réussit ou rien n'est appliqué)
    with context.begin_transaction():
        # On lance les migrations
        context.run_migrations()


# Mode "en ligne" (le mode normal) : Alembic se connecte à la base et applique les changements
def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    # On crée un moteur de connexion à partir des réglages
    connectable = engine_from_config(
        # La section [alembic] du fichier alembic.ini
        config.get_section(config.config_ini_section, {}),
        # On ne garde que les réglages qui commencent par "sqlalchemy."
        prefix="sqlalchemy.",
        # NullPool : pas de réserve de connexions, on en ouvre une seule puis on la ferme
        poolclass=pool.NullPool,
    )

    # On ouvre une connexion à la base ; le "with" la ferme automatiquement à la fin
    with connectable.connect() as connection:
        # On configure Alembic avec cette connexion et la liste de nos tables
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        # On ouvre une transaction
        with context.begin_transaction():
            # On lance les migrations
            context.run_migrations()


# Si Alembic est lancé en mode hors ligne (option --sql)...
if context.is_offline_mode():
    # ...on lance les migrations hors ligne
    run_migrations_offline()
# Sinon (le cas habituel)...
else:
    # ...on lance les migrations en ligne
    run_migrations_online()
