# Fonctionnement de l'agent IA

## Qu'est-ce qu'un agent IA ?

Un agent IA est un programme qui **perçoit** son environnement, **décide** et **agit**, en recommençant tant que sa tâche n'est pas terminée. Dans les agents construits autour d'un modèle de langage, on distingue habituellement cinq composants :

1. **le modèle**, qui lit une consigne et produit une réponse ;
2. **le prompt système**[^prompt], qui fixe son rôle et ses règles ;
3. **les outils**, c'est-à-dire des fonctions qui lui donnent accès au monde extérieur (données, calculs, actions) ;
4. **la mémoire**, ce dont l'agent se souvient d'une étape à l'autre ;
5. **la boucle**, qui enchaîne perception, décision et action.

Dans l'approche ReAct, le modèle alterne lui-même raisonnement et appels d'outils jusqu'à obtenir une réponse {cite:p}`yao2023`. Wall-E Street suit une approche plus encadrée : c'est le code qui mène la boucle, qui appelle les outils et qui prépare tout le contexte, puis le modèle répond par une décision choisie dans une liste fermée. Ce choix est justifié au chapitre {doc}`choix-technologiques`.

## Vue d'ensemble de l'architecture

```{figure} figures/architecture.png
:name: fig-architecture
:width: 100%

Architecture de Wall-E Street. À gauche, la perception (données du courtier et nouvelles) ; au centre, la décision (règles de la stratégie, décideur IA et modèle de langage local) ; à droite, l'action, toujours filtrée par les garde-fous du code.
```

Le tableau suivant relie les cinq composants d'un agent aux fichiers du projet.

| Composant | Dans Wall-E Street | Fichiers |
|---|---|---|
| Modèle | Modèle de langage local, servi par LM Studio ou Ollama | `llm.py` |
| Prompt système | Rôle du décideur, explication des stratégies et des niveaux de risque, format de réponse | `prompts/decideur_signal.txt` |
| Outils | Image et tableau de la séance, indicateurs du titre, résumé des positions, ordres, Telegram | `images_bougies.py`, `decideur.py`, `orders.py`, `order_notify.py`, `notifier.py` |
| Mémoire | Les cinq dernières décisions, gardées par le code et redonnées au modèle à chaque appel ; journal de tous les appels | `decideur.py`, `llm.py` |
| Boucle | Le moteur, qui avance bougie de 5 minutes par bougie de 5 minutes | `orb_etf.py` |

## La stratégie de base : la cassure de la première bougie

L'agent ne cherche pas lui-même ses occasions : elles viennent d'une stratégie à règles fixes, la **cassure de la fourchette d'ouverture** (*opening range breakout*, ORB), étudiée notamment par Zarattini, Barbon et Aziz {cite:p}`zarattini2023,zarattini2024`. Ses règles, appliquées à QQQ, SPY et SMH, sont les suivantes (heures de New York) :

1. La première bougie de 5 minutes de la séance (9 h 30 – 9 h 35) donne la direction : si elle est montante, on ne cherche que des achats ; si elle est descendante, que des ventes à découvert[^decouvert].
2. Entre 9 h 45 et 10 h 30, dès qu'une bougie **clôture** au-dessus du plus haut de la première bougie (achat) ou au-dessous de son plus bas (vente), un **signal** apparaît.
3. L'entrée se fait à l'ouverture de la bougie suivante. Le stop de protection est placé de l'autre côté de la première bougie ; la distance entre l'entrée et le stop vaut « 1 R »[^R]. L'objectif est placé à 3 R.
4. La taille de la position est calculée pour ne risquer que 0,5 % du capital si le stop est touché.

Deux variantes de sortie existent. En **day trade** (variante B), toute position encore ouverte est fermée à 15 h 55. En **swing de nuit** (variante C), la position peut rester ouverte jusqu'à cinq séances ; dès le deuxième jour, elle est fermée dès que le cours couvre les frais.

## Le décideur IA : le chemin d'un signal

À chaque signal, le décideur demande au modèle de langage ce qu'il faut en faire. La {numref}`fig-chemin` montre les étapes.

```{figure} figures/chemin_signal.png
:name: fig-chemin
:width: 100%

Le chemin d'un signal, de la bougie clôturée jusqu'à l'ordre et au message Telegram.
```

Le modèle a trois décisions possibles et deux niveaux de risque :

| Décision | Effet |
|---|---|
| `day_trade` | La position est prise et fermée au plus tard à 15 h 55. |
| `swing_nuit` | La position est prise et peut rester ouverte jusqu'à cinq séances. |
| `refuser` | Le signal est ignoré ; ce titre ne donne plus de signal ce jour-là. |
| risque `normal` | 0,5 % du capital risqué, le maximum permis. |
| risque `reduit` | 0,25 % du capital risqué. |

Le modèle peut donc **réduire** le risque, mais jamais l'augmenter. Une réponse illisible ou hors de la liste vaut un refus, et un niveau de risque illisible vaut « réduit ».

### Ce que le modèle reçoit

