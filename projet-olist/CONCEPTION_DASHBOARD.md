# Conception du dashboard Olist

## Objectif et périmètre

Explorer les commandes livrées, les ventes de produits hors frais de livraison, les clients, les catégories, les livraisons et les évaluations des données historiques Olist. Les indicateurs et règles de référence sont décrits dans `QUESTIONS_ET_INDICATEURS.md`.

## Navigation proposée

### 1. Vue d'ensemble et évolution

**Question :** Comment le nombre de commandes et le montant des ventes évoluent-ils dans le temps ?

- Cartes : commandes livrées, ventes de produits (BRL), panier moyen de produits (BRL) et clients uniques.
- Courbe mensuelle des commandes ; courbe mensuelle distincte des ventes, toutes deux selon la date d'achat. Des axes séparés rendent les unités lisibles.
- Préciser les limites de la période sélectionnée et signaler les mois partiels en début ou fin de sélection ou de données.

### 2. Produits et catégories

**Question :** Quelles catégories de produits génèrent le plus de ventes ?

- Cartes : ventes de produits, articles vendus et nombre de catégories présentes, catégorie non renseignée comprise.
- Barres horizontales des catégories par ventes (BRL), avec sélection du nombre de catégories à afficher.
- Tableau par catégorie : montant, nombre d'articles et part des ventes du périmètre de référence. Afficher aussi la catégorie non renseignée lorsqu'elle existe.
- La part utilise comme dénominateur toutes les catégories correspondant aux filtres de période et d'État, avant le filtre de catégorie et le choix du nombre de catégories affichées.

### 3. Clients et géographie

**Question :** Dans quels États brésiliens se concentrent les clients et les commandes ?

- Cartes : clients uniques, commandes livrées et nombre d'États clients représentés.
- Barres classées par État : clients uniques et commandes, avec un sélecteur d'indicateur.
- Tableau par État : clients uniques, commandes et ventes de produits (BRL).
- Préciser que l'État est celui du client et que la somme des clients par État peut dépasser le nombre total de clients uniques.

### 4. Livraisons

**Question :** Quels sont les délais de livraison et quelle proportion de commandes arrive en retard ?

- Cartes : délai médian en jours, taux de retard, nombre de commandes en retard et nombre de commandes sans dates suffisantes pour ce taux.
- Barres : taux de retard par État, accompagnées des effectifs et classées par taux ; un seuil d'effectif réglable aide à interpréter les petits groupes.
- Histogramme du délai de livraison (jours), calculé sur les commandes disposant des dates nécessaires.
- Définir le retard par comparaison des jours calendaires de livraison et de livraison estimée. Le jour prévu compte comme à temps.

### 5. Évaluations

**Question :** Comment les clients évaluent-ils leurs commandes ?

- Cartes : note moyenne par évaluation, nombre d'évaluations et nombre de commandes évaluées.
- Barres : nombre et pourcentage d'évaluations pour chaque note de 1 à 5.
- Comparaison de la note moyenne par commande selon le retard, avec le nombre de commandes dans chaque groupe. Une commande à plusieurs évaluations reçoit d'abord sa note moyenne.
- Mentionner que la comparaison est descriptive et n'établit pas de causalité.

### 6. À propos des données

- Source Olist/Kaggle, période disponible, date d'achat utilisée pour le temps et statut `delivered`.
- Définitions des ventes et indicateurs, règles de calcul, données manquantes et limites des comparaisons.
- Expliquer que les données ne sont pas actualisées en temps réel et préciser les catégories sans traduction.

## Filtres et comportement

Les filtres se trouvent dans la barre latérale ; ils proposent une sélection par défaut qui montre toutes les données disponibles.

| Filtre | Source | Règle |
|---|---|---|
| Période | Date d'achat des commandes | Inclure les deux jours sélectionnés, quelle que soit l'heure de commande. |
| État du client | `customer_state` des commandes | Ne conserver que les commandes dont l'État client est sélectionné. |
| Catégorie | `categorie` des articles | Facultatif ; sélectionner les commandes comportant au moins un article de la catégorie, et les articles de cette catégorie. |

Les cartes de commandes, clients, livraison et évaluations concernent les **commandes comportant au moins un article** de la catégorie choisie. Leurs indicateurs de livraison et d'évaluation décrivent la commande entière, pas l'article. Les ventes et les nombres d'articles concernent uniquement les articles de la catégorie choisie. Le panier moyen sous filtre de catégorie est le montant des articles sélectionnés divisé par le nombre de commandes ayant au moins un article sélectionné ; il ne s'agit pas de la valeur complète du panier de ces commandes. Les libellés doivent l'indiquer.

Les listes d'États et catégories sont déterminées à partir des données disponibles. Si une sélection ne retourne aucun résultat, afficher un message explicite plutôt qu'une erreur ou un chiffre trompeur. Les dates manquantes ne doivent pas être converties en retards négatifs.

## Logique de données

1. Filtrer `commandes` par date d'achat et État client.
2. Si une catégorie est sélectionnée, filtrer `articles` sur cette catégorie et ne conserver que les commandes correspondantes ; sinon conserver tous les articles des commandes filtrées.
3. Calculer les montants depuis les articles filtrés et les dénominateurs de commandes distinctes depuis les commandes sélectionnées.
4. Filtrer `evaluations` à partir des identifiants des commandes sélectionnées. Pour la comparaison des notes par retard, agréger d'abord les notes par commande.
5. Ne pas joindre directement les lignes d'articles et d'évaluations : cela multiplierait les enregistrements et les montants.

## Validation avant développement

- Vérifier les chiffres sans filtre contre `data/processed/rapport_qualite.json`.
- Tester une commande contenant plusieurs articles, des catégories multiples ou plusieurs évaluations.
- Tester les dates limites, les données manquantes et les filtres sans résultat.
- Vérifier les unités, les dénominateurs et l'explication des filtres sur chaque page.
