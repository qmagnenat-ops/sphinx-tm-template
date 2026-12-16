# Description du problème et motivation

## Le problème

Les marchés financiers produisent à chaque instant une quantité d'informations (prix, volumes, annonces des banques centrales, actualités) qu'un humain ne peut pas suivre en continu. Des programmes de trading automatiques existent, mais ils soulèvent deux questions.

- Une stratégie qui semble gagnante sur le papier l'est-elle vraiment, ou est-ce un résultat dû au hasard ou à un réglage trop fin des paramètres sur les données passées ? Ce piège s'appelle le *surapprentissage*[^surapprentissage].
- Une intelligence artificielle peut-elle aider un robot de trading à prendre de meilleures décisions, et comment le mesurer honnêtement ?

## Problématique

Ce travail répond à la question suivante :

> **Un modèle de langage exécuté en local peut-il améliorer, à risque égal, les décisions d'un robot de day trading sur des ETF du secteur de l'IA ?**

« À risque égal » signifie que le robot avec IA et le robot sans IA ont exactement les mêmes limites de risque. L'IA peut réduire le risque d'un trade, mais jamais l'augmenter : elle ne peut donc pas obtenir de meilleurs résultats simplement en risquant plus. La question est tranchée par des critères écrits avant les tests (voir plus bas) : l'IA doit faire mieux que les mêmes règles sans IA, et mieux qu'un choix au hasard.

La problématique de départ, rendue en octobre, était : « Un agent IA peut-il faire mieux que le S&P 500 en trading simulé ? » Elle a été reformulée en décembre 2026 pour trois raisons. D'abord, une performance n'a de sens que mise en relation avec le risque pris, comme l'a souligné l'enseignant. Ensuite, le projet s'est concentré sur le domaine de l'IA. Enfin, la vraie question du projet est ce que l'IA apporte par rapport au même robot sans IA. Le S&P 500 reste un point de comparaison.

## Motivation

Des amis se sont lancés dans le trading, et cela m'a donné envie de m'y intéresser. Je veux apprendre les bases du trading et mieux comprendre les IA. La bourse et le fonctionnement des banques m'intéressent d'ailleurs aussi pour mon avenir, car je pense peut-être m'orienter vers la finance.

Le trading réunit ces deux sujets avec un avantage décisif pour un travail de maturité : le résultat se mesure en chiffres, donc on ne peut pas se raconter d'histoires, du moins si le test est mené correctement. Je veux aussi comprendre pourquoi tant de stratégies « miracles » présentées dans de nombreuses vidéos échouent une fois appliquées en conditions réelles. Je préfère un résultat négatif, mais honnête et bien démontré, à un résultat flatteur dont je ne serais pas sûr.

## Cahier des charges initial (octobre 2026)

Cette section résume le cahier des charges rendu en octobre, tel qu'il a été écrit.

### Description et tâche à automatiser

Le projet est un agent IA de trading. Il surveille les actualités (financières et mondiales) et les cours, décide quand prendre une position et passe l'ordre tout seul, à ma place, quand je n'ai pas le temps. Un robot Telegram m'envoie en temps réel tout ce que fait l'agent. Il y a deux agents :

- un agent pour les actualités et le sentiment du marché, avec un modèle plus puissant ;
- un agent pour l'analyse technique, avec un modèle moins puissant.

La stratégie est testée sur des données passées (*backtest*[^backtest]) avant d'être lancée en direct.

**Résultat attendu :** un agent qui fonctionne, qui passe des ordres sur un compte factice et me prévient sur Telegram, et dont je peux dire, chiffres à l'appui, s'il fait mieux ou moins bien que le S&P 500 sur une période de trois mois.

### Technologies et outils prévus

- **IA :** Claude, ChatGPT, Gemini et JEV ;
- **notifications :** un robot Telegram ;
- **ordres :** MetaTrader 5 et Interactive Brokers ;
- **actualités et cours :** TradingView, Yahoo Finance, CNBC ;
- **données de test :** cours et actualités passés (Finnhub, Alpha Vantage, NewsAPI, GDELT) sur les deux à trois dernières années, et une partie des données jamais vue, gardée pour tester l'agent de façon honnête.

### Critères de réussite prévus

1. L'agent bat le S&P 500 sur trois mois de test en argent factice.
2. Il ne prend pas de risques excessifs : sa plus grande baisse (*drawdown*[^drawdown]) reste sous 10 %.
3. Je reçois tout sur Telegram : chaque ordre et chaque décision, en moins d'une minute.
4. Le backtest est cohérent : les résultats sur le passé vont dans le même sens que ceux en direct.

