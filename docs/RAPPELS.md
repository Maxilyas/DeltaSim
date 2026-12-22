# La carte de niveau

À la montée de niveau, une petite carte dit ce que le niveau apporte, dans l’ordre où l’on s’en sert. Elle remplace la fenêtre « À porter maintenant » de la 0.21.0 et garde toutes ses règles. À la connexion, une ligne dans le chat compte les pièces oubliées. Rien n’est équipé, placé ni appris à la place du joueur.

![La carte du niveau 23](media/carte-23.png)

| Ligne | Quand elle paraît | Un clic |
| --- | --- | --- |
| **À mettre** | Une pièce des sacs ou de la banque vient d’être débloquée. Trois au plus, puis leur nombre | Sa comparaison |
| **À placer** | Le client compte des points de talent libres. Le prochain talent est nommé si une destination est choisie ([voie](PROGRESSION.md#la-voie-des-talents)) | Les arbres de l’atelier |
| **À apprendre** | Le client donne des techniques pour ces niveaux et le personnage ne les connaît pas. Leurs noms sont sur la ligne, leurs rangs dans l’infobulle | Rien |
| **Nouveau lieu** | Un donjon entre à portée : jamais visité, avec au moins une pièce utile. Un seul, celui qui en donne le plus | La page Objectifs, sur ce lieu |

- **Silence** quand rien n’est nouveau. Une ligne disparaît aussi quand le client ne répond pas.
- **La croix d’une ligne** écarte une pièce ou un lieu pour ce personnage. `/dsim oublis tout` les fait revenir.
- **« Ne plus me le dire »**, en bas de la carte, l’éteint. Elle revient avec `/dsim oublis on` ou Réglages, Alertes.
- **Pendant les cinq étapes** de la première ouverture, la carte attend son tour.
- **Une carte laissée ouverte** garde ses niveaux : la suivante les couvre aussi.
- **Un point placé, une technique apprise** quittent la carte dès que le personnage est relu.
- Quand seules des pièces sont nouvelles, la fenêtre garde son titre « À porter maintenant ».
- Au niveau 60, la carte attend la simulation des sacs. Le nouveau lieu n’est nommé que si la page Objectifs a déjà ses réponses.

## Les pièces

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

`python tests/leveling.py` : les quatre lignes, leur ordre, plusieurs niveaux pendant un combat, carte ouverte, lignes faites ou refusées, client muet ou qui cache ses valeurs, noms les plus longs, niveau 60.

`python tests/reminders.py` : ordre pur, ligne de connexion, délai, pièce débloquée puis portée, niveau silencieux, deux niveaux pendant un combat, pièce écartée, rechargement, banque fermée, ambidextrie, armure seule, refus du client, niveau 60 et comparaison automatique coupée. Le client simulé échoue si l’addon tente d’équiper ou de déplacer un objet.

## Limites

- Aucun essai sur le client Forever. Vérifier en premier la réponse de `CanUseItem` sur une pièce en mailles ou en plaques, puis les points de [PROGRESSION.md](PROGRESSION.md#à-vérifier-en-jeu).
- La banque mémorisée peut dater. L’emplacement affiché est le dernier connu.
- Au niveau 60, le rappel demande la comparaison automatique et ne porte que sur les sacs et la banque ouverte.
