"""Tableau de bord interactif des données historiques Olist."""
import pandas as pd
import plotly.express as px
import streamlit as st
from src.indicateurs import charger_tables, filtrer, resume

st.set_page_config(page_title='Olist | Tableau de bord', page_icon='📦', layout='wide')

@st.cache_data
def donnees():
    return charger_tables()

def argent(x):
    return f'{x:,.2f} R$'.replace(',', ' ').replace('.', ',') if pd.notna(x) else '—'

def nombre(x):
    return f'{x:,}'.replace(',', ' ')

def carte(label, value, help=None):
    st.metric(label, value, help=help)

def graphique(fig):
    fig.update_layout(margin=dict(l=10, r=10, t=45, b=10))
    st.plotly_chart(fig, use_container_width=True)

try:
    commandes, articles, evaluations = donnees()
except FileNotFoundError:
    st.error('Les données préparées sont introuvables. Exécutez « python -m src.preparation » depuis le dossier projet-olist.')
    st.stop()

pages = ['Vue d’ensemble', 'Produits et catégories', 'Clients et géographie', 'Livraisons', 'Évaluations', 'À propos']
with st.sidebar:
    st.title('📦 Olist')
    page = st.radio('Navigation', pages)
    st.divider()
    st.subheader('Filtres')
    date_min = commandes.order_purchase_timestamp.min().date()
    date_max = commandes.order_purchase_timestamp.max().date()
    periode = st.date_input('Date d’achat', value=(date_min, date_max), min_value=date_min, max_value=date_max)
    etats_disponibles = sorted(commandes.customer_state.dropna().unique())
    etats = st.multiselect('État du client', etats_disponibles, default=etats_disponibles)
    categories = st.multiselect('Catégorie de produit', sorted(articles.categorie.dropna().unique()), placeholder='Toutes les catégories')
    st.caption('Données historiques • commandes livrées • ventes hors frais de livraison')

if len(periode) != 2:
    st.info('Sélectionnez une date de début et une date de fin.')
    st.stop()
if periode[0] > periode[1]:
    st.warning('La date de début doit précéder la date de fin.')
    st.stop()
c, a, e, base = filtrer(commandes, articles, evaluations, periode[0], periode[1], etats, categories)
st.title(page)
st.caption(f'Du {periode[0]:%d/%m/%Y} au {periode[1]:%d/%m/%Y} • date d’achat')
if categories:
    st.info('Les ventes portent sur les articles des catégories choisies. Les indicateurs de commandes, clients, livraison et notes concernent les commandes contenant au moins un de ces articles.')
if c.empty and page != 'À propos':
    st.warning('Aucune commande ne correspond aux filtres sélectionnés.')
    st.stop()

if page == 'Vue d’ensemble':
    chiffres = resume(c, a)
    cols = st.columns(4)
    cols[0].metric('Commandes livrées', nombre(chiffres['commandes']))
    cols[1].metric('Ventes de produits', argent(chiffres['ventes']))
    cols[2].metric('Panier moyen', argent(chiffres['panier']), help='Ventes des articles sélectionnés divisées par le nombre de commandes correspondantes.')
    cols[3].metric('Clients uniques', nombre(chiffres['clients']))
    mensuel = c.assign(mois=c.order_purchase_timestamp.dt.to_period('M').dt.to_timestamp()).groupby('mois').order_id.nunique().reset_index(name='commandes')
    articles_dates = a.merge(c[['order_id', 'order_purchase_timestamp']], on='order_id', validate='many_to_one')
    ventes = articles_dates.assign(mois=articles_dates.order_purchase_timestamp.dt.to_period('M').dt.to_timestamp()).groupby('mois').price.sum().reset_index(name='ventes')
    graphique(px.line(mensuel, x='mois', y='commandes', markers=True, title='Commandes livrées par mois d’achat', labels={'mois':'Mois', 'commandes':'Commandes'}))
    graphique(px.line(ventes, x='mois', y='ventes', markers=True, title='Ventes de produits par mois d’achat', labels={'mois':'Mois', 'ventes':'Ventes (R$)'}))
    st.caption('Les mois situés aux limites des données ou de la période sélectionnée peuvent être incomplets.')

elif page == 'Produits et catégories':
    cols = st.columns(3)
    cols[0].metric('Ventes de produits', argent(a.price.sum()))
    cols[1].metric('Articles vendus', nombre(len(a)))
    cols[2].metric('Catégories représentées', nombre(a.categorie.nunique()))
    tableau = a.groupby('categorie', dropna=False).agg(ventes=('price','sum'), articles=('order_item_id','size')).reset_index().sort_values('ventes', ascending=False)
    total = base.price.sum()
    tableau['part (%)'] = tableau.ventes.div(total).mul(100) if total else 0
    limite = st.slider('Nombre de catégories à afficher', 1, max(1, min(30, len(tableau))), min(10, len(tableau))) if len(tableau)>1 else 1
    graphique(px.bar(tableau.head(limite).sort_values('ventes'), x='ventes', y='categorie', orientation='h', title='Catégories par montant des ventes', labels={'ventes':'Ventes (R$)', 'categorie':'Catégorie'}))
    st.dataframe(tableau.rename(columns={'categorie':'Catégorie', 'ventes':'Ventes (R$)', 'articles':'Articles'}), use_container_width=True, hide_index=True)
    st.caption('La part est calculée avant le filtre de catégorie, sur les ventes correspondant à la période et aux États choisis. Les catégories sont nommées dans la langue source.')

