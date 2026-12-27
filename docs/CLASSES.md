# Les neuf classes

Voleur, Chasseur, [Mage](MAGE.md) et [Démoniste](DEMONISTE.md) ont un moteur : DeltaSim simule leurs combats au niveau 60. Les cinq autres classes en ont un pour une partie de leurs rôles : le [Guerrier](GUERRIER.md) pour ses trois rôles, le Paladin pour Vindicte, le [Prêtre](PRETRE.md) pour Ombre, le [Chaman](CHAMAN.md) pour Élémentaire et Amélioration, le [Druide](DRUIDE.md) pour Équilibre et Chat. Le Guerrier Protection se bat lui aussi, jugé sur [le temps qu’il tient](#les-coups-du-boss). Les autres rôles sont comparés sans combat, par leurs statistiques, et au niveau 60 par les poids que publie WoWSims, quand il y en a. DeltaSim le leur dit sur la page **Rôle** et n’écrit jamais le mot DPS pour eux.

| Classe | Rôles | Points au niveau 60 | Destinations de talents |
| --- | --- | --- | ---: |
| Guerrier | Armes, Fureur et Protection, simulés au niveau 60 | tous : deux armes ou une à deux mains, équilibré ou menace | 5 |
| Paladin | Vindicte, simulé au niveau 60 ; Sacré, Protection | Vindicte : avec ou sans Horion sacré. Aucun poids publié pour les deux autres | 4 |
| Mage | Arcanes, Feu, Givre | des combats | 6 |
| Démoniste | Affliction, Démonologie, Destruction, simulées au niveau 60 | aucun poids publié | 5 |
| Prêtre | Ombre, simulée au niveau 60 ; Châtiment, Discipline, Sacré | tous : une cible ou tout le raid pour les soins | 3 |
| Chaman | Élémentaire et Amélioration, simulés au niveau 60 ; Restauration | les deux premiers | 4 |
| Druide | Équilibre et Chat, simulés au niveau 60 ; Ours, Restauration | les trois premiers | 4 |

**Le rôle.** `Roles.lua` retient, dans l’ordre : le choix du joueur, [la tenue qu’il porte](TENUES.md), la destination de ses talents, ses talents (l’arbre qui a le plus de points, puis la destination la plus proche entre Chat et Ours), et sinon le rôle habituel de la classe. Tant que rien ne se lit, à la connexion ou devant le maître qui reprend les points, le rôle des derniers talents lus reste (`state.known`) : en changer referait la fiche. La page dit d’où il vient. Quelques talents du [Prêtre](PRETRE.md#son-rôle) ne comptent pas, d’autres désignent le Châtiment. Choisir une nouvelle destination remplace le choix : le dernier geste gagne. Au niveau 60, une classe qui se bat n’a plus de page pour sa destination : celle qu’elle gardait de ses niveaux ne compte plus, ses talents parlent. La barre du bas montre toujours le rôle : un clic en change avant le niveau 60, ou ouvre le choix dans les Réglages quand un combat répond.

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
- Les pièces que portent les classes qui frappent, armes à deux mains, bâtons, mailles, plaques et pièces de la classe, sont lues dans la référence par `tools/striker_effects.py`, avec les règles du Guerrier (`tools/warrior_effects.py`). Quatre listes par classe : ce que son fichier lit lui-même (`own`, puis `D.read`), ce qui ne change rien à ses combats (`asleep`), ce qui s’écrit à la main (`special`), ce que personne ne sait compter (`unread`). Une pièce que personne n’a rangée arrête la génération. `ManaProfiles.lua` charge ces lignes, `ManaEngine.lua` les joue, et `tools/class_wear.py` joue chacune dans la référence.
- Un moteur : `E.Prepare(profil)`, puis `E.NewFight(c)` qui rend la fonction jouant un combat et rendant sa durée. `E.Run` joue les séries pour tous. Chaque décision a sa suite de hasard, nommée d’après ce qu’elle décide ([MOTEUR.md](MOTEUR.md)). `ManaEngine.lua` lit la classe par `class.combat.fight`. Pour un lanceur de sorts, `CasterEngine.lua` et `CasterProfiles.lua` font déjà tout ce qui n’est pas propre à la classe : suivre [MAGE.md](MAGE.md), puis [PRETRE.md](PRETRE.md) pour une classe dont un seul rôle se bat.
- L’écran : les poids de `UI.lua`, les techniques de `Icons.lua`, les habitudes de `RoomTarget.lua`, dont se sert la recherche de `Search.lua`, les potions de `RoomPrep.lua`, le détail d’`Insights.lua`. Chercher `S.mana` : sans `hunter` ni `warrior`, ces endroits supposent un Paladin, sauf si la classe répond elle-même (`weights`, `lines`, `caps`, `habits`, `lists`, `priority`, `help`, `drink`, `icon`, `cooldowns` de `CasterProfiles.lua` et `MageCombat.lua`).

**Deux moteurs dans une classe.** Un Chaman lance ou frappe, un Druide est un sélénien ou un félin : deux façons de se battre qui n’ont rien en commun. Dans `PLAIN`, `engines=dict(elemental='caster',enhancement='mana')` donne un moteur à chaque rôle qui se bat, `fights` les nomme tous, et `engine` est celui du premier rôle. Un seul est en place à la fois (`Stage.lua`) :

- Au chargement, chaque moteur trouve la place comme elle était avant le premier. Ce que ses fichiers y changent est gardé à part : les fonctions de `DeltaSimProfiles` et de `DeltaSimEngine`, `class.combat`, les bonus d’ensemble, les améliorations, les consommables, les effets des pièces et leurs phrases. Un fichier peut donc être écrit comme si la classe n’avait que lui. Une table qui n’est pas dans la liste de `Stage.lua` reste commune aux deux.
- Les fichiers d’un moteur se suivent dans `DeltaSim.toc`. Ceux d’une classe qui frappe vont entre `WarriorCombat.lua` et `Casters.lua`, et commencent par `if not class or class.key~="…" or class.engine~="mana" then return end`.
- `R.sync` met en place le moteur du rôle à chaque lecture (`DeltaSimStage.play`). Un rôle sans moteur garde celui du premier rôle. `R.plays(rôle)` dit si celui qui est en place le joue ; `R.fights` si l’un des deux le peut.
- `M.live(state,found)` reçoit en second le rôle qui vient d’être trouvé, quand son moteur prend la place : si personne ne peut lire les talents, c’est une destination de ce rôle qui les remplace, et jamais celle d’un autre.
- `class.combat.key`, `"SHAMAN.enhancement"` par exemple, nomme le second moteur dans `UseOrder.lua` et `Proof.lua`. Les tests le demandent sous ce nom : `modules.load("SHAMAN.enhancement")`, `engine --class SHAMAN.enhancement`, `tools/use_order.py SHAMAN.enhancement --save`.
- Une tenue gardée avec l’autre moteur donne ses pièces, ni ses talents ni ses habitudes (`R.foreign`).
- Un fichier chargé après les moteurs qui passe par-dessus une de leurs fonctions, comme `Beta.lua` avec `M.build`, le fait par `DeltaSimStage.over` : écrite à la main, sa version disparaîtrait dès que l’autre moteur reprend sa place.
- Avant le niveau 60, `class.combat.first` dit à partir de quel niveau un rôle se bat quand sa classe commence plus tôt : 20 pour un félin, qui n’a pas sa forme avant.

`tests/stage.py` vérifie le tout.

**5. Les références.** Ajouter les destinations de la classe à `tools/class_bench.go`, qui joue la rotation d’origine de WoWSims, puis les cas à `tests/combat_refs.json`. Ou lui donner son propre banc, comme `tools/warrior_bench.go` : caractéristiques, tenues, plusieurs cibles, habitudes, pièces et talents un par un. `tests/combat_check.py` compare, `tools/proof.py` écrit l’écart que le petit « ? » montre au joueur. Pas de moteur sans cette mesure.

`tests/classes.py` contrôle les cinq classes qui ont des rôles sans combat à cinq niveaux, et les quatre autres avant le niveau 60. Sa partie `both` suit le Paladin, dont un rôle se bat et deux non : talents, barre, réglages, commandes, points, changement de rôle. `tests/mage.py` et `tests/warlock.py` suivent les pages d’un lanceur de sorts au niveau 60, `tests/priest.py` celles d’une classe dont un seul rôle se bat, `tests/shaman.py` et `tests/enhancement.py`, `tests/druid.py` et `tests/cat.py` celles d’une classe à deux moteurs : ce sont les exemples à suivre.

## Les coups du boss

Un tank est jugé sur ce qu’il encaisse. Tout ce qui le frappe est dans `Foe.lua`, un seul fichier pour le Guerrier Protection, le Paladin Protection et l’Ours ; un Guerrier seul devant une créature s’en sert aussi. Une classe n’écrit que ses techniques.

**Ce que vaut un combat.** Le temps qu’il tiendrait sans soigneur : sa vie, divisée par ce qu’il prend chaque seconde. La vie, l’armure, l’esquive et le blocage s’y mesurent ensemble, dans la même unité. Sur 37 changements de pièce joués dans WoWSims avec le soigneur de sa page, ce temps suit les morts (corrélation 0,86) et les pointes de dégâts (TMI, 0,89) : chaque pièce qui l’allonge de plus de 2,1 % a fait baisser les morts, chaque pièce qui le raccourcit de plus de 1,9 % les a fait monter. Un second nombre pour les pointes n’aurait rien ajouté. C’est toujours la vie sur une moyenne, jamais la moyenne de combats divisés un par un ([pourquoi](MOTEUR.md#ce-que-vaut-un-combat)).

**Ce que le joueur lit.** Des secondes ne disent rien à qui a toujours un soigneur. Un écart est donc une part du temps qu’il tient avec ce qu’il porte : « +4,1 % survie ». `S.pairedDiff` la donne, avec sa marge dans la même unité : tout ce qui compare la reçoit déjà ainsi, et `S.after` refait le total. Les secondes ne restent que pour ce total, page Combat et sur la barre du bas : « 18,6 s sans soins ».

**Son but.** Le joueur le choisit dans les Réglages, page **Mon combat**, à **Ton but** : tenir, la menace, ou ses dégâts. Il dit laquelle des trois mesures répond. Les deux autres viennent des mêmes combats et se lisent avec Maj, sauf celles qui restent dans leur marge. L’infobulle courte n’en dit une que si elle change la décision : la pièce est meilleure, mais lui coûte au moins un vingtième de sa menace, de ses dégâts ou du temps qu’il tient (`V.price`). Sans choix, il est jugé sur le temps qu’il tient, et seul devant une créature sur ses dégâts : elle ne le tue pas. Seuls les dégâts s’appellent DPS ; la menace par seconde s’appelle TPS, comme chez les joueurs.

**Un coup**, dans l’ordre de la référence (`sim/core/spell_outcome.go`) : raté, esquivé, paré, bloqué, critique, écrasant, normal, sur un seul jet.

- Le boss est le seul dont la référence connaît les coups, « Raid Target » : 5 085 à 5 675 avant l’armure, toutes les trois secondes. Trois niveaux de plus lui donnent 15 % de coups écrasants, une fois et demie plus forts.
- Un point de défense vaut 0,04 % à chacune des quatre défenses, et 0,04 % de critique en moins. Douze d’esquive, quinze de parade ou cinq de blocage valent 1 %.
- Après une parade, son prochain coup vient plus tôt, comme après une parade du boss.
- Le groupe du raid compte : Malédiction de faiblesse, Justification, Essaim d’insectes et l’Inspiration d’un soigneur 53 % du temps, ce que mettent les pages de la référence. Ils viennent avec les affaiblissements de la salle Préparation.
- L’armure d’une potion, d’un parchemin ou d’une amélioration compte, sans que rien ne la multiplie.
- Ce qu’il prend est la moyenne exacte de chaque coup, tel que le personnage se tient quand le coup part. Le jet ne décide que de la suite : la rage, une Vengeance. Deux pièces se séparent ainsi en bien moins de combats.

**Ce qu’une pièce fait pour lui** est dans `FoePieces.lua`, écrit par `tools/tank_effects.py` depuis la référence : ce qui répond à un coup, ce qui l’absorbe, ce qui ralentit le boss, une armure de quelques secondes. L’infobulle le dit en toutes lettres (`F.tell`). Ce que la référence ne joue pas rend la pièce « à vérifier » (`F.unread`).

**Ce qui n’est pas compté** : les techniques d’urgence (Mur protecteur, Dernier rempart), qui dépendent du soigneur ; les soins qu’il se donne ; un bonus de vie de quelques secondes ; Épines et l’Aura de vindicte d’un allié. Le boss ne lance pas de sort : une résistance ne vaut rien ici.

## Ajouter un tank

Le Guerrier Protection est l’exemple : `WarriorTank.lua` pour ce qu’il fait, `WarriorProfiles.lua` pour sa fiche, `tests/tank.py` pour ses contrôles. Tout ce qui le frappe, le juge ou s’affiche est déjà commun.

**1. La référence d’abord.** `tools/tank_bench.go` joue déjà le Paladin et l’Ours avec les bâtis, le groupe et la liste de leur page.

```
bash tools/setup_reference.sh                                   # construit .ref/bin/tank_bench
cd .ref/forever && RS_TRIALS=5000 ../bin/tank_bench paladin      # tests/paladin_tank_refs.json, ou bear
RS_TARGETS=2,3,4 …   RS_VARIATION=5 …   RS_WAYS=1 …              # plusieurs cibles, durée variable, un talent ou une habitude à la fois
RS_TRACE=1 RS_ONLY=balanced RS_CASE="page raid 180" ../bin/tank_bench paladin   # un combat, ligne à ligne
python tools/tank_wear.py PALADIN                               # une pièce à la fois, après avoir rempli BUILD et PLAIN
python tests/tank_check.py PALADIN refs 2000 --case="page raid 180" --detail    # chaque technique : lancers, dégâts, menace
```

**2. Le brancher.** Dans `tools/gear_modules.py`, `fights` reçoit son rôle, `styles` ses bâtis, et `engines` pour l’Ours, dont la classe a deux moteurs ; puis relancer l’outil. `Roles.lua` met alors le moteur en place au niveau 60, et montre **Ton but** dès que la classe a `aims`.

**3. Ce que donne sa classe**, dans `class.combat` :

| | |
| --- | --- |
| `aims`, `aim`, `measure`, `holds` | Ceux de `Foe.lua`, tels quels : les trois buts, celui qui sert, l’unité, ce qu’une pièce change à sa tenue |
| `counts` | Les statistiques pesées sur la page Combat, selon le but |
| `guards`, `firm` | Ce que fait une pièce (`F.tell`), l’armure d’une potion ou d’une amélioration (`F.firm`) |
| `turn` | Ses consommables et son groupe, quand il devient le rôle joué |

Sa fiche remplit `maxHealth`, `options.style`, `options.aim`, l’enchantement du plastron, et appelle `F.helped(target)`, ce que le raid met sur le boss.

**4. Ce que remplit son moteur**, dans l’ordre d’un combat :

| Quand | Quoi |
| --- | --- |
| Avant | `c.creature=F.sheet(p, own)`. `own` : `dodge`, `parry`, `block`, `def`, `taken`, `value`, `life`, et `weakens`, `slows` pour son cri et son ralentissement. Pas de `parry` ni de `block` pour l’Ours |
| Avant | `F.judge(c, but, vie)`, `E.resolveItems(p, c, DeltaSimFoe)`, puis `c.menace=c.menace*F.arm(c, c.creature)` |
| Une fois | `foe=F.fight(x, f)`. `f` prête `roll`, `schedule`, `now`, `targets`, `crowd`, `busy`, `moved`, et `met(quoi, brut, entier)` : ce que rend un coup esquivé, paré, bloqué ou reçu (rage, mana, une technique qui s’ouvre, `c.hears.struck` et `c.hears.blocked` à lancer) |
| Pendant | `foe.weaken`, `foe.slow`, `foe.shield`, `foe.apply`, `foe.use`, et `foe.parried()` quand le boss pare un de ses coups. Quand c’est lui qui pare, `F.sooner` dit quand part son propre coup |
| À chaque départ | `foe.start()` |
| À chaque fin | `c.taken=foe.taken()` et `c.loud`, la menace qui ne vient pas de ses dégâts, moins celle de `c.lent()` |

`c.menace` multiplie **tous** ses dégâts. Ce qui n’en multiplie qu’une partie va dans `c.loud`, comme Vengeance chez le Guerrier : ce que Fureur vertueuse n’ajoute qu’au Sacré (90 %, après 80 % sur tout), Bouclier sacré, ou Mutiler, Lacérer et Balayage de l’Ours.

**5. Ce que le Guerrier n’avait pas à résoudre.**

- Paladin : Bouclier sacré frappe à chaque blocage et compte ses charges (`holy_shield.go`), ses soins font une demi-menace, et son groupe apporte l’Aura de vindicte, qui n’est pas comptée.
- Ours : sa forme multiplie l’armure de ses objets, qu’Enrager diminue (`forms.go`, `enrage.go`). `F.sheet` ne prend que l’armure de la fiche : lui donner ce facteur. Son moteur compte de l’énergie, pas de la rage ; celle des coups reçus est dans `x.rage`. Dans le banc, `last` doit nommer Écorce et Régénération frénétique, comme Dernier rempart et Mur protecteur chez le Guerrier.

**6. Les contrôles.** Son nom dans `TANKS` de `tests/tank_check.py`, avec ses habitudes et le nom de ses techniques, `BUILD` et `PLAIN` de `tools/tank_wear.py`, `TANKS` de `tools/proof.py`, un cas `CLASSE.tank` dans `tests/engine.py` (puis `--save`), ses règles dans `tests/tank.py`, sa page dans `holders` d’`Exchange.lua`. Le but : 0,5 % d’écart sur chacune des trois mesures, et le même signe pour chaque pièce.

**Les pièges rencontrés.**

- **La chance d’un seul tirage.** 2 000 combats laissent encore 0,15 % d’erreur sur les dégâts, et une mauvaise série 0,5 %. Avant de chercher une cause, rejouer avec d’autres graines, des deux côtés : `RS_SEED=99999` en donne une autre au banc (deux graines voisines partagent presque tous leurs combats). Ce qui reste est une cause.
- **Tout ce qui frappe comme une arme peut être paré**, et chaque parade avance le coup du boss : l’effet physique d’une arme (Bloodfist), une créature appelée (Arcanite Dragonling). Donner `parried` à `Extras.lua`, et appeler `foe.parried()` pour les effets.
- **Pendant une incantation ou un explosif, il n’évite rien** : `busy()` doit le dire, sinon il encaisse 1,2 % de moins.
- **La rage et le mana font de la menace**, cinq points par rage, mais la rage des coups n’en fait pas, ni celle qui déborde de la barre : ce que rend un blocage vient après la rage du coup, et celle que la référence marque `UnscaledThreat` ne suit pas la posture. Rien de ce qui est gagné avant le départ ne compte.
- **Une créature appelée par un bijou** ajoute à ses dégâts, jamais à sa menace. Lame-tonnerre a la sienne (`F.odd`).
- **Une aura écrite dans `Items.lua` et dans `FoePieces.lua`** doit rester un seul effet (`joined`, Engine.lua) : la seconde effaçait la première, un tiers du temps de Quel’Serrar.
- **Les compteurs d’une technique** s’ajoutent d’un combat à l’autre quand une série reprend : retenir ceux du départ avant de compter les coups d’un seul combat.
- **Une question de la liste sur une aura qui n’existe pas** est supprimée sans rien dire par la référence. Lire la trace, pas seulement la liste.
- **Ce qui attend une vie basse** ne dépend que du soigneur, et n’est joué d’aucun côté : sinon l’écart monte à 3 % contre plusieurs cibles. Cela compte les capacités raciales, comme celle de l’Orc (1299026) : une seule, sur un combat de 45 secondes, faisait 1 % de menace. Dans le banc, leur numéro va dans `last`. La ligne reste dans la liste et ne part jamais (`never`) : ôtée, la technique partirait dès l’engagement, avec les recharges que la référence presse d’elle-même.
- **Jamais la moyenne de combats divisés un par un** : un combat chanceux tiendrait toujours.

## Les poids de chaque classe avant le niveau 60

Les nombres du [Guerrier](GUERRIER.md#avant-le-niveau-60), du [Mage](MAGE.md#avant-le-niveau-60), du [Démoniste](DEMONISTE.md#avant-le-niveau-60), du [Prêtre](PRETRE.md#avant-le-niveau-60), du [Chaman](CHAMAN.md#avant-le-niveau-60), du [Druide](DRUIDE.md#avant-le-niveau-60), du [Voleur](VOLEUR-CHASSEUR-PALADIN.md#le-voleur-avant-le-niveau-60), du [Chasseur](VOLEUR-CHASSEUR-PALADIN.md#le-chasseur-avant-le-niveau-60) et du [Paladin](VOLEUR-CHASSEUR-PALADIN.md#le-paladin-avant-le-niveau-60) sont dans leur page.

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
- **Lapidis Tankard of Tidesippe** est une boisson, qui demande de rester assis hors combat : elle ne compte pas. La référence la boit au milieu du combat, 2 490 points de mana.
- Un poids négatif vaut 0 : les points du Prêtre Ombre donnent −0,09 à la hâte, et une statistique utile ne doit pas faire perdre de points.
- Le poids d’un score vaut aussi pour son pourcentage. Quand un rôle frappe et lance des sorts, il est partagé entre les deux.
- La puissance d’attaque en forme animale vaut la puissance d’attaque.
- Une patte frappe avec les dégâts par seconde de l’arme, et ce qu’une pierre ou un enchantement y ajoute compte à chaque coup : toutes les secondes en félin, toutes les deux secondes et demie en ours, quelle que soit l’arme (`R.pace`, d’après `sim/druid/forms.go` et `imbue_test.go`).
- Pour un rôle qui n’a qu’une école, dégâts des sorts et dégâts de cette école servent les mêmes coups. Quand l’un monte et que l’autre baisse, DeltaSim écrit la somme et montre les deux nombres. De même pour la puissance d’attaque d’un Druide en forme, et pour la Force contre la puissance d’attaque quand un point de l’une en vaut toujours deux de l’autre : « +11 Force, -12 PA » s’écrit « +10 PA ». Un tank à bouclier bloque aussi avec sa Force : pour lui les deux restent à part.
- **Le toucher et l’expertise s’arrêtent à leur plafond.** Au-delà de 8 % aucune technique ne rate un boss, au-delà de 17 % aucun sort, au-delà de 6,5 % d’expertise il n’esquive plus. La référence donne ces seuils à chaque façon de jouer, et ce que vaut encore un point après (`statCaps`, `softCapBreakpoints`) : `tools/gear_modules.py` les lit, avec les talents qui en donnent déjà une part (Focalisation des flots, Focalisation de l’ombre, Portée de la nature, Précision). Un Nain en a 1 % de plus. Les meilleures tenues de WoWSims tombent sur ces seuils à un dixième près (`tests/classes.py`, partie `caps`). Le seuil de défense d’un tank n’est pas compté : ses poids ne séparent pas ce qu’il apporte.
- **Un bonus d’ensemble fait de statistiques est compté**, avec celles des pièces : +10 en puissance d’attaque à trois pièces de l’Étreinte de la vipère, +15 en Endurance à trois du Garde défias. `tools/gear.py` les lit dans les sorts de la référence (`setGives`), et `tests/modules.py` vérifie que leurs infobulles disent la même chose. Un bonus qui fait autre chose reste un effet (`setOpen`).
- Les effets spéciaux n’entrent ni dans les statistiques ni dans les points. Un effet non lu ne renforce jamais une réponse : il l’ouvre quand il pourrait la renverser.
- Moins d’un point d’écart ne tranche rien.
- La référence n’a pas de destination pour le Druide Restauration ni pour le Prêtre Châtiment. Elle n’a de poids ni pour le Mage, ni pour le Démoniste, ni pour le Paladin Sacré ou Protection, ni pour ces deux soigneurs : Chaman et Druide Restauration.