Le message ci-dessous a réellement été envoyé lors d'un essai de branchement, le 14 décembre 2026, pour un signal tiré au hasard dans les données de 2016 à 2020. L'essai utilisait un faux modèle, qui répond toujours la même chose. Le titre, la date et les prix sont cachés : seuls des écarts en pourcentage sont donnés[^anonymisation].

```{figure} figures/signal_exemple.png
:name: fig-signal
:width: 85%

Image jointe au message : la séance jusqu'à la bougie du signal (surlignée), avec la moyenne des 20 dernières bougies, le prix moyen pondéré par les volumes (VWAP)[^vwap] et les bornes de la première bougie.
```

```text
Signal du moment :
Signal de vente : la bougie n° 6 a clôturé au-dessous du bas de la 1re bougie.
Valeurs en % d'écart au prix d'ouverture du jour ; volume relatif à la moyenne des bougies montrées.
bougie | ouverture | haut | bas | clôture | moyenne 20 bougies | VWAP | volume
1 | +0.000 | +0.007 | -0.124 | -0.055 | -0.197 | -0.057 | 1.73
2 | -0.055 | -0.021 | -0.097 | -0.076 | -0.183 | -0.060 | 0.80
3 | -0.076 | -0.003 | -0.086 | -0.031 | -0.170 | -0.055 | 0.75
4 | -0.031 | -0.010 | -0.093 | -0.052 | -0.159 | -0.054 | 0.92
5 | -0.048 | -0.024 | -0.110 | -0.103 | -0.151 | -0.058 | 0.69
6 | -0.100 | -0.090 | -0.245 | -0.245 | -0.150 | -0.083 | 1.12

Une image du même graphique est jointe (mêmes valeurs que le tableau).

Situation du titre avant cette séance (calculée sur les séances précédentes) :
- Écart du dernier cours de clôture à sa moyenne sur 200 séances (%) : +4.79
- Écart du dernier cours de clôture à sa moyenne sur 20 séances (%) : +1.33
- Variation de la dernière séance (%) : -0.24
- Variation sur les 5 dernières séances (%) : +0.41
- Variation sur les 20 dernières séances (%) : +2.82
- Volatilité sur 20 séances, annualisée (%) : +10.53
- Volatilité sur 20 séances divisée par celle sur 100 séances (plus de 1 = plus agité que d'habitude) : +0.59
- Écart moyen entre la clôture et l'ouverture suivante, sur 20 séances, en valeur absolue (%) : +0.32
- Amplitude moyenne d'une séance (plus haut moins plus bas), sur 20 séances (%) : +0.72

Positions ouvertes en ce moment :
Aucune position ouverte.

Tes 5 dernières décisions (rappel, car tu n'as pas de mémoire), de la plus récente à la plus ancienne :
- il y a 1 décision(s) : refuser, risque reduit (faux modèle)
- il y a 2 décision(s) : refuser, risque reduit (faux modèle)

Décide pour ce signal. Réponds seulement par le JSON demandé.
```

Depuis le 16 décembre (section 46 du protocole), le message contient une partie de plus, placée après les indicateurs. Voici un exemple, tiré d'une démonstration avec le faux modèle, pour un autre signal de mars 2019 :

```text
Ouverture de la séance du signal (connue dès la fin de la 1re bougie) :
- Écart entre la clôture de la séance précédente et l'ouverture d'aujourd'hui (%) : -0.31
- Volume de la 1re bougie d'aujourd'hui divisé par sa moyenne sur les 14 séances précédentes (1 = normal) : 1.36
```

Le prompt système (version 2) rappelle aussi au modèle deux faits publiés, sans lui imposer de règle : la cassure de l'ouverture gagne surtout les journées agitées, et une grande partie de la hausse des actions s'est faite pendant la nuit, ce qui joue contre une vente à découvert gardée la nuit.

La réponse attendue est un objet JSON[^json] sur une ligne, par exemple :

```json
{"decision": "day_trade", "risque": "reduit", "raison": "cassure nette, mais la tendance de fond est haussière"}
```

### La mémoire est gardée par le code

Un modèle de langage ne se souvient de rien d'une demande à l'autre. Chaque appel doit donc contenir **tout** ce que le modèle doit savoir : le prompt système, toujours le même, et un message qui décrit la situation complète, y compris les cinq dernières décisions. La fonction `ask` de `llm.py` réalise un appel complet et indépendant, puis le note dans un journal (extrait simplifié) :

```python
def ask(client, prompt_name, message, image=None, journal=JOURNAL, key=None, prompt_dir=PROMPT_DIR):
    """UN appel complet et indépendant : prompt système + message avec tout le contexte."""
    system, digest = load_prompt(prompt_name, prompt_dir)
    started = time.perf_counter()
    error = None
    try:
        answer = client.complete(system, message, image)
    except Exception as exc:
        answer, error = "", f"{type(exc).__name__}: {exc}"   # erreur => réponse vide => refus
    # ... chaque appel est ajouté au journal : heure, modèle, empreinte du prompt,
    #     message, réponse, durée, et la clé (vrai titre, vraie date), jamais envoyée au modèle
    return answer
```

