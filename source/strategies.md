# Stratégies testées et protocole de test

## Le protocole : se protéger du hasard

Le danger principal d'un projet de trading n'est pas une erreur de programmation, mais l'illusion : à force d'essayer des variantes sur les mêmes données, on finit presque toujours par en trouver une qui aurait gagné par pur hasard {cite:p}`bailey2017`. Pour s'en protéger, le projet suit un protocole écrit dans le fichier `PROTOCOLE.md`, qui compte aujourd'hui 46 sections datées. Ses règles principales sont les suivantes.

1. **Tout est écrit avant le test.** La règle de la stratégie, ses paramètres, la période et les critères de réussite sont notés et datés avant le premier calcul.
2. **Les données sont coupées en trois.** Une période de *développement* sert à construire et à corriger ; une période de *validation* ne sert qu'une seule fois, pour un seul passage ; une période de *test final* reste « scellée »[^scelle] jusqu'à la toute fin.
3. **Aucune retouche après un résultat.** Une stratégie qui échoue est abandonnée ; on ne change pas un paramètre pour la « sauver ».
4. **Chaque essai est compté.** Le nombre d'idées testées est limité à dix, car chaque essai supplémentaire augmente la probabilité d'un succès dû au hasard.
5. **Les frais sont mesurés, pas supposés.** L'écart entre le prix d'achat et le prix de vente a été mesuré sur les données du courtier : 0,004 % pour QQQ, 0,003 % pour SPY et 0,030 % pour SMH. Les simulations utilisent 0,025 % par côté et vérifient que le résultat reste positif avec le double (0,05 %).

Le moteur de simulation lui-même a été contrôlé de deux façons. Sur des prix tirés au hasard, sans aucune régularité, il ne trouve aucun gain, ce qui montre qu'il ne « triche » pas en regardant le futur. Sur un marché artificiel dans lequel un avantage a été inséré volontairement, il retrouve cet avantage, ce qui montre qu'il sait le détecter quand il existe.

## Mesures obtenues jusqu'ici

Le tableau suivant résume les tests menés jusqu'au 16 décembre 2026. Les rendements sont nets de frais. Une stratégie n'est retenue que si elle remplit **tous** ses critères, fixés avant le test.

| Stratégie | Période (type) | Trades | Rendement net | Baisse max. | Facteur de profit | Verdict |
|---|---|---|---|---|---|---|
| 2. ORB, achats seulement, 13 actions | développement | 92 | –6,64 % | 7,81 % | 0,66 | échec |
| 3. Tendance (moyenne sur 200 jours), QQQ | validation 2023–2024 | 2 allers-retours | +67,7 % (contre +90,2 % sans stratégie) | 13,6 % | – | échec |
| 4. Tendance sur un panier d'ETF | validation 2011–2019 | 175 allers-retours | +128,2 % (contre +287,3 %) | 19,5 % | – | échec |
| 5B. ORB sur ETF, day trade | développement 2024–2025 | 491 | +6,23 % | 3,03 % | 1,24 | échec (1,24 < 1,3) |
| 5C. ORB sur ETF, swing de nuit | développement 2024–2025 | 487 | +9,67 % | 3,15 % | 1,27 | échec de peu |
| 5C. ORB sur ETF, swing de nuit | test long 2016–2024 | 3 491 | +3,40 % | 10,01 % | 1,01 | échec |
| 5C. idem, frais doublés | test long 2016–2024 | 647[^arret] | –9,23 % | – | 0,73 | échec |
| ORB sur 9 actions de l'IA | développement 2016–2020 | 237 | –9,41 % | 10,17 % | 0,65 | échec |
| Contrôle : 5B face au hasard[^controle] | développement 2016–2020 | 2 229 | –29,43 % | 29,97 % | 0,75 | pas mieux que le hasard (48 tirages battus sur 100) |
| Contrôle : 5C face au hasard[^controle] | développement 2016–2020 | 2 220 | –12,64 % | 15,54 % | 0,91 | pas mieux que le hasard (70 sur 100) |
| 6. Achat-conservation, part fixe de 7 % | test 2020–2026 | – | +18,7 % (2,5 %/an) | 8,0 % | – | réussite |
| 7. Part pilotée par la volatilité | test 2020–2026 | – | +20,0 % (2,7 %/an) | 4,0 % | – | réussite de justesse |
| Référence : 100 % investi | 2020–2026 | – | +266,0 % | 38,5 % | – | (référence) |

Trois autres idées de day trading (retour vers le prix moyen du jour, élan de fin de séance, dérive de nuit) ont été testées au développement ; aucune n'a rempli les critères. Le décideur IA n'a pas encore été mesuré avec un vrai modèle.

Ces chiffres montrent déjà un fait important : la stratégie de day trading étudiée ne gagne presque rien une fois les frais payés (facteur de profit de 1,01 sur huit ans). Le contrôle face au hasard va plus loin : sur 2016–2020, choisir le sens du trade (achat ou vente) à pile ou face donne à peu près le même résultat que la règle. La couleur de la première bougie n'apporte donc rien de démontré. Ce n'est pas propre à ce projet : la même règle, refaite par d'autres, ne gagne rien une fois les frais payés {cite:p}`krueger2026`, et presque tous les particuliers qui font du day trading perdent de l'argent {cite:p}`chague2020,barber2014`. Les deux seules stratégies retenues sont des stratégies de placement à long terme, qui investissent une petite part du capital ; elles limitent bien la baisse, mais rapportent peu.

