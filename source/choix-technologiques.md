# Justification des choix technologiques et architecturaux

## Choix technologiques

### Python

Python est le langage du séminaire et celui de presque toutes les bibliothèques utiles au projet : communication avec le courtier, calculs sur des séries de prix, graphiques, appels aux modèles de langage. Les calculs reposent sur pandas, conçu pour manipuler des tableaux de données datées {cite:p}`mckinney2010`, et les images sur Matplotlib {cite:p}`hunter2007`.

### Interactive Brokers plutôt que MetaTrader 5

Le cahier des charges hésitait entre deux plateformes. Interactive Brokers a été retenu pour trois raisons :

- il offre un compte de démonstration gratuit avec accès aux fonds indiciels et aux actions américaines, et il fournit leur historique en bougies de 5 minutes depuis 2016 ;
- son interface de programmation est documentée {cite:p}`twsapi`, et la bibliothèque `ib_async` la rend simple à utiliser en Python, y compris sous Linux {cite:p}`ibasync` ;
- le module Python de MetaTrader 5 ne fonctionne que sous Windows, alors que le projet tourne sous Linux (WSL), et beaucoup de courtiers MetaTrader proposent surtout des devises et des contrats sur différence (CFD).

### Une base de données locale (SQLite)

Les bougies téléchargées sont rangées dans des fichiers SQLite sur le disque. Le courtier limite le nombre de demandes de données par minute : sans cette copie locale, chaque simulation demanderait des heures de téléchargement. La copie rend aussi les tests reproductibles, car tous les essais travaillent sur exactement les mêmes données, même sans connexion.

### Un modèle de langage local plutôt qu'un service en ligne

| Critère | Modèle local | Service en ligne |
|---|---|---|
| Données | restent sur l'ordinateur | envoyées à une entreprise |
| Coût d'un appel | nul (électricité mise à part) | payant à chaque appel |
| Version du modèle | fixe, notée au journal | peut changer sans prévenir |
| Puissance | limitée par la carte graphique | très élevée |

Une validation demande environ 2 000 appels, et chaque essai doit pouvoir être refait à l'identique : le modèle local l'emporte sur ces deux points, au prix d'une puissance moindre. Sur mon ordinateur actuel, avec 8 Go de mémoire graphique, on peut utiliser des modèles d'environ 7 à 9 milliards de paramètres compressés sur 4 bits {cite:p}`localllm2026`. Ce matériel sert aux premiers essais ; les vrais tests se feront sur un matériel plus puissant loué par l'école, qui permettra d'utiliser des modèles plus grands. Grâce à l'interface commune décrite ci-dessous, ce changement ne demandera aucune modification du code. Le modèle choisi devra aussi savoir lire des images, pour la version du décideur qui reçoit le graphique.

### LM Studio ou Ollama, avec l'interface d'OpenAI

LM Studio et Ollama servent un modèle local à travers la même interface que celle d'OpenAI {cite:p}`lmstudio`. Le code envoie donc une requête standard (le prompt, le message, éventuellement une image) et ne dépend d'aucun logiciel en particulier : changer de modèle revient à changer une ligne de configuration (`LLM_MODEL`).

### Telegram

L'API des robots Telegram {cite:p}`telegrambotapi` est gratuite et fonctionne par simples requêtes web. Elle permet de recevoir un message instantané sur le téléphone et de donner des commandes au robot (`/etat`, `/positions`, `/stop`) de n'importe où. Seul l'identifiant du propriétaire est accepté.

### Tests automatiques et Git

Le projet contient plus de 330 tests automatiques (pytest), lancés en moins d'une minute. Ils vérifient, par exemple, que le moteur ne regarde jamais le futur, que les images ne montrent aucune bougie postérieure au signal et qu'une réponse illisible du modèle aboutit à un refus. Git conserve l'historique de chaque modification ; après chaque enregistrement (*commit*), un petit script copie automatiquement le code dans le dossier du travail de maturité.

### Sphinx et MyST

Le rapport est écrit en Markdown (MyST) et compilé avec Sphinx, comme le demande le séminaire {cite:p}`sphinx,myst`. Le même texte donne un site web et un PDF ; la bibliographie est gérée avec BibTeX.

## Choix architecturaux

### Les règles dans le code, l'IA dans une liste fermée

Le modèle ne peut choisir qu'entre trois décisions et deux niveaux de risque. Tout le reste (taille, stop, objectif, limites de perte, arrêt d'urgence) est écrit dans le code. Ce choix a trois avantages : un modèle qui se trompe ne peut pas mettre le compte en danger ; chaque décision est vérifiable ; et l'on peut comparer exactement le même robot avec et sans IA, ce qui est la seule façon de mesurer l'apport de l'IA.

### Le code mène la boucle

Dans un agent de type ReAct, le modèle décide lui-même quels outils appeler et quand s'arrêter {cite:p}`yao2023`. Ici, c'est le code qui appelle les outils et qui prépare un contexte toujours construit de la même façon. Le comportement est ainsi reproductible et rapide, ce qui est indispensable pour rejouer des milliers de signaux. L'approche ReAct reste prévue pour l'agent « actualités », qui devra choisir lui-même ses recherches.

### Un modèle sans mémoire, un contexte reconstruit

Puisque le modèle ne garde rien d'un appel à l'autre, le code lui redonne à chaque fois toute la situation, y compris ses dernières décisions. Chaque appel est indépendant et entièrement noté dans un journal : on peut toujours retrouver ce que le modèle a vu et répondu.

### L'anonymisation contre les fuites

Les données montrées au modèle ne contiennent ni nom de titre, ni date, ni heure, ni prix absolu. Un modèle entraîné sur des textes d'actualité pourrait sinon reconnaître une période et « savoir » ce qui s'est passé ensuite.

### Un faux modèle pour les tests

Un faux modèle, qui donne une réponse fixée d'avance, permet de tester toute la chaîne (images, messages, lecture des réponses, journal) sans carte graphique et en quelques secondes. Le vrai modèle n'intervient qu'une fois cette chaîne vérifiée.

### Un seul point d'accroche dans le moteur

Le décideur se branche sur le moteur de simulation par un seul paramètre (`accept_signal`). Sans décideur, le moteur reste exactement le même : 18 simulations de contrôle ont donné les mêmes trades, un par un, avant et après l'ajout. La comparaison « avec IA » contre « sans IA » est donc équitable.
