# Les outils utilisés par le modèle

Dans beaucoup d'agents, le modèle appelle lui-même des fonctions (*function calling*). Dans Wall-E Street, c'est le code qui appelle les outils à chaque signal, puis qui place leurs résultats dans le message envoyé au modèle (chapitre {doc}`choix-technologiques`). Ce chapitre documente chacun de ces outils : son rôle, ce qu'il reçoit, ce qu'il produit et ce qu'il garantit.

## Vue d'ensemble

| Outil | Rôle | Fichier et fonction | Tests |
|---|---|---|---|
| Séance du signal | Tableau (et image) de la séance jusqu'au signal | `images_bougies.py` : `signal_bars`, `normalise`, `signal_text`, `render` | `test_images_bougies.py` |
| Indicateurs du titre | Neuf mesures de la tendance et de l'agitation du marché | `decideur.py` : `symbol_features` | `test_decideur.py` |
| Ouverture du jour | Écart d'ouverture et volume de la 1re bougie | `decideur.py` : `opening_features` | `test_decideur.py` |
| Positions ouvertes | Résumé des positions en cours | `orb_etf.py` (moteur) | `test_decideur.py` |
| Mémoire des décisions | Les cinq dernières décisions et leurs raisons | `decideur.py` : `history_text` | `test_decideur.py` |
| Appel au modèle | Envoi du prompt et du message, journal | `llm.py` : `ask`, `LocalLLM`, `FakeLLM` | `test_llm.py` |
| Lecture de la réponse | Transforme le texte du modèle en décision sûre | `decideur.py` : `parse_answer` | `test_decideur.py` |

## Séance du signal

**Rôle.** Montrer au modèle ce qui s'est passé depuis l'ouverture, sous forme de tableau de chiffres (version B1) et, si le modèle sait lire les images, sous forme de graphique (version B2). Le tableau et l'image contiennent exactement les mêmes valeurs.

**Entrée.** Les bougies de 5 minutes du titre, le jour, l'heure de la bougie du signal et son sens (achat ou vente).

**Sortie.** Pour chaque bougie, depuis 9 h 30 jusqu'à la bougie du signal incluse : ouverture, plus haut, plus bas, clôture, moyenne des 20 dernières bougies et VWAP, exprimés en pourcentage d'écart au prix d'ouverture du jour, ainsi que le volume divisé par le volume moyen des bougies montrées. Les bougies sont numérotées (1 = 9 h 30) au lieu d'être datées.

**Garanties.** L'outil ne montre **aucune** bougie postérieure au signal : un test modifie toutes les bougies qui suivent le signal et vérifie que le tableau ne change pas. Si la séance est incomplète (une bougie manque), l'outil ne renvoie rien et le signal est refusé sans appeler le modèle.

```python
def signal_bars(prepared, day, signal_clock):
    """Bougies de 9 h 30 jusqu'à la bougie du signal INCLUSE.
    None si la séance a un trou ou ne commence pas à 9 h 30."""
    rows = prepared[(prepared["day"] == day) & (prepared["clock"] >= OPEN)
                    & (prepared["clock"] <= signal_clock)]
    ...
```

## Indicateurs du titre

**Rôle.** Décrire en neuf nombres la situation du titre **avant** la séance : sa tendance de fond, ses variations récentes et son agitation. Ce sont les éléments dont le modèle a besoin pour choisir entre une position d'un jour et une position gardée la nuit.

**Entrée.** Les bougies journalières des séances strictement antérieures au jour du signal (au moins 200).

**Sortie.** Les écarts du dernier cours à ses moyennes sur 200 et 20 séances, les variations sur 1, 5 et 20 séances, la volatilité sur 20 séances, le rapport entre la volatilité sur 20 et sur 100 séances, l'écart moyen entre la clôture et l'ouverture suivante, et l'amplitude moyenne d'une séance. Tous les nombres sont des pourcentages, arrondis au centième.

La volatilité mesure l'ampleur habituelle des variations quotidiennes. On la ramène à une année de 252 séances de bourse :

```{math}
\text{volatilité annualisée} = \sigma_{20} \times \sqrt{252} \times 100
```

où {math}`\sigma_{20}` est l'écart-type des variations quotidiennes des 20 dernières séances. Avec une volatilité de 10 %, le rendement sur une année s'écarte typiquement d'environ 10 % de sa valeur moyenne.

**Garanties.** Un test « empoisonne » les données du jour du signal et des jours suivants, puis vérifie que les indicateurs ne changent pas : l'outil ne regarde jamais le futur. Avec moins de 200 séances d'historique, il répond « indisponible ».

## Ouverture du jour

**Rôle.** Dire au modèle si la séance du signal commence de façon agitée. Les études montrent que la cassure de la première bougie gagne surtout ces jours-là (chapitre {doc}`strategies`). Ajouté le 16 décembre 2026 (section 46 du protocole).

**Entrée.** La première bougie du jour (9 h 30 à 9 h 35), les premières bougies des 14 séances précédentes et la clôture de la séance précédente.

