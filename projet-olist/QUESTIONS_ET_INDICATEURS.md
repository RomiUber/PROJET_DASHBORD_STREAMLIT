# Questions métier et indicateurs du dashboard Olist

## Périmètre et règles communes

- Les données sont historiques. La période d'analyse est définie par la date d'achat de la commande (`order_purchase_timestamp`).
- Pour les ventes, seules les commandes dont le statut est `delivered` (livrées) sont incluses.
- Le montant des ventes correspond à la somme du prix des articles (`price`), en réals brésiliens (BRL), hors frais de livraison. Il ne représente pas un bénéfice.
- Les commandes sont comptées par `order_id` distinct. Les indicateurs et leurs dénominateurs portent sur le même périmètre et les mêmes filtres.
- Les choix de calcul ci-dessous guideront la préparation des données. Les limites ou exclusions seront affichées lorsque nécessaire.

## 1. Comment le nombre de commandes et le montant des ventes évoluent-ils dans le temps ?

**Pourquoi ?** Repérer les périodes de hausse et de baisse de l'activité.

- **Commandes livrées** : nombre de `order_id` distincts au statut `delivered`.
- **Ventes de produits** : somme de `price` des articles de ces commandes.
- **Panier moyen** : ventes de produits divisées par le nombre de commandes livrées couvertes par ce montant.
- Regrouper les résultats par mois de commande et signaler les périodes incomplètes.

## 2. Quelles catégories de produits génèrent le plus de ventes ?

**Pourquoi ?** Identifier les catégories qui contribuent le plus en montant et en nombre d'articles.

- **Ventes par catégorie** : somme de `price` des articles des commandes livrées, par catégorie.
- **Articles vendus par catégorie** : nombre de lignes d'articles de ces commandes, par catégorie.
- **Part des ventes** : ventes de la catégorie divisées par les ventes totales de produits du périmètre, multipliées par 100.
- Regrouper les catégories manquantes sous « Catégorie non renseignée ».

## 3. Dans quels États brésiliens se concentrent les clients et les commandes ?

**Pourquoi ?** Comprendre la répartition géographique de l'activité.

- **Clients uniques** : nombre de `customer_unique_id` distincts associés à des commandes livrées, par État client.
- **Commandes livrées** : nombre de `order_id` distincts par État client.
- **Ventes de produits** : somme de `price` des articles de ces commandes par État client.
- Un client ayant utilisé des adresses dans plusieurs États peut être compté dans chacun : la somme des clients par État peut donc dépasser le total de clients uniques.

## 4. Quels sont les délais de livraison et quelle proportion de commandes arrive en retard ?

**Pourquoi ?** Évaluer la performance des livraisons et repérer les difficultés éventuelles.

- **Délai médian de livraison** : médiane des jours écoulés entre l'achat et la livraison au client, parmi les commandes livrées ayant les deux dates.
- **Commande en retard** : commande livrée dont le jour calendaire de livraison est postérieur au jour calendaire de livraison estimé. Une livraison le jour prévu est à temps.
- **Taux de retard** : nombre de commandes livrées en retard divisé par le nombre de commandes livrées ayant une date effective et une date estimée, multiplié par 100.
- Afficher le nombre de commandes exclues de chaque calcul faute de dates. Le résultat par jour calendaire peut différer de l'analyse exploratoire qui compare les horodatages exacts.

## 5. Comment les clients évaluent-ils leurs commandes ?

**Pourquoi ?** Analyser la répartition des notes et comparer les évaluations selon certaines situations, comme un retard de livraison.

- **Nombre d'évaluations** : nombre de lignes d'évaluation disponibles dans le périmètre des commandes livrées.
- **Note moyenne** : somme des notes disponibles divisée par leur nombre ; cette mesure est calculée au niveau des lignes d'évaluation.
- **Répartition des notes** : nombre et pourcentage de notes de 1 à 5 parmi les évaluations disponibles.
- **Notes et retard** : calculer d'abord la note moyenne par commande, puis comparer les moyennes des commandes en retard et à temps parmi celles qui possèdent une note et les dates requises. Afficher les effectifs.
- Cette comparaison est descriptive : elle ne démontre pas qu'un retard cause une mauvaise note.
