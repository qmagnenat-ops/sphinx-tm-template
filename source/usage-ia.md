# Utilisation de l'IA dans ce travail

L'IA joue deux rôles très différents dans ce travail. Elle est d'abord un **composant de l'agent** : le modèle de langage local qui décide à chaque signal, décrit dans les chapitres précédents. Elle a aussi été un **assistant** pour réaliser le projet et rédiger ce rapport. Ce chapitre décrit ce second usage, que le séminaire encourage, et la manière dont je l'ai encadré.

## L'outil utilisé

J'ai travaillé avec Claude, l'assistant d'IA de l'entreprise Anthropic {cite:p}`claude`, relié aux dossiers du projet sur mon ordinateur. Il pouvait donc lire et modifier les fichiers, lancer les tests et me montrer les résultats. Les exercices du séminaire, sous forme de laboratoires, m'ont d'abord appris à construire de petits agents (prompt système, outils, mémoire, boucle) avant de les appliquer à ce projet.

## Pour le projet informatique

- **Écriture du code.** La plus grande partie du code a été écrite par Claude, à partir de mes demandes et de mes décisions : le choix du day trading, celui de la stratégie de cassure, le système à plusieurs stratégies, le décideur qui choisit à chaque signal, les conseils de risque dans le prompt, les messages Telegram à chaque ordre et la commande `/positions`. Pour chaque ajout, j'ai lancé les tests et les commandes, j'ai lu les résultats et j'ai demandé des corrections.
- **Méthode de test.** Claude m'a proposé le protocole contre le surapprentissage et en a rédigé les sections. Les décisions importantes, en particulier celles qu'on ne peut pas annuler (utiliser une période de test qui ne sert qu'une fois), ont toujours été prises par moi.
- **Recherche et explications.** L'IA m'a aidé à trouver les modèles locaux adaptés à ma carte graphique, à suivre la décision de taux de la Réserve fédérale américaine du 9 décembre 2026 et à comprendre des notions de bourse, de programmation et de Sphinx.

L'IA s'est aussi trompée, et c'est en relisant que ces erreurs ont été trouvées. Trois exemples :

- la première version des images montrait au modèle des bougies **postérieures** au signal, donc une partie du futur ; l'erreur a été repérée en relisant le format et corrigée avant tout essai avec un vrai modèle ;
- le résumé d'une vidéo avait été attribué à la mauvaise vidéo ; il a été retiré du journal ;
- un premier système, qui choisissait la stratégie une seule fois le matin, ne correspondait pas à ce que je voulais ; il a été remplacé par le décideur qui choisit à chaque signal.

## Pour le rapport écrit

Un premier jet de ce rapport a été rédigé par Claude, à partir de mon journal de travail, des procès-verbaux d'entretien, du protocole et de mes décisions. Je l'ai relu, corrigé et complété. L'IA a aussi servi à vérifier l'orthographe et la grammaire. Chaque source de la bibliographie a été recherchée et vérifiée : titres et dates des vidéos relevés sur leur page, articles scientifiques retrouvés sur SSRN et arXiv.

## Mes règles d'usage

1. **Je prends les décisions.** L'IA propose, explique et exécute ; les choix du projet et toutes les décisions irréversibles restent les miens.
2. **Tout code est vérifié.** Aucun code n'est gardé sans tests automatiques qui passent et sans essai réel lorsque c'est possible.
3. **Je dois pouvoir tout expliquer.** Le projet contient une « carte du code » (`CARTE_DU_CODE.md`) qui donne le rôle de chaque fichier et un ordre de lecture ; je l'utilise pour apprendre le code avant la remise.
4. **Chaque usage est noté.** Le journal de travail prévoit une rubrique « Usage de l'IA » pour noter l'aide reçue pendant la séance.
5. **Aucun secret n'est confié à l'IA.** Les mots de passe et les jetons restent dans un fichier local qui n'est jamais affiché.

## Réflexion

L'IA m'a permis de construire un projet bien plus grand que ce que j'aurais pu écrire seul en quelques mois. Le risque est de ne plus comprendre ce que l'on a construit, ou de croire trop vite un résultat présenté avec assurance. Le protocole de test, les tests automatiques et la relecture servent justement à cela : ils protègent autant contre mes propres erreurs que contre celles de l'IA.
