# Accompagner de 1 à 60

Ce que DeltaSim ajoute à la [carte de niveau](RAPPELS.md) pendant la progression : l’entrée dans un donjon, les compétences d’armes, la voie des talents, la lecture au niveau 60 et les deux côtés d’un compromis. Le code est dans `Companion.lua`, `Facts.lua` et `Path.lua`.

## Entrer dans un donjon

Le chat dit ce qui reste à y gagner et les quêtes utiles du lieu, une fois par entrée et jamais en combat.

~~~text
La Prison   ·   6 pièces pour toi ici : Prison Shank, Belt of Vindication, Defias Renegade Ring et 3 autres
Quête utile ici : « The Fury Runs Deep ».
~~~

Sortie du client simulé pour un Voleur de niveau 24. En jeu, les noms sont ceux du client.

Avant le niveau 60, la recherche ne demande aucun combat : elle se fait à l’entrée, même si la page Objectifs n’a jamais été ouverte (`G.survey`). Au niveau 60, seules les réponses déjà connues servent. Les quêtes terminées ne comptent plus. Celles du journal sont citées à part. Le message attend jusqu’à une seconde et demie les noms dans la langue du client. La Prison, dans Hurlevent, et le Gouffre de Ragefeu, dans Orgrimmar, ne sont proposés qu’à leur faction.

## Compétences d’armes

| Situation | Ce que voit le joueur |
| --- | --- |
| Autre type d’arme, déjà appris | « Compétence Épées 1/150 » et « -6 % de toucher et de critique au début » |
| Type jamais appris | « Tu n’as pas appris à manier les masses à une main. » L’arme n’est conseillée nulle part |
| Le client ne répond pas | « Type d’arme différent », comme avant |

- **La règle du coût est celle du client**, dans son panneau Compétences : chaque point qui manque face à la défense de la cible retire 0,04 % de toucher et 0,04 % de critique (`Blizzard_UIPanels_Game/Camelot/SkillsFrame.lua`, lignes 40 à 55). DeltaSim compare la compétence de l’arme proposée à celle de l’arme tenue, ou à une compétence pleine si la main est vide.
- **À partir de 1 %**, ce coût compte comme une perte dans « supérieures » ou « inférieures ». En dessous, il est écrit sans compter.
- **Deux types appris** se lisent comme n’importe quelle autre paire. Seul le Voleur garde « Type d’arme différent » entre une dague et une autre arme en main droite : Attaque sournoise et Embuscade demandent une dague.
- **« Jamais appris »** n’est affirmé que si le client montre d’autres lignes d’armes et pas celle-ci, et s’il ne dit pas que l’objet est utilisable. L’arme de pugilat partage la ligne des mains nues : DeltaSim n’en conclut rien.
- Les lignes sont celles de la feuille de personnage (`Camelot/PaperDollFrameStats.lua`, lignes 22 à 38). Un point gagné en combat est relu après le combat.

## La voie des talents

![Les prochains points, dans l’ordre](media/voie-talents.jpg)

Avant le niveau 60, la pièce **Talents** de l’atelier demande où le joueur veut arriver : une spé connue, une tenue gardée, un code de WoWSims, ou une voie qu’il compose en cliquant sur les talents. Le choix est gardé pour ce personnage.

- **Coche verte** : ce talent est au bon rang. **1, 2, 3** : les prochains talents. **Ambre** : des points qui mènent ailleurs.
- L’ordre suit les règles des arbres : l’arbre principal d’abord, de haut en bas, chaque étape étant un arbre permis. **L’ordre est une proposition, il n’est pas mesuré**, et la fenêtre l’écrit.
- Rien n’est placé en jeu. Des talents remis à zéro repartent du premier point. Des talents illisibles donnent la destination entière, sans prochain point. Un code qui ne va plus dans les arbres n’est plus une destination.

## Quelles pièces proposer

Aucun nombre ne résume une pièce avant le niveau 60 : la page montre ses écarts, statistique par statistique. Il faut pourtant choisir lesquelles montrer, et dans quel ordre. `W.balance` (`Path.lua`) pèse ce qui monte et ce qui descend. Ce poids trie et filtre, il ne s’affiche jamais.

- **Une petite table par classe et par rôle** (`basis`) : Force, Agilité, puissance d’attaque, dégâts de l’arme, dégâts des sorts, soins. Ces rapports ne dépendent pas du niveau. Un point de pourcentage, lui, vaut un centième de ce que le personnage fait déjà : son poids suit le niveau. Les poids de raid de WoWSims donnaient à un Paladin de niveau 39 des casques de toucher et de tissu.
- **Un compromis est proposé** quand ce qu’il apporte vaut au moins 1,25 fois ce qu’il coûte. Avant la 0.27, une pièce qui perdait une seule statistique était écartée : ce Paladin lisait « Rien de mieux » pour la moitié de ses emplacements. Les dégâts des sorts et du Sacré comptent pour lui : ses sceaux et ses jugements sont des sorts.
- **Un écart trop petit** n’est pas un but : un dixième de ce que vaut la pièce portée, un vingtième pour une arme.
- **Les pièces des cinq niveaux suivants** ont leur propre colonne, « Plus tard », deux au plus, et ne sont jamais choisies d’office. L’Atelier s’ouvre sur « Mon niveau ».
- **Un monstre rare vit dans une région.** Le niveau où elle commence se lit dans ce que donnent ses quêtes et ses monstres : le premier quart des niveaux d’objet, moins cinq. Sur trente-six régions connues, l’écart moyen est de 1,6 niveau, le pire de 7. Une épaulière de niveau 30 portée par un monstre des Maleterres n’est donc pas proposée au niveau 39.
- **Sans source connue**, une pièce qui se lie quand elle est équipée se vend à l’hôtel des ventes : 2 595 pièces l’annoncent au lieu de « Source inconnue ».

