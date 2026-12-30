# Accompagner de 1 à 60

Ce que DeltaSim ajoute à la [carte de niveau](RAPPELS.md) pendant la progression : l’entrée dans un donjon, les compétences d’armes, la voie des talents, la barre qui dit mieux ou moins bien, la lecture au niveau 60 et les deux côtés d’un compromis. Le code est dans `Companion.lua`, `Facts.lua` et `Path.lua`.

## Entrer dans un donjon

Le chat dit ce qui reste à y gagner et les quêtes utiles du lieu, une fois par entrée et jamais en combat.

~~~text
La Prison   ·   6 pièces pour toi ici : Prison Shank, Belt of Vindication, Defias Renegade Ring et 3 autres
Quête utile ici : « The Fury Runs Deep ».
~~~

Sortie du client simulé pour un Voleur de niveau 24. En jeu, les noms sont ceux du client.

Avant le niveau 60, la recherche ne demande aucun combat : elle se fait à l’entrée, même si la page Objectifs n’a jamais été ouverte (`G.survey`). Au niveau 60, seules les réponses déjà connues servent. Les quêtes terminées ne comptent plus. Celles du journal sont citées à part. Le message attend jusqu’à une seconde et demie les noms dans la langue du client. La Prison, dans Hurlevent, la Salle des thanes, sous Forgefer, et le Gouffre de Ragefeu, dans Orgrimmar, ne sont proposés qu’à leur faction.

## Compétences d’armes

