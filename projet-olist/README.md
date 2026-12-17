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
