"""Préparation reproductible des données Olist : python -m src.preparation."""

import json
from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
BRUT = RACINE / 'data' / 'raw'
PREPARE = RACINE / 'data' / 'processed'
FICHIERS = {'commandes': 'olist_orders_dataset.csv', 'clients': 'olist_customers_dataset.csv',
            'articles': 'olist_order_items_dataset.csv', 'produits': 'olist_products_dataset.csv',
            'traductions': 'product_category_name_translation.csv', 'evaluations': 'olist_order_reviews_dataset.csv'}

def lire_donnees(dossier=BRUT):
    """Lit les données sources sans les modifier."""
    return {nom: pd.read_csv(Path(dossier) / fichier, dtype={'customer_zip_code_prefix': 'string'})
            for nom, fichier in FICHIERS.items()}

def preparer_tables(donnees):
    """Construit les tables livrées aux grains commande, article et évaluation."""
    commandes = donnees['commandes'].copy()
    for colonne in ['order_purchase_timestamp', 'order_delivered_customer_date', 'order_estimated_delivery_date']:
        original = commandes[colonne]
        converti = pd.to_datetime(original, errors='coerce')
        if (original.notna() & converti.isna()).any():
            raise ValueError(f'Dates invalides dans {colonne}')
        commandes[colonne] = converti
    if commandes['order_id'].isna().any() or commandes['order_id'].duplicated().any():
        raise ValueError('La clé order_id doit être unique et non nulle')
    commandes = commandes.loc[commandes['order_status'].eq('delivered')].copy()
    clients = donnees['clients'][['customer_id', 'customer_unique_id', 'customer_state']]
    commandes = commandes.merge(clients, on='customer_id', how='left', validate='many_to_one', indicator=True)
    if commandes['_merge'].ne('both').any():
        raise ValueError('Commande sans client correspondant')
    commandes = commandes.drop(columns='_merge')
    commandes['delai_livraison_jours'] = (commandes.order_delivered_customer_date - commandes.order_purchase_timestamp).dt.total_seconds().div(86400)
    dates_valides = commandes.order_delivered_customer_date.notna() & commandes.order_estimated_delivery_date.notna()
    commandes['en_retard'] = pd.Series(pd.NA, index=commandes.index, dtype='boolean')
    commandes.loc[dates_valides, 'en_retard'] = (commandes.loc[dates_valides, 'order_delivered_customer_date'].dt.normalize() > commandes.loc[dates_valides, 'order_estimated_delivery_date'].dt.normalize())

    articles = donnees['articles'].merge(commandes[['order_id']], on='order_id', how='inner', validate='many_to_one')
    if articles.duplicated(['order_id', 'order_item_id']).any():
        raise ValueError('Clé d’article dupliquée')
    produits = donnees['produits'][['product_id', 'product_category_name']]
    articles = articles.merge(produits, on='product_id', how='left', validate='many_to_one', indicator=True)
    if articles['_merge'].ne('both').any():
        raise ValueError('Article sans produit correspondant')
    articles = articles.drop(columns='_merge')
    traductions = donnees['traductions'][['product_category_name', 'product_category_name_english']]
    articles = articles.merge(traductions, on='product_category_name', how='left', validate='many_to_one')
    articles['categorie'] = articles['product_category_name'].fillna('Catégorie non renseignée')
    if articles['price'].isna().any():
        raise ValueError('Prix d’article manquant : définir une règle avant le calcul des ventes')
    montants = articles.groupby('order_id', as_index=False).agg(montant_produits=('price', 'sum'), nombre_articles=('order_item_id', 'size'))
    commandes = commandes.merge(montants, on='order_id', how='left', validate='one_to_one')

    evaluations = donnees['evaluations'].merge(commandes[['order_id']], on='order_id', how='inner', validate='many_to_one')
    notes = evaluations.groupby('order_id', as_index=False).agg(note_moyenne_commande=('review_score', 'mean'), nombre_evaluations=('review_score', 'count'))
    commandes = commandes.merge(notes, on='order_id', how='left', validate='one_to_one')
    commandes['nombre_evaluations'] = commandes['nombre_evaluations'].fillna(0).astype('int64')
    if len(commandes) != commandes.order_id.nunique():
        raise ValueError('Une commande apparaît plusieurs fois')
    if abs(articles.price.sum() - commandes.montant_produits.sum()) >= 0.01:
        raise ValueError('Montants des articles et des commandes incohérents')
    return {'commandes': commandes, 'articles': articles, 'evaluations': evaluations}

def main():
    tables = preparer_tables(lire_donnees())
    PREPARE.mkdir(parents=True, exist_ok=True)
    for nom, table in tables.items():
        chemin = PREPARE / f'{nom}.csv'
        table.to_csv(chemin, index=False)
        print(f'{nom}: {len(table):,} lignes -> {chemin}')
    commandes = tables['commandes']
    rapport = {'commandes_livrees': len(commandes),
               'commandes_sans_articles': int(commandes.montant_produits.isna().sum()),
               'articles': len(tables['articles']), 'evaluations': len(tables['evaluations']),
               'ventes_produits_brl': round(float(tables['articles'].price.sum()), 2),
               'commandes_dates_retard_disponibles': int(commandes.en_retard.notna().sum()),
               'commandes_en_retard_jour_calendaire': int(commandes.en_retard.sum()),
               'commandes_sans_date_retard': int(commandes.en_retard.isna().sum()),
               'commandes_sans_delai': int(commandes.delai_livraison_jours.isna().sum()),
               'articles_sans_categorie': int(tables['articles'].product_category_name.isna().sum())}
    (PREPARE / 'rapport_qualite.json').write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(rapport, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
