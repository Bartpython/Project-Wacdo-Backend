"""
Importe les produits de la borne (fichier produits.json) dans l'API Wacdo.
- Un produit absent  → il est CRÉÉ (POST).
- Un produit présent → il est MIS À JOUR (PATCH) si son prix, son image ou sa catégorie a changé.
À lancer AVEC LE SERVEUR ALLUMÉ :  python scripts/importer_produits.py
"""
import json
from pathlib import Path

import httpx

API = "http://127.0.0.1:8000"
FICHIER = Path(__file__).parent / "produits.json"


def main() -> None:
    # 1. Lire le fichier JSON
    with FICHIER.open(encoding="utf-8") as fichier:
        donnees = json.load(fichier)

    # 2. Les catégories de l'API : « nom en minuscules → id »
    categories = httpx.get(f"{API}/categories").json()
    id_par_nom = {categorie["name"].lower(): categorie["id"] for categorie in categories}

    # 3. Les produits déjà présents : « nom → produit complet »
    #    (avant, on gardait seulement les noms ; maintenant on garde tout, pour comparer)
    existants = {produit["name"]: produit for produit in httpx.get(f"{API}/products").json()}

    crees = mis_a_jour = identiques = erreurs = 0

    for nom_categorie, produits in donnees.items():
        if nom_categorie == "menus":
            print("[--] menus : ignorés (importés par scripts/importer_menus.py)")
            continue

        category_id = id_par_nom.get(nom_categorie.lower())
        if category_id is None:
            print(f"[!!] catégorie « {nom_categorie} » introuvable dans l'API : ignorée")
            continue

        for produit in produits:
            corps = {
                "name": produit["nom"],
                "price": f"{produit['prix']:.2f}",
                "image_url": produit.get("image"),
                "category_id": category_id,
            }

            # --- Cas 1 : le produit existe déjà → on compare ---
            if produit["nom"] in existants:
                ancien = existants[produit["nom"]]
                changements = {}
                # Un dictionnaire vide, qu'on remplit seulement avec ce qui a changé.

                for champ in ("price", "image_url", "category_id"):
                    if ancien[champ] != corps[champ]:
                        changements[champ] = corps[champ]
                # Pour chacun des 3 champs : si l'ancienne valeur est différente de la nouvelle,
                # on l'ajoute aux changements.

                if not changements:
                    # « not changements » = le dictionnaire est vide = rien n'a changé.
                    print(f"[==] {produit['nom']} : déjà à jour")
                    identiques += 1
                    continue

                reponse = httpx.patch(f"{API}/products/{ancien['id']}", json=changements)
                # PATCH /products/<id> avec SEULEMENT les champs qui ont changé.
                if reponse.status_code == 200:
                    print(f"[MAJ] {produit['nom']} : {', '.join(changements)} mis à jour")
                    # ', '.join(...) écrit les noms des champs séparés par des virgules.
                    mis_a_jour += 1
                else:
                    print(f"[ERREUR] {produit['nom']} : {reponse.status_code} {reponse.text}")
                    erreurs += 1
                continue

            # --- Cas 2 : le produit n'existe pas → on le crée ---
            reponse = httpx.post(f"{API}/products", json=corps)
            if reponse.status_code == 201:
                print(f"[OK] {produit['nom']} ({nom_categorie}) créé")
                crees += 1
                existants[produit["nom"]] = reponse.json()
            else:
                print(f"[ERREUR] {produit['nom']} : {reponse.status_code} {reponse.text}")
                erreurs += 1

    print(
        f"\nTerminé : {crees} créés, {mis_a_jour} mis à jour, "
        f"{identiques} déjà à jour, {erreurs} erreurs."
    )


if __name__ == "__main__":
    main()