Indicateurs suivis : le rendement, la baisse maximale, le ratio de Sharpe[^sharpe] et le pourcentage de trades gagnants.

### Souveraineté numérique prévue

Le système devait tourner en local, sur mon ordinateur, avec l'historique, la base de données et les journaux. Il n'était pas totalement souverain : les modèles d'IA devaient tourner sur les serveurs de leurs fournisseurs, et Telegram et les courtiers passent par des serveurs externes.

### Risques prévus et mesures

- **Trop de positions ou des positions trop grosses :** un nombre maximal de positions et un montant maximal par position, que l'agent ne peut pas modifier.
- **Grosse perte sur une position :** un stop de protection[^stop] placé chez le courtier sur chaque ordre, et un arrêt de l'agent si le compte baisse de plus de 10 %.
- **Vol des clés d'accès :** clés rangées dans un fichier séparé, jamais dans le code.
- **Prise de contrôle du robot Telegram :** le robot n'accepte que mon identifiant.
- **Fausses informations de l'IA et instructions cachées dans un article :** recouper les actualités, traiter le texte des articles comme des données et jamais comme des ordres.
- **Panne ou comportement bizarre :** un bouton d'arrêt d'urgence sur Telegram et un journal de toutes les décisions.

Toutes les transactions se font avec de l'argent factice, pour toute la durée du séminaire.

## Retours de l'enseignant et évolution du projet

Le 29 octobre 2026, l'enseignant a commenté ce cahier des charges. Le tableau suivant résume ses remarques et ce qu'elles ont changé.

| Remarque de l'enseignant | Ce qui a changé |
|---|---|
| Se limiter à un domaine de la bourse, par exemple l'IA. | L'agent travaille sur QQQ (grandes valeurs technologiques) et SMH (semi-conducteurs), avec SPY comme témoin. |
| Mettre la performance en relation avec le risque pris, adapter les seuils à la volatilité. | Risque fixé à 0,5 % du capital par trade, facteur de profit et baisse maximale dans tous les critères, stratégie dont la part investie dépend de la volatilité (chapitre {doc}`strategies`). |
| Tester sur tout l'historique, pas seulement sur trois mois. | Dix ans de bougies de 5 minutes (2016-2026), découpés en développement, validation et test final. |
| Un LLM connaît les événements passés : le backtest est biaisé. | Données anonymisées (ni titre, ni date, ni prix) et test de fuite avant toute validation (chapitre {doc}`agent`). |
| L'accès gratuit aux articles financiers est douteux. | L'agent « actualités » sera mesuré en direct seulement ; une archive des titres de CNBC, avec leur heure de publication, est déjà tenue. |
| Les conditions de marché changent d'une période à l'autre. | Chaque stratégie est testée sur plusieurs périodes, et un succès sur une seule période ne suffit pas. |

D'autres choix ont suivi les tests :

- **Interactive Brokers plutôt que MetaTrader 5**, pour les raisons données au chapitre {doc}`choix-technologiques`.
- **Des modèles d'IA locaux plutôt que des services en ligne :** le système devient souverain pour la partie IA, et chaque essai peut être refait à l'identique.
- **L'agent « analyse technique » est devenu un décideur.** À chaque occasion, il regarde le graphique de la séance et choisit de refuser le trade, de le faire pour la journée ou de le garder plusieurs jours, avec un risque normal ou réduit (chapitre {doc}`agent`).
- **La décision de taux de la Réserve fédérale américaine du 9 décembre 2026** a servi d'exercice d'observation pour l'agent « actualités » : des scénarios ont été préparés à l'avance, notamment à partir d'une analyse vidéo {cite:p}`swissquote2026`, puis comparés au résultat, sans aucun trade.
- **Plusieurs stratégies ont été testées**, et la plupart ont échoué aux critères. Ces échecs font partie des résultats (chapitre {doc}`strategies`).

## Critères de réussite actuels et indicateurs de performance

Les critères sont désormais fixés par écrit **avant** chaque test, dans un protocole (chapitre {doc}`strategies`). Une stratégie n'est retenue que si elle remplit toutes les conditions suivantes :

- un gain net positif, frais compris, sur au moins 30 trades ;
- une baisse maximale du capital inférieure à 10 % ;
- un facteur de profit supérieur à 1,3 (défini ci-dessous) ;
- un résultat encore positif lorsque les frais de transaction sont doublés.

Le facteur de profit compare ce que rapportent les trades gagnants à ce que coûtent les trades perdants :

```{math}
\text{facteur de profit} = \frac{\text{somme des gains des trades gagnants}}{\text{somme des pertes des trades perdants}}
```