L'empreinte du prompt (`digest`) est un code calculé à partir de son texte. Elle prouve, dans le journal, que le prompt n'a pas été modifié entre deux essais.

### Le branchement dans le moteur

Le moteur de simulation (`orb_etf.py`) appelle le décideur au moment exact où un signal naît, à la clôture de la bougie, avant de connaître la suite. Le décideur renvoie `False` (refus) ou un couple (stratégie, facteur de risque). Extrait simplifié :

```python
answer = accept_signal(symbol, day, t, meta["dir"], summary)
if answer is True:
    pass                                   # règles du moteur, sans changement
elif (isinstance(answer, tuple) and len(answer) == 2 and answer[0] in MODES
      and isinstance(answer[1], (int, float)) and 0.0 < answer[1] <= 1.0):
    swing = answer[0] == "swing_nuit"
    factor, breakeven = float(answer[1]), swing
else:                                      # refusé, ou réponse invalide
    meta["done"] = True
    accepted = False
```

Le facteur de risque ne peut être compris qu'entre 0 et 1 : même un décideur défaillant ne peut pas augmenter la taille d'une position. Sans décideur, le moteur donne exactement les mêmes trades qu'avant son ajout. Cette propriété a été vérifiée sur 18 simulations de marchés aléatoires, trade par trade.

## Les garde-fous

| Règle | Valeur | Où elle est appliquée |
|---|---|---|
| Risque par trade | 0,5 % du capital au plus (0,25 % si le modèle choisit « réduit ») | moteur |
| Taille d'une position | 20 % du capital au plus | moteur |
| Positions simultanées | 3 au plus | moteur |
| Perte sur une journée | 2 % au plus, puis plus aucun trade ce jour-là | moteur |
| Arrêt d'urgence | après une baisse de 10 % depuis le plus haut, le robot s'arrête | moteur |
| Compte | compte de démonstration seulement (port et numéro de compte vérifiés) | `orders.py`, `connection.py` |
| Envoi d'ordres | désactivé par défaut ; il faut `LIVE_PAPER=1` et l'absence du fichier `STOP.txt` | `orders.py` |

Aucune de ces règles ne passe par le modèle de langage.

## Le robot quotidien et Telegram

Chaque soir, après la clôture américaine, un script met à jour les données et envoie un résumé sur Telegram. Ce robot suit aujourd'hui, en mode virtuel (`DRY_RUN`), une stratégie de tendance sur QQQ : il n'envoie aucun ordre réel. Cette stratégie a échoué à sa validation (chapitre {doc}`strategies`) ; elle sert ici à faire tourner toute la chaîne en conditions réelles (données, décision, journal, messages), pas à gagner.

Le robot écoute aussi trois commandes, acceptées uniquement depuis le compte Telegram du propriétaire :

| Commande | Réponse |
|---|---|
| `/etat` | Résumé de la situation : cours, moyenne sur 200 jours, décision, suivi virtuel |
| `/positions` | Positions ouvertes sur le compte de démonstration (lues en lecture seule chez le courtier) et position virtuelle du robot |
| `/stop` | Arrêt d'urgence : crée le fichier `STOP.txt`, qui bloque tout nouvel ordre |

Enfin, **chaque ordre** passé sur le compte de démonstration envoie un message avec ses détails (titre, quantité, type d'ordre, prix du stop, identifiant, stratégie, heure), puis un second message avec son état chez le courtier. Ce mécanisme ne dépend d'aucune stratégie : le courtier est « enveloppé » par une classe qui ajoute le message à chaque ordre.

```python
class NotifyingBroker:
    """Enveloppe n'importe quel courtier : même comportement, plus un message à chaque ordre."""

    def place_moo(self, symbol: str, action: str, quantity: int) -> str:
        order_id = self.inner.place_moo(symbol, action, quantity)     # l'ordre part d'abord
        self._placed_event(ACTIONS.get(action, action), symbol, quantity,
                           "au marché, à l'ouverture (MOO)", order_id)   # puis le message
        return order_id
```

Si Telegram ne répond pas, l'erreur est seulement affichée : l'ordre est déjà parti et n'est jamais bloqué par un problème de message.

[^prompt]: Le prompt système est le texte d'instructions donné au modèle avant chaque demande. Il décrit son rôle, ce qu'il a le droit de faire et la forme exacte de sa réponse.

[^decouvert]: Vendre à découvert, c'est vendre un titre emprunté en espérant le racheter moins cher plus tard. On gagne si le prix baisse.

[^R]: « R » est l'unité de risque d'un trade : la perte subie si le stop est touché. Un objectif à 3 R rapporte trois fois ce que l'on risque.

[^anonymisation]: Sans cette précaution, le modèle pourrait reconnaître une date ou un titre et se souvenir de ce qui s'est passé ensuite, car il a été entraîné sur des textes qui en parlent. Il « tricherait » alors sans le vouloir.

[^vwap]: Le VWAP (*volume-weighted average price*) est le prix moyen auquel le titre s'est échangé depuis l'ouverture, chaque prix étant pondéré par le volume échangé.

[^json]: JSON est un format de texte structuré, facile à lire pour un programme : des paires « nom : valeur » entre accolades.