**Sortie.** Deux nombres, arrondis au centième. L'écart d'ouverture, en pourcentage :

```{math}
\text{écart d'ouverture} = \left( \frac{\text{ouverture du jour}}{\text{clôture de la veille}} - 1 \right) \times 100
```

Un écart de –0,31 signifie que le titre a ouvert 0,31 % plus bas que la veille au soir. Puis le volume relatif de la première bougie :

```{math}
\text{volume relatif} = \frac{\text{volume de la 1re bougie du jour}}{\text{moyenne de ce volume sur les 14 séances précédentes}}
```

Une valeur de 1 signifie un volume normal ; une valeur de 2, deux fois plus d'échanges que d'habitude à l'ouverture.

**Garanties.** Les deux nombres sont connus dès 9 h 35, avant tout signal (les signaux naissent entre 9 h 45 et 10 h 30). Un test modifie toutes les bougies qui suivent la première bougie du jour, ainsi que les jours suivants, et vérifie que les deux nombres ne changent pas. Avec moins de 14 séances d'historique, l'outil répond « indisponible ».

## Positions ouvertes

**Rôle.** Dire au modèle combien de positions sont déjà ouvertes, dans quel sens, depuis combien de séances et avec quelle stratégie. Le prompt conseille de réduire le risque lorsque des positions sont déjà ouvertes.

**Sortie.** Une ligne par position, sans nom de titre ni prix, par exemple : « achat ouverte depuis 2 séance(s), stratégie swing_nuit ».

## Mémoire des décisions

**Rôle.** Remplacer la mémoire que le modèle n'a pas. Le code garde les cinq dernières décisions et leurs raisons, puis les remet dans chaque message, de la plus récente à la plus ancienne.

## Appel au modèle

**Rôle.** Envoyer au modèle le prompt système et le message, recevoir la réponse et tout noter dans le journal `data_cache/journal_llm.jsonl`.

Le client `LocalLLM` construit une requête au format d'OpenAI, que LM Studio et Ollama comprennent {cite:p}`lmstudio`. La température est fixée à 0 pour que la même question donne, autant que possible, la même réponse. L'image éventuelle est jointe encodée en base64[^base64] :

```python
payload = {"model": self.name, "temperature": 0,
           "messages": [{"role": "system", "content": system},
                        {"role": "user", "content": content}]}
result = self._transport(f"{self.base_url}/chat/completions", payload, self.timeout)
return str(result["choices"][0]["message"]["content"])
```

Le faux modèle `FakeLLM` remplace le vrai dans les tests : il renvoie une réponse fixée d'avance et garde une copie de chaque message reçu, ce qui permet de vérifier que le message est complet et anonyme.

**Garanties.** Une erreur du modèle (serveur éteint, délai dépassé) ne fait jamais planter le robot : la réponse est alors vide, donc lue comme un refus. Le vrai titre et la vraie date sont écrits dans le journal pour l'analyse, mais ne sont jamais envoyés au modèle.

## Lecture de la réponse

**Rôle.** Transformer le texte du modèle en une décision que le moteur peut appliquer sans risque.

La fonction cherche le premier objet JSON dans la réponse (le modèle l'entoure parfois d'une phrase), puis vérifie chaque valeur :

```python
def parse_answer(text):
    """(décision, risque, raison, lisible). Décision illisible => refuser ;
    risque illisible => reduit (prudence)."""
    decision, reason, readable = llm.parse_choice(text, "decision", DECISIONS, "refuser")
    if not readable:
        return "refuser", "reduit", reason, False
    risk = str((llm.extract_json(text) or {}).get("risque", "")).strip().lower().replace("é", "e")
    return decision, (risk if risk in RISK_FACTORS else "reduit"), reason, True
```

**Garanties.** Toute réponse qui n'est pas exactement une des valeurs permises donne le choix le plus prudent : un refus pour la décision, un risque réduit pour le niveau de risque.

## Outils du côté de l'action

Ces outils ne sont pas utilisés par le modèle, mais par l'agent pour agir et rendre compte.

| Outil | Rôle | Fichier |
|---|---|---|
| Ordres | Envoie les ordres au compte de démonstration, après plusieurs vérifications (compte, port, fichier `STOP.txt`, ordre déjà envoyé) | `orders.py` |
| Message à chaque ordre | Enveloppe le courtier pour envoyer les détails de chaque ordre sur Telegram | `order_notify.py` |
| Commandes Telegram | `/etat`, `/positions` (lecture seule chez le courtier), `/stop` | `main.py`, `notifier.py` |
| Archive des nouvelles | Enregistre les titres de CNBC avec leur heure de publication et l'heure de lecture | `news_archive.py` |

L'archive des nouvelles prépare l'agent « actualités », qui sera mesuré en direct seulement. Lui, en revanche, devra choisir lui-même ses recherches, à la manière d'un agent ReAct {cite:p}`yao2023`.

[^base64]: Le base64 est une façon d'écrire un fichier binaire, comme une image, avec des caractères de texte ordinaires, pour pouvoir l'envoyer dans une requête web.