Au-dessus de 1, la stratégie gagne plus qu'elle ne perd ; le seuil de 1,3 laisse une marge pour les frais imprévus.

Pour la partie IA, il faut en plus que l'agent avec IA fasse mieux que les mêmes règles sans IA (facteur de profit supérieur d'au moins 0,15) et mieux que 95 tirages sur 100 d'un « décideur au hasard ». Ce contrôle vérifie que l'IA apporte plus que la chance. Ce sont ces deux conditions qui répondent à la problématique.

## Souveraineté numérique et gestion des données aujourd'hui

Pour l'instant, tout le système tourne **en local**, sur mon ordinateur personnel : le code, les données de marché et le modèle de langage. Aucune donnée n'est envoyée à un service d'IA en ligne pendant le fonctionnement de l'agent. Les seules communications avec l'extérieur sont celles qui sont nécessaires : le courtier (données et ordres sur le compte de démonstration) et Telegram (messages au propriétaire). Les données de marché sont conservées dans des fichiers SQLite sur le disque, hors du dépôt Git.

Pour les vrais tests, le modèle tournera sur un matériel plus puissant, que l'école prévoit de louer. Le principe restera le même : un modèle installé et contrôlé par nous, et non un service d'IA en ligne. Le lieu exact (ordinateur de l'école ou serveur loué) sera précisé dans la version finale.

## Risques de sécurité et de confidentialité aujourd'hui

| Risque | Mesure prise |
|---|---|
| Fuite des mots de passe ou des jetons (Telegram, courtier) | Ils sont rangés dans un fichier `.env` exclu de Git, jamais affichés ni écrits dans les journaux ; un message d'erreur qui contiendrait le jeton est masqué. |
| Ordre passé sur un compte réel par erreur | Le code refuse tout port de connexion et tout compte qui ne sont pas ceux de la démonstration ; l'envoi d'ordres est désactivé par défaut. |
| Une autre personne commande le robot par Telegram | Seul l'identifiant Telegram du propriétaire est accepté ; tout autre message est ignoré. |
| Le modèle de langage répond n'importe quoi | Il ne peut choisir que dans une liste fermée ; une réponse illisible vaut un refus ; les limites de risque restent dans le code. |
| Pertes importantes | Argent fictif uniquement ; arrêt d'urgence à 10 % de baisse ; commande `/stop` sur Telegram. |

## Contraintes

- **Aucun argent réel.** Tous les tests se font sur un compte de démonstration. Le but est d'apprendre, pas de gagner de l'argent.
- **Matériel limité, puis plus puissant.** Pour l'instant, les modèles doivent tenir sur mon ordinateur personnel (carte RTX 3060 Ti de 8 Go, 32 Go de mémoire vive). Pour les vrais tests, l'école prévoit de louer un matériel plus puissant, qui permettra d'utiliser des modèles plus grands.
- **Temps limité.** Le travail se fait en parallèle des cours, à raison de quelques heures par semaine.
- **Coûts de transaction réalistes.** Les simulations incluent les frais et l'écart entre le prix d'achat et le prix de vente, car ils suffisent à transformer une stratégie gagnante en perdante.

## Ce que ce travail ne prétend pas faire

Il ne prétend pas trouver une méthode pour s'enrichir en bourse. Il vise à construire un outil, à le tester avec rigueur et à rapporter ce que les chiffres montrent, qu'ils soient bons ou mauvais.

[^surapprentissage]: Le surapprentissage (*overfitting*) consiste à ajuster une stratégie si finement aux données passées qu'elle « apprend » leur bruit au lieu d'une vraie régularité ; elle échoue alors sur de nouvelles données. Bailey et ses coauteurs montrent qu'en essayant beaucoup de variantes, on finit presque toujours par en trouver une qui aurait gagné par hasard {cite:p}`bailey2017`.

[^backtest]: Un *backtest* est une simulation d'une stratégie sur des données passées : on rejoue l'historique comme si le robot avait tourné à l'époque, sans lui laisser voir le futur.

[^stop]: Un stop de protection est un ordre qui ferme automatiquement une position si le prix va trop loin dans le mauvais sens, ce qui limite la perte d'un trade.

[^drawdown]: La baisse maximale (*drawdown*) est la plus forte chute du capital entre un sommet et le creux qui suit, en pourcentage du sommet.

[^sharpe]: Le ratio de Sharpe divise le rendement moyen par sa variabilité : plus il est élevé, plus le rendement a été obtenu avec des variations faibles, donc avec peu de risque.
