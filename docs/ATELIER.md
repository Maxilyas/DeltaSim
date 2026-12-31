# L’Atelier

L’Atelier répond à « et si je changeais ceci ? ». Rien n’est équipé, acheté ni dépensé en jeu : tout se passe sur un personnage d’essai.

![Une pièce, un emplacement, tout ce qui peut la remplacer](media/atelier-pieces.jpg)

## Le personnage d’essai

La fiche (`S.sheet`) porte l’équipement, les enchantements, les talents et la préparation. Le vrai personnage (`W.real()`) est l’équipement porté avec les talents appris, sous la même préparation et le même combat.

- Chaque changement relance le total. Tant que quelque chose est à l’essai, [la barre du bas](FENETRE.md#ce-qui-est-à-lessai) est dorée, sur toutes les pages : ce total, l’écart avec la vraie tenue sur les mêmes combats, une image par changement et « Reprendre ma tenue ».
- « À l’essai » liste ce qui diffère, avec une croix pour revenir sur un seul changement. **Revenir en arrière**, dans la barre dorée, défait le dernier, jusqu’à vingt : le bouton n’existe que tant que quelque chose est à l’essai.
- La pièce du joueur reste au-dessus de la liste de son emplacement, quels que soient le filtre et la recherche. Tout lui est comparé. Quand une autre pièce est à l’essai, la liste se compare à l’essai : une ligne bleue le dit, l’essai seul porte le cadre doré, et la pièce du joueur montre ce que coûterait le retour. Une pièce dont personne ne sait d’où elle vient passe après celles qu’on sait trouver. « Laisser vide » est un essai comme un autre.
- **Les poisons se choisissent par paire.** Ce qu’un poison apporte à une main dépend de l’autre. Poison mortel est un seul affaiblissement de cinq charges pour les deux mains, et l’arme qui touche le plus souvent les entretient le mieux. La liste compare sept paires et la tienne (`together`, `RoomPieces.lua`) ; « Main droite » ou « Main gauche » montre tous les rangs d’une seule main. L’infobulle donne les charges en moyenne sur le combat (`stacks`). La référence donne aux deux mains le rang le plus haut ; ici chaque main lance le sien, et un rang plus faible de Poison mortel n’apporte rien à côté d’un plus fort (`Engine.lua`). Avant le niveau 60, la liste ne montre que les rangs que le personnage peut préparer (`K.vial`, `Tips.lua`), et aucun avant le niveau 20.
- **Le poison et la pierre d’une main** ne se perdent pas. Une arme qui ne les prend pas, ou une main vide, les met de côté dans la fiche (`kept`, `M.hold`). Ils reviennent avec la première arme qui les prend. La tenue rendue est donc exactement celle d’avant, et `L.baseline`, ce à quoi tout est comparé, les garde pendant l’essai.

## Cinq salles

![Ce que chaque point de talent rapporte](media/atelier-talents.jpg)

![Ce que le groupe et les sacs apportent](media/atelier-preparation.jpg)

| Salle | Contenu |
| --- | --- |
| Pièces | Un emplacement, ce qu’il porte, et tout le catalogue de la classe. Objet, enchantement, suffixe, poison et pierre. Filtres : tout, hors raid (mon niveau, avant 60), mes affaires, suivies. « Tout le personnage » compare les enchantements de tous les emplacements, par gain ou par pièce d’or. Sans combat, chaque image porte le signe de sa réponse : flèche verte, flèche rouge ou « ± » ([la barre](PROGRESSION.md#la-barre-du-verdict)) |
| Talents | Les trois arbres. Chaque talent montre ce qu’il rapporte ou ce que coûterait son retrait. [Mes meilleurs talents](#mes-meilleurs-talents), spécialisations connues, races, code WoWSims |
| Préparation | Améliorations du groupe, consommables, affaiblissements de l’ennemi, poisons et pierres, chacun avec sa valeur. **Sur l’ennemi** range les affaiblissements par famille : dans les deux qui baissent l’armure, un seul compte et un clic remplace l’autre. La page dit si c’est encore le raid habituel (`M.target`), et le remet sans toucher au reste. **Raid complet** et **Tout retirer** règlent l’ennemi aussi. [Comme en ce moment](#comme-en-ce-moment) lit ce que le joueur porte vraiment |
| Adversaire | Six combats de départ et les lieux du moment, en images (`Emblems.lua`). Durée, niveau, armure, type ; derrière un bouton, nombre de cibles, renforts et pause. Chaque choix de la rotation montre ce qu’il change. [Régler ma façon de jouer](#régler-ma-façon-de-jouer) trouve la meilleure combinaison |
| Tenues | Comparer des tenues entières en solo, en donjon et en raid, avec ce que rapporte chaque pièce. Lire [celle d’un autre joueur](#la-tenue-dun-autre-joueur). Chercher [la meilleure](OBJECTIFS.md#la-tenue-idéale), ou [comparer les pièces de son choix](#combinaisons), puis [les talents et les habitudes qui lui vont](#la-tenue-puis-les-talents-et-les-habitudes). Importer et exporter |

Une salle ne s’affiche que si elle a un sens : pas de préparation en mode EP, pas d’adversaire avant le niveau 60.

## Comme en ce moment

Un bouton de la salle Préparation, au niveau 60 : la fiche prend les améliorations, l’élixir, le repas et la pierre que le joueur a sur lui à cet instant (`Present.lua`). **Revenir en arrière** rend la préparation d’avant.

- **Ce qui est lu** : les auras du joueur (`C_UnitAuras.GetBuffDataByIndex`) et l’enchantement temporaire de chaque arme. `Auras.lua` dit à quoi correspond chaque numéro. `tools/auras.py` l’écrit d’après WoWSims, tous les rangs compris, et `tests/data_check.py` vérifie qu’il est à jour.
- **Un repas** laisse la même aura pour vingt plats : c’est le nombre qu’elle donne qui dit lequel. Sans ce nombre, aucun plat n’est supposé.
- **Un rang plus faible** que celui du niveau 60 compte pour ce qu’il donne : 83 de puissance d’attaque pour la Bénédiction de puissance du niveau 42, 112 pour celle du niveau 52. La fiche garde le numéro de son sort (`b.buffs`), et `M.gives` (`Profiles.lua`) lit ses nombres.
- **Les bonus que l’on va chercher dans le monde** : Rallying Cry of the Dragonslayer, Might of Stormwind, Warchief’s Blessing, Songflower Serenade, Spirit of Zandalar, ceux d’Hache-tripes (Fengus, Mol’dar, Slip’kik), les bonnes aventures de Sayge et Traces of Silithyst. Hâte et pourcentages compris (`M.times`). WoWSims ne les joue pas, et l’export vers son site les laisse de côté : leurs nombres viennent des textes de la référence, et `tools/auras.py` refuse d’écrire un nombre qui n’y est pas. Chacun a sa tuile, sous le nom que le jeu lui donne ; un clic le retire, un autre le remet.
- **Dans un raid, la plupart de ces bonus ne font rien** : leur texte le dit (`outside`, `Auras.lua`). Contre un boss de raid, ceux-là restent sur la fiche, la tuile l’écrit et ils ne comptent pas. Lus dans une instance de raid, ils sont laissés de côté. Spirit of Zandalar et Traces of Silithyst n’en disent rien : ils comptent partout.
- **Un bonus de dégâts de Sayge ou de Silithyst** porte sur les coups du joueur, pas sur ceux de son familier ou de son démon, qui ont leur propre multiplicateur dans WoWSims. Les faucons d’un Chasseur, eux, prennent le sien.
- **Un rang lu ne vaut que tant que la lecture tient** : « Raid complet », ou un clic qui retire la tuile puis la remet, rendent le rang du niveau 60, et la tuile dit toujours ce que la fiche compte.
- **Ce que la classe lance elle-même** dans ses combats simulés, le Cri de guerre d’un Guerrier ou les totems d’un Chaman, n’est pas pris pour l’aide d’un autre. L’aura dit qui l’a donnée.
- **Une potion, une rune ou un explosif** ne laissent pas d’aura : le bouton les retire, le joueur les remet s’il compte s’en servir.
- **Le jeu peut cacher une aura**, en combat surtout (`UnitAuraDocumentation.lua`). Cachée parmi d’autres, elle manque ; si tout est caché, rien ne change et une phrase le dit.

**Mes vrais combats** s’en sert aussi : ce que le joueur portait se lit au début du combat, ou à sa fin quand le jeu l’a caché, et les potions dans les sorts lancés. La simulation à côté joue alors avec cela, pas avec la préparation de l’Atelier : le rang exact et les bonus du monde comptent aussi avant le niveau 60. Les affaiblissements de l’ennemi, eux, restent ceux de la préparation : personne ne peut les lire pendant le combat.

`tests/present.py` joue tout cela dans un client simulé. En jeu, un Paladin de niveau 42 l’a confirmé pour Rallying Cry (+140 de puissance d’attaque, +10 % de critique, +80 dégâts des sorts), Might of Stormwind (une arme de 3,3 s frappe toutes les 2,87 s) et la Bénédiction de puissance de son niveau (+83).

## D’où viennent les nombres d’une liste

`Bench.lua` mesure des variantes de la fiche pendant les images libres. Une ligne est une fonction `apply(fiche, combat)`, comparée à la même fiche sans elle. Une ligne peut avoir sa propre référence avec `base`.

1. Les lignes visibles d’abord, sur une première série courte, en gris.
2. Au-delà de huit lignes, toute la liste reçoit une [estimation](MOTEUR.md#lestimation), avec « ≈ » : ce que disent les statistiques, puis les effets qui pourraient atteindre la tête de la liste. Elle la classe, sans jamais prendre une couleur. Les quelque 460 armes d’un Voleur ont ainsi toutes un nombre, et une vingtaine seulement combattent.
3. Les lignes visibles et les mieux placées passent à davantage de combats, sans rejouer ceux qu’elles ont déjà. Le nombre prend alors sa couleur.
4. Les autres effets sont mesurés en dernier, une fois l’écran servi.
5. Une ligne choisie par le joueur (`wanted`) va jusqu’à 200 combats, comme un nombre définitif.

La même ligne, le total de la barre et la comparaison d’un sac donnent le même nombre, parce qu’ils rejouent les mêmes combats. `tests/workshop.py` le vérifie. Huit listes restent en mémoire, et les estimations des trois dernières : revenir en arrière est immédiat. `B.join` ajoute des lignes à la liste affichée : les pièces d’une tenue que le joueur vient de choisir. Une liste dont les nombres ne dépendent pas de toute la fiche le dit avec `ground` : [la progression](FENETRE.md#ma-progression) ne refait que la marche nouvelle.

### La longue liste se lit en plusieurs images

Avant le niveau 60, la liste d’une main a six cents pièces, chacune lue en un cinquième de milliseconde. Lues ensemble, elles retenaient une image 116 ms dans le client simulé, et un joueur a eu deux images de plus de 100 ms. `read` (`RoomPieces.lua`) lit d’abord ce qui est à l’écran, 12 ms, puis le reste, 8 ms par image, et redessine à la fin. Une ligne pas encore lue a son nom, sans nombre. La liste finie est la même, ligne pour ligne : `tests/beta.py spread` la compare à une lecture d’un seul coup. Revenir sur cette page ne relit rien, tant que la fiche, les réglages et les combats de la bêta sont les mêmes (`R.known`). Si seuls d’autres combats sont finis, les statistiques n’ont pas bougé (`R.plain`) : elle ne relit que les soixante premières lignes et celles que les combats ont déjà fait parler. `tests/beta.py spared` compare les deux lectures.

La liste elle-même se fait en une image. Un objet vert y est lu une fois pour ses vingt suffixes (`W.finest`, `Path.lua`), et l’ordre de lecture est le niveau d’objet, pour un tank comme pour les autres. La première image d’un Paladin Protection de niveau 59 est ainsi passée de 87 à 57 ms pour les torses, de 57 à 41 ms pour les armes. Un Paladin de niveau 42 attend 36 ms.

### Un seul calcul à la fois

Le moteur n’a qu’une source de hasard. Une série n’est donc jamais entamée pendant une autre. Un calcul demandé par le joueur passe devant l’Atelier, qui passe devant les sacs. Une infobulle passe entre deux séries. Si elle se ferme au milieu d’un combat, sa série est perdue. En combat, tout s’arrête, sauf la première réponse de [ce qui ne peut pas attendre](QUETES.md#pendant-un-combat).

Les longues recherches (la meilleure tenue, les meilleurs talents, les meilleures habitudes) se partagent un seul ouvrier, `Planner.lua`. Tant que `P.running` est vrai, tous les autres attendent. `P.run(tâche)` lance une recherche, et l’arrête d’elle-même si la fiche ou le combat change.

## Mes meilleurs talents

![Les points à déplacer, et ce qu’ils rapportent](media/meilleurs-talents.jpg)

Au niveau 60, dans **Talents**, un bouton cherche les meilleurs arbres pour la tenue, la préparation et le combat de la fiche. La réponse est une liste de points à retirer et à mettre, avec un nombre et sa marge. **Essayer ces talents** les met sur le personnage d’essai, **Revenir en arrière** les retire. Rien n’est appris en jeu.

Trois réponses au plus, de la plus légère à la plus forte :

| Réponse | Ce qu’elle respecte |
| --- | --- |
| Quelques points | Dix points déplacés au plus, aucun talent utilitaire touché |
| Garder l’utilitaire | Le meilleur arbre qui garde tous les points sans effet sur ces dégâts, et la position du Chasseur |
| Le meilleur | Le plus de dégâts. Seuls les talents marqués « gardé » sont sûrs de rester |

Une réponse n’est montrée que si son gain dépasse sa marge, et si elle apporte quelque chose de plus que la précédente. Sinon la page dit que les talents font déjà partie des meilleurs.

### Les points à garder

Un clic sur un talent le marque « gardé » : il reste dans toutes les réponses. Rien n’est gardé par défaut. Un talent qui ne change rien aux dégâts simulés peut servir ailleurs, et la simulation ne peut pas le savoir. Le garder d’office paraissait prudent, mais ces points sont aussi ceux qui ouvrent les rangées d’un arbre. Dans les combats de donjon du tableau plus bas, garder 5 points de remplissage enlève 46 des 85 DPS trouvés au Voleur, et les 28 DPS trouvés au Chasseur disparaissent.

La page le dit donc à la place du joueur :

- « = » sous un talent : il ne rapporte rien dans ce combat, la recherche peut l’enlever.
- En ambre dans la réponse : les points sans effet que le joueur perd, avec leur nombre.
- En gris : des points au choix, qui ouvrent seulement la suite de l’arbre. Ils suivent d’abord les talents du joueur, puis la spécialisation connue la plus proche.
- « Garder l’utilitaire » montre ce que coûte le fait de ne rien perdre.

Un talent peut être à « = » à cause du combat choisi. Le Pistage amélioré du Chasseur ne compte que contre un type de créature, et les économies de mana ne servent pas dans un combat court. Choisir l’adversaire avant de chercher.

### Comment elle cherche

`Search.lua` procède ainsi :

1. **La valeur de chaque point.** Autour d’un arbre, chaque talent est combattu sans ses points, ou avec tous ses rangs. Un arbre troué n’est pas légal mais se combat : c’est la question posée. Un talent sans aucun effet donne les mêmes combats au dernier chiffre, il est écarté après le quart des combats.
2. **Les arbres que ces valeurs permettent.** `Q.solve` trouve exactement le meilleur arbre légal : rangées, prérequis, points gardés, 51 points. Deux millisecondes. Il est appelé six fois, avec un attachement de plus en plus fort aux points en place : on obtient des propositions qui vont de quelques points à un autre arbre.
3. **De vrais combats** entre ces propositions, avec le même hasard des deux côtés. La meilleure est rejouée sur trois fois plus de combats, acceptée si elle gagne, puis tout recommence autour d’elle.
4. **Plusieurs départs.** Les talents du joueur, puis les trois meilleures spécialisations connues sur cette tenue. Partir d’un seul côté laisse la recherche sur une colline. Deux façons de jouer sans hasard en commun, tirer ou frapper, deux écoles de magie, se départagent sur quatre fois plus de combats.
5. **La façon de jouer.** Chaque arbre est essayé avec et sans Débiter, avec et sans Attaque sournoise, avec et sans familier. La réponse dit quelles habitudes changent, et le bouton les règle avec les points.
6. **Le plus simple.** Parmi les arbres qui valent le meilleur à un millième près, celui qui déplace le moins de points.
7. **Le nombre** vient de 200 combats nouveaux, 600 si un doute subsiste. Aucun n’a servi à choisir.

Une recherche interrompue reprend où elle en était. Les réponses de huit recherches restent en mémoire : passer de Donjon à Raid puis revenir est immédiat.

### Ce qu’elle trouve

Mesuré hors jeu, tenues pré-raid des modèles de WoWSims, six recherches par ligne avec un hasard différent, DPS relu sur 1 500 à 4 000 autres combats. Solo et donjon sans aide de groupe, raid avec. La spécialisation connue est jouée de la façon qui lui va le mieux.

| Personnage | Combat | Talents de départ | Meilleure spé connue | Trouvé | Points déplacés | Temps en jeu |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Voleur, Combat | Solo, 15 s | 719 | 719 | 719 | 0 | 7 s |
| | Donjon, 45 s | 563 | 636 | 636 à 649 | 32 à 34 | 18 s |
| | Raid, 180 s | 1 017 | 1 161 | 1 160 à 1 161 | 32 à 34 | 28 s |
| Chasseur, Précision | Solo, 15 s | 700 | 700 | 730 | 13 | 7 s |
| | Donjon, 45 s | 578 | 596 | 605 à 606 | 24 | 9 s |
| | Raid, 180 s | 641 | 692 | 715 à 716 | 22 | 20 s |
| Paladin, Vindicte | Solo, 15 s | 407 | 407 | 427 à 428 | 8 ou 9 | 5 s |
| | Donjon, 45 s | 463 | 463 | 463 | 0 | 3 s |
| | Raid, 180 s | 631 | 631 | 653 à 656 | 2 | 11 s |

- **Contre la meilleure spécialisation connue** : de 0 à +5 %, et 0,1 % en dessous au pire. Les modèles publiés sont déjà très bons pour leur propre tenue. L’écart grandit avec une autre tenue : +8 % pour le Voleur à deux dagues sur 15 secondes.
- **Contre une recherche dix à trente fois plus longue**, qui essaie en plus tous les échanges d’un ou deux points : 0,9 % de moins au pire, 0,2 % en moyenne.
- **Le temps** : 1 à 10 secondes de calcul, 2 000 à 10 000 combats. Le temps en jeu suppose 60 images par seconde et la vitesse normale ; une machine plus lente demande la moitié de plus. La première réponse utile arrive en une à sept secondes. Huit cibles pendant 3 minutes demandent 17 à 23 secondes, un combat de dix minutes environ 80. Une image prend 5 à 6 millisecondes de calcul, comme les autres recherches.
- **Le nombre affiché** : sur 72 réponses, 0,8 DPS sous la vérité en moyenne, une seule hors de sa marge. Lu sur les combats qui ont choisi l’arbre, il serait trop flatteur de 2,6 DPS chez le Chasseur et de 5,5 chez le Paladin.

## Régler ma façon de jouer

Dans **Adversaire**, un bouton cherche la meilleure combinaison des habitudes pour cette fiche et ce combat. La réponse dit lesquelles changent et ce que l’ensemble rapporte. **Jouer comme ça** règle la fiche.

La recherche essaie chaque habitude, puis les plus prometteuses deux par deux, et recommence tant que quelque chose s’améliore. Elle part de la façon de jouer du joueur, puis de celle que demandent ses talents. Quand plus rien ne s’améliore, chaque habitude repasse seule sur quatre fois plus de combats, puis seize fois plus pour celles qui gardent une chance : un gain de moins d’un centième se cache dans le hasard d’un premier coup d’œil. Une habitude qui n’apporte rien seule revient à ce que fait le joueur. Le nombre vient de combats nouveaux. Une à six secondes en jeu.

Trois choses ne sont jamais touchées :

- ce qui est un fait et non un choix : rangs appris, munitions, carquois, temps passé par le familier sur la cible, sa compétence ;
- la famille du familier, qui a sa propre liste ;
- Exposer l’armure quand le joueur l’entretient déjà, parce que tout son groupe en profite.

`tests/search.py` compare le résultat à toutes les combinaisons possibles du Paladin, du Chasseur et du Guerrier.

## La tenue, puis les talents et les habitudes

Dans **Tenues**, **La meilleure tenue**, la case « Puis mes talents et mes habitudes » enchaîne les trois recherches. Le nombre compte tout, une ligne dit la part des talents et des habitudes, et **Essayer cette tenue** met l’ensemble sur le personnage d’essai. Le détail des points est alors dans **Mes meilleurs talents**.

Un seul tour suffit. Refaire la tenue avec les nouveaux talents a été mesuré hors raid, combat de 45 secondes :

| | Tenue portée | Meilleure tenue | Puis talents et habitudes | Deuxième tour |
| --- | ---: | ---: | ---: | ---: |
| Voleur, Combat | 775 | 1 139 | 1 221 | 1 225 |
| Chasseur, Précision | 688 | 930 | 969 | 969 |
| Paladin, Vindicte | 449 | 683 | 711 | 711 |

Le deuxième tour double le temps pour 0,3 % au plus. Il n’est donc pas proposé.

## Combinaisons

![Cinq bijoux cochés, toutes les paires classées](media/combinaisons.jpg)

« La meilleure tenue » choisit ses pièces elle-même. Ici, c’est le joueur : il coche deux bijoux, trois anneaux, une arme, et l’addon joue chaque façon de les porter ensemble. Rien d’autre ne bouge sur le personnage. Demandé par des joueurs qui connaissaient une page semblable dans une autre version du jeu. `Combos.lua` compte et combat, `RoomCombos.lua` dessine.

**Cocher.** Chaque emplacement montre ce que le joueur possède, banque comprise. La recherche ajoute n’importe quelle pièce du jeu. Ce qu’il porte est coché au départ. Les anneaux ont une seule liste pour deux doigts, les bijoux aussi. Les coches restent avec le personnage (`S.state.picks`). Le bouton « Comparer plusieurs » de la salle Pièces ouvre la page au bon emplacement.

**Compter.** Deux anneaux ou deux bijoux ne font qu’une paire, dans l’ordre où il les porte. Une pièce unique n’est jamais mise deux fois ; une pièce qui ne l’est pas l’est seulement s’il en a deux. Une arme à deux mains vide l’autre main. L’enchantement de la pièce remplacée passe à la nouvelle, comme partout. Au-delà de 500 tenues, la page demande d’en décocher : le premier regard seul prendrait des minutes.

**Jouer.** Tout jouer mille fois ferait attendre pour rien. Chaque tenue reçoit un premier regard, de 12 à 200 combats selon leur nombre. Celles qu’une autre bat nettement s’arrêtent là. Les autres recommencent sur de nouveaux combats : la meilleure d’une longue liste doit une part de son rang à la chance de ceux qui l’ont choisie. Elles passent à 200, puis à 1 000, puis à 5 000 si le joueur l’a demandé. Quinze paires de bijoux d’un Voleur prennent près d’une minute dans le jeu. Un combat l’arrête, et changer de page aussi.

**Lire.** Chaque ligne donne l’écart avec la tenue portée et sa marge. Les tenues qu’aucun combat ne sépare de la première portent le même rang, et la page le dit : « les 2 premières se valent ». Une ligne essayée va sur le personnage d’essai, jamais sur le vrai.

**Vérifié.** Quinze paires d’un Voleur, les anneaux d’un Paladin et les bijoux d’un Mage, chacune rejouée 3 000 fois avec d’autres tirages : la première est la bonne à chaque fois, et aucune ligne ne sort de sa marge. `tests/combos.py` rejoue les quinze paires.

**Seulement au niveau 60.** Avant, les combats de la bêta ne sont pas assez précis pour départager des paires.

## Le lieu du combat

Cinquante-sept pièces changent de valeur en forêt, dans la neige, en ville ou de nuit : trente-quatre par leurs statistiques, vingt-trois par leur effet. « Lieu » place le combat dans une instance, à l’endroit où se trouve le personnage, ou dans des biomes choisis un par un. Solo, Donjon et Raid n’ont aucun lieu : un bonus n’est jamais compté en silence. Les règles viennent de WoWSims (`tools/areas.py`, `tests/biomes.py`).

## La tenue d’un autre joueur

![Ce que la tenue d’un autre donnerait sur toi](media/tenue-d-un-autre.jpg)

Sous la liste des tenues, une bande dit qui est en cible et ce que l’on peut en faire, avant tout clic. **Lire sa tenue** lit ce qu’il porte, enchantements et suffixes compris (`Inspect.lua`). Sa tenue entre dans la liste, portée par le personnage : mes talents, ma race, ma préparation.

À droite, la même tenue en solo, en donjon et en raid, puis **Pièce par pièce** : ce que chaque changement rapporte seul sur la tenue portée. Un clic sur une ligne essaie ce changement, **Essayer** met toute la tenue, **Garder** l’enregistre. Les deux mains changent ensemble quand l’une ne peut pas suivre seule. Un anneau ou un bijou commun aux deux tenues n’est pas une différence, quel que soit son côté.

| Situation | Ce que dit la bande |
| --- | --- |
| Personne, une créature, soi-même | Cibler un joueur de sa classe |
| Une autre classe | Son nom, sa classe, et que seules les tenues de la même classe se comparent |
| Adversaire, trop loin, refus du jeu, fenêtre du jeu ouverte sur quelqu’un d’autre | La raison, et quoi faire |
| Deux demandes en moins de deux secondes | Attendre |
| Pas de réponse en cinq secondes, joueur parti, aucune pièce donnée | Ce qui s’est passé. Rien n’est redemandé sans un clic |

- **Une pièce inconnue** du catalogue, ou cachée par le client, laisse la mienne à sa place, et le panneau de droite dit combien. Un enchantement illisible ne compte pas, et c’est dit.
- **Les noms ne sont pas enregistrés.** Les six dernières tenues lues restent en mémoire jusqu’à la déconnexion. Seul **Garder** en met une dans la sauvegarde, sous ce nom et telle qu’elle a été lue : un emplacement illisible reste le mien, et la phrase pour la discussion le dit aussi.
- **Un bouton DeltaSim** apparaît à côté de la fenêtre d’inspection du jeu, pour un joueur de la même classe et au niveau 60. Il ouvre cette salle sur sa tenue.
- **Une classe sans moteur** compare ces tenues par points, quand son rôle en a. Sinon la salle et le bouton n’apparaissent pas ([les neuf classes](CLASSES.md)).

### Ce que le client permet

Lu dans le code d’interface de Forever 1.60.1 (71542), sous `Interface/AddOns`. `tests/client_api.py` relit ces points.

| Sujet | Source | Conséquence |
| --- | --- | --- |
| `NotifyInspect` n’est ni protégé ni restreint | `Blizzard_APIDocumentationGenerated/PlayerScriptDocumentation.lua`, ligne 1516 | Un addon peut demander, hors combat |
| La réponse est `INSPECT_READY`, avec l’identifiant du joueur | `PaperDollInfoDocumentation.lua`, ligne 352 | Une réponse pour quelqu’un d’autre est ignorée |
| Le serveur abandonne les demandes trop rapprochées | `Blizzard_InspectUI/Camelot/Blizzard_InspectUI.lua`, ligne 106 | Deux secondes entre deux demandes, jamais de seconde demande automatique |
| Le jeu écrit l’unité au moment de demander, ouvre sa fenêtre à la réponse, oublie le joueur en la fermant | Même fichier, lignes 41 à 50, 88 à 95 et 144 à 152 | Fenêtre ouverte sur le même joueur : ses pièces sont lues sans rien demander. `ClearInspectPlayer` seulement si aucune fenêtre du jeu n’inspecte |
| Le menu du jeu refuse un adversaire, une cible trop loin, et tout le monde quand on est mort | `Blizzard_UnitPopupShared/UnitPopupSharedButtonMixins.lua`, lignes 285 à 302 | `UnitCanAttack`, `UnitIsDeadOrGhost`, `CanInspect` et `CheckInteractDistance` donnent la raison |
| Identité, classe et nom peuvent être cachés | `UnitDocumentation.lua`, lignes 911, 1241, 2489 et 3296 | `issecretvalue` sur chaque réponse. Sans identité, rien n’est lu |
| Les pièces se lisent par lien | `Blizzard_InspectUI/Mainline/InspectPaperDollFrame.lua`, ligne 220 | Le lien porte l’enchantement et le suffixe. Il arrive parfois après la réponse : relu pendant trois secondes au plus |

La fenêtre d’inspection n’est ni modifiée ni accrochée à une fonction. Le bouton est créé hors combat, comme celui de la fenêtre du personnage (`Dock.lua`, `K.face` et `K.foot`).

## Échanger une tenue

`Exchange.lua` lit et écrit le format des addons d’export de WoWSims : un texte JSON avec la classe, la race, le niveau, les talents et les pièces. La race d’un texte importé n’est pas appliquée. Une pièce inconnue est comptée et signalée. **Tout le combat** (`X.fight`) ajoute la préparation, l’adversaire et les options de la page : de quoi retrouver le DPS de DeltaSim sur le site, par **Import**, **JSON**. C’est le texte dont se sert `tests/any_check.py`, qui le fait jouer à la référence. Les habitudes de jeu, le lieu et la pause n’y sont pas. La ligne pour Pawn reprend les poids mesurés par la page Combat, pour cette tenue et ce combat.

## Ajouter une salle

```lua
local R={needs="fights"}          -- "fights", "sixty", "simulation" ou rien
DeltaSim.workshop.rooms.name=R    -- et son nom dans W.order
function R.draw(ui,X,Y,w,h) … end -- enter() et leave() sont facultatifs
```

Afficher une liste mesurée : `B.show(id, lignes)` une fois par état, `B.look(lignes visibles)` à chaque dessin, `W.window` et `W.value` pour la présentation. Changer la fiche passe toujours par `W.change(fonction)`, le combat par `W.fight(fonction)` : l’annulation et le total suivent.

## Limites

- Les prix demandent Auctionator, et les composants viennent du client. Sans l’un des deux, aucun prix n’est affiché.
- Les talents de l’autre joueur ne sont pas lus : sa tenue est essayée avec les miens.
- La valeur d’un talent est celle d’un point ajouté ou retiré à cette fiche. Deux valeurs ne s’additionnent pas.
- **Aucune recherche ne prouve qu’il n’existe rien de mieux.** Celle des talents donne la même réponse à 0,5 % près d’un hasard à l’autre.
- Une spécialisation qui demande d’autres armes n’est proposée que si la tenue les porte : deux dagues pour Estropier.
- Une tenue visée avec « En faire mon but » garde ses pièces, pas les talents trouvés avec elle.
- **Un effet dont personne ne connaît la fréquence** vaut zéro. La salle Pièces permet de donner la sienne ([lesquels](VOLEUR-CHASSEUR-PALADIN.md#les-effets-qui-ne-sont-pas-comptés)).
- Vues en jeu avec un Voleur, le 22 décembre 2026 : les salles Pièces, Talents et Préparation. Le reste n’est pas confirmé, surtout la lecture d’un autre joueur.
