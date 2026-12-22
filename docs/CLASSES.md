# Les neuf classes

Voleur, Chasseur et Paladin ont un moteur : DeltaSim simule leurs combats au niveau 60. Les six autres classes sont comparées sans combat, par leurs statistiques, et au niveau 60 par les poids que publie WoWSims. DeltaSim le leur dit sur la page **Rôle** et n’écrit jamais le mot DPS pour elles.

| Classe | Rôles | Points au niveau 60 | Destinations de talents |
| --- | --- | --- | ---: |
| Guerrier | Armes, Fureur, Protection | tous : deux armes ou une à deux mains, équilibré ou menace | 5 |
| Mage | Arcanes, Feu, Givre | aucun poids publié | 6 |
| Démoniste | Affliction, Démonologie, Destruction | aucun poids publié | 5 |
| Prêtre | Ombre, Châtiment, Discipline, Sacré | tous : une cible ou tout le raid pour les soins | 3 |
| Chaman | Élémentaire, Amélioration, Restauration | les deux premiers | 4 |
| Druide | Équilibre, Chat, Ours, Restauration | les trois premiers | 4 |

**Le rôle.** `Roles.lua` retient, dans l’ordre : le choix du joueur, la destination de ses talents, ses talents (l’arbre qui a le plus de points, puis la destination la plus proche entre Chat et Ours), et sinon le rôle habituel de la classe. La page dit d’où il vient. Choisir une nouvelle destination remplace le choix : le dernier geste gagne.

## Ce qu’il faut à une classe, étape par étape

**1. Les pièces.** Rien à faire. `Gear.lua` contient l’équipement des neuf classes, ses sources et ses niveaux. `Armory.lua` n’en garde que les lignes de la classe. Qui porte quoi vient de la référence (`capabilities_auto_gen.ts`, lu par `tools/gear.py`), et le client confirme en jeu.

**2. Les statistiques qui comptent.** Un rôle par façon de jouer, dans la table `PLAIN` de `tools/gear_modules.py` : sa spécialisation dans la référence (`epStats` donne la liste), son arbre, ses écoles de magie, ses destinations. `python tools/gear_modules.py` écrit le fichier de la classe. Les mots vont dans `Texts.lua` et `TextsEN.lua` : `class.`, `ranged.`, `tree.`, `role.`, `build.`. Le côté d’un rôle (`kill`, `hold`, `heal`) range ses compromis.

**3. Les points.** Le champ `weights` du rôle nomme une constante de `ui/specs/*/*/presets.ts`. Sans poids publié, la liste reste vide et les statistiques répondent aussi au niveau 60.

**4. Le moteur.** Dans `PLAIN`, ajouter `engine="..."`, et `fights=("arms","fury")` s’il laisse des rôles de côté. Le reste suit :

- `S.engine` vaut ce nom quand un combat répond : au niveau 60, pour un rôle que le moteur joue. Sinon il vaut `nil`, et la page Rôle, les statistiques et les points reviennent. `S.mana` est alors `class.combat`, `nil` avec lui. Demander `S.engine`, jamais le nom de la classe.
- Un fichier de profil, chargé pour ce moteur seulement, après `EquipmentPoints.lua` et avant `UI.lua`. `ManaProfiles.lua` sert de modèle. Il remplit `class.combat` (`auto`, `detect`, `choose`, `migrate`, `potions`), remplace `M.live`, `M.build`, `M.preset`, `M.prepareRaid`, `M.stoneFits`, `M.rateKey`, `M.partialItem` et `M.partialEnchant`, et met `class.mode="simulation"`. `M.build` rend les points tant que `S.ep` est là, et une phrase dans `p.error` plutôt qu’une erreur.
- `db.sets`, vide pour une classe sans moteur, reçoit les bonus d’ensemble de la classe. Un effet qui manque à `Items.lua` s’ajoute dans `tools/effect_rules.py`. Ce qui n’est pas simulé doit rendre `M.partialItem` vrai : la pièce est alors annoncée « à vérifier ».
- Un moteur : `E.Prepare(profil)`, puis `E.NewFight(c)` qui rend la fonction jouant un combat et rendant sa durée. `E.Run` joue les séries pour tous. Chaque décision a sa suite de hasard, nommée d’après ce qu’elle décide ([MOTEUR.md](MOTEUR.md)). `ManaEngine.lua` lit la classe par `class.combat.fight`.
- L’écran : les poids de `UI.lua`, les techniques de `Icons.lua`, les habitudes de `RoomTarget.lua`, les potions de `RoomPrep.lua`, le détail d’`Insights.lua`. Chercher `S.mana` : sans `hunter`, ces endroits supposent encore un Paladin.

