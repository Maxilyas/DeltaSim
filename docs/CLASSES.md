# Les neuf classes

Voleur, Chasseur et [Mage](MAGE.md) ont un moteur : DeltaSim simule leurs combats au niveau 60. Le [Guerrier](GUERRIER.md) en a un pour deux rôles, Armes et Fureur, et le Paladin pour un, Vindicte. Le Guerrier Protection, le Paladin Sacré ou Protection et les quatre autres classes sont comparés sans combat, par leurs statistiques, et au niveau 60 par les poids que publie WoWSims, quand il y en a. DeltaSim le leur dit sur la page **Rôle** et n’écrit jamais le mot DPS pour eux.

| Classe | Rôles | Points au niveau 60 | Destinations de talents |
| --- | --- | --- | ---: |
| Guerrier | Armes et Fureur, simulés au niveau 60 ; Protection | tous : deux armes ou une à deux mains, équilibré ou menace | 5 |
| Paladin | Vindicte, simulé au niveau 60 ; Sacré, Protection | Vindicte : avec ou sans Horion sacré. Aucun poids publié pour les deux autres | 4 |
| Mage | Arcanes, Feu, Givre | des combats | 6 |
| Démoniste | Affliction, Démonologie, Destruction | aucun poids publié | 5 |
| Prêtre | Ombre, Châtiment, Discipline, Sacré | tous : une cible ou tout le raid pour les soins | 3 |
| Chaman | Élémentaire, Amélioration, Restauration | les deux premiers | 4 |
| Druide | Équilibre, Chat, Ours, Restauration | les trois premiers | 4 |

**Le rôle.** `Roles.lua` retient, dans l’ordre : le choix du joueur, la destination de ses talents, ses talents (l’arbre qui a le plus de points, puis la destination la plus proche entre Chat et Ours), et sinon le rôle habituel de la classe. La page dit d’où il vient. Tout Prêtre prend Wand Specialization et Spirit Tap pour monter : ces points ne disent rien. Un point dans Power in Light, Holy Precision ou Searing Light, que seuls les dégâts du Sacré justifient, désigne le Châtiment. Choisir une nouvelle destination remplace le choix : le dernier geste gagne. Au niveau 60, une classe qui se bat n’a plus de page pour sa destination : celle qu’elle gardait de ses niveaux ne compte plus, ses talents parlent. La barre du bas montre toujours le rôle : un clic en change avant le niveau 60, ou ouvre le choix dans les Réglages quand un combat répond.

**Le Paladin** a gardé son moteur et ses nombres en recevant ses rôles. Une sauvegarde d’avant la 0.27 retrouve sa fiche, ses tenues, ses poids et sa destination (`tests/display.py`, `old_paladins`). Un joueur dont les talents sont surtout Sacré soigne par défaut. S’il se bat quand même, un clic le dit.

## Ce qu’il faut à une classe, étape par étape

**1. Les pièces.** Rien à faire. `Gear.lua` contient l’équipement des neuf classes, ses sources et ses niveaux. `Armory.lua` n’en garde que les lignes de la classe. Qui porte quoi vient de la référence (`capabilities_auto_gen.ts`, lu par `tools/gear.py`), et le client confirme en jeu.

**2. Les statistiques qui comptent.** Un rôle par façon de jouer, dans la table `PLAIN` de `tools/gear_modules.py` : sa spécialisation dans la référence (`epStats` donne la liste), son arbre, ses écoles de magie, ses destinations. `python tools/gear_modules.py` écrit le fichier de la classe. Les mots vont dans `Texts.lua` et `TextsEN.lua` : `class.`, `ranged.`, `tree.`, `role.`, `build.`. Le côté d’un rôle (`kill`, `hold`, `heal`) range ses compromis. `two=True` dit d’un rôle qu’il se bat avec une arme à deux mains quand sa spécialisation de la référence couvre aussi deux armes : le Guerrier Armes.

**3. Les points.** Le champ `weights` du rôle nomme une constante de `ui/specs/*/*/presets.ts`. Sans poids publié, la liste reste vide et les statistiques répondent aussi au niveau 60.

**4. Le moteur.** Dans `PLAIN`, ajouter `engine="..."`, et `fights=("arms","fury")` s’il laisse des rôles de côté. Le Guerrier est l’exemple à suivre ([GUERRIER.md](GUERRIER.md)). Le reste suit :