## Ce qui reste à mesurer : le décideur IA

C'est ce test qui répondra à la problématique : l'IA améliore-t-elle, à risque égal, les décisions du robot ? Il est décrit dans la section 44 du protocole, écrite avant tout appel à un vrai modèle. Il se fera en trois étapes, toutes lancées à la main.

1. **Essai de format** sur 50 signaux au plus de la période de développement : il vérifie seulement que les réponses du modèle sont lisibles (au moins 95 %) et mesure la durée d'un appel.
2. **Test de fuite** : on montre au modèle 200 séances anonymisées et on lui demande de deviner l'année. S'il la trouve nettement plus souvent que le hasard, il « reconnaît » le passé et le test s'arrête.
3. **Un seul passage de validation**, de 2021 à fin 2024, sur environ 2 000 signaux.

Pour être retenu, le décideur devra notamment faire mieux, d'au moins 0,15 de facteur de profit, que les deux stratégies sans IA (« toujours day trade » et « toujours swing de nuit »), et mieux que 95 tirages sur 100 d'un décideur au hasard qui prend les mêmes proportions de décisions. Ce dernier contrôle vérifie que l'IA fait mieux que la chance, et pas seulement mieux que rien.

### Ce que les études publiées ont ajouté au protocole

Le 16 décembre 2026, avant tout appel à un vrai modèle, la lecture d'études et de répliques indépendantes a ajouté au protocole (section 46) un contrôle, des mesures et deux informations pour le modèle. **Aucune règle de la stratégie n'a été modifiée** : nos résultats de développement étant déjà connus, changer l'objectif ou ajouter des filtres reviendrait à s'adapter au passé.

- **Contrôle « sens au hasard ».** La même règle est simulée 100 fois avec un sens (achat ou vente) tiré au sort, au lieu de la couleur de la première bougie, comme le recommande une réplique de l'article d'origine {cite:p}`krueger2026`. Si la règle ne bat pas au moins 95 de ces tirages, la première bougie n'apporte rien de démontré. Résultat, le 16 décembre, sur le développement 2016–2020 : la règle bat 48 tirages sur 100 en day trade et 70 en swing de nuit, loin des 95 exigés (tableau ci-dessus). Le décideur IA ne pourra donc, au mieux, que trier des signaux qui n'ont pas d'avantage propre. Dans le même calcul, le trade médian est une perte d'un stop complet (–1 R), et les ventes à découvert gardées la nuit perdent nettement plus que les achats, ce qui va dans le sens de l'étude sur les rendements de nuit.
- **D'où vient le gain.** Chaque rapport donne maintenant le résultat médian d'un trade, la part du gain due aux dix meilleurs trades, le résultat par année et quatre cas séparés : achat ou vente, gardé la journée ou la nuit. Dans une réplique avec de vrais ordres, dix trades faisaient les deux tiers du gain {cite:p}`marx2026`. Et une grande part de la hausse des actions se fait pendant la nuit {cite:p}`lou2019` : un achat et une vente gardés la nuit ne se comportent donc pas de la même façon.
- **Deux informations sur l'ouverture du jour** sont données au modèle : l'écart entre la clôture de la veille et l'ouverture, et le volume de la première bougie comparé à d'habitude (chapitre {doc}`outils`). La cassure paie surtout les journées agitées et les titres anormalement actifs {cite:p}`zarattini2024,marx2026`, et l'élan du début de séance est plus fort les jours volatils et de gros volume {cite:p}`gao2018`. Deviner si la journée sera agitée, c'est justement ce qu'on demande au modèle.
- **Résultats par année** pour le décideur, car les stratégies fondées sur des modèles de langage se montrent souvent trop prudentes quand le marché monte et trop risquées quand il baisse {cite:p}`li2025finsaber`.
- **Test en direct.** La preuve la plus forte sera un essai sur le compte de démonstration, où chaque décision est notée avant que son résultat existe : l'anonymisation réduit le risque que le modèle se souvienne du passé, sans le supprimer.

[^scelle]: Une période « scellée » n'est utilisée qu'une seule fois, à la toute fin, pour mesurer la stratégie retenue. Comme personne ne l'a regardée pendant le développement, son résultat donne une idée honnête de ce que la stratégie ferait sur des données nouvelles.

[^controle]: Calcul du 16 décembre 2026 (`controle_hasard_orb.py`, section 47 du protocole) : sans arrêt d'urgence, pour que la comparaison aille jusqu'au bout, et avec des frais doublés (0,05 % par côté). La règle et les 100 tirages au hasard paient les mêmes frais, si bien que la comparaison reste valable.

[^arret]: Avec des frais doublés, l'arrêt d'urgence s'est déclenché dès octobre 2017 ; le robot a alors cessé de trader, d'où le petit nombre de trades.
