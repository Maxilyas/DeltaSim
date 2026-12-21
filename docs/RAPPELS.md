# Pièces à porter maintenant

Livré dans la 0.21.0. À la montée de niveau, une petite fenêtre nomme les pièces déjà possédées qui deviennent portables et dépassent la pièce portée. À la connexion, une ligne dans le chat compte celles qui ont été oubliées. Rien n’est équipé.

![Une pièce débloquée au niveau 23](media/rappel-23.png)

## Quand

| Moment | Résultat |
| --- | --- |
| Montée de niveau | Fenêtre deux secondes après, si une pièce vient d’être débloquée. Les autres pièces supérieures suivent |
| Niveau gagné en combat | Après le combat. Plusieurs niveaux donnent une seule liste |
| Niveau 60 | Après la simulation des sacs. Seulement les gains nets, marge comprise |
| Connexion | Une ligne dans le chat, une fois par session |
| Niveau sans rien de nouveau | Silence |

`/dsim oublis` ouvre la liste, `on` et `off` règlent le rappel. La croix d’une ligne écarte une pièce pour ce personnage, `/dsim oublis tout` les fait revenir.

## Ce qui est retenu

- **Sacs**, et **banque** telle qu’elle était à sa dernière ouverture. Seuls les liens et les emplacements sont enregistrés, avant le niveau 60, dans la sauvegarde du personnage.
- **Gain** au sens de l’infobulle : toutes les statistiques utiles égalent ou dépassent celles de la pièce portée.
- **Compromis** seulement pour une arme plus forte, et seulement le jour où elle devient portable.
- **Armure seule** : retenue si l’emplacement est vide. Autrement, chaque objet blanc deviendrait un rappel.
- Une pièce dominée par une autre dans le même emplacement n’est pas listée.

## La réponse du client

`C_PlayerInfo.CanUseItem` existe dans le code d’interface de Forever 1.60.1. Blizzard l’utilise pour proposer des pièces rangées dans les sacs. Sa documentation ne dit pas ce que couvre un refus : niveau, apprentissage ou objet pas encore chargé.

- Un **oui** confirme le type d’armure. « Armure à vérifier » disparaît alors, aussi sur l’infobulle et dans la fenêtre.
- Un **non** ne suffit jamais à déclarer une pièce inutilisable. Il empêche seulement un rappel, sauf si une pièce portée du même type prouve l’apprentissage.

## Vérifications

`python tests/reminders.py` : ordre pur, ligne de connexion, délai, pièce débloquée puis portée, niveau silencieux, deux niveaux pendant un combat, pièce écartée, rechargement, banque fermée, ambidextrie, armure seule, refus du client, niveau 60 et comparaison automatique coupée. Le client simulé échoue si l’addon tente d’équiper ou de déplacer un objet.

## Limites

- Aucun essai sur le client Forever. Vérifier en premier la réponse de `CanUseItem` sur une pièce en mailles ou en plaques.
- La banque mémorisée peut dater. L’emplacement affiché est le dernier connu.
- Au niveau 60, le rappel demande la comparaison automatique et ne porte que sur les sacs et la banque ouverte.
