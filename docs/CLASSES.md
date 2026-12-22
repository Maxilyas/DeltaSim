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

**Le rôle.** `Roles.lua` retient, dans l’ordre : le choix du joueur, la destination de ses talents, ses talents (l’arbre qui a le plus de points, puis la destination la plus proche entre Chat et Ours), et sinon le rôle habituel de la classe. La page dit d’où il vient. Choisir une nouvelle destination remplace le choix : le dernier geste gagne. Au niveau 60, une classe qui se bat n’a plus de page pour sa destination : celle qu’elle gardait de ses niveaux ne compte plus, ses talents parlent. La barre du bas montre toujours le rôle : un clic en change avant le niveau 60, ou ouvre le choix dans les Réglages quand un combat répond.

**Le Paladin** a gardé son moteur et ses nombres en recevant ses rôles. Une sauvegarde d’avant la 0.27 retrouve sa fiche, ses tenues, ses poids et sa destination (`tests/display.py`, `old_paladins`). Un joueur dont les talents sont surtout Sacré soigne par défaut. S’il se bat quand même, un clic le dit.

## Ce qu’il faut à une classe, étape par étape

**1. Les pièces.** Rien à faire. `Gear.lua` contient l’équipement des neuf classes, ses sources et ses niveaux. `Armory.lua` n’en garde que les lignes de la classe. Qui porte quoi vient de la référence (`capabilities_auto_gen.ts`, lu par `tools/gear.py`), et le client confirme en jeu.

**2. Les statistiques qui comptent.** Un rôle par façon de jouer, dans la table `PLAIN` de `tools/gear_modules.py` : sa spécialisation dans la référence (`epStats` donne la liste), son arbre, ses écoles de magie, ses destinations. `python tools/gear_modules.py` écrit le fichier de la classe. Les mots vont dans `Texts.lua` et `TextsEN.lua` : `class.`, `ranged.`, `tree.`, `role.`, `build.`. Le côté d’un rôle (`kill`, `hold`, `heal`) range ses compromis.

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
- Pour un rôle qui n’a qu’une école, dégâts des sorts et dégâts de cette école servent les mêmes coups. Quand l’un monte et que l’autre baisse, DeltaSim écrit la somme et montre les deux nombres. De même pour la puissance d’attaque d’un Druide en forme.
- Les effets spéciaux, les bonus d’ensemble et les plafonds n’entrent ni dans les statistiques ni dans les points. Un effet non lu ne renforce jamais une réponse : il l’ouvre quand il pourrait la renverser.
- Moins d’un point d’écart ne tranche rien.
- La référence n’a pas de destination pour le Druide Restauration ni pour le Prêtre Châtiment. Elle n’a de poids ni pour le Mage, ni pour le Démoniste, ni pour le Paladin Sacré ou Protection, ni pour ces deux soigneurs : Chaman et Druide Restauration.
