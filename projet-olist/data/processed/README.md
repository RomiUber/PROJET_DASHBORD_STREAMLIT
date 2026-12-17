# Données préparées

Depuis la racine `projet-olist`, lancer `python -m src.preparation` pour reconstruire les trois fichiers CSV et le rapport de qualité à partir de `data/raw`. Les fichiers bruts ne sont pas modifiés. Les fichiers préparés existants sont remplacés à chaque exécution.

- `commandes.csv` : une ligne par commande livrée, enrichie de l'État et de l'identifiant client, du montant des articles, du délai, du retard calendaire et de la note moyenne par commande. Les commandes sans date conservent une valeur de retard ou de délai manquante.
- `articles.csv` : une ligne par article de commande livrée, avec catégorie d'origine et traduction anglaise lorsqu'elle existe. Les catégories manquantes sont regroupées dans la colonne `categorie`.
- `evaluations.csv` : une ligne par évaluation associée à une commande livrée. Une commande peut avoir plusieurs évaluations.
- `rapport_qualite.json` : volumes, montant total et nombre de valeurs indisponibles pour les calculs.

Les tables se relient par `order_id`. Il faut agréger les articles et les évaluations avant de les joindre ensemble pour éviter de multiplier les lignes et les montants. La date de filtrage est la date d'achat. Le retard compare les jours calendaires, sans prendre l'heure en compte.

Les fichiers CSV ne conservent pas les types Pandas : lors de leur lecture, reconvertir les dates avec `pd.to_datetime` et `en_retard` en booléen nullable, en conservant les valeurs manquantes. Les noms de catégories d'origine sont en portugais ; les traductions anglaises manquantes restent vides.

Pour un filtre par catégorie, décider explicitement si un indicateur concerne les articles sélectionnés ou l'ensemble des articles des commandes correspondantes ; ne pas additionner directement les montants de commande après une jointure article.
