"""Chargement, filtres et indicateurs du dashboard Olist."""
from pathlib import Path
import pandas as pd

DOSSIER = Path(__file__).resolve().parents[1] / 'data' / 'processed'

def charger_tables(dossier=DOSSIER):
    commandes = pd.read_csv(dossier / 'commandes.csv', parse_dates=['order_purchase_timestamp', 'order_delivered_customer_date', 'order_estimated_delivery_date'])
    retard = commandes['en_retard'].astype('string').str.lower().map({'true': True, 'false': False})
    commandes['en_retard'] = retard.astype('boolean')
    articles = pd.read_csv(dossier / 'articles.csv')
    evaluations = pd.read_csv(dossier / 'evaluations.csv')
    return commandes, articles, evaluations

def filtrer(commandes, articles, evaluations, debut, fin, etats, categories):
    dates = commandes.order_purchase_timestamp.dt.date
    c = commandes.loc[dates.between(debut, fin) & commandes.customer_state.isin(etats)].copy()
    a = articles.loc[articles.order_id.isin(c.order_id)].copy()
    # La part par catégorie conserve toutes les catégories pour la période et les États.
    base_categories = a.copy()
    if categories:
        a = a.loc[a.categorie.isin(categories)].copy()
        c = c.loc[c.order_id.isin(a.order_id)].copy()
    e = evaluations.loc[evaluations.order_id.isin(c.order_id)].copy()
    return c, a, e, base_categories

def resume(commandes, articles):
    montant = float(articles.price.sum())
    n = commandes.order_id.nunique()
    return {'commandes': n, 'ventes': montant, 'panier': montant / n if n else None,
            'clients': commandes.customer_unique_id.nunique()}