- `S.engine` vaut ce nom quand un combat répond : au niveau 60, pour un rôle que le moteur joue. Sinon il vaut `nil`, et la page Rôle, les statistiques et les points reviennent. `S.mana` est alors `class.combat`, `nil` avec lui. Demander `S.engine`, jamais le nom de la classe.
- Un fichier de profil, chargé pour ce moteur seulement, après `EquipmentPoints.lua` et avant `UI.lua`. `ManaProfiles.lua` sert de modèle. Il remplit `class.combat` (`auto`, `detect`, `choose`, `migrate`, `potions`), remplace `M.live`, `M.build`, `M.preset`, `M.prepareRaid`, `M.stoneFits`, `M.rateKey`, `M.partialItem` et `M.partialEnchant`, et met `class.mode="simulation"`. `M.build` rend les points tant que `S.ep` est là, et une phrase dans `p.error` plutôt qu’une erreur. Une classe de mêlée peut garder `ManaProfiles.lua`, qui additionne les pièces, et donner ses caractéristiques par `class.combat.sheet`, comme `WarriorProfiles.lua`.
- Un rôle laissé de côté lit encore les pièces d’avant le niveau 60 : `Facts.sync` les garde pour lui et les retire quand un combat répond.
- `db.sets`, vide pour une classe sans moteur, reçoit les bonus d’ensemble de la classe. Un effet qui manque à `Items.lua` s’ajoute dans `tools/effect_rules.py`. Ce qui n’est pas simulé doit rendre `M.partialItem` vrai : la pièce est alors annoncée « à vérifier ».
- Un moteur : `E.Prepare(profil)`, puis `E.NewFight(c)` qui rend la fonction jouant un combat et rendant sa durée. `E.Run` joue les séries pour tous. Chaque décision a sa suite de hasard, nommée d’après ce qu’elle décide ([MOTEUR.md](MOTEUR.md)). `ManaEngine.lua` lit la classe par `class.combat.fight`. Pour un lanceur de sorts, `CasterEngine.lua` et `CasterProfiles.lua` font déjà tout ce qui n’est pas propre à la classe : suivre [MAGE.md](MAGE.md).
- L’écran : les poids de `UI.lua`, les techniques de `Icons.lua`, les habitudes de `RoomTarget.lua`, dont se sert la recherche de `Search.lua`, les potions de `RoomPrep.lua`, le détail d’`Insights.lua`. Chercher `S.mana` : sans `hunter` ni `warrior`, ces endroits supposent un Paladin, sauf si la classe répond elle-même (`weights`, `lines`, `caps`, `habits`, `lists`, `priority`, `help`, `drink`, `icon`, `cooldowns` de `CasterProfiles.lua` et `MageCombat.lua`).

**5. Les références.** Ajouter les destinations de la classe à `tools/class_bench.go`, qui joue la rotation d’origine de WoWSims, puis les cas à `tests/combat_refs.json`. Ou lui donner son propre banc, comme `tools/warrior_bench.go` : caractéristiques, tenues, plusieurs cibles, habitudes, pièces et talents un par un. `tests/combat_check.py` compare, `tools/proof.py` écrit l’écart que le petit « ? » montre au joueur. Pas de moteur sans cette mesure.

`tests/classes.py` contrôle les six classes qui ont des rôles sans combat à cinq niveaux, et les trois autres avant le niveau 60. Sa partie `both` suit le Paladin, dont un rôle se bat et deux non : talents, barre, réglages, commandes, points, changement de rôle. `tests/mage.py` suit les pages d’un lanceur de sorts au niveau 60 : c’est l’exemple à suivre.

## Le Druide avant le niveau 60

Ses quatre rôles ont chacun leur ligne dans `Path.lua` (`DRUID.cat`, `DRUID.bear`, `DRUID.balance`, `DRUID.restoration`). Les nombres viennent des rangs de sorts de la référence à chaque niveau et de ses mesures en jeu, avec une tenue de quêtes et de donjons. Ils trient les pièces et ne s’affichent jamais.