| Situation | Ce que voit le joueur |
| --- | --- |
| Autre type d’arme, déjà appris, et un gain | « Compétence Épées 1/150, à monter », en ambre sous la réponse. Quand elle est loin du maximum : « Épées 1/150 : bien plus faible au début, à monter ». Avec Maj : « comptée au maximum », et « -94 % aux attaques auto au début » en gris |
| Type jamais appris | « Tu n’as pas appris à manier les masses à une main. » L’arme n’est jamais le conseil. Une seule peut se montrer sur la page de l’emplacement, avec « À apprendre » ([laquelle](#quelles-pièces-proposer)) |
| Type jamais appris, pour des griffes ou des sorts | « À apprendre chez un maître d’armes », dans la page de l’emplacement |
| Le client ne répond pas | « Type d’arme différent », comme avant |
| L’arme qu’il porte, quinze points ou plus à prendre | Une ligne dans la page Équipement : « Épées à deux mains 242/300 ». Le DPS suppose une compétence au maximum, et la ligne le dit, avec ce que les attaques auto perdent pour l’instant et le niveau des créatures contre qui rien n’est perdu (`clumsy`, `Tips.lua`) |

- **La compétence du moment ne compte dans aucune réponse.** Elle monte en frappant, et l’arme reste. Le 29 décembre 2026, un Chasseur a lu « Moins bien, -13 DPS » sous un arc qui ajoute 7 dégâts par seconde à son fusil, parce que ses Arcs étaient à 150 sur 225. Un arc et un fusil n’ont pas de type d’arme dans les données, et DeltaSim les prenait pour la même arme. Le même soir, un Paladin a lu « Mieux, +52 DPS » sous son épée de soigneur, face à une masse qui donne 13 dégâts par seconde de plus : le retard de l’arme portée comptait, 175 sur 225, et pas celui d’une arme d’un autre type. Le DPS de sa tenue tombait de 113 à 53, et ses autres pièces étaient jugées sur ce nombre. Maintenant, les deux côtés ont une compétence pleine, comme au niveau 60 : la même arme vaut le même nombre pour tout le monde. Ce qui manque est dit à côté, à partir de quinze points (`F.BEHIND`, `V.unready`).
- **Ce que coûte un retard est mesuré.** Le panneau Compétences du client écrit 0,04 % de toucher et de critique par point (`Blizzard_UIPanels_Game/Camelot/SkillsFrame.lua`). La table de WoWSims dit bien plus : au-delà de trente points sous la défense de la créature, presque chaque coup simple devient une éraflure. Le 30 décembre 2026, un Paladin a pris une masse à deux mains à 176 sur 225 et s’est battu 42 fois en la montant. Le retard se compte face à la créature : cinq fois son niveau, moins la compétence.

| Retard | Un coup simple, à côté de ceux de son épée sans retard | La table de WoWSims |
| --- | --- | --- |
| 10 à 15 points | 72 % | 90 % |
| 15 à 20 | 70 % | 68 % |
| 20 à 30 | 53 % | 38 % |
| 30 et plus | 9 % | 6 % |

  Peu de coups par ligne, 32 pour la dernière : la marge est large, mais la règle du client annonce 100 % partout. Le DPS entier suit : à 30 points et plus, 95 en vrai, 102 calculés avec cette compétence, 187 avec une compétence pleine. Un autre Paladin, de niveau 60 et à 242 sur 300, frappait à pleine force des créatures de niveau 22 à 28. `F.early` (`Facts.lua`) prend donc la table de WoWSims, sans jamais dire plus que ces 94 % perdus. Un tir n’est ni paré ni éraflé : il rate plus, et personne ne l’a mesuré.
- **Deux types appris** se lisent comme n’importe quelle autre paire. Un Voleur lit en plus ce que devient sa dague : Attaque sournoise et Embuscade en demandent une en main droite. Vers l’arme que ses talents demandent, c’est un compromis qui le dit. Dans l’autre sens, la réponse reste « Type d’arme différent » ([pourquoi](VOLEUR-CHASSEUR-PALADIN.md#le-voleur-avant-le-niveau-60)).
- **« Jamais appris »** n’est affirmé que si le client montre d’autres lignes d’armes et pas celle-ci, et s’il ne dit pas que l’objet est utilisable. L’arme de pugilat partage la ligne des mains nues : DeltaSim n’en conclut rien.
- **Les griffes d’un Druide et les sorts n’utilisent pas la compétence de l’arme.** Un Elfe de la nuit ne sait manier que les bâtons et les dagues : la masse à deux mains des Mortemines lui restait cachée. Elle est maintenant proposée avec ses écarts et ce qu’il faut faire, une arme d’hast à partir du niveau 20. Sa réponse reste « Pas encore apprise ».
- Les lignes sont celles de la feuille de personnage (`Camelot/PaperDollFrameStats.lua`, lignes 22 à 38). Un point gagné en combat est relu après le combat.

## La voie des talents

![Les prochains points, dans l’ordre](media/voie-talents.jpg)

Avant le niveau 60, la pièce **Talents** de l’atelier demande où le joueur veut arriver : une spé connue, une tenue gardée, un code de WoWSims, ou une voie qu’il compose en cliquant sur les talents. Le choix est gardé pour ce personnage.

- **Sans choix encore**, la page nomme la destination la plus proche des talents du joueur, et chacune porte un bouton « Choisir ». La ligne « À placer » de la carte de niveau arrive là.
- **Coche verte** : ce talent est au bon rang. **1, 2, 3** : les prochains talents. **Ambre, « hors plan »** : un talent appris en jeu qui n’est pas dans la destination.
- **Un point retiré ou déplacé pour voir** : avec [la bêta](AVANT-60.md), la page dit ce que ces talents feraient aujourd’hui à la place de ceux du joueur, en DPS et avec sa marge (`trial`, `RoomTalents.lua`). Seulement si la destination ne demande pas plus de points qu’il n’en a : celle du niveau 60 attend.
- L’ordre suit les règles des arbres : l’arbre principal d’abord, de haut en bas, chaque étape étant un arbre permis. Le talent du pied de l’arbre passe devant dès qu’il s’ouvre, et celui qu’il demande avant lui : Attaques circulaires au niveau 30, Frappe mortelle au niveau 40. Cet ordre-là est une proposition, il n’est pas mesuré, et la fenêtre l’écrit.
- **Une voie faite pour monter de niveau** passe en premier avant le niveau 60 : les spés connues sont celles d’un raid. Le Prêtre en a deux. « Ombre, pour monter de niveau » : la baguette, Spirit Tap, Fouet mental au niveau 22, la Forme d’Ombre au 42. « Châtiment, pour monter de niveau » finit sur les talents du niveau 60 : Pénitence au niveau 30, puis les critiques et la vitesse du Sacré. Celle du Paladin finit sur les talents du raid et n’en change que l’ordre : le Sceau d’autorité au niveau 20 au lieu de 24. Elle prend alors la place de la spé de raid dans la liste. Le Chaman en a trois, une par rôle : Frappe-tempête au niveau 25 au lieu de 32. Le Mage aussi : la baguette et les projectiles gratuits d’abord ([pourquoi](MAGE.md#avant-le-niveau-60)). Le Chasseur en a une, « Maîtrise des bêtes, pour monter de niveau » : Summon Hawk au niveau 25 au lieu de 32. Le Voleur aussi, « Combat, pour monter de niveau » : Riposte au niveau 20, les deux armes au 30, Poussée d’adrénaline au 40 ([pourquoi](VOLEUR-CHASSEUR-PALADIN.md#le-voleur-avant-le-niveau-60)). La sienne est dans `tools/generate.py`. Le Démoniste en a trois : Corruption instantanée au niveau 14, Conflagration au 25 ([pourquoi](DEMONISTE.md#avant-le-niveau-60)). Le Guerrier et le Druide en ont trois, le Chasseur Précision la sienne : les talents du raid, dans [un ordre mesuré](#lordre-mesuré). Une voie est écrite dans `tools/gear_modules.py` (`roads`), avec son ordre.
- Rien n’est placé en jeu. Des talents remis à zéro repartent du premier point. Un arbre vide n’est pas un arbre illisible : le nombre de points encore libres, que le jeu donne, fait la différence (`C.untouched`). Des talents illisibles donnent la destination entière, sans prochain point. Un code qui ne va plus dans les arbres n’est plus une destination.

### L’ordre mesuré

Pour qui fait des dégâts, chaque voie faite pour monter de niveau a été comparée à d’autres ordres des mêmes talents, du niveau 10 au niveau 59, dans les combats de [la bêta](AVANT-60.md). La fenêtre dit alors « Ordre mesuré (bêta), à 2 % près le meilleur trouvé ». Tanks, soigneurs, spés de raid et voies composées par le joueur gardent « une proposition ». Des points placés ailleurs aussi : ce n’est plus l’ordre qui a été mesuré.

**La mesure** (`tools/roads.py`). Une créature prend sa vie divisée par le DPS du jour, vingt secondes avec l’ordre de départ, puis douze secondes de marche et l’eau que la marche n’a pas rendue. Un niveau pèse autant de créatures qu’il en demande. L’outil déplace un talent, ou une partie de ses points, et garde ce qui va plus vite avec l’eau comme sans elle, revérifié sur un autre tirage.

**Ce que ces combats ne voient pas** : un talent qui soigne, qui fait courir, qui touche plusieurs ennemis, ou qui revient en deux minutes et plus. Il reste au plus près de sa place : Attaques circulaires et Souhait mortel au niveau 30, Sniper Shot et la forme de sélénien au 40.

Neuf voies ont changé. Le temps gagné du niveau 10 au 59, sur l’ordre de la 0.35, et le niveau où le DPS gagne ou perd le plus :

| Voie | Temps gagné | Sans boire | Au mieux | Au pire |
| --- | ---: | ---: | ---: | ---: |
| Druide Équilibre | 4,1 % | 2,3 % | +10 % au 50 | 0 |
| Mage Arcanes | 2,2 % | 2,0 % | +7,5 % au 18 | 0 |
| Chasseur Précision | 1,9 % | 1,3 % | +7 % au 21 | 0 |
| Mage Feu | 1,1 % | 1,4 % | +11 % au 55 | 0 |
| Druide Chat et ours | 1,0 % | 1,0 % | +19 % au 40 | 0 |
| Druide Chat | 0,9 % | 0,9 % | +11 % au 26 | 0 |
| Guerrier Fureur, deux armes | 0,7 % | 0,7 % | +7 % au 31 | -1,1 % au 49 |
| Guerrier Armes | 0,4 % | 0,4 % | +7 % au 37 | -1,6 % au 46 |
| Guerrier Fureur, arme à deux mains | 0,3 % | 0,3 % | +6 % au 25 | 0 |

**Les autres n’ont pas bougé** : l’outil n’y trouve pas un demi pour cent des deux façons, ou ce qu’il trouve ne se défend pas. Pour le Prêtre Ombre, il gagne 1,5 % en repoussant la baguette, dont ces combats comptent mal les premiers niveaux. Pour le Châtiment, écrit à la main puis cherché librement (`--free`), 0,3 %.

**Ce qu’il faut en attendre** : peu. Bien placer ses points fait gagner quelques heures au mieux, moins que la pièce suivante. Un sort retardé par les coups reçus n’est pas compté, ni une mort, ni un groupe.

## Quelles pièces proposer

Aucun nombre ne résume une pièce avant le niveau 60, sauf dans [la bêta](AVANT-60.md) : la page montre ses écarts, statistique par statistique. Il faut pourtant choisir lesquelles montrer, et dans quel ordre. `W.balance` (`Path.lua`) pèse ce qui monte et ce qui descend. Ce poids trie, filtre et dessine [la barre](#la-barre-du-verdict), il ne s’écrit jamais.

- **Une petite table par classe et par rôle** (`basis`), dont [le Guerrier](GUERRIER.md#avant-le-niveau-60), [le Druide](DRUIDE.md#avant-le-niveau-60), [le Paladin](VOLEUR-CHASSEUR-PALADIN.md#le-paladin-avant-le-niveau-60), [le Voleur](VOLEUR-CHASSEUR-PALADIN.md#le-voleur-avant-le-niveau-60) et [le Chasseur](VOLEUR-CHASSEUR-PALADIN.md#le-chasseur-avant-le-niveau-60) disent d’où viennent les nombres : Force, Agilité, puissance d’attaque, dégâts de l’arme, dégâts des sorts, soins. Ces rapports ne dépendent du niveau que là où une table le dit. Un point de pourcentage, lui, vaut un centième de ce que le personnage fait déjà : son poids suit le niveau. Les poids de raid de WoWSims donnaient à un Paladin de niveau 39 des casques de toucher et de tissu.
- **Un compromis est proposé** quand ce qu’il apporte vaut au moins 1,25 fois ce qu’il coûte. Avant la 0.27, une pièce qui perdait une seule statistique était écartée : ce Paladin lisait « Rien de mieux » pour la moitié de ses emplacements. Les dégâts des sorts et du Sacré comptent pour lui : ses sceaux et ses jugements sont des sorts.
- **Un emplacement vide** prend tout ce qui compte, même une pièce qui n’a que de l’Endurance. À la place d’une pièce portée, il faut au moins une statistique qui sert au rôle.
- **Un écart trop petit** n’est pas un but : un dixième de ce que vaut la pièce portée, un vingtième pour une arme.
- **Seul ce que le rôle compte est pesé** pour choisir les pièces à comparer. Dix points d’Intelligence ne font pas entrer une bague dans la liste d’un Guerrier. Une classe peut quand même départager deux pièces proches avec ce qu’elle écrit en gris (`quiet`), comme [le Guerrier](GUERRIER.md#avant-le-niveau-60). L’ordre d’une liste d’armes compte aussi ce que leurs nombres ne disent pas (`W.extra`) : les dégâts par seconde de leur effet, quand la référence les donne.
- **Chaque main a ses pièces.** Une arme à une main se compare dans la main droite, et les armes à deux mains ont leurs propres places dans la liste, pour ne pas prendre toutes les autres. Rien n’est proposé dans une main qui ne frappe pas pour ce rôle. Un tank tient un bouclier. S’il porte une arme à deux mains, la page lui montre des armes à une main (« + bouclier » d’abord, puis ce qu’elles coûtent) et des boucliers, avec ce qu’ils demandent. Le sous-titre de sa page dit la même chose : « Il te manque un bouclier : prends une arme à une main. » Une autre arme à deux mains, même meilleure en tout, reste un compromis : « Sans bouclier avec elle ». Au niveau 60, les points d’un tank disent la même chose : une arme à deux mains est « à vérifier », et une arme à une main qui a plus de points est un gain, au moins de ce nombre.
- **Une arme qui frappe un cinquième plus fort est mieux**, même si l’ancienne a un effet que DeltaSim ne lit pas. Avant le niveau 60, l’effet le plus fort dont la référence donne la fréquence et les dégâts ajoute 18 % à ceux de l’arme, celui du milieu 8 %. Quand la référence connaît l’effet de l’ancienne, il suffit de le dépasser d’un quart.
- **Une arme se propose aussi pour son effet**, quand la page dit ce qu’il vaut : il compte alors d’un côté ou de l’autre du compromis, pour la moitié, ou en entier pour un Paladin qui frappe. Sans lui, un Paladin de niveau 39 ne voyait ni Ravager ni Pendulum of Doom. Un Voleur a un nombre pour chaque main.
- **La page dit ce que vaut l’effet d’une arme**, en dégâts par seconde, pour les 186 dont la référence donne la fréquence et les dégâts, dix-neuf arcs, arbalètes ou fusils et une baguette compris : « effet ≈ 7,7/s » dans la colonne, une phrase sous les chiffres. Il est à côté des chiffres, jamais dedans : ni les talents ni la Force du joueur n’y comptent. Pour 25 autres, la fréquence manque : l’ordre des listes en suppose une, la page ne la donne pas.
- **Un donjon a jusqu’à trois offres par emplacement** : ce que donne une de ses quêtes, puis, quand cela apporte davantage, ce que porte un boss, puis ce que n’importe lequel de ses monstres laisse quelques fois sur cent passages. Une seule cachait les autres. Ce dernier cas n’est ni le point faible ni la pièce choisie d’office.
- **Les pièces des cinq niveaux suivants** ont leur propre colonne, « Plus tard » : les deux meilleures de tous les lieux, y compris ceux qui donnent déjà mieux aujourd’hui. Elles ne sont jamais choisies d’office. L’Atelier s’ouvre sur « Mon niveau ».
- **Le niveau annoncé** est le plus haut entre celui que la pièce demande et son niveau d’objet moins cinq. Trente-quatre quêtes de classe, dont ce calcul se trompe de trois niveaux ou plus, ont le leur (`given`, `Path.lua`). Une étape dans un donjon compte au niveau de ce donjon. Les plaques attendent le niveau 40, comme les mailles d’un Chasseur ou d’un Chaman, les armes d’hast le niveau 20. Une quête du journal peut être finie : sa récompense n’attend que le niveau écrit sur elle.
- **Un monstre rare vit dans une région.** Le niveau où elle commence se lit dans ce que donnent ses quêtes et ses monstres : le premier quart des niveaux d’objet, moins cinq. Sur trente-six régions connues, l’écart moyen est de 1,6 niveau, le pire de 7. Une épaulière de niveau 30 portée par un monstre des Maleterres n’est donc pas proposée au niveau 39. Sept monstres rares de l’Alliance, chez la Horde, ne donnent leur butin qu’à elle : la référence ne dit pas leur camp, `tools/gear.py` le dit (`PREY`).
- **Le butin de hasard d’un donjon est montré, jamais choisi.** 241 pièces ne tombent que de ses monstres ordinaires, une fois sur des centaines. Elles ne cachent pas celle d’un boss du même lieu, et ne sont ni « ton point faible » ni la pièce choisie d’office.
- **Une baguette est une arme.** Ses dégâts comptent pour un Prêtre, un Mage et un Démoniste, davantage avant le niveau 40. Sans eux, les baguettes sans autre statistique n’étaient jamais proposées. Le Prêtre a ses propres rapports : la baguette et l’Esprit valent plus pour lui, à cause de Spirit Tap. Ils viennent d’un calcul de sa montée avec les sorts de la référence. Le Mage a [les siens](MAGE.md#avant-le-niveau-60), un par école. [Le Démoniste](DEMONISTE.md#avant-le-niveau-60) aussi, un par rôle : Drain de vie prend la place de la baguette.
- **Une deuxième pièce** est montrée pour les quêtes et les artisans, qui rassemblent beaucoup de lieux en un : elle vient d’une autre quête et vaut au moins la moitié de la première. Elle est parfois bien plus proche.
- **Les pièces vertes de l’hôtel des ventes** ont leur lieu, avec ou sans Auctionator. Leur suffixe se tire au sort quand elles tombent, mais les joueurs les revendent sous leur nom. Pour chaque emplacement, DeltaSim pèse chaque suffixe sur chaque pièce à portée et montre le meilleur : « … de Courroux de l’ombre, +27 dégâts d’Ombre » (`greens`, `Goals.lua`). La pièce nommée est un exemple, une autre du même niveau fait aussi bien. Une offre n’est jamais certaine : ce lieu n’est ni « Commence ici », ni le point faible, ni la pièce choisie d’office. Au niveau 28, « du Tigre » bat tout ce que la base connaît sur les épaules, le dos et le torse d’un Chat ; au niveau 40, « de Courroux de l’ombre » sur six emplacements d’un Démoniste.
- **Deux récompenses d’une même quête** ne sont pas deux buts : la page Objectifs écrit « Une récompense au choix » sous chacune, et la page d’un emplacement « une au choix ».
- **Ce qui manque sur l’arme** est dit à part, sous « Avec ce que tu portes déjà » : la meilleure huile ou la meilleure pierre de ce niveau, pesée comme une pièce, tant que l’arme n’en porte pas (`Tips.lua`). La Pierre de feu ou la Pierre de sort d’un Démoniste a sa place à côté de l’huile, et sa propre ligne. [Les poisons d’un Voleur](VOLEUR-CHASSEUR-PALADIN.md#le-voleur-avant-le-niveau-60) aussi, à partir du niveau 20, à côté de la pierre. Le sort qu’un Chaman pose sur son arme aussi : une pierre ou une huile s’y ajoute. Les parchemins d’un Mage s’y ajouteraient de même, mais aucune source ne dit comment il les obtient : ils ne sont pas proposés. Le client ne nomme peut-être qu’une des deux : dès que l’arme porte quelque chose, rien n’est dit. Avec [la bêta](AVANT-60.md), chaque ligne porte son DPS, et deux armes dans la mauvaise main ont la leur, avec un essai en un clic. Les niveaux, les armes et les nombres viennent de la référence (`coats`, `tools/gear.py`). Un Chat frappe une fois par seconde, même avec un bâton : une pierre lui apporte plus qu’à tous les autres. L’huile d’ombre et l’huile de givre frappent à leur heure, sans fréquence connue avant le niveau 60 : elles sont laissées de côté.
- **L’arme d’une quête de classe** est montrée même si le personnage n’a pas appris son type : elle porte « À apprendre », chez un maître d’armes. **Une autre arme d’un type à apprendre** se montre aussi à qui se bat avec elle, dès le niveau 10, quand elle apporte plus d’un septième de ce que vaut celle qu’il tient (`errand`, `Path.lua`) : une épée pour un Voleur qui ne connaît que les dagues. Une seule par page, la meilleure, à côté des autres. Elle dit ce que coûte la première heure, une maîtrise qui part de 1. Elle n’est ni sur la carte, ni choisie d’avance.
- **Une pièce d’artisan** se porte au niveau qu’elle annonce. Pour les autres, c’est le niveau d’objet moins cinq quand il est plus haut.
- **Le point faible** est l’emplacement où il y a le plus à gagner, et le lieu le plus facile qui en donne les trois quarts. Son gain doit sortir de sa marge, sauf à une place vide, et il se tait quand les sacs ont déjà mieux pour cette place.
- **Un marchand** vend contre de l’or ce qui peut changer de main, et le matériel blanc. Une pièce liée quand elle est ramassée demande une réputation, des jetons ou un concours : elle attend, comme l’honneur. Le butin d’un donjon dix niveaux au-dessus du personnage n’est pas un but non plus.
- **Un bâton prend deux mains.** Pour qui lance des sorts, une arme à une main et un objet en main gauche font souvent mieux qu’un bâton, et aucun des deux ne le dit seul. Quand un bâton est porté, la page de la main droite montre les écarts de la paire, « + » et le nom de l’objet, avec l’endroit où le trouver. « Essayer » met les deux. L’infobulle, les quêtes et les jets font de même avec l’objet que le joueur a déjà, dans ses sacs ou à la banque. Sans objet, une arme qui vaut au moins la moitié du bâton n’est pas une perte : « Libère ta main gauche pour un objet ». Une arme à une main déjà meilleure seule garde ses nombres, et la main qu’elle libère compte dans l’ordre. [Le Chasseur](VOLEUR-CHASSEUR-PALADIN.md#le-chasseur-avant-le-niveau-60) lit de la même façon deux armes contre une arme à deux mains.
- **Une idole, un libram ou un totem n’a qu’un effet**, sans aucune statistique : `W.relic` (`Path.lua`) garde pour chaque rôle du Druide, du Paladin et du Chaman ceux qui l’aident, dans un ordre écrit à la main, avec leur effet en une phrase. Ils restent « à regarder », jamais conseillés. Avant le niveau 52, la page d’un Paladin dit que seuls les enchanteurs font des librams, pour eux-mêmes. Devant une pièce portée que personne n’a rangée, la page dit que DeltaSim ne compare pas ces effets, au lieu de « Rien de mieux ».
- **Un objet épique qui se lie quand il est équipé** tombe de n’importe quel monstre : le lieu connu est celui où quelqu’un l’a vu un jour. Il n’est pas un but avant le niveau 60, seulement une offre de l’hôtel des ventes. La Fiery War Axe n’est donc jamais le conseil d’un Paladin de niveau 39.
- **Sans source connue**, une pièce qui se lie quand elle est équipée se vend à l’hôtel des ventes : 2 595 pièces l’annoncent au lieu de « Source inconnue ».

`tests/progression.py` rejoue ce Paladin (`paladin`) et refait chaque compromis avec des poids écrits à part. `tests/experts/` garde les choix attendus pour chaque classe : pour un personnage précis, ce qui doit être proposé en premier, ce qui doit être annoncé pour plus tard et ce qui ne doit jamais l’être. Claude les a écrits, classe par classe, d’après les données du jeu et de la référence. Aucun joueur ne les a relus : si le tien dit autre chose, [c’est lui qui compte](../CONTRIBUTING.md).

## Au niveau 60, dès le niveau 50

Beaucoup de joueurs craignent de vendre une bonne pièce. À partir du niveau 50, l’infobulle ajoute une ligne quand la pièce est nettement meilleure au niveau 60 : « Garde cette pièce pour le niveau 60 ». Avec Maj, elle en donne le nombre : « Au niveau 60 : +14 DPS, à 5 près ».

- **L’hypothèse est nommée** avec Maj, sous le « ? » de la réponse et dans la fenêtre : l’équipement porté aujourd’hui, les talents de la destination, aucune préparation, le combat réglé dans DeltaSim. Sans destination, ce sont les talents connus les plus proches des siens, et c’est écrit.
- **Les combats sont ceux du niveau 60.** `tests/leveling.py` compare chaque réponse, combat par combat, à celle d’un personnage de niveau 60 avec le même équipement et les mêmes talents : même écart, même marge, au dernier chiffre.
- **Ce nombre ne se mélange jamais** à la réponse du jour, qui reste une comparaison de statistiques.
- **« Garde cette pièce pour le niveau 60 »** : elle n’est pas mieux aujourd’hui, et son gain au niveau 60 dépasse sa marge. Les sacs lui donnent le signe ambre, la page Équipement un groupe à part, et une récompense de quête n’est plus conseillée à la vente.
- **Silence** si la pièce ou la pièce portée au même endroit est absente du catalogue du niveau 60, si les armes portées ne permettent pas les talents choisis, si un effet n’est pas simulé, ou en mode EP. Une autre pièce portée inconnue au niveau 60 ne compte d’aucun côté, et l’infobulle le dit.
- **Les calculs** passent après les réponses du jour, l’objet survolé d’abord, puis la récompense de quête affichée, puis les sacs. Ils s’arrêtent en combat. Un niveau de plus ou une reconnexion ne les refait pas.

## Le niveau des pièces, niveau après niveau

Page Combat, ou Rôle pour une classe sans moteur, **Ma progression**. Elle ne suit pas le DPS avant le niveau 60, même quand [la bêta](AVANT-60.md) en donne un : la vue montre le niveau moyen des pièces portées, celui que le jeu écrit sur la fiche de personnage à partir du niveau 10, et les pièces arrivées à chaque niveau. C’est un repère et la page le dit : une pièce d’un niveau plus bas peut mieux convenir. Le nombre vient du client (`GetAverageItemLevel`), il est relu à chaque changement. [La même vue au niveau 60](FENETRE.md#ma-progression) suit le DPS.

## La barre du verdict

Sans combat simulé, une comparaison a la même barre que le DPS, dans l’infobulle, la page Équipement, celle d’un emplacement, les quêtes et les jets de butin. Vert à droite, rouge à gauche, ambre quand DeltaSim ne peut pas trancher. À la place du DPS se lit l’écart qui pèse le plus, « -16,9 dégâts/s ». Aucun nombre ne résume la pièce, et aucun DPS n’est inventé. Avec [la bêta](AVANT-60.md), le DPS estimé prend la place de cet écart, et le poids de tout ce qui sert à tuer. Pour un tank, c’est sa survie, et tout ce qui sert à tenir.

![Moins bien, mieux, incertain](media/barre-38.png)

`W.tilt` (`Path.lua`) pèse chaque écart, puis demande de combien chaque poids peut se tromper. La réponse est nette quand la marge ne passe pas de l’autre côté.

| Ce qui change | Marge de son poids |
| --- | ---: |
| Force, Agilité, puissance d’attaque, dégâts de l’arme, dégâts des sorts, soins | 20 % |
| Dégâts d’une seule école | 30 % |
| Critique, hâte, expertise | 40 % |
| Intelligence, Esprit, mana | 60 % |
| L’Esprit et la mana par 5 s d’un soigneur, et en sens inverse son Intelligence, comptés ensemble | [80 % et 20 %](#ce-que-vaut-la-mana-dun-soigneur) |
| Toucher, qui ne sert plus passé un plafond | 80 % |
| Endurance et armure de qui est là pour tuer : c’est à lui de dire ce qu’elles valent | 100 % |
| Un tank sans son nombre, avant le niveau 10 ou la bêta éteinte | 40 % pour tenir, 60 % pour le reste |
| Un tank qui lit [sa survie](AVANT-60.md#les-trois-tanks), un soigneur [ses soins](AVANT-60.md#les-quatre-soigneurs) | celle de son nombre, 100 % pour le reste |

- **Les marges s’ajoutent** comme des erreurs indépendantes, et le total est élargi d’un quart, sauf la mana d’un soigneur. Quand tous les écarts vont dans le même sens, le poids de chacun ne change pas la réponse.
- **Ce qu’aucune statistique ne dit** a sa propre marge : la vitesse de l’arme, un effet compté pour une partie, et tout ce que rapporterait un effet que personne ne lit.
- **Une maîtrise qui repart de 1** ne peut que coûter : la barre dit « incertain » quand la première heure annule le gain.
- **Lâcher une arme à deux mains** pour une arme à une main coûte aussi les talents et les coups qui la demandent, trois dixièmes de ce qu’elle frappe au plus.
- **La moitié de la barre** vaut un septième du poids de toute la tenue, soit environ cinq centièmes de ce que fait le personnage : la même mesure que la barre du DPS.
- **Une pièce pour plus tard** garde sa couleur : la jeter ou la garder se lit tout de suite.
- **Plusieurs récompenses supérieures** : l’une est « Meilleur choix » quand elle apporte au moins plus que les autres au mieux, quel que soit leur emplacement.

**Mesuré.** `tools/tilt.py` habille des personnages de niveau 59 au hasard, change une pièce, et rejoue l’échange dans les combats du niveau 60, seul contre une cible. Sur 3 908 échanges et dix-huit façons de se battre, la réponse est nette 56 fois sur cent, et les combats la contredisent 1,6 fois sur cent, de plus de 0,3 % du DPS. La plupart du temps, le personnage manque de mana à la fin d’un combat de quarante secondes. En vingt secondes, plus près d’une vraie montée de niveau, c’est 0,9 fois sur cent, sur 2 601 échanges. Pour un tank, [le calcul de sa survie](AVANT-60.md#les-trois-tanks) répond, pour un soigneur [celui de ses soins](AVANT-60.md#les-quatre-soigneurs), et aucune réponse ne va contre eux.

### Ce que vaut la mana d’un soigneur

Deux soigneurs habillés pareil n’en font pas la même chose. Quand le groupe est en danger, c’est la force d’un soin qui compte. Quand rien ne presse, c’est la mana de tout le donjon, qui décide des pauses. [Le calcul](AVANT-60.md#les-quatre-soigneurs) tient les deux bouts, et les statistiques qui rangent les listes pèsent leur milieu, avec la tenue et les talents d’un soigneur ordinaire de ce niveau :

| En points de soin | Niveau | Intelligence | Esprit | Mana par 5 s |
| --- | ---: | ---: | ---: | ---: |
| Prêtre | 10, puis 30 | 0,55, puis 0,65 | 1,1, puis 1,4 | 3,3, puis 3,7 |
| Paladin | 10, 30, 40 | 0,45, 0,5, 0,6 | 1,5, 1, 1,2 | 2,6, 3, 3,3 |
| Chaman | 10 | 0,75 | 1,8 | 3,8 |
| Druide | 10, puis 30 | 0,55, puis 0,65 | 1,2, puis 1,6 | 3,1, puis 3,7 |
| Druide avec le talent Bloom | 10, puis 30 | comme lui | 2,1, puis 2,5 | comme lui |

**La marge suit les deux bouts.** Un point d’Esprit ou de mana par 5 s vaut un cinquième de cela en danger, presque le double sur le donjon. Un point d’Intelligence vaut un cinquième de plus en danger, un cinquième de moins sur le donjon. Ils se trompent donc ensemble, l’Intelligence dans l’autre sens, et leur marge se compte sur leur somme. La réponse n’est nette que si elle vaut dans les deux cas. Sinon, « Soigne plus, mais moins de mana », ou « Plus de mana, mais soigne moins » (`V.sides`, `tests/healers.py`).

L’Intelligence d’un soigneur reste rangée sous « Pour la mana », et non sous « Pour soigner ».

**Au niveau 60**, rien de cela ne sert : [les combats](CLASSES.md#les-soins) comptent la mana, et la durée choisie dit ce qu’elle vaut.

## Pour tuer, pour tenir

Une réponse incertaine range ses écarts sur deux lignes, et dit pourquoi sous la barre. Si tous les écarts de dégâts vont dans un sens et tous ceux d’Endurance, de points de vie et d’armure dans l’autre, elle porte leur nom : « Mieux pour tuer, moins bien pour tenir ». Sinon c’est un « Compromis », plutôt favorable, plutôt défavorable, ou aucun des deux.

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
5. Ce que rend `GetTemporaryEnchantmentInfo` pour une arme qui porte à la fois une huile et la pierre d’un Démoniste, ou une pierre et le poison d’un Voleur.
6. Les quêtes des trois démons du Démoniste, aux niveaux 10, 20 et 30 : trois guides les donnent, la référence ne connaît que les sorts.
