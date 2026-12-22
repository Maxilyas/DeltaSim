# Récompenses de quête

Livré dans la 0.20.0. Une fenêtre compare les objets au choix à côté du donneur de quête. Elle ne sélectionne, n’accepte et ne termine rien. `tests/scenarios.py` interdit les fonctions correspondantes dans les sources et le client simulé échoue si l’une d’elles est appelée.

![Une seule pièce supérieure et un compromis](media/quete-27.png) ![Aucune amélioration, le meilleur prix](media/quete-prix.png)

## Pourquoi

La base de référence compte 1 239 quêtes qui donnent de l’équipement, dont 673 plusieurs pièces. Le choix est définitif.

## Lecture du client

Les signatures viennent du code d’interface de Forever 1.60.1 (71542), famille *Mainline*. `tests/client_api.py` les vérifie.

| Appel | Usage |
| --- | --- |
| `QUEST_DETAIL`, `QUEST_COMPLETE` | Ouvrir. `QUEST_FINISHED`, `QUEST_PROGRESS` et `QUEST_GREETING` ferment |
| `C_QuestLog.ShouldShowQuestRewards` | À l’offre, ne pas révéler une récompense que le jeu cache |
| `GetQuestItemInfoLootType` | Écarter une monnaie parmi les choix |
| `GetQuestItemInfo`, `GetQuestItemLink` | Nom, quantité, identifiant, lien, et si ce personnage peut utiliser l’objet |
| `C_Item.GetItemInfo` | Prix au marchand |

Le client indique qu’une pièce est utilisable, type d’armure compris. « Armure à vérifier » ne s’affiche donc plus pour une récompense qu’il confirme.

La fenêtre se place à droite de la fenêtre de quête, ou du portrait que le client affiche parfois au même endroit. Elle reste où le joueur la déplace.

## Décision

`DeltaSim.quests.decide(entrées)` est pure. Elle renvoie `status`, `pick`, `sell`, `trades` et `open`, le nombre de pièces non comparées.

| `status` | Règle |
| --- | --- |
| `only` | Une seule pièce utilisable dépasse la pièce portée |
| `best` | Avant 60 : une pièce fait au moins aussi bien que toutes les autres sur chaque statistique, dans le même emplacement. À 60 : le bas de son intervalle dépasse le haut de tous les autres |
| `several` | Plusieurs pièces supérieures sans ordre défendable |
| `lead` | À 60, la première est en tête mais les intervalles se touchent |
| `trade`, `flat` | Des compromis avant 60, aucun gain net à 60 |
| `later` | Un gain, à un niveau supérieur |
| `none` | Aucune amélioration. `sell` désigne le meilleur prix si toutes les pièces ont été lues et chiffrées |
| `unread`, `waiting` | Une pièce manque au catalogue, ou une lecture est en cours |

Un compromis est toujours compté à côté d’une pièce supérieure : une arme plus forte qui coûte une statistique peut valoir davantage que des gants sans défaut. DeltaSim ne tranche pas entre les deux.

## Limites

- Aucun essai sur le client Forever.
- Le journal de quêtes n’ouvre pas la fenêtre. L’infobulle y donne la comparaison de chaque objet.
- Devant un vrai choix, les objets donnés en plus ne sont pas dans la fenêtre.
- La base ne distingue pas les objets au choix des objets donnés ensemble. Seul le client le sait.
- Un addon qui remplace la fenêtre de quête peut changer l’endroit où la comparaison s’affiche.

## 0.23.0 · Une seule récompense

Retour en jeu du 22 décembre 2026 : la fenêtre ne s’est pas ouverte pour une quête qui donnait un seul objet. Elle exigeait au moins deux objets au choix.

![Une seule pièce, comparée à celle portée](media/quete-seule.jpg)

- La fenêtre s’ouvre aussi pour une pièce unique, au choix ou donnée d’office (`GetNumQuestRewards`, type `reward`).
- Elle répond « Mieux que ta pièce », « Moins bien que ta pièce », « Trop proche pour trancher », « Un compromis » ou « À vérifier ». Elle ne recommande pas de choix, puisqu’il n’y en a pas.
- Une potion, une monnaie ou de l’or n’ouvrent rien.

