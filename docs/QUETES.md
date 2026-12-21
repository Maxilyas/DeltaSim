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
- Les objets donnés en plus du choix ne sont pas dans la fenêtre.
- La base ne distingue pas les objets au choix des objets donnés ensemble. Seul le client le sait.
- Un addon qui remplace la fenêtre de quête peut changer l’endroit où la comparaison s’affiche.
