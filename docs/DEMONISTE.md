# Le Démoniste et son démon

Au niveau 60, l’Affliction, la Démonologie et la Destruction se battent : cinq façons de jouer, celles de la [page de WoWSims Forever](https://github.com/wowsims/forever/tree/a04b1478e8bd6305b8d318d51195fcb369f7fe2c/ui/specs/warlock/dps), avec leurs talents, leurs tenues et leurs priorités, à la révision épinglée. Affliction et Destruction en est partie le 21 décembre 2026 : `tools/kept` garde sa liste et sa tenue de raid. [Avant le niveau 60](#avant-le-niveau-60), une bêta joue ses combats à son niveau, et ses statistiques ont leurs propres poids.

En bref : l’écart moyen avec WoWSims est sous 0,2 % à une cible, un combat coûte moins cher que celui du Voleur, et l’horloge est celle du [Mage](MAGE.md). Sa vie n’est jamais comptée : Connexion suppose que quelqu’un le soigne, et la page Combat le dit.

## Les fichiers

| Fichier | Ce qu’il contient |
| --- | --- |
| `WarlockCombat.lua` | tout ce qui n’est qu’à lui : nombres des sorts et des talents, ensembles, bijoux, pierres, démons, cinq listes de priorités, habitudes, icônes |
| `CasterEngine.lua`, `CasterProfiles.lua`, `Casters.lua` | [ce que tout lanceur de sorts partage](MAGE.md#les-fichiers) |
| `Warlock.lua` | ses rôles, ses tenues et ses poids, écrits par `tools/gear_modules.py` |

`tools/caster_bench.go` produit les références (`warlock_*refs.json`), `tests/casters.py` compare, `tests/warlock.py` contrôle les règles.

## Ce qui est simulé

- **Les cinq listes** : Affliction avec Wrack, Affliction et Destruction, Démonologie de Feu, Démonologie d’Ombre, Destruction. La liste suit les talents, ou le choix du joueur dans l’Atelier parmi celles que ses talents permettent. Wrack porte la sienne. Sans lui, chaque talent compte pour ce qu’il apporte à une liste, environ un point pour un pour cent de dégâts (`carried`, `WarlockCombat.lua`) : la Démonologie garde sa liste sans Demonic Brand quand Énergies et Connaissance démoniaques nourrissent son Diablotin.
- **Un combat de moins d’une minute change la liste.** Un fléau qui attend son tour arrive trop tard pour battre. La liste d’Affliction les pose tous d’abord, puis finit par Trait de l’ombre pour qui n’a pas Wrack : un Démoniste que l’Affliction a nourri la joue alors. La durée lue est celle du combat demandé, jamais celle qui est tirée autour, à cinq secondes près : les deux tenues d’une comparaison jouent la même liste.
- **Les fléaux** : Corruption, Siphon de vie, Bane of Agony, Bane of Doom, la brûlure d’Immolation, Wrack. Chaque battement lit la puissance et les améliorations de son instant, et peut être critique. Une liste relance un fléau quand il finit, ou quand il vaut encore plus que son meilleur sort simple. Siphon de vie suit Corruption dans toutes les listes pour qui l’a pris : +1,9 % en moyenne là où la page de WoWSims n’en parle pas.
- **Une malédiction** : celle des éléments. Un seul Bane à la fois par ennemi.
- **Connexion**, l’Esprit qui s’y ajoute, le talent, la part qu’en reçoit le démon.
- **Les fragments d’âme** : 32 au départ, comme sur la page. Feu de l’âme et Brûlure de l’ombre en prennent un, Ombre et flammes en rend.
- **Le démon** : Diablotin, Succube, Marcheur du Vide ou Chasseur corrompu. Il frappe, lance Éclair de feu ou Fouet de la douleur, dépense sa propre mana, attend quand elle manque, et porte la Marque démoniaque.
- **Le démon sacrifié** : Ombre pour le Diablotin, Feu pour la Succube, mana pour le Marcheur du Vide. Sans Demonic Pact, il n’en reste aucun à côté de lui : DeltaSim garde alors le démon, qui vaut 7,6 % de plus en moyenne que son sacrifice, sauf dans la liste de Wrack, dont la page sacrifie le Diablotin. Qui joue cette liste sans avoir Wrack garde le sien.
- **Les talents** qui changent un sort, un fléau ou le démon, dont Crépuscule, Ombre et flammes, Trait de l’ombre amélioré, Décimation, Maître démonologue, Lien spirituel, Connaissance démoniaque, Siphon d’âme.
- **La pierre sur l’arme**, de sort ou de feu, à côté de l’huile. Celle qu’il fabrique est dans Préparation, Consommables.
- **Les pièces** : tout ce que lit déjà le Mage, et ses propres ensembles (champs de bataille, Zul’Gurub, Ahn’Qiraj, Fléau, Demonheart), The Black Book, le Charme de destruction de Hazza’rah.
- **Plusieurs cibles** : la malédiction et les fléaux sur chacun, Bane of Havoc, et Flammes infernales à partir de trois ennemis. Les deux listes d’Affliction de WoWSims restent à distance et n’ont pas Flammes infernales : DeltaSim joue alors celle de Destruction avec leurs talents. Avec Demonic Pact, la Démonologie d’Ombre joue celle de Feu à partir de trois ennemis : le Diablotin à ses côtés, la Succube sacrifiée pour Flammes infernales. Le choix se fait au nombre d’ennemis, mesuré sur les deux tenues de la page, de 30 à 300 secondes, sauf la ligne qui dit sa durée :

| Talents | Liste jouée | À partir de | Seul | Préparation de raid |
| --- | --- | ---: | ---: | ---: |
| Affliction et Destruction | Destruction | 2 ennemis | +5 à +13 % | +5 à +13 % |
| Affliction et Destruction | Destruction | 3 ennemis | +19 à +36 % | +8 à +20 % |
| Wrack, en 15 à 45 secondes | Destruction | 3 ennemis | +5 à +29 % | −9 à +14 % |
| Wrack | Destruction | 4 ennemis | +7 à +32 % | −5 à +15 % |
| Wrack | Destruction | 5 ennemis | +66 à +148 % | +51 à +96 % |
| Démonologie d’Ombre | Démonologie de Feu | 3 ou 4 ennemis | +8 à +17 % | +7 à +15 % |

- **Wrack contre quatre ennemis en raid** est le seul cas partagé : +10 à +15 % en 30 secondes, −1 à −5 % à partir d’une minute, et seulement avec le flacon de puissance suprême. Sans ce flacon, la Destruction gagne partout. Attendre un cinquième ennemi coûterait davantage à tous les autres.
- **Wrack contre trois ennemis** passe à la Destruction sous cinquante secondes. Avec tous les consommables d’un raid, il y perd jusqu’à 3 % en 30 secondes et 9 % en 45 ; partout ailleurs, il y gagne. Au-delà, il garde ses fléaux : à 55 secondes, la Destruction lui coûterait 8 à 15 %, seul ou avec tous ces consommables.
- **La liste d’Affliction sans Wrack** laisse la place à la Destruction contre deux ennemis, comme dans un long combat, et contre trois en moins d’une demi-minute.

**Chaque choix du joueur se coupe à part** dans l’Atelier, page Adversaire : la malédiction, chaque fléau, Malédiction amplifiée, la marque, Feu de l’âme, Conflagration, Brûlure de l’ombre. Le démon qui l’accompagne et celui qu’il a sacrifié se choisissent aussi. Le dernier rang de trois sorts vient d’un livre.

## Écarts mesurés

Façon par façon, dans [VALIDATION.md](../VALIDATION.md#démoniste) : moins de 0,2 % en moyenne à une cible, 0,5 % au pire. 1 000 combats de DeltaSim par cas, 4 000 de WoWSims. Les statistiques de la fiche sont égales au dernier chiffre sur les 265 cas.

- **Les cas** : la tenue d’avant les raids et celle de raid de sa page, seul, en raid et avec tous les consommables, cinq peuples, 45, 180 et 300 secondes. Affliction et Destruction porte avant les raids la tenue de la liste avec Wrack.
- **Une pièce changée** (un bijou, un bâton, un enchantement ou un ensemble entier) : 66 cas, 0,5 DPS d’erreur en moyenne, 3,6 au plus. Les 56 qui valent au moins 2 DPS vont dans le même sens dans les deux moteurs.
- **La liste que choisissent les talents** laisse 0,35 % en moyenne à la meilleure des cinq, 10 % au pire, sur 1 358 Démonistes : modèles auxquels il manque un à trois talents, arbres ordinaires, talents tirés au hasard. La règle d’avant laissait 0,9 % et 24 %. WoWSims le confirme : la page de Démonologie de Feu sans Demonic Brand fait 610 DPS avec sa liste, 536 avec celle de Destruction. `python tests/lists.py WARLOCK` refait le contrôle sur 157 arbres, en 180 et en 45 secondes.
- **Dans un combat court**, 290 Démonistes que la règle n’a pas servis à régler, avec les améliorations d’un raid. Le tableau dit ce que la liste choisie laisse à la meilleure des cinq, en moyenne puis au pire. À partir d’une minute, rien ne change : 0,6 % en 60 secondes, 0,4 % en 180 et en 300.

| Combat | Avant | Maintenant |
| --- | ---: | ---: |
| 15 secondes | 6,9 %, 28 % | 0,6 %, 10 % |
| 22 secondes | 6,2 %, 22 % | 0,9 %, 14 % |
| 30 secondes | 2,7 %, 14 % | 0,5 %, 9 % |
| 45 secondes | 1,0 %, 9 % | 0,6 %, 6 % |
| 15 secondes, trois ennemis | 4,1 %, 31 % | 2,9 %, 19 % |
| 45 secondes, trois ennemis | 1,8 %, 28 % | 0,7 %, 7 % |

- **WoWSims le confirme** sur la page Affliction et Destruction, avec sa tenue d’avant les raids : Solo, 499 puis 610 DPS ; ouverture d’un raid, 586 puis 634 ; Donjon, 658 puis 665. Avec sa tenue de raid, 20 et 9 % de plus, et rien en Donjon. En trois minutes, sa propre liste reste devant : 568 contre 548.
- **Démonologie d’Ombre en Solo** joue celle de Feu : 668 puis 708 DPS avec la tenue d’avant les raids, 790 puis 768 avec celle de raid. Les pièces ne changent pas la liste, et c’est voulu : deux tenues comparées jouent la même. Le choix gagne en moyenne, pas à chaque fois.
- **Démonologie de Feu sans Demonic Brand : 1,5 % au-dessus de WoWSims, et c’est voulu.** La liste de sa page lance Douleur brûlante dès que la Marque manque. Sans le talent, WoWSims ignore ce morceau de la condition, et ne garde que « pas deux de suite » : Douleur brûlante passe alors avant Immolation, Corruption et Feu de l’âme. Rejouée ainsi, la liste donne 610,2 DPS contre 610,4 dans WoWSims. DeltaSim ne renouvelle pas une marque qui n’existe pas : 619,8, avec 6,6 Feu de l’âme par combat contre 4,4.
- **Les choix du joueur** : quatorze démons, sacrifices et malédictions, comparés de la même façon, à 0,7 DPS au plus. C’est là qu’une erreur s’est montrée : Maître démonologue ne donne aucun dégât avec le Marcheur du Vide ni avec le Chasseur corrompu.
- **La recherche de la meilleure tenue**, partie d’une tenue de donjon et ouverte à tout le jeu : 934 DPS contre 944 pour la tenue de raid de WoWSims en Affliction, 970 contre 958 et 963 contre 962 en Démonologie de Feu et d’Ombre, 917 contre 912 en Destruction. Sans enchantement, sur 1 500 combats, et sans honneur, réputations ni jetons, dont se sert celle de WoWSims.

Pour refaire ces nombres : `python tests/combat_check.py --casters --save`, puis `multi_check.py` et `varied_check.py` avec les mêmes mots. `RS_DETAILS=all` montre le premier technique par technique.

## Règles à ne pas reperdre

Chacune a été trouvée dans le code Go ou dans ses traces. `tests/warlock.py` en vérifie 31, chacune sur un combat joué événement par événement.

**Les fléaux**

- **Le dernier battement tombe à l’instant où le fléau finit**, avant tout ce qui se passe au même instant. Un fléau relancé à l’instant d’un battement le garde (`sim/core/dot.go`).
- **Bane of Agony** monte par tiers de sa durée : la moitié de sa base, toute, la moitié de plus. Sa part de puissance ne bouge pas. Malédiction amplifiée multiplie tout le battement, et part avec le Bane qui touche (`sim/warlock/agony.go`).
- **Bane of Doom** ne frappe qu’une fois, après 60 secondes. Les listes ne le lancent que si le combat dure encore assez (`sim/warlock/doom.go`).
- **Wrack** fait battre deux fois plus vite Corruption, Bane of Agony et Siphon de vie. Les battements ajoutés tombent entre deux battements ordinaires, en dernier de leur instant (`sim/warlock/wrack.go`). Le joueur le coupe quand Corruption ou Bane of Agony a fini, jamais avant deux battements (`ui/specs/warlock/dps/builds/aff_wrack.build.json`, `interruptIf`).
- **La pénétration ne sert pas aux battements** (`sim/core/spell_resistances.go`).
- **Un fléau posé compte comme un sort qui blesse** pour Toucher de la tombe du Réprouvé et pour le Jugement de sagesse. Les battements ne comptent pas (`sim/core/racials.go`).

**Les sorts**

- **Résister en bloc** : Immolation, Incinérer, Brûlure de l’ombre, Bane of Agony, Voile mortel et Éclair de feu font autre chose que des dégâts. Un point de pénétration leur retire un sixième de point de raté sur cent (`sim/core/spelldata/spell.go`, `IsBinary`).
- **Incinérer** fait un quart de plus sur une cible qui brûle, puissance comprise (`sim/warlock/incinerate.go`).
- **Trait de l’ombre amélioré** : un critique ajoute 20 % aux dégâts d’Ombre que lui seul fait à cette cible, effets de ses pièces compris, pendant douze secondes (`sim/warlock/talents_destruction.go`).
- **Ombre et flammes** : Conflagration ne fait plus disparaître Immolation, elle donne de l’Ombre ; Brûlure de l’ombre donne du Feu et rend son fragment (`sim/warlock/talents_destruction.go`).
- **Décimation** : sous 35 % de vie, Trait de l’ombre et Douleur brûlante rendent Feu de l’âme rapide et sans fragment. WoWSims lit ces 35 % sur la durée du combat (`sim/warlock/talents_demonology.go`).
- **Eureka!** du Gnome ne baisse ni le prix des Banes et de Corruption, ni celui d’Incinérer, et n’ajoute rien à Incinérer (`sim/core/racials.go`, masques du sort 1259821).
- **Révélation** sert aussi au coup direct d’Immolation, et au premier battement critique de Wrack. Chaque seconde de Flammes infernales peut la déclencher, sur le premier ennemi touché, et la suivante est alors critique sur tous (`sim/common/forever/enchants.go`).
- **Sa malédiction remplace celle du raid** : un autre Démoniste ne la pose plus (`sim/warlock/warlock.go`). S’il l’éteint, celle du raid reste.

**Le démon**

- **Il relit son maître toutes les 5,25 secondes**, à partir d’un moment tiré au hasard. Un bijou lui arrive en retard et le quitte en retard (`sim/core/pet.go`).
- **Il reçoit** 10 % des dégâts des sorts de son maître, 17 % en puissance d’attaque, tout son critique, son toucher (8/17 pour les coups) et sa vitesse (`sim/warlock/pets.go`, `petStatInheritance`).
- **Sa vitesse est double** : ses sorts suivent celle des sorts de son maître, ses coups celle des coups. Une cote de hâte passe entière aux deux, Arcanum of Rapidity aussi. La pierre de sort et le reste de l’équipement n’accélèrent que ses sorts (`sim/warlock/pets.go`, `sim/core/pet.go`).
- **Le coup** suit la table des créatures : la Succube en fait 69,8 %, en deux secondes, et 17 % de moins pour les attaques d’un démon (`sim/warlock/pets.go`).
- **La Marque démoniaque** a six charges et dix secondes. Chaque coup ou sort du démon qui touche en prend une. Ce coup est de Feu avec le Diablotin, d’Ombre avec les autres, et lit la puissance du maître (`registerDemonicBrand`).
- **Maître démonologue** ne donne des dégâts qu’avec le Diablotin, en Feu, et la Succube, en Ombre.
- **Il part à côté de son maître** et marche huit mètres par seconde : son premier coup tombe à 1,9 seconde, son premier sort juste après. Toutes les listes, sauf Affliction et Destruction, l’envoient une seconde avant le combat (`sim/warlock/pets.go`, `prepullActions`).

**Les listes**

- **Une décision est prise à la fin de chaque sort**, avant que son effet se voie. Une liste qui demande « est-il en train de lancer ce sort ? » en tient compte (`sim/core/apl.go`).
- **À partir de trois ennemis, il marche d’abord vers eux** : les bijoux et Eureka! attendent ce premier pas. Pendant une recharge globale, il regarde encore à chaque temps de réaction, et le dernier de ces regards choisit : un fléau qui finit juste après compte pour présent (`sim/core/apl.go`, `looksThroughGCD`).
- **Une amélioration se voit après 150 à 350 millisecondes** pour les listes qui demandent le temps de réaction.
- **Plusieurs cibles** : trois listes marchent vers les ennemis, et regardent encore pendant la recharge globale. Celle de l’Affliction et Destruction pose chaque fléau sur tous avant de passer au suivant, tant qu’il vaut plus que son meilleur sort simple (`sim/core/apl_actions_casting.go`, `strictMultidot`).
- **Un objet qui frappe à dix ou quinze mètres** ne sert pas à vingt : Briquet de Smokey, Gourde de Tonnebière, Cape de feu (`sim/core/spelldata/resolve_spell.go`).

## Limites

- **Sa vie.** Connexion et Flammes infernales lui coûtent de la vie : elle n’est jamais comptée. Une Connexion prend plus de 400 points.
- **Drain de vie, Drain d’âme, Pluie de feu et Peur** ne sont dans aucune liste de la référence. Ils n’ont pas de combat ici.
- **Invoquer un autre démon pendant le combat** n’est pas joué. Le Doomguard de Bane of Doom non plus : WoWSims ne le compte pas.
- **Plusieurs cibles** : Bane of Havoc ne recopie pas les coups des bijoux.
- **Liste avec Wrack** : dans WoWSims, une ligne éteinte empêche Eureka! et Heart of the Scale de servir. Ici ils suivent la règle de ses voisins : les trois fléaux en place. Avec plusieurs cibles, elle ne se sert ni de Fureur sanguinaire, ni de Weakness Analyzer, ni de la potion de dégâts, comme dans WoWSims.
- **Temps de réaction** : dans les listes de Démonologie et de Destruction, un bijou part avec le sort suivant plutôt qu’au milieu d’une recharge.
- « Un effet n’est pas compté » s’affiche pour [les mêmes pièces que chez le Mage](MAGE.md#limites), et pour Pimgib’s Collar, dont personne n’a mesuré l’effet.

## Écarts voulus

- **Un bijou n’arrête pas la main.** Quand un bijou revient dans moins de 0,4 seconde, la liste de WoWSims l’attend sans rien lancer. DeltaSim lance le sort suivant, comme un joueur, et s’en sert ensuite. Sur 45 secondes, la Démonologie d’Ombre y gagne un Trait de l’ombre qui touche encore avant la fin. C’est le plus grand écart de cette page : +0,5 % dans le cas enregistré, +0,8 % sur 18 000 combats.
- **Deux bijoux d’un même temps de recharge** : DeltaSim suit le meilleur ordre (`UseOrder.lua`), WoWSims celui des emplacements. Les comparaisons suivent les emplacements.

## À mesurer en jeu

WoWSims dit lui-même ne pas être sûr de ces points (`sim/warlock`, « TODO ») :

- la part de chaque statistique que reçoit le démon, lue sur la Succube seulement, et ses coups au niveau 60. Celles du Chasseur corrompu n’ont jamais été lues ;
- si le critique du maître passe vraiment à son démon ;
- si Lien spirituel et les dégâts du démon comptent dans la Marque démoniaque ;
- si Bane of Agony lit la puissance à chaque battement ;
- si l’Immolation d’un autre Démoniste suffit à Incinérer ;
- si les 20 % de Demonheart s’ajoutent à Connexion améliorée, ou la multiplient.

Et, propre à DeltaSim : l’ordre de ses sorts et son rythme se jugent avec « Mes vrais combats », et les noms français de Wrack, Bane of Agony, Bane of Doom et Bane of Havoc viennent du client. Hors du jeu, ils restent en anglais.

## Ce que vaut un point au niveau 60

La page de la référence ne publie aucun poids, mais son simulateur les donne : `tools/weights_bench.go` joue ses cinq spés avec un peu plus de chaque statistique. Les parts d’Ombre et de Feu rangent les pièces avant leurs combats (`D.uses`). Aucun de ces nombres n’entre dans un DPS.

| Un point, contre un dégât des sorts | Ombre | Feu | Intelligence | Esprit | Toucher | Critique | Hâte | Pénétration |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Affliction | 1,00 | 0 | 0,26 | 0,02 | 0,62 | 0,76 | 0,34 | 0,26 |
| Affliction et Destruction | 0,91 | 0,09 | 0,35 | 0,12 | 0,98 | 0,81 | 0,84 | 1,27 |
| Démonologie, Feu | 0,25 | 0,81 | 0,35 | 0,07 | 1,23 | 0,61 | 0,91 | 1,35 |
| Démonologie, Ombre | 0,91 | 0,09 | 0,46 | 0,12 | 1,35 | 0,93 | 1,02 | 1,46 |
| Destruction | 0,33 | 0,68 | 0,36 | 0,15 | 0,06 | 0,73 | 0,84 | 1,41 |

3 000 combats de trois minutes par nombre, une cible, l’équipement et les réglages de sa page. Marge : 0,05 à 0,11 sur le toucher, moins ailleurs. L’Endurance n’ajoute aucun dégât. La tenue de la page de Destruction a déjà presque tout son toucher. La hâte compte aussi par le démon qui la reçoit : 0,29 de plus en Démonologie Feu, 0,17 en Démonologie Ombre. Dans les listes (`Path.lua`), les autres poids sont ceux d’une mesure plus ancienne, qui en est proche, sauf pour la Destruction.

## Avant le niveau 60

**Avec la bêta** ([AVANT-60.md](AVANT-60.md)), chaque sort et chaque démon prend le dernier rang appris, et la liste est celle des vrais Démonistes :

- **Ses maux d’abord** : Bane of Agony, Corruption, Siphon de vie, Immolation, puis Trait de l’ombre. Avec Wrack, lui, sans Immolation.
- **Douleur brûlante** avec la Marque démoniaque. En Destruction, Conflagration et Brûlure de l’ombre en plus.
- **La baguette** finit les cinq dernières secondes avant le niveau 40, sauf avec Wrack ou la Marque.
- **Le démon qui est à côté de lui**, un Diablotin sinon. Sur 160 vrais Démonistes, 84 ont un Diablotin et 55 une Succube.

Deux nombres viennent des vrais combats, parce que WoWSims ne les a pas : le démon a cinq points de critique de plus, et le Diablotin lance un trait toutes les 2,44 secondes. Sa mana avant le niveau 60 et les rangs qu’il a appris sont supposés.

Sans la bêta, la page compare des statistiques ([PROGRESSION.md](PROGRESSION.md#quelles-pièces-proposer)).

Ses trois rôles ont chacun leur ligne dans `Path.lua`. Les nombres viennent d’un petit calcul, qui n’est pas dans le dépôt : un Démoniste habillé pour son niveau tue des monstres seul, l’un après l’autre, puis entre dans un donjon, avec les rangs de sorts, les talents, les démons, les créatures, la nourriture et l’eau de la référence. La vie et la mana de base avant le niveau 60, la marche entre deux monstres et la part des coups que prend son démon y sont supposées. Ils trient les pièces et ne s’affichent jamais.

| Ce qui pèse, contre un dégât des sorts | D’où vient le nombre |
| --- | --- |
| Endurance, Intelligence et Esprit 0,3 | Connexion change un point de vie en un point de mana, et chaque point d’Esprit en ajoute un (`sim/warlock/lifetap.go`). Un point d’Endurance vaut 15 points de vie (EV-0245), un point d’Intelligence 15 de mana. Le calcul leur donne 0 à 0,5 : un Démoniste manque rarement de mana. La Destruction en dépense plus : Intelligence 0,35 |
| Mana / 5 s 0,8, vie / 5 s 0,6 | La vie rendue paie ses sorts elle aussi : 0,4 à 1,3 selon le niveau, plus de 2 entre les niveaux 20 et 30, quand il mange plus qu’il ne boit |
| Baguette 6, puis 4,5 au niveau 15 | Ses sorts rongent, son démon frappe, elle fait le reste. Affliction : 3 au niveau 20, 2 au 25, 1 au 30, quand Drain de vie prend sa place. Les deux autres : 4 au niveau 20, 2 au 30, 1 au 35 ou au 40 |
| Ombre et Feu | Affliction : 0,9 et 0,25, écrit en gris, pour Immolation. Démonologie : 0,8 et 0,35. Destruction : 0,7 et 0,45, puis 0,4 et 0,8 au niveau 40, avec Incinérer |
| Critique et toucher | Affliction : 0,6 et 0,4 fois la règle commune. Cinq points de Suppression ne laissent presque rien à rater, jusqu’aux donjons du niveau 55 |

- **Une pièce qui n’a que de l’Endurance ou de la mana peut être un but** : pour lui, les deux deviennent des sorts.
- **Trois voies de talents** pour monter de niveau. Du haut des arbres, les spés de raid rendent Corruption instantanée au niveau 21, 54 ou jamais, et Conflagration n’arrive qu’au 33. Ici, Corruption est instantanée au niveau 14 pour l’Affliction, la Marque démoniaque est complète au 27, Brûlure de l’ombre s’ouvre au 20 et Conflagration au 25. La voie de la Destruction finit sur les talents du raid.
- **Les quêtes de sa classe.** L’orbe et le bâton de Soran’ruk sont annoncés au niveau 23 : leurs fragments sont sur des monstres de niveau 24, dans les Profondeurs de Brassenoire. La robe du niveau 33 n’a aucun dégât des sorts. Les bâtons du 35 n’aident qu’une école et ne remplacent pas celui de Soran’ruk pour qui en a deux. Au 50, le Temple d’Atal’Hakkar donne Soul Harvester, 73 dégâts d’Ombre.
- **Ses pierres vont avec une huile**, sur la même arme : le client leur donne deux places (effets 54 et 360, `sim/core/database.go`). La page Équipement dit donc les deux. Pierre de sort pour l’Ombre, aux niveaux 36, 48 et 60. Pierre de feu pour le Feu, aux niveaux 28, 36, 46 et 56. La Destruction prend celle du Feu dès le niveau 40, avec Incinérer. L’Atelier n’en pose qu’une à la fois, l’huile ou la pierre.
- **À l’hôtel des ventes**, une pièce verte « of Shadow Wrath » bat la meilleure pièce connue pour six emplacements sur neuf au niveau 40, pour l’Affliction. L’Atelier les montre. « Où trouver mieux » ne les montre pas : personne ne sait quel suffixe tombera.
- **Vérifié contre ce que disent les joueurs.** Le guide que Warcraft Tavern a écrit pour cette version range dans cet ordre les dégâts des sorts et d’Ombre, la baguette jusqu’au niveau 30, l’Esprit et l’Intelligence, puis l’Endurance. Ceux de Method et de Guided.news gardent aussi la baguette jusqu’au niveau 30. L’Endurance monte ici au rang de l’Intelligence : depuis le 1er décembre 2026, un point donne 15 points de vie au lieu de 10. L’outil de timesaver.gg nomme une pièce par emplacement, de 10 à 55, avec ses propres poids : sans aucune pièce portée, la sienne est la première de DeltaSim 46 fois sur cent (45 avant ces nombres), parmi les trois premières 73 fois sur cent (72 avant).

`tests/experts/WARLOCK.json` garde 31 choix attendus, des niveaux 13 à 58.

## Ce qui reste à faire

- Voir la fenêtre dans le vrai client : noms des sorts, icônes, pierres.
- Le jour où WoWSims remet une liste pour Affliction et Destruction, retirer celle de `tools/kept`.