| Rôle | Ce qui pèse | D’où vient le nombre |
| --- | --- | --- |
| Chat | 1 dégât/s de l’arme : 10,5 de puissance d’attaque. Force 2,1, Agilité 1,6 | La patte frappe avec les dégâts par seconde de l’arme, quelle que soit sa vitesse (`sim/druid/forms.go`, 218 coups sur 218 dans EV-0268) : 14 de puissance pour un coup, moins avec Griffure, Déchirure et Morsure féroce, qui ne lisent que la puissance |
| Chat avant le niveau 20 | 1 dégât/s : 14. Agilité 0,6 | C’est un ours qui se bat, et l’Agilité ne lui donne pas de puissance |
| Ours | 1 d’Endurance vaut 2,2 de Force, 10 d’armure et 2 de défense, puis 5,5 d’armure et 1 de défense à partir du niveau 40 | L’ours compte 2,8 fois l’armure des pièces, 4,6 fois à partir du niveau 40 (EV-0037), et Peau épaisse ajoute 3 d’armure par point de défense (`sim/druid/talents_feral_combat.go`) |
| Équilibre | 1 dégât des sorts vaut 1,7 de Nature, 2,5 des Arcanes ou d’Intelligence | Colère fait l’essentiel des coups. Un pour cent de toucher y vaut deux fois moins qu’à une Boule de feu |
| Restauration | 1 soin vaut 0,8 d’Intelligence ou de mana, 1 d’Esprit, 4 dégâts des sorts | Dans un donjon la mana manque avant le temps. L’Esprit rend de la mana et, avec le talent Bloom, soigne à la fin d’une Récupération (EV-0274) |

Deux nombres sont supposés : le critique par point d’Agilité avant le niveau 60, une droite entre les deux bouts que donne Classic, et la part de la mana dans la valeur d’un soigneur, trois dixièmes. `tests/experts/DRUID.json` garde 37 choix attendus, des niveaux 12 à 59.

## Le Chaman avant le niveau 60

Ses trois rôles ont chacun leur ligne dans `Path.lua`. Les nombres viennent d’un petit calcul, qui n’est pas dans le dépôt : un Chaman habillé pour son niveau tue des monstres seul, ou soigne dans un donjon, avec les rangs de sorts, les talents, la mana et les créatures de la référence. La nourriture, l’eau, la marche entre deux monstres et la mana de base avant le niveau 60 y sont supposées. Ils trient les pièces et ne s’affichent jamais.

| Rôle | Ce qui pèse | D’où vient le nombre |
| --- | --- | --- |
| Amélioration | 1 dégât/s de l’arme : 14 de puissance d’attaque. Force 2 | Un Chaman ne frappe que d’une main (`sim/shaman/enhancement/enhancement.go`). Croque-roc et Furie-des-vents gardent le même rapport à 0,1 près |
| | Intelligence 0,4, puis 1,3 au niveau 17 et 1,8 au niveau 35 | Trois points de talent donnent un point de puissance d’attaque par point (spell 415140), deux autres 0,3 dégât des sorts (30812). Au niveau 60 la référence publie 2,21 |
| | Agilité 0,6, 1 au niveau 20, 1,4 au niveau 30. Critique 2 fois, toucher 2,3 fois et expertise 2,2 fois la règle commune | Chaque critique lance Rafale, chaque coup nourrit Furie-des-vents et Arme du Maelström, et le toucher sert aussi aux horions |
| | Dégâts des sorts 1,3, Nature 1, Feu 0,4 | Un horion toutes les six secondes quand la mana suit. La référence publie 1,38 et porte des pièces de lanceur de sorts avant un raid |
| | Une arme lente | À dégâts/s égaux, une seconde de moins en coûte 9 à 11 % dès Frappe-tempête, au niveau 25 : la règle du Guerrier Armes |
| Élémentaire | Dégâts des sorts 1, Nature 0,9, Feu 0,2. Intelligence 0,4, puis 0,5 | Éclair et Horion de terre font l’essentiel. Seul, la mana compte peu ; en donjon, un point d’Intelligence vaut 1 à 2. Retenu : le bas de la fourchette |
| | Critique 0,55 fois la règle commune, 0,85 au niveau 40 | Un critique ne donne que la moitié du coup avant Fureur élémentaire |
| Restauration | 1 soin vaut 1 d’Intelligence ou d’Esprit, la moitié d’un point de mana toutes les 5 s, 4 dégâts des sorts | La mana manque avant la fin du donjon. La moitié de ce que rend l’Esprit continue en combat (spell 1223033) |

- **Un bouclier.** Son armure compte pour l’ordre : comme pour un Guerrier quand le Chaman frappe, à peine quand il lance des sorts. Mille points y valent trois de dégâts des sorts.
- **Les armes de la Tempête** (Rage of the Storm, Lightning’s Grasp, Tidebringer’s Claw et le bouclier Elementalist’s Guard) s’annoncent au niveau 30, où leur quête est donnée aux deux camps, et non à 35. Chacune est la meilleure de son rôle à ce niveau.
- **Les totems de relique** n’ont qu’un effet : quatorze ont leur phrase, ceux dont l’ordre est sûr sont rangés pour chaque rôle.
- **Trois voies de talents** pour monter de niveau. Du haut des arbres, les spés de raid apprennent Frappe-tempête au niveau 32 et le Bouclier d’eau au 43 ; ici, chaque talent arrive le jour où il s’ouvre, à 25 et à 20.
- **Vérifié contre une liste faite ailleurs** : l’outil de timesaver.gg nomme une pièce par emplacement, de 10 à 55, avec ses propres poids. Sans aucune pièce portée, la sienne est la première de DeltaSim 40 fois sur cent pour Amélioration (31 avant ces nombres), parmi les trois premières 60 fois sur cent.

