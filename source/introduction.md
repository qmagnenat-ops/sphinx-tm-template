# Introduction

## Présentation du projet

Wall-E Street est un agent d'intelligence artificielle qui pratique le *day trading* sur un compte de simulation. Il observe trois fonds indiciels cotés[^etf] américains (QQQ, SPY et SMH), repère des occasions d'achat ou de vente à l'aide d'une stratégie à règles fixes, puis demande à un modèle de langage[^llm] exécuté sur l'ordinateur ce qu'il faut faire de chaque occasion : la saisir pour la journée, la garder plusieurs jours ou la refuser. Tout ce qui touche à la sécurité du compte (taille des positions, limites de perte, arrêt d'urgence) reste dans le code et échappe au modèle. L'agent travaille sur un compte de démonstration du courtier Interactive Brokers : aucun argent réel n'est engagé[^paper].

Le projet a deux faces. La première est un robot qui tourne chaque soir, met ses données à jour et rend compte de ses décisions sur Telegram. La seconde est un laboratoire de test, qui rejoue plusieurs années de marché, bougie de 5 minutes par bougie de 5 minutes, pour mesurer si une stratégie ou une IA apporte réellement quelque chose.

## Problématique

> **Un modèle de langage exécuté en local peut-il améliorer, à risque égal, les décisions d'un robot de day trading sur des ETF du secteur de l'IA ?**

Le chapitre {doc}`cahier-des-charges` explique cette question, et pourquoi elle remplace la problématique de départ (« faire mieux que le S&P 500 »).

## Intérêt du projet et solutions existantes

Des robots de trading existent depuis longtemps : les plateformes grand public permettent d'automatiser des règles simples, et des études publiées décrivent des stratégies de day trading précises, comme la cassure de la première bougie de la séance {cite:p}`zarattini2023,zarattini2024`. Les modèles de langage ouvrent une possibilité nouvelle : leur confier une partie du jugement, par exemple la lecture d'un graphique ou le choix du moment.

Les études plus récentes invitent pourtant à la prudence. Refaite par d'autres sur de nouvelles données, la cassure de la première bougie retrouve le gain annoncé avant frais, mais plus rien après frais {cite:p}`krueger2026` ; une autre réplique, dont les règles avaient été écrites à l'avance, a réussi en développement puis échoué sur les années mises de côté {cite:p}`marx2026`. Du côté des modèles de langage, les avantages annoncés fondent quand on les teste sur vingt ans et plus de cent titres {cite:p}`li2025finsaber`, et un modèle peut « se souvenir » de l'évolution réelle des cours qu'il a lue pendant son entraînement, ce qui fausse les tests sur le passé[^memoire] {cite:p}`li2026fincad`. Plus largement, très peu de particuliers gagnent de l'argent en day trading : au Brésil, 97 % de ceux qui l'ont pratiqué plus de 300 jours ont perdu de l'argent {cite:p}`chague2020`, et à Taïwan, moins de 1 % des day traders battent le marché de façon répétée, d'une année à l'autre {cite:p}`barber2014`. Ce projet reprend ces leçons : il mesure les frais, écrit ses tests à l'avance et cache au modèle le nom du titre et la date (chapitre {doc}`strategies`).

L'intérêt de ce travail ne réside pas dans la promesse de gains. Il tient à deux questions concrètes : comment construire un agent IA qui agit sur un marché sans pouvoir mettre le compte en danger, et comment mesurer honnêtement si l'IA améliore les décisions. La seconde question est difficile : en finance, il est très facile de trouver par hasard une stratégie qui aurait gagné dans le passé et qui échoue ensuite {cite:p}`bailey2017`. Une grande partie du projet consiste donc à se protéger contre cette illusion.

## Aperçu des technologies utilisées

Le projet est écrit en Python. Il utilise la bibliothèque `ib_async` pour communiquer avec Interactive Brokers {cite:p}`ibasync`, pandas pour les calculs sur les données {cite:p}`mckinney2010`, Matplotlib pour les graphiques {cite:p}`hunter2007` et SQLite pour conserver les données sur le disque. Les messages passent par l'API des robots Telegram {cite:p}`telegrambotapi`. Le modèle de langage tourne en local, servi par LM Studio ou Ollama au travers d'une interface compatible avec celle d'OpenAI {cite:p}`lmstudio`. Le code est vérifié par plus de 330 tests automatiques (pytest) et suivi avec Git. Le présent rapport est rédigé avec Sphinx et MyST {cite:p}`sphinx,myst`. Le chapitre {doc}`choix-technologiques` justifie ces choix.

En plus de ces bibliothèques, le projet repose sur des outils construits spécialement pour l'agent. Chacun est un fichier Python du projet :

| Outil | Fichier | Rôle |
|---|---|---|
| Connexion sûre | `connection.py` | Se connecte au courtier et refuse tout port ou compte qui n'est pas celui de la démonstration. |
| Données de marché | `data.py`, `download_5m_etf.py` | Télécharge les bougies de 5 minutes et journalières, et vérifie qu'elles sont complètes et récentes. |
| Moteur de simulation | `orb_etf.py` | Rejoue le passé bougie par bougie, sans jamais voir le futur ; contient aussi les règles de risque de la stratégie (0,5 % du capital par trade, 3 positions, arrêt d'urgence). |
| Garde-fous des ordres | `orders.py`, `risk.py` | Vérifient chaque ordre avant son envoi : compte de démonstration, fichier d'arrêt, pas de doublon, limites de taille et de perte[^risk]. |
| Générateur d'images | `images_bougies.py` | Dessine la séance jusqu'au signal, sans nom de titre, sans date et sans prix. |
| Décideur IA | `decideur.py` | Prépare le contexte de chaque signal et lit la réponse du modèle. |
| Client du modèle | `llm.py` | Envoie le prompt et le message au modèle local, et note chaque appel dans un journal. |
| Messages et commandes | `notifier.py`, `order_notify.py` | Envoient un message Telegram à chaque ordre, avec sa raison, et reçoivent les commandes `/etat`, `/positions` et `/stop`. |
| Robot du soir | `main.py` | Met les données à jour chaque soir et envoie le résumé. |
| Tests automatiques | dossier `tests/` | Plus de 330 vérifications, par exemple qu'aucune image ne montre une bougie postérieure au signal. |

Le chapitre {doc}`agent` montre comment ces outils s'assemblent, et le chapitre {doc}`outils` documente ceux que le modèle utilise.

## Configuration matérielle requise

- Un ordinateur sous Windows avec le sous-système Linux (WSL, Ubuntu), où tourne le code.
- Le programme IB Gateway d'Interactive Brokers, connecté à un compte de démonstration.
- Pour le modèle de langage : une carte graphique avec assez de mémoire pour le modèle choisi. Les premiers essais se font en local sur mon ordinateur personnel (carte RTX 3060 Ti de 8 Go, 32 Go de mémoire vive) ; les vrais tests se feront sur un matériel plus puissant (voir le chapitre {doc}`choix-technologiques`).
- Un compte Telegram, pour recevoir les messages du robot et lui envoyer des commandes.

## Connaissances requises

Pour **utiliser** l'agent, il suffit de savoir ouvrir un terminal et lancer une commande. Pour **comprendre son fonctionnement**, il faut des bases en programmation Python et quelques notions de bourse (action, fonds indiciel, bougie, stop de protection), qui sont expliquées au fil du rapport, souvent en note de bas de page. J'ai moi-même acquis ces bases grâce aux vidéos conseillées par l'enseignant {cite:p}`hewitt2021,percoco2026,kasper2025,tradinglab2026` et à un cours d'analyse technique {cite:p}`tradingchannel2021`.

## État du travail à la version intermédiaire

À ce stade, les données de marché, le moteur de simulation, sept stratégies testées selon un protocole écrit d'avance, le robot quotidien avec Telegram et le code complet du décideur IA sont en place. Le décideur a été vérifié avec un faux modèle. La prochaine étape est de l'essayer avec un vrai modèle, d'abord en local sur mon ordinateur personnel, puis, pour les vrais tests, sur un matériel plus puissant. La conclusion et l'évaluation de l'agent ne font pas partie de cette version intermédiaire.

## Structure du rapport

Le chapitre {doc}`cahier-des-charges` présente le problème, la motivation et le cahier des charges. Le chapitre {doc}`agent` décrit le fonctionnement de l'agent, ses composants et son architecture. Le chapitre {doc}`strategies` présente les stratégies testées, le protocole de test et les mesures obtenues jusqu'ici. Le chapitre {doc}`choix-technologiques` justifie les choix techniques, et le chapitre {doc}`outils` documente les outils que le code met à la disposition du modèle. Le chapitre {doc}`usage-ia` décrit comment l'IA a été utilisée pour réaliser le projet et rédiger ce rapport.

[^etf]: Un fonds indiciel coté, ou ETF (*exchange-traded fund*), est un fonds qui suit un indice et s'échange en bourse comme une action. QQQ suit les 100 plus grandes entreprises non financières du Nasdaq, SPY l'indice S&P 500 et SMH un indice d'entreprises de semi-conducteurs.

[^llm]: Un modèle de langage (LLM, *large language model*) est un programme d'IA entraîné sur de très grandes quantités de texte, capable de comprendre une consigne et d'y répondre par écrit. Certains modèles savent aussi lire des images.

[^risk]: `risk.py` contient les règles de sécurité des premières stratégies testées sur des actions (par exemple 1 % du capital risqué par trade au plus) ; celles de la stratégie actuelle sont dans le moteur `orb_etf.py`.

[^memoire]: Les chercheurs parlent de biais d'anticipation (*look-ahead bias*) : pour « réussir » un test sur le passé, le modèle n'a pas besoin de prévoir l'avenir, il lui suffit de se souvenir de ce qui s'est passé.

[^paper]: Le compte de démonstration (*paper trading*) reproduit le fonctionnement d'un vrai compte, avec de l'argent fictif.
