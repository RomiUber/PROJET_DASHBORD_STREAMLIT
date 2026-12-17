# Dashboard Olist

Projet d’analyse des données Olist et de création d’un tableau de bord Streamlit.

## Organisation

- `data/raw/` : données brutes, conservées sans modification.
- `data/processed/` : données préparées pour l’analyse et le tableau de bord.
- `notebooks/` : exploration et analyse des données.
- `src/` : fonctions de préparation et de calcul des indicateurs.
- `pages/` : pages complémentaires du tableau de bord.
- `app.py` : point d’entrée de l’application Streamlit.
- `requirements.txt` : dépendances Python.

## Lancement

```bash
pip install -r requirements.txt
streamlit run app.py
```

L'application utilise les trois fichiers CSV de `data/processed/`. S'ils sont absents, générer d'abord les données préparées depuis les fichiers Olist placés dans `data/raw/` :

```bash
python -m src.preparation
```

Le dashboard comprend six rubriques et des filtres par date d'achat, État client et catégorie. Il couvre les commandes livrées ; les ventes portent sur les articles hors frais de livraison. Les définitions et le comportement des filtres sont documentés dans `QUESTIONS_ET_INDICATEURS.md` et `CONCEPTION_DASHBOARD.md`.

La préparation nécessite les fichiers CSV bruts. Le lancement du dashboard nécessite quant à lui les trois CSV préparés. Avant un déploiement, vérifier que les fichiers préparés sont accessibles dans le dépôt et que leur diffusion respecte les conditions du jeu de données.