`tests/experts/SHAMAN.json` garde 41 choix attendus, des niveaux 12 à 58.

## Le Démoniste avant le niveau 60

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
- **Au niveau 60**, la page de la référence ne publie aucun poids, mais son simulateur les donne : `tools/weights_bench.go` joue ses cinq spés avec un peu plus de chaque statistique. L’ordre des listes suit ces nombres. Les pièces de ses tenues de raid sont alors la première de leur emplacement 47 fois sur 82, au lieu de 37.

| Un point, contre un dégât des sorts | Ombre | Feu | Intelligence | Esprit | Toucher | Critique | Hâte | Pénétration |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Affliction | 1,00 | 0 | 0,32 | 0,03 | 0,68 | 0,76 | 0,32 | 0,30 |
| Affliction et Destruction | 0,91 | 0,09 | 0,34 | 0,12 | 0,92 | 0,79 | 0,77 | 1,27 |
| Démonologie, Feu | 0,26 | 0,80 | 0,32 | 0,06 | 1,28 | 0,60 | 0,57 | 1,48 |
| Démonologie, Ombre | 0,91 | 0,10 | 0,39 | 0,12 | 1,31 | 0,75 | 0,77 | 1,37 |
| Destruction | 0,35 | 0,67 | 0,34 | 0,13 | 1,14 | 0,71 | 0,74 | 2,66 |

3 000 combats de trois minutes par nombre, une cible, l’équipement et les réglages de sa page. Marge : 0,03 à 0,10 sur le toucher, moins ailleurs. L’Endurance n’ajoute aucun dégât.

- **Vérifié contre ce que disent les joueurs.** Le guide que Warcraft Tavern a écrit pour cette version range dans cet ordre les dégâts des sorts et d’Ombre, la baguette jusqu’au niveau 30, l’Esprit et l’Intelligence, puis l’Endurance. Ceux de Method et de Guided.news gardent aussi la baguette jusqu’au niveau 30. L’Endurance monte ici au rang de l’Intelligence : depuis le 1er décembre 2026, un point donne 15 points de vie au lieu de 10. L’outil de timesaver.gg nomme une pièce par emplacement, de 10 à 55, avec ses propres poids : sans aucune pièce portée, la sienne est la première de DeltaSim 46 fois sur cent (45 avant ces nombres), parmi les trois premières 73 fois sur cent (72 avant).

`tests/experts/WARLOCK.json` garde 31 choix attendus, des niveaux 13 à 58.

## Les autres classes avant le niveau 60

