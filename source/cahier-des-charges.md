# Description du problème et motivation

## Le problème

Les marchés financiers produisent à chaque instant une quantité d'informations (prix, volumes, annonces des banques centrales, actualités) qu'un humain ne peut pas suivre en continu. Des programmes de trading automatiques existent, mais ils soulèvent deux questions.

- Une stratégie qui semble gagnante sur le papier l'est-elle vraiment, ou est-ce un résultat dû au hasard ou à un réglage trop fin des paramètres sur les données passées ? Ce piège s'appelle le *surapprentissage*[^surapprentissage].
- Une intelligence artificielle peut-elle aider un robot de trading à prendre de meilleures décisions, et comment le mesurer honnêtement ?

Ce travail cherche à répondre à ces deux questions en construisant un agent de trading réel, testé sans argent réel.

## Motivation

Je m'intéresse à la bourse et au fonctionnement des banques, et je pense peut-être m'orienter plus tard vers la finance. Les agents IA m'intéressent aussi : ce sont des programmes qui perçoivent leur environnement, décident et agissent, avec un modèle de langage comme composant. Le trading réunit les deux sujets, avec un avantage décisif pour un travail de maturité : le résultat se mesure en chiffres, donc on ne peut pas se raconter d'histoires, du moins si le test est mené correctement.

Je veux aussi comprendre pourquoi tant de stratégies « miracles » présentées dans de nombreuses vidéos échouent une fois appliquées en conditions réelles. Je préfère un résultat négatif, mais honnête et bien démontré, à un résultat flatteur dont je ne serais pas sûr.

## Cahier des charges initial

### Tâche à automatiser

Au départ, le projet prévoyait un agent de trading composé de **deux agents IA** :

- un agent « actualités » qui lit les nouvelles économiques et en tire un sentiment (positif ou négatif), avec un modèle de langage puissant ;
- un agent « analyse technique » qui étudie les graphiques de prix, avec un modèle plus léger.

Leurs avis devaient guider un robot qui passe des ordres sur un compte de démonstration, et dont le résultat serait comparé à celui de l'indice S&P 500 (fonds SPY).

### Exigences

1. **Un robot fonctionnel.** Le programme se connecte à un compte de démonstration (MetaTrader 5 ou Interactive Brokers), lit les prix du marché, repère des occasions selon une stratégie définie et passe les ordres automatiquement.
2. **Une stratégie claire et expliquée.** La stratégie doit pouvoir être décrite en quelques phrases et testée sur des données historiques (*backtest*[^backtest]).
3. **Une gestion du risque stricte.** Chaque position est limitée en taille, avec un stop de protection[^stop], une limite de perte journalière et un arrêt d'urgence. Ces règles sont écrites dans le code et ne sont pas laissées à l'IA.
4. **Une partie « agent IA ».** Les deux agents décrits ci-dessus conseillent le robot, sans jamais décider de la taille des positions, des stops ou de l'arrêt d'urgence.
5. **Un suivi à distance.** Un robot Telegram envoie un résumé et permet d'arrêter le système à tout moment.
6. **Un suivi du travail.** Un journal de travail, des procès-verbaux d'entretien avec les tuteurs et un rapport écrit.

### Technologies prévues

Python, une interface de programmation de courtier (MetaTrader 5 ou Interactive Brokers), des données historiques pour le backtest, un ou deux modèles de langage et l'API des robots Telegram.

## Critères de réussite et indicateurs de performance

Les critères sont fixés par écrit **avant** chaque test, dans un protocole (voir le chapitre {doc}`strategies`). Une stratégie n'est retenue que si elle remplit toutes les conditions suivantes :

- un gain net positif, frais compris, sur au moins 30 trades ;
- une baisse maximale du capital (*drawdown*[^drawdown]) inférieure à 10 % ;
- un facteur de profit supérieur à 1,3 (défini ci-dessous) ;
- un résultat encore positif lorsque les frais de transaction sont doublés.

