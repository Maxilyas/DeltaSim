# La carte de niveau

Une petite carte dit ce qu’un niveau apporte, dans l’ordre où l’on s’en sert. **Elle ne s’ouvre pas toute seule** : un bouton « Niveau 27 : du nouveau » l’attend en haut de la page Équipement, jusqu’à ce qu’elle soit lue (`R.news`). Avec **Réglages › Accompagne-moi**, `/dsim guide on` ou `/dsim oublis on`, elle vient d’elle-même à la montée de niveau, et une ligne dans le chat compte les pièces oubliées à la connexion. Rien n’est équipé, placé ni appris à la place du joueur.

![La carte du niveau 23](media/carte-23.png)

| Ligne | Quand elle paraît | Un clic |
| --- | --- | --- |
| **À mettre** | Une pièce des sacs ou de la banque vient d’être débloquée. Trois au plus, puis leur nombre | Sa comparaison |
| **À placer** | Le client compte des points de talent libres. Le prochain talent est nommé si une destination est choisie ([voie](PROGRESSION.md#la-voie-des-talents)) | L’Atelier, pièce Talents : la liste des destinations, chacune avec son bouton « Choisir », puis les arbres |
| **À apprendre** | Le client donne des techniques pour ces niveaux et le personnage ne les connaît pas. Leurs noms sont sur la ligne, leurs rangs dans l’infobulle | Rien |
| **À apprendre**, chez l’entraîneur | Tenir deux armes (Voleur au niveau 10, Guerrier et Chasseur au 20), porter la maille ou les plaques (niveau 40), et les trois démons d’un Démoniste, que donnent les quêtes de sa classe aux niveaux 10, 20 et 30. Pour un Voleur, la quête de ses poisons (niveau 20). Jamais si le personnage le fait déjà, ou si le client l’a nommé ligne au-dessus | Rien |
| **Sur ton arme** | Une huile ou une pierre plus forte s’ouvre à ces niveaux, pour l’arme en main et ce que le rôle compte. La pierre qu’un Démoniste crée lui-même a sa ligne, à côté de l’huile. Les poisons d’un Voleur aussi, chaque rang le jour où il s’ouvre. Rien pour un Chasseur qui tire. Un Chasseur qui frappe avec la Survie lit la pierre | La page Équipement, sur elle |
| **Quête** | Une quête réservée à la classe s’ouvre à ce niveau et une de ses récompenses vaut mieux que la pièce portée. Ni prise, ni faite | La page Objectifs, sur les quêtes |
| **Nouveau lieu** | Un donjon entre à portée : jamais visité, avec au moins une pièce utile. Un seul, celui qui en donne le plus | La page Objectifs, sur ce lieu |

- **Silence** quand rien n’est nouveau. Une ligne disparaît aussi quand le client ne répond pas.
- **Avec [la bêta](AVANT-60.md)**, le point à placer et ce qui se met sur l’arme disent leur DPS : « ≈ +29 DPS · Wrack ». Le nombre arrive quelques secondes après la carte, et seulement quand le gain est net : un talent que les combats laissent de côté garde son nom seul.
- **La croix d’une ligne** écarte une pièce, une huile, un poison, une quête ou un lieu pour ce personnage. `/dsim oublis tout` les fait revenir.
- **« Ne plus me le dire »**, en bas d’une carte venue d’elle-même, l’éteint. Elle revient avec `/dsim oublis on` ou Réglages, Alertes.
- **Pendant les cinq étapes** de la première ouverture, la carte attend son tour.
- **Une ligne qui ouvre la fenêtre** écarte la carte : elle cacherait le personnage, là où la page montre ce qui change. Elle revient quand la fenêtre se ferme, avec les lignes qui restent.
- **Une carte laissée ouverte** garde ses niveaux : la suivante les couvre aussi.
- **Un point placé, une technique apprise** quittent la carte dès que le personnage est relu.
- **Elle est prête deux secondes après le niveau**, ou après le combat. Plusieurs niveaux donnent une seule carte.
- **Au niveau 60**, elle attend la simulation des sacs et ne garde que les gains nets, marge comprise. Le nouveau lieu n’est nommé que si la page Objectifs a déjà ses réponses.
- **Une pièce par emplacement**, deux pour les anneaux et les bijoux : la meilleure. Les suivantes sont comptées en bas, « + 1 dans tes sacs », et la croix d’une ligne fait monter la prochaine (`R.order`).
- **`/dsim oublis`** la rouvre, avec toutes les pièces oubliées.

Quand seules des pièces sont nouvelles, elle s’appelle « À porter maintenant » :

![Une pièce débloquée au niveau 23](media/rappel-23.png)

## Les pièces retenues

- **Sacs**, et **banque** telle qu’elle était à sa dernière ouverture. Seuls les liens et les emplacements sont enregistrés, avant le niveau 60, dans la sauvegarde du personnage.
- **Gain** au sens de l’infobulle : « Mieux », barre verte ([la règle](PROGRESSION.md#la-barre-du-verdict)).
- **Compromis** seulement s’il paie clairement ([la règle](PROGRESSION.md#quelles-pièces-proposer)), et seulement le jour où la pièce devient portable.
- **Armure seule** : retenue si l’emplacement est vide. Autrement, chaque objet blanc deviendrait un rappel.
- Une pièce dominée par une autre dans le même emplacement n’est pas listée.

## La réponse du client

`C_PlayerInfo.CanUseItem` existe dans le code d’interface de Forever 1.60.1. Blizzard l’utilise pour proposer des pièces rangées dans les sacs. Sa documentation ne dit pas ce que couvre un refus : niveau, apprentissage ou objet pas encore chargé. Un refus peut être faux : un Paladin de niveau 59, en plaques de la tête aux pieds, en a reçu un le 28 décembre 2026 pour une pièce en plaques de niveau 40.

- Un **oui** confirme le type d’armure. « Armure à vérifier » disparaît alors, aussi sur l’infobulle et dans la fenêtre.
- Un **non** ne suffit jamais à déclarer une pièce inutilisable. Il empêche seulement un rappel, sauf si une pièce portée du même type prouve l’apprentissage.

## Vérifications

`python tests/leveling.py` : les six lignes, leur ordre, plusieurs niveaux pendant un combat, carte ouverte, lignes faites ou refusées, client muet ou qui cache ses valeurs, noms les plus longs, niveau 60.

`python tests/reminders.py` : ordre pur, ligne de connexion, délai, pièce débloquée puis portée, niveau silencieux, deux niveaux pendant un combat, pièce écartée, rechargement, banque fermée, ambidextrie, armure seule, refus du client, niveau 60 et comparaison automatique coupée. Le client simulé échoue si l’addon tente d’équiper ou de déplacer un objet.

## Limites

- La carte a été vue en jeu au niveau 40, par un Paladin : ses quatre lignes, et où mène chacune. Vérifier ensuite la réponse de `CanUseItem` sur une pièce en mailles ou en plaques, puis les points de [PROGRESSION.md](PROGRESSION.md#à-vérifier-en-jeu).
- La banque mémorisée peut dater. L’emplacement affiché est le dernier connu.
- Au niveau 60, le rappel demande la comparaison automatique et ne porte que sur les sacs et la banque ouverte.