## 0.21.1 · Quand le hasard choisit l’emplacement

Premier retour en jeu, le 21 décembre 2026 : un Voleur porte Chained Essence of Eranikus et Hand of Justice, et rend « General Drakkisath’s Demise ». Le choix conseillé était bon. Eye of the Beast affichait −15,1 DPS au bijou 2 et −16,9 au bijou 1, alors que sa valeur au bijou 1 est proche de −6.

![Les trois récompenses après affinage](media/quete-bijoux.png)

**Cause.** Un bijou qui change les tirages du combat, comme Hand of Justice, donne une marge de 12 à 15 DPS sur 60 combats. La meilleure des deux réponses peut alors désigner le mauvais emplacement. Sur 24 tirages de cette scène, l’erreur apparaît 2 à 5 fois selon la pièce.

**Correction.** DeltaSim compare aussi les deux emplacements entre eux. Tant que leur écart reste dans leurs deux marges réunies, la fenêtre de quête prolonge le calcul à 200 puis 600 combats. La même règle s’applique à l’infobulle d’un objet survolé, jusqu’à 1 000 combats.

- Le calcul prolongé passe en arrière-plan. La réponse déjà affichée reste à l’écran, avec « Calcul prolongé… » en bas de la fenêtre.
- Il s’arrête quand la quête se ferme, en combat ou si l’équipement change.
- L’infobulle d’une ligne donne la marge de chaque emplacement.
- **Départager** pousse à 1 000 combats et disparaît quand il n’apporterait plus rien.

Le rappel de niveau garde 60 combats, avec sa marge.

### 0.21.2 · Fenêtre de butin

La même règle s’applique aux jets de groupe, avec la comparaison automatique.

![Le résultat reste lisible pendant que le calcul se prolonge](media/jet-prolonge.png)

- Chaque objet mis aux dés reçoit d’abord ses 60 combats. L’objet affiché est ensuite prolongé en premier, puis les autres.
- Un jet passe avant une quête ouverte en même temps, car son temps est limité.
- Le calcul s’arrête à la fin du jet, à la fermeture de la fenêtre et en combat.
- Sans comparaison automatique, rien ne change : 60 combats et le bouton **Affiner**.
- Un nom d’objet long ne déborde plus sur les chiffres.

`python tests/rolls.py` contrôle ces cas.

## 0.21.1 · Deux bijoux à activer

Deux bijoux d’une même famille ne s’activent pas ensemble : le premier bloque l’autre pendant 10 à 30 secondes. WoWSims active d’abord celui de l’emplacement 1. Un joueur active d’abord le plus utile, et l’emplacement n’a alors aucune importance.

DeltaSim s’écarte ici volontairement de sa référence. `tools/use_order.py` mesure ce que perd chaque bijou quand son premier usage attend 20 secondes, avec les mêmes combats des deux côtés, sur les profils pré-raid de la classe. Le plus pénalisé passe en premier. Certains gagnent au contraire à attendre, surtout chez le Paladin : ils passent en dernier. Une valeur n’est retenue que si elle dépasse deux fois sa marge et si aucun profil ne la contredit. Toutes les mesures sont dans [`tests/use_order.json`](../tests/use_order.json).

- **Voleur** : Badge of the Swarmguard, Jom Gabbar, Earthstrike puis Slayer’s Crest passent en premier. Un départ retardé leur coûte 2 à 3 DPS en moyenne.
- **Chasseur** : Earthstrike et Slayer’s Crest, pour 0,6 DPS.
- **Paladin** : six bijoux gagnent 0,3 à 1,5 DPS à partir en second.
- Intervertir les deux bijoux ne change plus le résultat.
- Un seul bijou à activer, ou deux recharges séparées : rien ne change. Les profils de référence de WoWSims sont dans ce cas, les mesures de [VALIDATION.md](../VALIDATION.md) restent donc valables.

`python tests/quests.py` rejoue la scène de ce joueur avec trois tirages. `python tests/use_order.py` contrôle l’ordre pour les trois classes.