elif page == 'Clients et géographie':
    cols = st.columns(3)
    cols[0].metric('Clients uniques', nombre(c.customer_unique_id.nunique()))
    cols[1].metric('Commandes livrées', nombre(c.order_id.nunique()))
    cols[2].metric('États représentés', nombre(c.customer_state.nunique()))
    geo = c.groupby('customer_state').agg(clients=('customer_unique_id','nunique'), commandes=('order_id','nunique')).reset_index()
    ventes_etat = a.merge(c[['order_id','customer_state']], on='order_id', validate='many_to_one').groupby('customer_state').price.sum().rename('ventes')
    geo = geo.merge(ventes_etat, on='customer_state', how='left')
    choix = st.selectbox('Indicateur géographique', ['Clients uniques', 'Commandes livrées'])
    col = 'clients' if choix == 'Clients uniques' else 'commandes'
    graphique(px.bar(geo.sort_values(col, ascending=False), x='customer_state', y=col, title=f'{choix} par État client', labels={'customer_state':'État', col:choix}))
    st.dataframe(geo.rename(columns={'customer_state':'État', 'clients':'Clients uniques', 'commandes':'Commandes', 'ventes':'Ventes (R$)'}), hide_index=True, use_container_width=True)
    st.caption('Un client présent dans plusieurs États peut être compté dans chacun : la somme par État peut dépasser le total de clients uniques.')

elif page == 'Livraisons':
    valides = c[c.en_retard.notna()]
    cols = st.columns(4)
    mediane = c.delai_livraison_jours.median()
    cols[0].metric('Délai médian', f'{mediane:.1f} jours' if pd.notna(mediane) else '—')
    cols[1].metric('Taux de retard', f'{valides.en_retard.mean():.1%}' if len(valides) else '—')
    cols[2].metric('Commandes en retard', nombre(int(valides.en_retard.sum())))
    cols[3].metric('Dates de retard manquantes', nombre(c.en_retard.isna().sum()))
    seuil = st.number_input('Nombre minimal de commandes par État', min_value=1, value=30, step=1)
    par_etat = valides.groupby('customer_state').agg(commandes=('order_id','size'), taux=('en_retard','mean')).reset_index()
    par_etat = par_etat[par_etat.commandes >= seuil].copy()
    par_etat['taux'] = par_etat.taux.astype(float) * 100
    if len(par_etat):
        graphique(px.bar(par_etat.sort_values('taux', ascending=False), x='customer_state', y='taux', hover_data=['commandes'], title='Taux de retard par État client', labels={'customer_state':'État', 'taux':'Retard (%)', 'commandes':'Commandes'}))
    else:
        st.info('Aucun État ne satisfait le seuil d’effectif choisi.')
    delais = c.dropna(subset=['delai_livraison_jours'])
    if len(delais): graphique(px.histogram(delais, x='delai_livraison_jours', nbins=50, title='Distribution des délais de livraison', labels={'delai_livraison_jours':'Délai (jours)'}))
    st.caption('Un retard signifie que le jour de livraison est postérieur au jour estimé. Les dates manquantes sont exclues du taux.')

elif page == 'Évaluations':
    cols = st.columns(3)
    cols[0].metric('Note moyenne par évaluation', f'{e.review_score.mean():.2f} / 5' if e.review_score.notna().any() else '—')
    cols[1].metric('Évaluations', nombre(len(e)))
    cols[2].metric('Commandes évaluées', nombre(e.order_id.nunique()))
    if e.empty:
        st.info('Aucune évaluation ne correspond aux filtres.')
    else:
        notes = e.review_score.value_counts().reindex(range(1,6), fill_value=0).rename_axis('note').reset_index(name='evaluations')
        notes['pourcentage'] = notes.evaluations / notes.evaluations.sum() * 100 if notes.evaluations.sum() else 0
        graphique(px.bar(notes, x='note', y='evaluations', hover_data=['pourcentage'], title='Répartition des notes', labels={'note':'Note', 'evaluations':'Évaluations', 'pourcentage':'Part (%)'}))
        comparaison = c.dropna(subset=['en_retard', 'note_moyenne_commande']).groupby('en_retard').agg(note=('note_moyenne_commande','mean'), commandes=('order_id','size')).reset_index()
        comparaison['situation'] = comparaison.en_retard.map({True:'En retard', False:'À temps ou en avance'}).astype(str)
        if len(comparaison): graphique(px.bar(comparaison, x='situation', y='note', text='commandes', range_y=[0,5], title='Note moyenne par commande selon la livraison', labels={'situation':'Livraison', 'note':'Note moyenne / 5', 'commandes':'Commandes'}))
        st.caption('Les nombres sur les barres indiquent les commandes évaluées. La comparaison est descriptive et ne démontre pas une causalité.')

else:
    st.markdown('''Données historiques du jeu [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

**Périmètre :** commandes livrées, selon leur date d’achat. Les ventes correspondent à la somme du prix des articles, hors frais de livraison ; elles ne représentent pas un bénéfice.

**Livraison :** les commandes sans dates suffisantes sont exclues du calcul du retard. Le délai médian utilise les dates d’achat et de livraison disponibles. Une livraison le jour estimé est considérée à temps.

**Évaluations :** la note globale est calculée par évaluation ; la comparaison avec le retard utilise d’abord une moyenne par commande. Les catégories sont présentées dans leur langue d’origine, les catégories absentes étant regroupées.

Ces données ne sont pas actualisées en temps réel. Les périodes partielles et les valeurs manquantes limitent les comparaisons.''')