Les nombres du [Guerrier](GUERRIER.md#avant-le-niveau-60), du [Mage](MAGE.md#avant-le-niveau-60), du [Voleur](VOLEUR-CHASSEUR-PALADIN.md#le-voleur-avant-le-niveau-60), du [Chasseur](VOLEUR-CHASSEUR-PALADIN.md#le-chasseur-avant-le-niveau-60) et du [Paladin](VOLEUR-CHASSEUR-PALADIN.md#le-paladin-avant-le-niveau-60) sont dans leur page. Ceux du Prêtre sont dans `Path.lua`, avec leur raison.

## Mesures

Chargement de tout l’addon dans le client de test, meilleur temps sur vingt-cinq, avant et après la table unique, les deux versions à tour de rôle. Mémoire au sommet du chargement, puis gardée au niveau 27.

| | Temps, ms | Sommet, Mo | Gardée, Mo |
| --- | ---: | ---: | ---: |
| Voleur | 130 → 89 | 22,6 → 16,0 | 13,8 → 11,9 |
| Chasseur | 128 → 91 | 31,2 → 16,3 | 14,9 → 13,2 |
| Paladin | 131 → 98 | 28,9 → 16,8 | 15,9 → 14,3 |
| Guerrier | 127 → 93 | 22,6 → 18,2 | 13,3 → 14,4 |
| Mage | 124 → 77 | 22,6 → 15,8 | 13,3 → 9,2 |
| Démoniste | 126 → 78 | 22,6 → 15,8 | 13,3 → 9,2 |
| Prêtre | 127 → 79 | 22,6 → 15,9 | 13,3 → 9,2 |
| Chaman | 129 → 91 | 22,6 → 16,3 | 13,3 → 13,2 |
| Druide | 124 → 83 | 22,6 → 16,1 | 13,3 → 11,3 |

Les fichiers Lua passent de 5,20 à 3,66 Mo. Avant, une classe sans module gardait pour rien le catalogue du Voleur. Les pièces d’avant le niveau 60 rejoignent le catalogue à la première lecture du personnage : 6 à 19 ms selon la classe, contre 3 à 4 auparavant.

Le moteur du Guerrier ajoute 8 ms à son chargement (94 → 102 ms, 0,2 Mo gardés de plus) et 3 ms à celui des autres classes, qui lisent ses quatre fichiers sans rien en garder.

Lue comme du Lua ordinaire, la même table demanderait 19 Mo au sommet à chaque classe. `Gear.lua` la garde donc en 61 textes, un par groupe de classes, et `Armory.lua` ne compile que ceux de la classe, avec `loadstring`, dont le client de Forever se sert aussi. S’il venait à le refuser, DeltaSim le dirait en une phrase et ne comparerait rien. Pour les trois premières classes, les tables obtenues sont identiques à celles d’avant, champ par champ.

## Ce qui s’écarte de la référence

- Le Paladin Sacré compte aussi les dégâts des sorts, rangés **Pour tuer**. La référence ne les garde pas pour lui. Ses jugements s’en servent quand il avance seul, et ses pièces de soin en portent toutes un peu.
- Six pièces du Paladin donnent 1 à 4 dégâts physiques et un enchantement donne 150 mana. Ses statistiques les comptent, ses combats ne les lisent pas encore.
- Un poids négatif vaut 0 : le Prêtre Ombre a −0,09 en hâte, et une statistique utile ne doit pas faire perdre de points.
- Le poids d’un score vaut aussi pour son pourcentage. Quand un rôle frappe et lance des sorts, il est partagé entre les deux.
- La puissance d’attaque en forme animale vaut la puissance d’attaque.
- Une patte frappe avec les dégâts par seconde de l’arme, et ce qu’une pierre ou un enchantement y ajoute compte à chaque coup : toutes les secondes en félin, toutes les deux secondes et demie en ours, quelle que soit l’arme (`R.pace`, d’après `sim/druid/forms.go` et `imbue_test.go`).
- Pour un rôle qui n’a qu’une école, dégâts des sorts et dégâts de cette école servent les mêmes coups. Quand l’un monte et que l’autre baisse, DeltaSim écrit la somme et montre les deux nombres. De même pour la puissance d’attaque d’un Druide en forme, et pour la Force contre la puissance d’attaque quand un point de l’une en vaut toujours deux de l’autre : « +11 Force, -12 PA » s’écrit « +10 PA ». Un tank à bouclier bloque aussi avec sa Force : pour lui les deux restent à part.
- **Le toucher et l’expertise s’arrêtent à leur plafond.** Au-delà de 8 % aucune technique ne rate un boss, au-delà de 17 % aucun sort, au-delà de 6,5 % d’expertise il n’esquive plus. La référence donne ces seuils à chaque façon de jouer, et ce que vaut encore un point après (`statCaps`, `softCapBreakpoints`) : `tools/gear_modules.py` les lit, avec les talents qui en donnent déjà une part (Focalisation des flots, Focalisation de l’ombre, Portée de la nature, Précision). Un Nain en a 1 % de plus. Les meilleures tenues de WoWSims tombent sur ces seuils à un dixième près (`tests/classes.py`, partie `caps`). Le seuil de défense d’un tank n’est pas compté : ses poids ne séparent pas ce qu’il apporte.
- **Un bonus d’ensemble fait de statistiques est compté**, avec celles des pièces : +10 en puissance d’attaque à trois pièces de l’Étreinte de la vipère, +15 en Endurance à trois du Garde défias. `tools/gear.py` les lit dans les sorts de la référence (`setGives`), et `tests/modules.py` vérifie que leurs infobulles disent la même chose. Un bonus qui fait autre chose reste un effet (`setOpen`).
- Les effets spéciaux n’entrent ni dans les statistiques ni dans les points. Un effet non lu ne renforce jamais une réponse : il l’ouvre quand il pourrait la renverser.
- Moins d’un point d’écart ne tranche rien.
- La référence n’a pas de destination pour le Druide Restauration ni pour le Prêtre Châtiment. Elle n’a de poids ni pour le Mage, ni pour le Démoniste, ni pour le Paladin Sacré ou Protection, ni pour ces deux soigneurs : Chaman et Druide Restauration.