`tests/progression.py` rejoue ce Paladin (`paladin`) et refait chaque compromis avec des poids écrits à part.

## Au niveau 60, dès le niveau 50

Beaucoup de joueurs craignent de vendre une bonne pièce. À partir du niveau 50, l’infobulle ajoute une ligne : « Au niveau 60 : +14 DPS, à 5 près ».

- **L’hypothèse est nommée** avec Maj, sous le « ? » de la réponse et dans la fenêtre : l’équipement porté aujourd’hui, les talents de la destination, aucune préparation, le combat réglé dans DeltaSim. Sans destination, ce sont les talents connus les plus proches des siens, et c’est écrit.
- **Les combats sont ceux du niveau 60.** `tests/leveling.py` compare chaque réponse, combat par combat, à celle d’un personnage de niveau 60 avec le même équipement et les mêmes talents : même écart, même marge, au dernier chiffre.
- **Ce nombre ne se mélange jamais** à la réponse du jour, qui reste une comparaison de statistiques.
- **« Garde cette pièce pour le niveau 60 »** : elle n’est pas mieux aujourd’hui, et son gain au niveau 60 dépasse sa marge. Les sacs lui donnent le signe ambre, la page Équipement un groupe à part, et une récompense de quête n’est plus conseillée à la vente.
- **Silence** si la pièce ou la pièce portée au même endroit est absente du catalogue du niveau 60, si les armes portées ne permettent pas les talents choisis, si un effet n’est pas simulé, ou en mode EP. Une autre pièce portée inconnue au niveau 60 ne compte d’aucun côté, et l’infobulle le dit.
- **Les calculs** passent après les réponses du jour, l’objet survolé d’abord, puis la récompense de quête affichée, puis les sacs. Ils s’arrêtent en combat. Un niveau de plus ou une reconnexion ne les refait pas.

## Le niveau des pièces, niveau après niveau

Page Combat, ou Rôle pour une classe sans moteur, **Ma progression**. Il n’existe aucun DPS avant le niveau 60 : la vue montre le niveau moyen des pièces portées, celui que le jeu écrit sur la fiche de personnage à partir du niveau 10, et les pièces arrivées à chaque niveau. C’est un repère et la page le dit : une pièce d’un niveau plus bas peut mieux convenir. Le nombre vient du client (`GetAverageItemLevel`), il est relu à chaque changement. [La même vue au niveau 60](FENETRE.md#ma-progression) suit le DPS.

## Pour tuer, pour tenir

Un compromis s’écrit sur deux lignes, avec les signes de chaque écart. Si tous les écarts de dégâts vont dans un sens et tous ceux d’Endurance, de points de vie et d’armure dans l’autre, il porte son nom : « Mieux pour tuer, moins bien pour tenir ». Sinon il reste « Compromis ». Aucun poids n’est ajouté.

## Fonctions du client

Lues dans le code d’interface de Forever 1.60.1 (71542), famille *Mainline*, jeu *camelot*. Chaque appel est protégé, chaque valeur est contrôlée avec `issecretvalue`, et la ligne disparaît sans réponse.

| Appel | Fichier et ligne | Usage |
| --- | --- | --- |
| `C_ClassTalents.HasUnspentTalentPoints` | `ClassTalentsDocumentation.lua`, 195 | Points de talent libres. Le client donne deux nombres, classe et spécialisation : le plus grand est retenu |
| `C_SpellBook.GetCurrentLevelSpells` | `SpellBookDocumentation.lua`, 120 | Techniques d’un niveau |
| `C_SpellBook.IsSpellKnown` | `SpellBookDocumentation.lua`, 738 | Écarter celles qui sont déjà connues |
| `C_Spell.GetSpellName`, `GetSpellSubtext` | `SpellDocumentation.lua`, 518 et 578 | Nom et rang |
| `C_SkillInfo.GetSkillLineInfoByID`, `SKILL_LINES_CHANGED` | `SkillInfoDocumentation.lua`, 74 et 105 | Compétence d’une arme |
| `C_QuestLog.GetTitleForQuestID` | `QuestLogDocumentation.lua`, 668 | Nom d’une quête dans la langue du client |

## À vérifier en jeu

1. Ce que rend `GetCurrentLevelSpells` : rangs, talents jamais pris, sorts appris par une quête.
2. `HasUnspentTalentPoints` avec la spécialisation double, et avant le niveau 10 pour un personnage dont l’arbre d’héritage avance ce niveau.
3. `GetSkillLineInfoByID` pour un type d’arme jamais appris : absence de ligne, ou rang 0. Les deux sont prévus.
4. La place de la carte deux secondes après l’animation de niveau.