Le facteur de profit compare ce que rapportent les trades gagnants à ce que coûtent les trades perdants :

```{math}
\text{facteur de profit} = \frac{\text{somme des gains des trades gagnants}}{\text{somme des pertes des trades perdants}}
```

Au-dessus de 1, la stratégie gagne plus qu'elle ne perd ; le seuil de 1,3 laisse une marge pour les frais imprévus.

Pour la partie IA, il faut en plus que l'agent avec IA fasse mieux que les mêmes règles sans IA (facteur de profit supérieur d'au moins 0,15) et mieux que 95 tirages sur 100 d'un « décideur au hasard ». Ce contrôle vérifie que l'IA apporte plus que la chance.

## Souveraineté numérique et gestion des données

Pour l'instant, tout le système tourne **en local**, sur mon ordinateur personnel : le code, les données de marché et le modèle de langage. Aucune donnée n'est envoyée à un service d'IA en ligne pendant le fonctionnement de l'agent. Les seules communications avec l'extérieur sont celles qui sont nécessaires : le courtier (données et ordres sur le compte de démonstration) et Telegram (messages au propriétaire). Les données de marché sont conservées dans des fichiers SQLite sur le disque, hors du dépôt Git.

Pour les vrais tests, le modèle tournera sur un matériel plus puissant, que l'école prévoit de louer. Le principe restera le même : un modèle installé et contrôlé par nous, et non un service d'IA en ligne. Le lieu exact (ordinateur de l'école ou serveur loué) sera précisé dans la version finale.

## Risques de sécurité et de confidentialité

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

## Évolution depuis le cahier des charges initial

Le projet a évolué au fil des tests, sans que le but change :

- **Interactive Brokers plutôt que MetaTrader 5**, pour les raisons données au chapitre {doc}`choix-technologiques`.
- **L'agent « actualités » ne peut pas être testé sur le passé.** On ne dispose pas d'une archive de nouvelles datée à la minute près, et un modèle de langage connaît souvent déjà les événements passés. Il sera donc mesuré seulement en direct, sur le compte de démonstration. En attendant, la décision de taux de la Réserve fédérale américaine du 9 décembre 2026 a servi d'exercice d'observation : des scénarios ont été préparés à l'avance, notamment à partir d'une analyse vidéo {cite:p}`swissquote2026`, puis comparés au résultat, sans aucun trade.
- **L'agent « analyse technique » est devenu un décideur.** À chaque occasion, il regarde le graphique de la séance et choisit de refuser le trade, de le faire pour la journée ou de le garder plusieurs jours, avec un risque normal ou réduit (chapitre {doc}`agent`).
- **Plusieurs stratégies ont été testées**, et la plupart ont échoué aux critères. Ces échecs font partie des résultats (chapitre {doc}`strategies`).

## Ce que ce travail ne prétend pas faire

Il ne prétend pas trouver une méthode pour s'enrichir en bourse. Il vise à construire un outil, à le tester avec rigueur et à rapporter ce que les chiffres montrent, qu'ils soient bons ou mauvais.

[^surapprentissage]: Le surapprentissage (*overfitting*) consiste à ajuster une stratégie si finement aux données passées qu'elle « apprend » leur bruit au lieu d'une vraie régularité ; elle échoue alors sur de nouvelles données. Bailey et ses coauteurs montrent qu'en essayant beaucoup de variantes, on finit presque toujours par en trouver une qui aurait gagné par hasard {cite:p}`bailey2017`.

[^backtest]: Un *backtest* est une simulation d'une stratégie sur des données passées : on rejoue l'historique comme si le robot avait tourné à l'époque, sans lui laisser voir le futur.

[^stop]: Un stop de protection est un ordre qui ferme automatiquement une position si le prix va trop loin dans le mauvais sens, ce qui limite la perte d'un trade.

[^drawdown]: La baisse maximale (*drawdown*) est la plus forte chute du capital entre un sommet et le creux qui suit, en pourcentage du sommet.
