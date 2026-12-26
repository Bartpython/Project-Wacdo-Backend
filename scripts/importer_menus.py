"""
Importe les 13 menus de la borne (scripts/produits.json) dans l'API Wacdo.

- Menu absent       → POST /menus (avec ses 3 questions et leurs réponses)
- Menu présent      → on compare prix, image, produit principal et questions :
                      PATCH seulement ce qui a changé
- Rien n'a changé   → on ne touche à rien

Le serveur doit tourner (python -m fastapi dev app/main.py).
Lancement : python scripts/importer_menus.py
"""

import json
from pathlib import Path

import httpx

API_URL = "http://127.0.0.1:8000"
FICHIER = Path(__file__).parent / "produits.json"
# Path(__file__).parent = le dossier de CE script (scripts/), d'où qu'on le lance.

# ---------------------------------------------------------------------
# Les réponses proposées dans chaque menu.
# (nom EXACT dans la table products, texte affiché sur la borne)
# ---------------------------------------------------------------------
ACCOMPAGNEMENTS = [
    ("Moyenne Frite", "Frites"),
    ("Potatoes", "Potatoes"),
]
BOISSONS = [
    ("Coca Cola", "Coca-Cola"),
    ("Coca Sans Sucres", "Coca-Zéro"),
    ("Eau", "Eau"),
    ("Ice Tea Pêche", "Thé Glacé"),
    ("Jus de Pommes Bio", "Jus de pomme BIO"),
]
SUPPLEMENT_MAXI = "2.00"   # le supplément "Maxi Best Of", modifiable ici en un seul endroit


def construire_options(ids_produits: dict[str, int]) -> list[dict]:
    # Fabrique les 3 questions, au format attendu par MenuCreate.
    return [
        {
            "label": "Taille",
            "choices": [
                {"label": "Best Of"},
                {"label": "Maxi Best Of", "extra_price": SUPPLEMENT_MAXI},
            ],
        },
        {
            "label": "Accompagnement",
            "choices": [
                {"product_id": ids_produits[nom], "label": texte}
                for nom, texte in ACCOMPAGNEMENTS
            ],
            # Liste en compréhension : une réponse par ligne de ACCOMPAGNEMENTS.
        },
        {
            "label": "Boisson",
            "choices": [
                {"product_id": ids_produits[nom], "label": texte}
                for nom, texte in BOISSONS
            ],
        },
    ]


def resumer_options(options: list[dict]) -> list:
    # Réduit des questions à l'essentiel pour pouvoir les COMPARER.
    # On ignore les id (ceux de l'API) et on écrit les prix tous de la même façon ("0.00").
    return [
        (
            o["label"],
            o.get("min_choices", 1),
            o.get("max_choices", 1),
            [
                (c.get("product_id"), c.get("label"), f"{float(c.get('extra_price', 0)):.2f}")
                for c in o["choices"]
            ],
        )
        for o in options
    ]
    # .get("clé", défaut) : la valeur si la clé existe, sinon le défaut.
    # Nos questions n'ont pas min_choices → 1 ; celles de l'API l'ont → 1 aussi. On peut comparer.


def main() -> None:
    donnees = json.loads(FICHIER.read_text(encoding="utf-8"))

    with httpx.Client(base_url=API_URL) as client:
        # 1. Les produits : nom → id
        reponse = client.get("/products")
        reponse.raise_for_status()   # arrête le script si l'API ne répond pas 200
        ids_produits = {p["name"]: p["id"] for p in reponse.json()}

        # 2. Vérifier que les produits des réponses existent tous
        manquants = [nom for nom, _ in ACCOMPAGNEMENTS + BOISSONS if nom not in ids_produits]
        if manquants:
            print(f"[ERREUR] Produits introuvables dans l'API : {manquants}")
            print("Lance d'abord : python scripts/importer_produits.py")
            return

        options = construire_options(ids_produits)

        # 3. Les menus déjà présents : nom → menu complet
        reponse = client.get("/menus")
        reponse.raise_for_status()
        existants = {m["name"]: m for m in reponse.json()}

        compteurs = {"créés": 0, "mis à jour": 0, "déjà à jour": 0, "erreurs": 0}

        # 4. Pour chaque menu du fichier
        for menu in donnees["menus"]:
            nom = menu["nom"]
            nom_produit = nom.removeprefix("Menu ")
            # "Menu Big Mac".removeprefix("Menu ") → "Big Mac"

            if nom_produit not in ids_produits:
                print(f"[ERREUR] {nom} : produit principal « {nom_produit} » introuvable")
                compteurs["erreurs"] += 1
                continue

            voulu = {
                "name": nom,
                "price": f"{menu['prix']:.2f}",          # 8.0 → "8.00"
                "image_url": menu["image"],
                "main_product_id": ids_produits[nom_produit],
                "options": options,
            }

            # 4a. Menu absent → on le crée
            if nom not in existants:
                r = client.post("/menus", json=voulu)
                if r.status_code == 201:
                    print(f"[OK]  {nom} : créé")
                    compteurs["créés"] += 1
                else:
                    print(f"[ERREUR] {nom} : {r.status_code} {r.text}")
                    compteurs["erreurs"] += 1
                continue

            # 4b. Menu présent → on cherche les différences
            actuel = existants[nom]
            changements = {}
            for champ in ("price", "image_url", "main_product_id"):
                if actuel[champ] != voulu[champ]:
                    changements[champ] = voulu[champ]
            if resumer_options(actuel["options"]) != resumer_options(options):
                changements["options"] = options

            if not changements:
                print(f"[--]  {nom} : déjà à jour")
                compteurs["déjà à jour"] += 1
                continue

            r = client.patch(f"/menus/{actuel['id']}", json=changements)
            if r.status_code == 200:
                print(f"[MAJ] {nom} : {', '.join(changements)} mis à jour")
                compteurs["mis à jour"] += 1
            else:
                print(f"[ERREUR] {nom} : {r.status_code} {r.text}")
                compteurs["erreurs"] += 1

    print()
    print(
        f"Terminé : {compteurs['créés']} créés, {compteurs['mis à jour']} mis à jour, "
        f"{compteurs['déjà à jour']} déjà à jour, {compteurs['erreurs']} erreurs."
    )


if __name__ == "__main__":
    main()
    # Ce bloc ne s'exécute que si on LANCE le fichier (pas si on l'importe).