**5. Les références.** Ajouter les destinations de la classe à `tools/class_bench.go`, qui joue la rotation d’origine de WoWSims, puis les cas à `tests/combat_refs.json`. `tests/combat_check.py` compare, `tools/proof.py` écrit l’écart que le petit « ? » montre au joueur. Pas de moteur sans cette mesure.

`tests/classes.py` contrôle les six classes. Sa partie `both` donne trois rôles au Paladin et vérifie une classe qui a les deux : c’est l’exemple à suivre.

## Mesures

Chargement de tout l’addon dans le client de test, meilleur temps sur cinq, avant et après la table unique. Mémoire au sommet du chargement, puis gardée au niveau 27.

| | Temps, ms | Sommet, Mo | Gardée, Mo |
| --- | ---: | ---: | ---: |
| Voleur | 124 → 86 | 21,7 → 15,9 | 13,1 → 11,6 |
| Chasseur | 131 → 89 | 30,2 → 16,2 | 14,1 → 13,0 |
| Paladin | 138 → 93 | 28,0 → 16,0 | 15,1 → 14,1 |
| Guerrier | 123 → 93 | 21,7 → 16,2 | 12,6 → 14,2 |
| Mage | 123 → 75 | 21,7 → 15,8 | 12,6 → 8,9 |
| Démoniste | 121 → 77 | 21,7 → 15,8 | 12,6 → 8,9 |
| Prêtre | 118 → 77 | 21,7 → 15,8 | 12,6 → 9,0 |
| Chaman | 122 → 87 | 21,7 → 16,2 | 12,6 → 12,9 |
| Druide | 125 → 81 | 21,7 → 16,1 | 12,6 → 11,0 |

Les fichiers Lua passent de 4,97 à 3,53 Mo, textes anglais compris. Avant, chaque classe sans module gardait pour rien le catalogue du Voleur. L’arrivée des pièces d’avant le niveau 60 se fait au premier chargement du personnage, en 7 à 17 ms.

Lue comme du Lua ordinaire, la même table demanderait 19 Mo au sommet à chaque classe. `Gear.lua` la garde donc en 61 textes, un par groupe de classes, et `Armory.lua` ne compile que ceux de la classe, avec `loadstring`, dont le client de Forever se sert aussi. S’il venait à le refuser, DeltaSim le dirait en une phrase et ne comparerait rien. Pour les trois premières classes, les tables obtenues sont identiques à celles d’avant, champ par champ.

## Ce qui s’écarte de la référence

- Un poids négatif vaut 0 : le Prêtre Ombre a −0,09 en hâte, et une statistique utile ne doit pas faire perdre de points.
- Le poids d’un score vaut aussi pour son pourcentage. Quand un rôle frappe et lance des sorts, il est partagé entre les deux.
- La puissance d’attaque en forme animale vaut la puissance d’attaque.
- Pour un rôle qui n’a qu’une école, dégâts des sorts et dégâts de cette école servent les mêmes coups. Quand l’un monte et que l’autre baisse, DeltaSim écrit la somme et montre les deux nombres. De même pour la puissance d’attaque d’un Druide en forme.
- Les effets spéciaux, les bonus d’ensemble et les plafonds n’entrent ni dans les statistiques ni dans les points. Un effet non lu ne renforce jamais une réponse : il l’ouvre quand il pourrait la renverser.
- Moins d’un point d’écart ne tranche rien.
- La référence n’a pas de destination pour le Druide Restauration ni pour le Prêtre Châtiment. Elle n’a de poids ni pour le Mage, ni pour le Démoniste, ni pour ces deux soigneurs : Chaman et Druide Restauration.
