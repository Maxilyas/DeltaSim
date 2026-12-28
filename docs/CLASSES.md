# Les neuf classes

Voleur, Chasseur, [Mage](MAGE.md) et [Démoniste](DEMONISTE.md) ont un moteur : DeltaSim simule leurs combats au niveau 60. Les cinq autres classes en ont un pour une partie de leurs rôles : le [Guerrier](GUERRIER.md) pour ses trois rôles, le [Paladin](VOLEUR-CHASSEUR-PALADIN.md) pour ses trois rôles, le [Prêtre](PRETRE.md) pour ses quatre rôles, le [Chaman](CHAMAN.md) pour ses trois rôles, le [Druide](DRUIDE.md) pour Équilibre, Chat et Ours. Le Guerrier Protection, le Paladin Protection et l’Ours sont jugés sur [le temps qu’ils tiennent](#les-coups-du-boss), le Prêtre Discipline ou Sacré, le [Paladin Sacré](VOLEUR-CHASSEUR-PALADIN.md#le-paladin-sacré) et le [Chaman Restauration](CHAMAN.md#le-chaman-restauration) sur [les soins que leur mana peut tenir](#les-soins). Les autres rôles sont comparés sans combat, par leurs statistiques, et au niveau 60 par les poids que publie WoWSims, quand il y en a. DeltaSim le leur dit sur la page **Rôle** et n’écrit jamais le mot DPS pour eux.

| Classe | Rôles | Points au niveau 60 | Destinations de talents |
| --- | --- | --- | ---: |
| Guerrier | Armes, Fureur et Protection, simulés au niveau 60 | tous : deux armes ou une à deux mains, équilibré ou menace | 5 |
| Paladin | Vindicte, Sacré et Protection, simulés au niveau 60 | Vindicte : avec ou sans Horion sacré. Aucun poids publié pour les deux autres | 4 |
| Mage | Arcanes, Feu, Givre | des combats | 6 |
| Démoniste | Affliction, Démonologie, Destruction, simulées au niveau 60 | aucun poids publié | 5 |
| Prêtre | tous, simulés au niveau 60 | tous : une cible ou tout le raid pour les soins | 4 |
| Chaman | Élémentaire, Amélioration, Restauration, simulés au niveau 60 | les deux premiers | 4 |
| Druide | Équilibre, Chat et Ours, simulés au niveau 60 ; Restauration | les trois premiers | 4 |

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
- Un moteur : `E.Prepare(profil)`, puis `E.NewFight(c)` qui rend la fonction jouant un combat et rendant sa durée. `E.Run` joue les séries pour tous. Chaque décision a sa suite de hasard, nommée d’après ce qu’elle décide ([MOTEUR.md](MOTEUR.md)). `ManaEngine.lua` lit la classe par `class.combat.fight`. Pour un lanceur de sorts, `CasterEngine.lua` et `CasterProfiles.lua` font déjà tout ce qui n’est pas propre à la classe : suivre [MAGE.md](MAGE.md), puis [PRETRE.md](PRETRE.md) pour une classe dont tous les rôles ne se battent pas, ou dont deux rôles se partagent un moteur : `D.style` y choisit la liste, `D.who` le nom sous lequel ses preuves sont rangées.
- L’écran : les poids de `UI.lua`, les techniques de `Icons.lua`, les habitudes de `RoomTarget.lua`, dont se sert la recherche de `Search.lua`, les potions de `RoomPrep.lua`, le détail d’`Insights.lua`. Chercher `S.mana` : sans `hunter` ni `warrior`, ces endroits supposent un Paladin, sauf si la classe répond elle-même (`weights`, `lines`, `caps`, `habits`, `lists`, `priority`, `help`, `drink`, `icon`, `cooldowns` de `CasterProfiles.lua` et `MageCombat.lua`).

**Deux moteurs dans une classe.** Un Chaman lance ou frappe, un Druide est un sélénien ou un félin : deux façons de se battre qui n’ont rien en commun. Dans `PLAIN`, `engines=dict(elemental='caster',enhancement='mana')` donne un moteur à chaque rôle qui se bat, `fights` les nomme tous, et `engine` est celui du premier rôle. Un seul est en place à la fois (`Stage.lua`) :

- Au chargement, chaque moteur trouve la place comme elle était avant le premier. Ce que ses fichiers y changent est gardé à part : les fonctions de `DeltaSimProfiles` et de `DeltaSimEngine`, `class.combat`, les bonus d’ensemble, les améliorations, les consommables, les effets des pièces et leurs phrases. Un fichier peut donc être écrit comme si la classe n’avait que lui. Une table qui n’est pas dans la liste de `Stage.lua` reste commune aux deux. Les consommables qu’aucun moteur ne change sont eux aussi communs, une fois les fichiers lus : une seconde copie pesait 0,2 Mo pour quelques lignes. Une ligne de `db.consumes` ne se change donc qu’au chargement.
- Les fichiers d’un moteur se suivent dans `DeltaSim.toc`. Ceux d’une classe qui frappe vont entre `WarriorCombat.lua` et `Casters.lua`, et commencent par `if not class or class.key~="…" or class.engine~="mana" then return end`.
- `R.sync` met en place le moteur du rôle à chaque lecture (`DeltaSimStage.play`). Un rôle sans moteur garde celui du premier rôle. `R.plays(rôle)` dit si celui qui est en place le joue ; `R.fights` si l’un des deux le peut.
- `M.live(state,found)` reçoit en second le rôle qui vient d’être trouvé, quand son moteur prend la place : si personne ne peut lire les talents, c’est une destination de ce rôle qui les remplace, et jamais celle d’un autre.
- `class.combat.key`, `"SHAMAN.enhancement"` par exemple, nomme le second moteur dans `UseOrder.lua` et `Proof.lua`. Les tests le demandent sous ce nom : `modules.load("SHAMAN.enhancement")`, `engine --class SHAMAN.enhancement`, `tools/use_order.py SHAMAN.enhancement --save`.
- Une tenue gardée avec l’autre moteur donne ses pièces, ni ses talents ni ses habitudes (`R.foreign`).
- Un fichier chargé après les moteurs qui passe par-dessus une de leurs fonctions, comme `Beta.lua` avec `M.build`, le fait par `DeltaSimStage.over` : écrite à la main, sa version disparaîtrait dès que l’autre moteur reprend sa place.
- Avant le niveau 60, `class.combat.first` dit à partir de quel niveau un rôle se bat quand sa classe commence plus tôt : 20 pour un félin, qui n’a pas sa forme avant.

`tests/stage.py` vérifie le tout.

**Deux côtés d’un même moteur.** Un Prêtre soigne et blesse avec les mêmes horloges, la même fiche et les mêmes pièces : ses soins ne sont pas un second moteur. `Healers.lua` garde à part ce qu’un soigneur lit autrement (`H.own(table, mot, valeur)`), et `R.sync` le met en place avec `class.combat.turn(true)` quand son rôle vient. Un rôle du même moteur qui lit autre chose suit le même chemin. Dans une classe à deux moteurs, tout dépend de celui des sorts. S’il ne fait que soigner, comme celui du Paladin, son côté est mis en place une fois pour toutes au chargement (`D.turn(true)`, puis `D.turn=nil`), et `Stage.lua` le garde ainsi. S’il blesse aussi, comme celui du Chaman, `R.sync` remet l’autre côté (`turn(false)`) avant que `Stage.play` le quitte.

**5. Les références.** Ajouter les destinations de la classe à `tools/class_bench.go`, qui joue la rotation d’origine de WoWSims, puis les cas à `tests/combat_refs.json`. Ou lui donner son propre banc, comme `tools/warrior_bench.go` : caractéristiques, tenues, plusieurs cibles, habitudes, pièces et talents un par un. `tests/combat_check.py` compare, `tools/proof.py` écrit l’écart que le petit « ? » montre au joueur. Pas de moteur sans cette mesure.

`tests/classes.py` contrôle les cinq classes qui ont des rôles sans combat à cinq niveaux, et les quatre autres avant le niveau 60. Sa partie `both` suit le Paladin, dont les trois rôles se battent avec deux moteurs : talents, barre, réglages, commandes, points, et l’aller-retour d’un rôle à l’autre, où chacun retrouve sa préparation et ses nombres. Elle finit par un Druide, dont un rôle ne se bat pas. `tests/mage.py` et `tests/warlock.py` suivent les pages d’un lanceur de sorts au niveau 60, `tests/priest.py`, `tests/smite.py` et `tests/heals.py` celles d’une classe qui blesse et qui soigne avec le même moteur, `tests/shaman.py` et `tests/enhancement.py`, `tests/druid.py`, `tests/cat.py` et `tests/druid_tank.py` celles d’une classe à deux moteurs : ce sont les exemples à suivre.

## Les coups du boss

Un tank est jugé sur ce qu’il encaisse. Tout ce qui le frappe est dans `Foe.lua`, un seul fichier pour le Guerrier Protection, le Paladin Protection et l’Ours ; un Guerrier seul devant une créature s’en sert aussi. Une classe n’écrit que ses techniques.

**Ce que vaut un combat.** Le temps qu’il tiendrait sans soigneur : sa vie, divisée par ce qu’il prend chaque seconde. La vie, l’armure, l’esquive et le blocage s’y mesurent ensemble, dans la même unité. Sur 37 changements de pièce joués dans WoWSims avec le soigneur de sa page, ce temps suit les morts (corrélation 0,86) et les pointes de dégâts (TMI, 0,89) : chaque pièce qui l’allonge de plus de 2,1 % a fait baisser les morts, chaque pièce qui le raccourcit de plus de 1,9 % les a fait monter. Un second nombre pour les pointes n’aurait rien ajouté. C’est toujours la vie sur une moyenne, jamais la moyenne de combats divisés un par un ([pourquoi](MOTEUR.md#ce-que-vaut-un-combat)). La vie qu’une pièce rend toutes les cinq secondes se retranche de ce qu’il prend.

**Quand il ne risque rien.** Seul devant une créature, un tank de niveau 60 tiendrait plus d’une heure : un pourcentage de ce temps ne veut rien dire. Le compte s’arrête à dix minutes (`F.SAFE`). Deux tenues qui les passent se valent, et l’infobulle dit pourquoi : « Tu ne risques rien ici ». Avec Maj, il lit ce que la pièce change à sa menace et à ses dégâts.

**De vrais raids le confirment** : [31 075 coups de onze boss](MOTEUR.md#les-tanks) tombent comme dans cette table, à trois dixièmes de point près pour l’esquive, la parade et les écrasants.

**Ce que le joueur lit.** Des secondes ne disent rien à qui a toujours un soigneur. Un écart est donc une part du temps qu’il tient avec ce qu’il porte : « +4,1 % survie ». `S.pairedDiff` la donne, avec sa marge dans la même unité : tout ce qui compare la reçoit déjà ainsi, et `S.after` refait le total. Les secondes ne restent que pour ce total, page Combat et sur la barre du bas : « 18,6 s sans soins ».

**Son but.** Le joueur le choisit dans les Réglages, page **Mon combat**, à **Ton but** : tenir, la menace, ou ses dégâts. Il dit laquelle des trois mesures répond. Les deux autres viennent des mêmes combats et se lisent avec Maj, sauf celles qui restent dans leur marge. L’infobulle courte n’en dit une que si elle change la décision : la pièce est meilleure, mais lui coûte au moins un vingtième de sa menace, de ses dégâts ou du temps qu’il tient (`V.price`). Quand une arme coûte de la menace et des dégâts, c’est la menace qui est dite : ses dégâts en sont la plus grande part. Sans choix, il est jugé sur le temps qu’il tient, et seul devant une créature sur ses dégâts : elle ne le tue pas. Seuls les dégâts s’appellent DPS ; la menace par seconde s’appelle TPS, comme chez les joueurs.

**Avant le niveau 60**, les trois lisent aussi leur survie, par un calcul sans combat : [les trois tanks](AVANT-60.md#les-trois-tanks). Il partage avec les combats la fiche (`F.sheet`) et la table des coups (`expected`). « Ton but » y a deux réponses, tenir et les dégâts. Avec la seconde, leur moteur du niveau 60 joue [les combats de leur niveau](AVANT-60.md#les-dégâts-dun-tank) : `S.fought` nomme ce rôle, et `F.on` dit si les coups comptent.

**Un coup**, dans l’ordre de la référence (`sim/core/spell_outcome.go`) : raté, esquivé, paré, bloqué, critique, écrasant, normal, sur un seul jet.

- Le boss est « Raid Target », celui de la référence qui ne fait que frapper : 5 085 à 5 675 avant l’armure, toutes les trois secondes. Trois niveaux de plus lui donnent 15 % de coups écrasants, une fois et demie plus forts.
- La référence a aussi Onyxia et Umbrinoth, la rencontre par défaut de sa page Protection. Umbrinoth a le même niveau et la même armure, frappe toutes les deux secondes, et la moitié de ce qu’il prend à un tank vient de sorts, que l’addon ne simule pas. Sur 20 pièces jouées dans WoWSims contre l’un puis l’autre, aucune ne change de sens et 12 couples sur 190 changent d’ordre. L’armure et le blocage y valent un peu moins, l’Endurance un peu plus.
- Un point de défense vaut 0,04 % à chacune des quatre défenses, et 0,04 % de critique en moins. Douze d’esquive, quinze de parade ou cinq de blocage valent 1 %.
- Après une parade, son prochain coup vient plus tôt, comme après une parade du boss.
- Le groupe du raid compte : Essaim d’insectes et l’Inspiration d’un soigneur 53 % du temps, puis Malédiction de faiblesse et Justification pour le Guerrier, Cri démoralisant pour le Paladin, Justification pour l’Ours, ce que met la page de chacun dans la référence (`F.group`). Ils viennent avec les affaiblissements de la salle Préparation.
- L’armure d’une potion, d’un parchemin ou d’une amélioration compte, sans que rien ne la multiplie. Aucune armure n’arrête plus des trois quarts d’un coup : au-delà de 17 265, elle ne sert plus. L’Ours de la page de référence y arrive en raid, inspiré par un soigneur, avec une potion d’armure.
- Ce qu’il prend est la moyenne exacte de chaque coup, tel que le personnage se tient quand le coup part. Le jet ne décide que de la suite : la rage, une Vengeance. Deux pièces se séparent ainsi en bien moins de combats.

**Ce qu’une pièce fait pour lui** est dans `FoePieces.lua`, écrit par `tools/tank_effects.py` depuis la référence : ce qui répond à un coup, ce qui l’absorbe, ce qui ralentit le boss, une armure de quelques secondes. L’infobulle le dit en toutes lettres (`F.tell`). Ce que la référence ne joue pas rend la pièce « à vérifier » (`F.unread`).

**Ses ensembles.** Ceux qui frappent ne lisent que ce qui aide à frapper. Un tank lit aussi la défense, l’armure, le blocage et la vie rendue (`F.outfit`), et ce qu’un palier ajoute à une de ses techniques (`F.sets`). Un palier utile que personne ne joue est dit, jamais tu (`F.setUnread`). Chaque palier qu’il peut porter est rangé dans `tools/tank_effects.py` : joué, dit, ou sans intérêt pour lui. Un palier nouveau arrête l’outil, et `tests/data_check.py`. The Darksoul ne donne sa défense qu’à un forgeron : elle est comptée, et l’infobulle le dit.

**Une créature appelée par une pièce** (Gnomish Battle Chicken, Arcanite Dragonling, Book of the Dead…) frappe à côté de lui. Dans la référence, le boss la pare et frappe alors plus tôt : la première fait perdre 5 % de tenue. Personne ne l’a vu en jeu. La pièce reste « à vérifier » pour qui veut tenir, et l’infobulle dit pourquoi (`F.calls`). Pour qui a un autre but, seul le prix le dit : « Mais -5 % de survie, à vérifier en jeu » (`price.called`).

**Ce qui n’est pas compté** : les techniques d’urgence (Mur protecteur, Dernier rempart), qui dépendent du soigneur ; les soins qu’il se donne ; un bonus de vie de quelques secondes. Épines et l’Aura de vindicte d’un allié répondent aux coups chez le Paladin et chez l’Ours, dont les pages les ont ; pas chez le Guerrier. Le boss ne lance pas de sort : une résistance ne vaut rien ici.

## Ajouter un tank

Trois exemples, et plus aucun tank à ajouter au niveau 60 : ces pages servent à corriger ceux-là, puis à les faire se battre plus tôt. Le Guerrier a son propre moteur : `WarriorTank.lua` pour ce qu’il fait, `WarriorProfiles.lua` pour sa fiche, `tests/tank.py` pour ses contrôles et ceux de tout tank. Le Paladin partage `ManaEngine.lua` avec ceux qui frappent : `PaladinTank.lua` et `tests/paladin_tank.py`. L’Ours partage `DruidCatCombat.lua` avec le Chat : `DruidBear.lua` et `tests/druid_tank.py`. Tout ce qui les frappe, les juge ou s’affiche est commun.

**1. La référence d’abord.** `tools/tank_bench.go` joue les trois avec les bâtis, le groupe et la liste de leur page.

```
bash tools/setup_reference.sh                                   # construit .ref/bin/tank_bench
cd .ref/forever && RS_TRIALS=5000 ../bin/tank_bench bear         # tests/<classe>_tank_refs.json, ou warrior, paladin
RS_TARGETS=2,3,4 …   RS_VARIATION=5 …   RS_WAYS=1 …              # plusieurs cibles, durée variable, un talent ou une habitude à la fois
RS_OWN=1 …                                                      # l’Ours, quand personne d’autre ne fait saigner le boss
RS_TRACE=1 RS_ONLY=balanced RS_CASE="page raid 180" ../bin/tank_bench paladin   # un combat, ligne à ligne : la réponse à presque toutes les questions
python tools/tank_wear.py PALADIN 0 40                          # une pièce à la fois, par parts, après avoir rempli BUILD, PLAIN et SETS
python tests/tank_check.py PALADIN refs 2000 --case="page raid 180" --detail    # chaque technique : lancers, dégâts, menace
```

Avant le niveau 60, sa classe écrit `F.brings(p)` : ce que ses talents et ses techniques font des coups qu’il reçoit, à son niveau. `tests/low_tank.py` la compare à WoWSims. `D.known(p)` donne ses techniques au dernier rang appris, et `tests/low_tank_dps.py` compare ses dégâts.

**2. Le brancher.** Dans `tools/gear_modules.py`, `fights` reçoit son rôle, `styles` ses bâtis, et `engines` quand la classe a deux moteurs, comme le Paladin et le Druide : celui des coups, `mana`, joue le tank ; puis relancer l’outil. Un tank et celui qui frappe ont alors la même fiche : ce qu’elle dit du rôle, `options.style` chez le Paladin, change avec lui (`D.turn`). `Roles.lua` met alors le moteur en place au niveau 60, et montre **Ton but** dès que la classe a `aims`. Le mot du rôle n’est pas toujours `tank`, celui d’un Druide est `bear` : le code demande `role.side=="hold"` ou `F.on()`, jamais le mot. Les tests, l’écart affiché et les empreintes disent `CLASSE.tank` pour tous.

**Quand un moteur sert deux rôles**, comme celui du Chat et de l’Ours, `DeltaSimStage` ne voit pas passer de l’un à l’autre. Ce que les fenêtres lisent dans `class.combat` (`key`, `read`, `setTexts`, `steps`, `cooldowns`, `priority`) est alors échangé dans `D.turn`, que `R.sync` appelle à chaque lecture, et les phrases gardées par les fichiers sont redites (`S.language.again()`) : `R.sync` ne le fait que si le moteur ou la mesure change, et un Ours jugé sur ses dégâts a la même mesure qu’un Chat. Une phrase propre à ce rôle finit par `.DRUID.bear`. `roles` dans `tests/druid_tank.py` compare chaque rôle, après treize changements, à ce qu’il est dans une session neuve.

**3. Ce que donne sa classe**, dans `class.combat`. `F.join(D,held)` en remplit presque tout, une fois les tables de la classe lues : les trois buts, l’unité, ce qu’une pièce, un ensemble ou une potion fait pour lui, et sa préparation quand il devient le rôle joué (`held`, ce que boit sa page et ce que lui donne son groupe). Restent à écrire `counts`, les statistiques pesées sur la page Combat selon le but, et son groupe s’il n’est pas celui du Guerrier (`F.group`). Partout, `F.on()` dit si un tank est en place : ce qu’il lit autrement ne doit rien changer à ceux qui frappent.

Sa classe s’ajoute à `FIGHTS` dans `tools/tank_effects.py`, avec ses listes : `MINE`, ce que son moteur lit lui-même, `PROPER`, ses reliques et ses pièces, `OTHERS`, les paliers que seule une autre classe joue. L’outil s’arrête tant qu’une pièce ou un palier n’est pas rangé.

Sa fiche remplit `maxHealth`, `options.style`, `options.aim`, les enchantements du plastron, des gants et de la cape, et appelle `F.helped(target)`, ce que le raid met sur le boss, `F.dressed(p)` et `F.calls(p)`, ce qui n’est pas compté.

**4. Ce que remplit son moteur**, dans l’ordre d’un combat :

| Quand | Quoi |
| --- | --- |
| Avant | `c.creature=F.sheet(p, own)`. `own` : `dodge`, `parry`, `block`, `def`, `taken`, `value`, `life`, et `weakens`, `slows` pour son cri et son ralentissement. Pas de `parry` ni de `block` pour l’Ours, mais `hide`, `tough` et `skin`, ce que sa forme fait de l’armure de ses pièces, d’un point de défense et d’un talent. Le premier chiffre d’`own.dodge` vient de sa classe (`sim/core/base_stats_auto_gen.go`) |
| Avant | `F.judge(c, but, vie)`, puis `c.menace=c.menace*F.arm(c, c.creature)`. Un moteur à lui appelle entre les deux `E.resolveItems(p, c, DeltaSimFoe)` ; `ManaEngine.lua` le fait seul |
| Une fois | `foe=F.fight(x, f)`. `f` prête `roll`, `schedule`, `now`, `targets`, `crowd`, `busy`, `moved`, et `met(quoi, brut, entier)` : ce que rend un coup esquivé, paré, bloqué ou reçu (rage, mana, une technique qui s’ouvre, `c.hears.struck` et `c.hears.blocked` à lancer) |
| Pendant | `foe.weaken`, `foe.slow`, `foe.shield`, `foe.eased` (il prend moins pendant quelques secondes), `foe.apply`, `foe.use`, et `foe.parried()` quand le boss pare un de ses coups. Quand c’est lui qui pare, `F.sooner` dit quand part son propre coup |
| À chaque départ | `foe.start()` |
| À chaque fin | `c.taken=foe.taken()` et `c.loud`, la menace qui ne vient pas de ses dégâts, moins celle de `c.lent()` |

`c.menace` multiplie **tous** ses dégâts. Ce qui n’en multiplie qu’une partie va dans `c.loud`, comme Vengeance chez le Guerrier : ce que Fureur vertueuse n’ajoute qu’au Sacré (90 %, après 80 % sur tout), Bouclier sacré, ou Mutiler, Lacérer et Balayage de l’Ours.

Avec `ManaEngine.lua`, `F.clock` règle les rendez-vous du boss sur l’horloge du moteur, et `own` porte le reste : `foe`, `parried`, `adds` (une menace sans dégâts), `fed` (la mana qui fait de la menace), `hallows` (ce qui est Sacré), `hushed` (les coups que n’entend aucune pièce), `over` (la fin du combat).

**5. Ce que chacun a eu à résoudre.**

- Paladin : [sa page](VOLEUR-CHASSEUR-PALADIN.md#le-paladin-protection) dit ses règles. Sa mana borne sa menace. Ce qu’une potion, une rune ou le jugement d’un autre lui rend fait une demi-menace par point, ce que rend sa propre régénération aucune.
- Ours : [sa page](DRUIDE.md#lours) dit ses règles. Sa forme multiplie l’armure de ses pièces, pas celle que donne un ensemble, une potion ou son Agilité. Le Chat compte de l’énergie, lui de la rage : `DruidCatCombat.lua` lui laisse sa liste, ses techniques et son prochain coup (`K`), et garde ce qu’ils partagent. Enrager lui prend de l’armure, mais dix secondes avant le combat : elle est revenue au premier coup.

**6. Les contrôles.** Son nom dans `TANKS` de `tests/tank_check.py`, avec ses habitudes et le nom de ses techniques, `BUILD`, `PLAIN` et `SETS` de `tools/tank_wear.py`, `TANKS` de `tools/proof.py`, un cas `CLASSE.tank` dans `tests/engine.py` (puis `--save`) et dans `tests/estimate.py`, ses règles dans une suite à lui, qui appelle `answer`, `safe`, `coverage` et `screens` de `tests/tank.py`, sa page dans `holders` d’`Exchange.lua`, ses images dans `Icons.lua`, ses noms dans `Review.lua`, ses habitudes dans `RoomTarget.lua` (`D.habits`), son rôle dans `FIGHTS` de `tests/classes.py` et dans les écrans de `tests/english.py`. Chercher aussi les suites qui disaient qu’il n’a pas de combats, et la fiche CurseForge, que `tests/publish.py` relit. Les empreintes des autres rôles de la classe ne doivent pas bouger (`engine --class PALADIN`) : `tests/engine_cases.lua` tire ses bâtis dans la liste de la classe, un bâti de tank n’y entre que pour un tank. Le but : 0,5 % d’écart sur chacune des trois mesures, et le même signe pour chaque pièce.

**Les pièges rencontrés.**

- **La chance d’un seul tirage.** 2 000 combats laissent encore 0,15 % d’erreur sur les dégâts, et une mauvaise série 0,5 %. Avant de chercher une cause, rejouer avec d’autres graines, des deux côtés : `RS_SEED=99999` en donne une autre au banc (deux graines voisines partagent presque tous leurs combats). Ce qui reste est une cause.
- **Tout ce qui frappe comme une arme peut être paré**, et chaque parade avance le coup du boss : l’effet physique d’une arme (Bloodfist), une créature appelée (Arcanite Dragonling). Donner `parried` à `Extras.lua`, et appeler `foe.parried()` pour les effets. Puncture Armor, un coup sans dégâts, coûte ainsi 1,3 % de survie à qui porte Bashguuder.
- **Pendant une incantation ou un explosif, il n’évite rien** : `busy()` doit le dire, sinon il encaisse 1,2 % de moins.
- **La rage et le mana font de la menace**, cinq points par rage, mais la rage des coups n’en fait pas, ni celle qui déborde de la barre : ce que rend un blocage vient après la rage du coup, et celle que la référence marque `UnscaledThreat` ne suit pas la posture. Rien de ce qui est gagné avant le départ ne compte.
- **Ce qui réveille une pièce** : le coup d’un sceau et la réponse d’un bouclier n’en réveillent aucune, la pose de Consécration si (`own.hushed`, `k.hears`). Le masque de chaque sort est dans son fichier (`ProcMask`, `spelldata.Proc()`).
- **Le critique que les niveaux enlèvent** ne se retire qu’une fois : un coup à qui un talent ne donne rien, comme un jugement, le perdait deux fois.
- **Un explosif part pendant le temps de recharge global**, quand il laisse la place de le lancer, et rien n’est évité pendant ce lancer.
- **Le banc ne joue que ce que l’addon joue** : un bijou part dès qu’il est prêt, même ceux que la liste de l’Ours garde pour une vie basse ; ni le jugement d’un autre Paladin sur les autres créatures, ni un métier que la page n’a pas.
- **L’estimation rapide** de la première page ne lit que ce qu’on lui nomme : la vie, l’armure, la défense et l’esquive lui manquaient (`F.reads`). `tests/estimate.py` le voit, la comparaison avec la référence non.
- **Une créature appelée par un bijou** ajoute à ses dégâts, jamais à sa menace. Lame-tonnerre a la sienne (`F.odd`).
- **Une aura écrite dans `Items.lua` et dans `FoePieces.lua`** doit rester un seul effet (`joined`, Engine.lua) : la seconde effaçait la première, un tiers du temps de Quel’Serrar.
- **Les compteurs d’une technique** s’ajoutent d’un combat à l’autre quand une série reprend : retenir ceux du départ avant de compter les coups d’un seul combat.
- **Une question de la liste sur une aura qui n’existe pas** est supprimée sans rien dire par la référence. Lire la trace, pas seulement la liste.
- **Ce qui attend une vie basse** ne dépend que du soigneur, et n’est joué d’aucun côté : sinon l’écart monte à 3 % contre plusieurs cibles. Cela compte les capacités raciales, comme celle de l’Orc (1299026) : une seule, sur un combat de 45 secondes, faisait 1 % de menace. Dans le banc, leur numéro va dans `last`. La ligne reste dans la liste et ne part jamais (`never`) : ôtée, la technique partirait dès l’engagement, avec les recharges que la référence presse d’elle-même.
- **Tous les cas du banc jouent avec la même graine.** Sans parade ni blocage, 4 000 combats laissent un demi-pour-cent de chance sur ce qu’un Ours encaisse, la même pour toutes les pièces qui ne changent que des statistiques : le changement est alors juste, et faux de 0,6 % pour celles qui décalent les tirages. Trois fois plus de combats (`MORE`, `tools/tank_wear.py`) l’enlèvent, une autre graine le montre.
- **Lucioles n’enlève de l’armure qu’à la première cible**, et les points d’un saignement restent jusqu’à sa fin, pas jusqu’à son dernier battement : deux règles que seules plusieurs cibles montrent.
- **Jamais la moyenne de combats divisés un par un** : un combat chanceux tiendrait toujours.

## Les soins

Un soigneur est jugé sur les soins par seconde qu’il peut **tenir** jusqu’à la fin du combat, boucliers compris. `Healers.lua` a ce que toutes les classes partagent, `PriestHeal.lua`, `PaladinHeal.lua` et `ShamanHeal.lua` ce qui est propre à chacune, et leurs pages les nombres et les mesures : [le Prêtre](PRETRE.md#discipline-et-sacré), [le Paladin](VOLEUR-CHASSEUR-PALADIN.md#le-paladin-sacré), [le Chaman](CHAMAN.md#le-chaman-restauration).

**Avant le niveau 60**, les quatre lisent combien de vie ils rendraient en plus, par un calcul sans combat : [les quatre soigneurs](AVANT-60.md#les-quatre-soigneurs). Un point d’Intelligence y vaut un demi-point de soin, bien moins que dans un combat de trois minutes : un donjon laisse boire.

**Ce que vaut une pièce.** Un seul nombre, et la durée du combat décide du reste. En quarante-cinq secondes sur une personne, un soigneur a plus de mana que de temps : la force d’un sort compte, la mana presque pas. En trois minutes, la même Intelligence vaut au moins cinq fois plus de points de soin, parce qu’elle devient un sort de plus. Sur un groupe, où il dépense davantage, elle compte dès quarante-cinq secondes ([les nombres du Prêtre](PRETRE.md#ce-que-vaut-un-point)). Personne n’a donc à choisir entre « force » et « mana » : il choisit son combat, comme tout le monde. À côté, tirés des mêmes combats, la force du sort qu’il répète (`beside.spell`) et le temps que durerait sa mana sans jamais attendre (`beside.lasts`).

**Une durée à un cinquième près.** Personne ne connaît la durée de son combat à la demi-minute, et la mana d’un soigneur en dépend : une potion qui revient cinq secondes avant la fin ne sert plus. Avec des combats de 270 ± 5 secondes, une pièce pouvait être meilleure, puis moins bonne à 300, puis meilleure encore. Ceux d’un soigneur durent donc jusqu’à un cinquième de plus ou de moins (180 ± 36 s), davantage si le joueur l’a demandé (`around`, `Healers.lua`). Sur 288 comparaisons d’un Prêtre de groupe, entre trois et cinq minutes, 17 changeaient de réponse nette quand le combat durait trente secondes de plus ; il n’en reste aucune. La marge affichée compte cette variation, puisque chaque combat a sa durée. Les autres lanceurs de sorts gardent ± 5 s : sur 505 comparaisons du Mage Arcanes, du Chaman Élémentaire et du Prêtre Châtiment, aucune ne se retourne.

**Trois allures.** Pour le Prêtre, `H.plan` range ses sorts d’après ce qu’ils soignent, coûtent et durent, sur le personnage tel qu’il est habillé :

1. **À fond**, tant que sa mana, avec la potion et la rune qui l’attendent, couvre les deux tiers de ce qu’il lui faudrait pour finir le combat ainsi : les sorts qui soignent le plus par seconde.
2. **Économe**, tant qu’il lui reste plus de mana que de combat : ceux qui soignent le plus par point de mana.
3. **Au plus juste**, sinon : le meilleur de ceux qui reviennent d’eux-mêmes, et il attend.

La même règle s’écrit dans une liste de WoWSims, ce qui la rend comparable sort par sort. Elle fait au moins aussi bien que toutes les paires de listes essayées à la main, à 1,8 % près au pire. Elle ne va pas à tout le monde : un Paladin, dont le sort économe est aussi celui qu’il répète, y perdrait, et un Chaman n’a rien à gagner à attendre. Chacun a la sienne ([Paladin](VOLEUR-CHASSEUR-PALADIN.md#comment-il-compte-sa-mana), [Chaman](CHAMAN.md#comment-il-compte-sa-mana)), et `H.burn`, ce qu’un sort répété prend à sa mana, reste commun.

**Ce que personne ne sait.** L’excès de soin : la référence soigne des mannequins qui ne perdent jamais de vie. Le nombre est ce que ses sorts peuvent soigner, l’écran le dit, et aucun mot de DPS ne l’accompagne.

**Pour qu’une autre classe soigne**, dans cet ordre. `PriestHeal.lua` est l’exemple à suivre pour une classe qui blesse et soigne avec le même moteur, `PaladinHeal.lua` pour un moteur qui ne fait que soigner, `ShamanHeal.lua` pour une classe à deux moteurs dont l’un fait les deux.

1. **Un moteur de lanceur de sorts.** Ajouter le rôle à `fights` et à `engines` dans `PLAIN` (`tools/gear_modules.py`), puis relancer l’outil. Un Druide a déjà celui des sorts. Une classe qui n’avait que celui des coups, comme le Paladin, en reçoit un second sans rien d’autre à écrire que son personnage nu : la ligne `bare` de `CasterProfiles.lua` (Intelligence, Esprit, Endurance, mana, vie, critique et ce qu’un point d’Intelligence y ajoute), lue dans la référence. `PLACE` (`tests/modules.py`) reconnaît seul un moteur qui ne fait que soigner : `modules.load("PALADIN.holy")`.
2. **Un fichier à la classe**, après `Healers.lua` dans `DeltaSim.toc`, qui commence par `if not … class.combat.healer then return end`. Il écrit ses incantations (`C.spells`), `C.heals` (`base`, `gain`, `spread`, `coef`, `cost`, `cast`, `cd`, `dot`, `talents`) et les points de talents qui manquent à `C.talents`.
3. **Son combat** : `H.own(D,"fight",…)`. `k.spell` prépare un sort, `k.send` le fait arriver, `k.burn` un soin sur la durée, `k.pulses` ce qui saute, `k.start` un canal, `k.wear` et `k.shed` un effet, `k.major` ce qui se lance sans prendre de temps, `k.gain` et `k.pay` la mana, `k.expect` ce qu’un sort soigne en moyenne. Le moteur appelle `own.list` (que lancer), `own.landed` (un soin arrive, critique ou non : Illumination), `own.done` (un sort est fini : Prompte guérison, Faveur divine), `own.free`, `own.sure`, `own.item` et `own.reset`.
4. **Ce que chaque sort vaut** : `H.plan(options, p, k, H.springs(k))`, une ligne par sort, ou un plan à lui qui rend au moins `heal`, `lasts` et `springs`. `back` pour ce qui revient tout seul, `hits`, `first` et `every` pour ce qui n’a pas fini de soigner quand le combat s’arrête. Les trois allures, la durée de la mana et la force d’un sort en sortent.
5. **Sa fiche et ses choix** : `H.own(D,"finish",…)` finit par `H.settle`, qui prend la puissance de soin, retire le toucher et laisse varier la durée. `H.own(D,"habits",…)` commence par `H.people`, une personne ou un groupe, puis ses choix et ses livres. `H.own(D,"icon",…)` donne ses images.
6. **Ses pièces** : ses ensembles (`H.bonuses`, et `H.unread` pour ce qui n’est pas compté), ses reliques et ses bijoux (`H.own(X,…)`). `Healers.lua` a ce que toutes les classes partagent, et `H.open` ce que rien ne mesure.
7. **La preuve** : un fichier comme `tests/heal_paladin.py`, qui garde le calcul de `tests/heal_check.py` et ne donne que ses cas, ses noms de sorts et sa liste écrite pour WoWSims ; ses règles dans une suite comme `tests/paladin_holy.py`, qui se sert des contrôles de `tests/heals.py` (`numbers`, `mana`, `coverage`, `session`) ; son nom dans `tools/proof.py`, `engine --class CLASSE.role`, `tools/use_order.py CLASSE.role --save`, sa page dans `Exchange.lua`. Sans tenue dans la référence, en écrire deux dans `tools/ours`, avec les pièces que sa base d’objets donne à la classe, et le dire à l’écran.
8. **Ses mots** : `play.groupTip.CLASSE` si celui du Prêtre est faux pour lui, `origin.proof.CLASSE.heal` si sa liste ou ses tenues viennent d’ici, le nom de ses sorts (`source.`), `later.role.noFight` avant le niveau 60, dans les deux langues.

```sh
python tests/heal_check.py cases .ref/heal.cases.json                       # nos personnages et nos listes, pour WoWSims (tests/heal_paladin.py, tests/heal_shaman.py pour les deux autres)
(cd .ref/forever && ../bin/heal_bench ../../.ref/heal.cases.json ../../tests/heal_refs.json)
python tests/heal_check.py --only "holy 5 180"                              # un cas sort par sort
(cd .ref/forever && TRACE_SEED=3 ../bin/heal_bench ../../.ref/heal.cases.json trace "holy 5 180" Renew Mana)
```

**Les pièges**, tous rencontrés avec le Prêtre ou le Paladin :

- `Stage.lua` garde ce qu’un moteur a changé la première fois qu’il le quitte. Quitter le moteur des sorts avec le côté soigneur en place le mélangerait à l’autre : `R.sync` appelle `turn(false)` avant `DeltaSimStage.play`, et qui joue un rôle sans passer par lui doit faire de même (`tests/shaman_heal.py`, `sides`).
- Comparer une chose à la fois. Une erreur de la référence se voit là, jamais dans un total : dix points de critique qui ne valaient qu’un dixième de point, un bijou de cinq soins qui les renforçait tous.
- Donner aux combats comparés avec WoWSims une seule durée (`p.durationVariation=0`), qui ne tombe pas sur la fin d’un sort (180,7 s) : sinon la moitié des soins arrivent avec la dernière seconde, et leur sort se joue au millième.
- Garder un sort de remplissage dans chaque liste, et laisser le meilleur sort attendre sa mana : sans cela, un sort bon marché lui prend sa place.
- Un trait, un saut ou un coup d’un soin ne compte pas comme un sort lancé pour les bijoux qui se déclenchent.
- La référence choisit le sort suivant dès que le précédent commence, et le lance avant tout ce qui ne prend pas de temps. Une Faveur divine posée dans la liste servirait au mauvais soin : l’écrire avec le sien dans une `strictSequence`. Un repos (`waitUntil`) ne se décide qu’une fois libre (`gcdIsReady`, et aucun soin en cours), sinon il commence un soin trop tôt, et il finit pour chaque raison qui ferait lancer un sort.
- Une aura posée avant le combat, comme Oath of Light, va dans `prepullActions`.
- Dans une liste de WoWSims, un oui ou non ne se multiplie pas : le terme disparaît, et seul un avertissement le dit. Compter avec un minimum et un maximum de durées.
- Un soin de rang bas qui paraît très économe l’est peut-être trop : la référence n’applique la perte de puissance de ses petits rangs qu’au Prêtre (`EV-0243`).
- Un bijou qui monte à chaque sort (Talisman d’ascension) ne compte que ceux partis après lui : un soin déjà en route quand il s’allume ne l’avance pas. Trouvé avec le Paladin, corrigé pour tout le monde (`CasterEngine.lua`).

**Où en est la référence** pour la classe qui reste, essayée sur ce banc :

| Classe | Ce qu’elle simule | Ce qu’elle annonce seulement | Peut-on comparer ? |
| --- | --- | --- | --- |
| Druide Restauration | Aucun soin : le banc rend 0 | Huit talents y sont des fonctions vides, sa page n’a ni tenue, ni talents, ni liste | **Non.** Mais `docs/evidence/EV-0274` a mesuré en jeu ses sorts, leurs prix, leurs durées, leurs talents, Floraison et Prompte guérison, sur plus de 16 000 soins : chaque soin se contrôle contre ces formules, et le total reste sans témoin. Le dire à l’écran, après [quelques mesures](#ce-quil-faudrait-mesurer-pour-le-druide) |

### Ce qu’il faudrait mesurer pour le Druide

Personne ne peut dire si son total est juste tant que WoWSims ne le soigne pas. `docs/evidence` de la référence mesure déjà beaucoup : la force, le prix et la durée de cinq sorts à leur dernier rang, l’effet de ses talents les plus pris, Floraison et Prompte guérison (`EV-0274`), Augure de clarté sur ses soins (`EV-0020`). Il manque, du plus utile au moins utile :

1. **Des combats entiers.** Le journal de combat d’un Druide Restauration de niveau 60 dont on connaît la tenue, les talents et les aides : une dizaine de combats d’une à cinq minutes, seul puis en raid, sa mana au début et à la fin. Excès de soin compris, le total par seconde d’un même enchaînement de sorts est le témoin qui remplace celui de WoWSims : 1 % d’écart au plus.
2. **Ce qu’il lance vraiment** : quels rangs, sur combien de personnes à la fois, et quand il se repose. Un même soin sur la durée ne se cumule pas sur une personne : le nombre de ses cibles décide de tout, bien plus que pour les autres.
3. **Le coefficient des rangs bas.** Récupération rang 10 a tout le sien, Rétablissement rang 5 n’en garde que 65 %. Pour Toucher guérisseur et les autres rangs de Rétablissement, quelques centaines de soins d’un rang, à deux puissances de soin éloignées, suffisent.
4. **Tranquil Spirit**, que le personnage mesuré n’avait pas, et ce que chaque ensemble ou idole de soin fait vraiment : lancer le même sort cent fois avec, puis sans.
5. **Deux restes d’`EV-0274`** : quel sort Prompte guérison choisit quand les deux totaux sont proches, et si Tranquillité est critique aussi souvent que le reste (16 fois sur 150, pour 15 % sur la fiche).

Tout le reste est prêt : la durée à un cinquième près, la mana, les pièces communes, les mots. Un soin sur la durée (`k.burn`) et ce qui saute (`k.pulses`) sont déjà joués chez le Prêtre.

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

Beaucoup de pièces se ressemblent : le même emplacement, la même qualité, la même phase, parfois les mêmes statistiques ou la même source. `tools/gear.py` écrit chacun de ces groupes une seule fois, et une pièce y renvoie (`common`, `Armory.lua`). Elle répond aux mêmes questions qu’avant, mais `pairs` ne voit plus que ce qu’elle a en propre, et ses statistiques peuvent être celles d’une autre : on ne les modifie jamais. Gardée au niveau 27, en Mo, dans la 0.39.0 puis avec ce partage : Voleur 13,4 → 11,3, Chasseur 15,0 → 12,4, Paladin 16,1 → 13,7, Guerrier 17,0 → 14,4, Mage et Démoniste 11,1 → 9,9, Prêtre 11,5 → 10,2, Chaman 16,8 → 14,5, Druide 14,6 → 12,9.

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
- La référence n’a pas de destination pour le Druide Restauration. Le Prêtre Châtiment a gardé celle qu’elle a retirée ([d’où elle vient](PRETRE.md#doù-vient-sa-liste)). Elle n’a de poids ni pour le Mage, ni pour le Démoniste, ni pour le Paladin Sacré ou Protection, ni pour ces deux soigneurs : Chaman et Druide Restauration.
