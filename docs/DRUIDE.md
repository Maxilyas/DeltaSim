# Le Druide

Ses quatre rôles se battent au niveau 60, les trois premiers comme les joue [WoWSims Forever](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/druid) à la révision épinglée. Équilibre lance Colère, Feu stellaire, Éclat lunaire et Essaim d’insectes sous la forme de sélénien. [Le Chat](#le-chat) frappe avec de l’énergie et des points de combo. [L’Ours](#lours) tient le boss avec sa rage, sur le moteur du Chat, et il est jugé sur ce qu’il encaisse. [Restauration](#restauration) soigne avec le moteur d’Équilibre, et il est jugé sur ce que sa mana peut tenir. [Avant le niveau 60](#avant-le-niveau-60), une bêta joue les combats des deux premiers à leur niveau, et les statistiques de chacun ont leurs propres poids.

En bref : pour les deux premiers, l’écart moyen avec WoWSims est sous 0,2 % à une cible, et sous 0,4 % pour chacune des trois mesures de l’Ours. Un combat d’Équilibre coûte la moitié de celui du Voleur, un combat du Chat les deux tiers. L’horloge d’Équilibre est celle du [Mage](MAGE.md), le Chat a la sienne.

D’ici aux mesures à faire en jeu, tout parle d’Équilibre. Le Chat a les mêmes parties [plus bas](#le-chat), l’Ours [après lui](#lours), puis [Restauration](#restauration).

## Les fichiers

| Fichier | Ce qu’il contient |
| --- | --- |
| `DruidCombat.lua` | tout ce qui n’est qu’à lui : sorts, talents, idoles, ensembles, liste de priorités, habitudes, icônes, ce que sa page boit |
| `CasterEngine.lua`, `CasterProfiles.lua`, `Casters.lua` | l’horloge, la fiche et les nombres que tous les lanceurs de sorts partagent |
| `DruidHeal.lua` | ce qu’il faut pour soigner : ses soins, leurs rangs, sa façon de compter sa mana |
| `Druid.lua` | écrit par `tools/gear_modules.py` : rôles, talents, tenues, puis `engines`, qui dit avec quel moteur chaque rôle se bat |

`tools/caster_bench.go` produit les références, `tests/casters.py` compare, `tests/druid.py` contrôle les règles et les pages.

## Ce qui est simulé

- **La liste de priorités** de sa page (`ui/specs/druid/balance/defaults.siml`), dans cet ordre : potion, rune et bijoux, Innervation sous 40 % de mana, Ouragan, Éclat lunaire puis Essaim d’insectes là où ils manquent, Feu stellaire tant qu’il reste une charge d’Éclipse, Colère.
- **Ses habitudes**, dans la salle Adversaire : Éclat lunaire, Essaim d’insectes, Feu stellaire et Ouragan se coupent un par un. L’Innervation va sur lui, à un autre ou à personne : donnée, le talent Dreamstate lui en garde un cinquième par point. Le septième rang de Feu stellaire vient d’un livre : le client dit s’il est appris.
- **Le début** : deux Colères avant l’engagement, et la première touche juste après. Un Skyborne du Haut Ordre lit les lignes telluriques avant elles.
- **Ce qui dure** : Éclat lunaire et Essaim d’insectes, sur quatre ennemis au plus. Chaque battement lit la puissance du moment et peut être critique.
- **Les talents** : tous ceux qui changent un sort, la mana ou une statistique. Rapidité de la nature ne sert que hors de la forme de sélénien. Augure de clarté ne demande plus de talent.
- **La mana** : Esprit et règle des cinq secondes, Reflection, Innervation, Jugement de sagesse, totems, potions et runes.
- **Les pièces** : cinq idoles, le collier Pristine Enchanted South Seas Kelp, les ensembles qui changent un sort ou rendent de la mana, et tout ce que `Casters.lua` sait des bijoux, des bâtons et des enchantements.
- **Plusieurs cibles** : Ouragan sur tous à partir de cinq ennemis, ou de quatre qui ont déjà ceux des deux sorts qui durent qu’il connaît.
- **La préparation** : la fiche du niveau 60 et le bouton « Raid complet » mettent les améliorations d’un raid, et ce que sa page boit, mange et lance. Sa liste boit une potion de mana sous 80 % et une potion de dégâts des sorts au-dessus : les deux tiennent côte à côte.

## Écarts mesurés

Façon par façon, dans [VALIDATION.md](../VALIDATION.md#druide-équilibre) : moins de 0,2 % en moyenne à une cible, 0,5 % au pire. 1 000 combats de DeltaSim par cas, 4 000 de WoWSims. Les statistiques de la fiche sont égales au dernier chiffre sur les 149 cas.

- **Une pièce changée** (un bijou, un bâton, un enchantement, une idole ou un ensemble entier) : 60 cas, 0,5 DPS d’erreur en moyenne, 1,1 au plus. Les 57 qui valent au moins 2 DPS vont dans le même sens dans les deux moteurs.
- **Un talent, une habitude, l’Innervation ou l’Infusion d’un autre**, un par un : 31 cas, 0,3 DPS en moyenne, 1,0 au plus.
- **Sur un Druide nu**, 121 paliers d’ensembles et 22 améliorations donnent les mêmes statistiques que WoWSims.
- **Ce qui reste est du hasard** : avec 40 000 combats de chaque côté, la tenue pré-raid en raid est à 0,02 %, et aucun sort ne s’écarte de plus de 0,1 DPS.
- **La recherche de la meilleure tenue**, partie d’une tenue de donjon et ouverte à tout le jeu : 914 DPS contre 917 pour la tenue de raid de WoWSims, avec treize pièces en commun. Sans enchantement, sur 1 500 combats, et sans honneur, réputations ni jetons, dont se sert celle de WoWSims.

Les références se refont avec `caster_bench druid` ; `python tests/casters.py swaps DRUID` et `ways DRUID` donnent ses réglages.

Pour refaire ces nombres : `python tests/combat_check.py --casters --save`, puis `multi_check.py` et `varied_check.py` avec les mêmes mots. `RS_DETAILS=all` montre le premier technique par technique.

## Règles à ne pas reperdre

Chacune vient du code Go, dont le fichier est nommé. `tests/druid.py` les vérifie, avec d’autres, sur des combats joués événement par événement.

| Règle | Où elle est écrite |
| --- | --- |
| **Éclipse.** Une Colère qui touchera laisse deux charges à la fin de son incantation, pas à son arrivée : quatre au plus, pour quinze secondes. Chaque Feu stellaire en prend une, qu’il touche ou non, et dure une demi-seconde de moins. Sans ce talent, la liste ne lance plus que Feu stellaire | `sim/druid/talents_balance.go` |
| **Grâce de la nature.** Un critique direct donne 10 % de vitesse pendant trois secondes, et raccourcit d’un dixième la recharge globale de ses propres sorts. Un battement ou un coup d’Ouragan ne la donne pas | `sim/druid/talents_balance.go` |
| **Augure de clarté.** Deux fois par minute pour ce que dure l’incantation sans la hâte, une seconde et demie pour un sort instantané, une fois en dix secondes. Sous la forme, le double, et une fois en cinq secondes. Le sort suivant est gratuit, mais Colère et Innervation le laissent passer | `sim/druid/omen_of_clarity.go`, `sim/druid/forms.go` |
| **Essaim d’insectes** touche ou rate en entier : la pénétration y compte aussi comme du toucher. Ses battements en prennent tout le gain, ceux d’Éclat lunaire rien | `sim/druid/insect_swarm.go`, `sim/druid/moonfire.go` |
| **Ouragan** dure dix secondes. La hâte serre ses coups et en ajoute. Aucun ne prend la pénétration, et le lancer tire Augure de clarté une fois par ennemi | `sim/druid/hurricane.go` |
| **Naturaliste** compte pour toutes les écoles, éclairs des bijoux et bombes compris. La forme ne compte que pour la nature et les arcanes | `sim/druid/talents_restoration.go`, `sim/druid/forms.go` |
| **Son aura de sélénien** partage sa place avec celle du raid, Chef de la meute et la chaise du camp : la plus forte compte seule | `sim/core/buffs/buffs_auto_gen.go` |
| **Idol of the Wild Court.** Un critique de Colère prolonge Essaim d’insectes, jamais au-delà d’un neuf. Une fin qui tombe entre deux battements en donne un entier | `sim/druid/item_idols.go`, `sim/core/dot.go` |
| **Idol of the Moon** donne 33 points de puissance à Éclat lunaire seul, que ses coefficients réduisent | `sim/druid/item_idols.go` |
| **Wildheart à cinq pièces, Feralheart à quatre** : 200 points de mana, une fois par minute pour ce que durent les incantations | `sim/common/forever/items_sets.go` |
| **Une Innervation donnée** revient par ses deux effets, le taux et la part qui continue en lançant, chacun à la mesure de Dreamstate. Celle d’un autre Druide vient à 1 000 points de mana, jamais pendant la sienne, et la plus forte de deux compte seule | `sim/druid/innervate.go`, `sim/core/buffs/buffs.go`, `sim/core/buffs/drivers.go` |
| **Révélation** part avec la Colère, le Feu stellaire ou l’Éclat lunaire suivant. Essaim d’insectes la laisse. Chaque seconde d’Ouragan est un sort de plus : elle peut la déclencher, sur le premier ennemi touché, et la suivante est alors critique sur tous | `sim/common/forever/enchants.go` |
| **Linken’s Boomerang** prend une demi-seconde à lancer, et son coup rencontre l’armure. Moonshadow Stave envoie un éclair sur deux. À vingt mètres, Smokey’s Lighter, Cloak of Fire et Thunderbrew’s Boot Flask ne brûlent personne | `sim/core/spelldata/spells_auto_gen.go`, `sim/core/spell_resistances.go`, `sim/common/forever/items_weapons.go` |

- **Une marge plus large que celle des autres** : ses coups sont peu nombreux et lourds ([pourquoi](MOTEUR.md#une-marge-qui-résiste-aux-relectures)).
- **Headmaster’s Charge** est utilisée avant chaque combat : sa fiche compte ses 20 points d’Intelligence dès le début.
- **Deux bijoux d’un même temps de recharge** partent dans le meilleur ordre (`UseOrder.lua`), pas dans celui des emplacements comme dans WoWSims. Talisman of Ascendance passe devant ; Weakness Analyzer, Talisman of Ephemeral Power et Zandalarian Hero Charm gagnent à attendre.

## Limites

- Personne ne bouge et rien n’interrompt un sort. Lucioles, Écorce et Emprise de la nature ne sont pas lancées, comme dans la liste de WoWSims.
- **L’Innervation** : sa liste la lance sous 40 % de mana. En raid, au bout de trois minutes, elle lui coûte alors 2 DPS au lieu d’en rapporter : la mana du groupe lui suffit. La salle Adversaire le mesure pour sa fiche.
- « Un effet n’est pas compté » s’affiche pour 30 pièces : celles qui invoquent, et Major Recombobulator, Skum’s Bucket, Six Demon Bag, Electromagnetic Gigaflux Reactivator, Mirage Mirror, Mysticbloom Seed, Chained Essence of Eranikus, Everlook Pathcarver, Everlook Delivery Bot, Scented Runewood Brooch, Zum’rah’s Vexing Cane, Gloves of Holy Might, Helm of Fire, Twisted Bough of the World Tree et Taldramir, the Whispering Wood. Une invocation compte si le joueur entre ses dégâts.
- **Trois ensembles** sont annoncés de même : Blood Tiger Harness, dont le bonus demande un métier, Rotmender’s Raiment à quatre pièces, Violet Sorcerer’s Vestments à quatre et cinq. Le bonus de Bloodvine Garb, qui demande aussi un métier, est compté, comme pour le Mage.
- Les idoles des autres rôles, le coup d’une arme et ce qui arrive quand il est frappé ne changent rien à ces combats : ces pièces n’affaiblissent aucune réponse.
- L’Innervation ne tire pas les 200 points de mana de Wildheart, une chance sur quarante, une ou deux fois par combat.
- La cible n’a aucune résistance propre. Le gain de la pénétration vaut sa moyenne au lieu d’être tiré.

## À mesurer en jeu

- Si les quatre secondes de Grovekeeper Eclipse à cinq pièces comptent dans la durée qu’Idol of the Wild Court ne dépasse pas. WoWSims le suppose (`sim/druid/item_idols.go`).
- Ce que vaut un point de pénétration, comme pour [le Mage](MAGE.md#à-mesurer-en-jeu).
- Les noms des sorts dans le vrai client, le rang du livre, les icônes, et le rythme d’un vrai joueur, avec « Mes vrais combats ».

## Le Chat

Au niveau 60, le Chat se bat avec l’énergie, les points de combo et la mana de ses formes : Lambeau ou Griffe, Griffure, Déchirure, Morsure féroce et Shifting Power, comme les joue la [page Chat de WoWSims Forever](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/druid/feralcat). C’est le second moteur de la classe. Celui d’Équilibre et le sien ne sont jamais en place ensemble (`Stage.lua`) : l’un ne lit donc aucune table de l’autre.

En bref : l’écart moyen avec WoWSims est de 0,08 % à une cible et de 0,06 % à plusieurs, presque tout du hasard. Un combat coûte les deux tiers de celui du Voleur.

### Les fichiers du Chat

| Fichier | Ce qu’il contient |
| --- | --- |
| `DruidCat.lua` | sa fiche en forme et hors d’elle, sa patte, ce que ses pièces font pour lui seul, ses habitudes, et ce qu’il répond aux pages |
| `DruidCatCombat.lua` | un combat : énergie, mana, formes, techniques, saignements, liste de priorités |
| `Druid.lua` | écrit par `tools/gear_modules.py` : la patte de chaque arme (`paws`), ce qu’aucune forme ne permet (`barred`), les ensembles (`sets`), d’après `tools/cat_rows.py` |
| `ManaProfiles.lua`, `Engine.lua`, `Extras.lua` | la fiche commune, les suites de hasard, et les effets d’objets que d’autres classes partagent |

`tools/cat_bench.go` et `tools/cat_wear.py` produisent les références, `tests/cat_check.py` compare, `tests/cat.py` contrôle les règles une par une et toutes ses pages.

### Ce que ses combats simulent

- **Sa liste de priorités**, la seule de sa page (`apls/adaptive.apl.siml`), dans le même ordre. Elle suit les talents, l’idole et la durée du combat : Déchirure à cinq points de combo dès qu’elle manque, à quatre quand l’énergie ne suffirait pas pour la suite, Griffure dès qu’elle manque, Morsure féroce quand Déchirure a encore du temps, Shifting Power dès que l’énergie baisse, puis Lambeau, ou Griffe sans le talent qui rend Lambeau moins cher.
- **Le temps d’un joueur** : une réaction de 0,15 à 0,35 seconde tirée à chaque instant, une technique pressée pendant les 0,4 dernières secondes de la recharge globale, et la course jusqu’à la cible.
- **L’énergie** : un point tous les dixièmes de seconde, à un moment tiré au sort. Quatre cinquièmes du prix reviennent quand une technique n’atteint pas sa cible.
- **La mana** : Esprit, règle des cinq secondes, Reflection, totem, Jugement de sagesse, potions, runes, et quatre bijoux qui en rendent. Sous 1 400 points il quitte sa forme pour Innervation, puis la reprend.
- **Les talents** : tous ceux qui changent ses dégâts, son énergie, sa mana ou sa course.
- **Les pièces** : 162 ont un effet qui compte dans ses combats, dont six idoles, Wolfshead Helm et quatre bijoux de mana. S’y ajoutent les enchantements, les pierres, les huiles et les ensembles. Il reste 21 pièces [dont l’effet ne compte pas](#ses-limites). Aucune ne se tait : la fiche d’une pièce dit ce qu’elle fait à un chat, ou pourquoi elle ne lui fait rien.
- **Ses habitudes**, dans la salle Adversaire : où il se tient, une cible qui saigne déjà ou qui ne peut pas saigner, Idées claires avant le combat, et Déchirure, Griffure, Shifting Power, Innervation, qui se coupent une par une. Lucioles n’apparaît que si personne d’autre ne baisse cette armure. Le sixième rang de Morsure féroce vient d’un livre : le client dit s’il est appris.
- **Plusieurs cibles** : il frappe la première, comme dans WoWSims. La charge gobeline, le piment et quelques bijoux touchent les autres.
- **La préparation** : le raid de sa page. « Raid complet » ajoute ce qu’elle boit, mange et lance, avec Mighty Rage et une potion de mana côte à côte, à deux minutes l’une de l’autre.

### Ses écarts

Un cas est un personnage complet, sa préparation et son combat. Chaque référence compte 4 000 combats, DeltaSim en joue 3 000 (2 000 pour les habitudes et les talents, 300 pour les pièces). Le hasard seul explique 0,1 % d’écart.

| | Cas | Écart moyen | Pire cas | Écart sur ce que rapporte le changement |
| --- | ---: | ---: | ---: | ---: |
| Une cible : tenues, durées, avec et sans raid, une pièce changée | 50 | 0,07 % | 0,31 % | 0,3 DPS |
| Durée tirée à ± 5 s | 50 | 0,06 % | 0,16 % | 0,4 DPS |
| Une à huit cibles | 24 | 0,06 % | 0,15 % | — |
| Habitudes, races, adversaire, préparation | 58 | 0,06 % | 0,38 % | 0,3 DPS |
| Talents, un par un | 44 | 0,05 % | 0,16 % | 0,2 DPS |
| Chaque pièce à effet, enchantement, pierre, ensemble, potion et bombe | 187 | 0,06 % | 0,20 % | 0,4 DPS |

Chaque changement qui vaut au moins 5 DPS a le bon signe. Façon par façon, dans [VALIDATION.md](../VALIDATION.md#druide-chat).

**Sans le hasard ou presque**, l’écart est de 0,03 % en moyenne et 0,09 % au pire : huit cas, les deux façons de jouer, seul, en raid et préparé, sur 32 000 à 60 000 combats de chaque côté. Chaque technique part autant de fois, à deux centièmes près par combat. Dégâts par technique, sur ces huit cas :

| Technique | Chat | Chat et ours |
| --- | ---: | ---: |
| Coup de patte | +0,02 % | -0,02 % |
| Lambeau | -0,07 % | +0,08 % |
| Griffe | — | -0,05 % |
| Griffure | +0,01 % | +0,03 % |
| Déchirure | -0,01 % | +0,00 % |
| Morsure féroce | +0,09 % | +0,23 % |
| Totem Furie-des-vents | +0,05 % | -0,02 % |
| Charge gobeline | +0,09 % | +0,43 % |
| Piment | -0,30 % | +0,02 % |

- **Une moyenne sur beaucoup de cas n’efface pas la chance de WoWSims** : son banc joue tous les cas avec la même graine. Un doute se tranche sur un seul cas, 40 000 combats de chaque côté, puis source par source : lancers, énergie, mana. Trois règles fines ont été trouvées ainsi, invisibles dans la moyenne : la mana regagnée jusqu’à l’instant du paiement, la chance d’Idées claires d’un coup donné hors de la forme, la dernière seconde de Feralheart.
- **Les statistiques** de 134 fiches sont justes au dernier chiffre, quinze nombres chacune. Celles de 4 156 pièces, de 274 enchantements et de 121 paliers d’ensembles l’étaient aussi, essayés un à un (`RS_SHEETS`, `RS_SETS`).
- **La recherche des talents**, partie de ceux de sa page, déplace le point de Feral Charge vers Nature’s Reach et annonce 9,6 DPS de plus sur 45 secondes. WoWSims, à qui on donne ces talents, en trouve 9,8.
- **La recherche de la meilleure tenue**, partie d’une tenue de donjon et ouverte à tout le jeu, en trouve une à 894 DPS sans aucun enchantement, contre 789 pour celle de sa page, sans les siens. Jouée dans WoWSims, elle donne le même nombre à 0,05 % près. Honneur, réputations et jetons étaient permis.

Pour refaire ces nombres, `cat_bench` et `python tools/cat_wear.py` dans la référence (`tools/setup_reference.sh` donne les réglages), puis :

~~~sh
python tests/cat_check.py --save 3000          # une cible, durée tirée, plusieurs cibles
python tests/cat_check.py habits talents wear 2000
python tests/cat_check.py refs 2000 --only=cat --case="page raid 180" --detail
~~~

### Sa vitesse

Un combat de 180 secondes coûte 1,5 ms, contre 2,1 à 2,6 pour le Voleur au même moment, et ne laisse aucune mémoire derrière lui ([le tableau](MOTEUR.md#ce-que-coûte-un-combat)).

- **Ni l’énergie ni la mana n’ont d’horloge** : chacune se compte quand quelqu’un la lit.
- **Pendant la recharge globale**, il ne relit sa liste que dans les 0,4 dernières secondes, les seules où une technique peut être pressée.
- **Aucune table n’est créée à chaque coup** : un événement passé rend la sienne au suivant.

### Ses règles à ne pas reperdre

Chacune vient du code Go, dont le fichier est nommé. `tests/cat.py` les vérifie sur des combats dont la chance est fixée.

| Règle | Où elle est écrite |
| --- | --- |
| **La patte** frappe avec les dégâts par seconde de l’arme, un cinquième de moins ou de plus, une fois par seconde, quelle que soit la vitesse de l’arme. Une pierre ou un enchantement ajoute son nombre tel quel. Sans arme, un point | `sim/druid/forms.go`, `sim/druid/imbue_test.go` |
| **Les effets d’une arme en forme** (chance au toucher, enchantement, huile) ne partent que des coups de patte, jamais d’une technique ni du coup du totem. Un bijou ou des gants entendent tout | `sim/core/aura_helpers.go` |
| **Ce qu’aucune forme ne permet** : neuf pièces, les dynamites, presque toutes les bombes et Juju Flurry. Les statistiques d’une pièce comptent, pas son effet. Une bombe interdite attend qu’Innervation l’ait fait quitter sa forme. La charge gobeline part | attribut `0x10000`, `sim/core/shapeshift.go` |
| **Un lancer relance la patte** : l’Huile d’immolation et le lasso d’Infernal Lasso, qui partent en forme, font repartir sa seconde de zéro. En raid, l’huile rapporte 14 DPS au lieu des 19 comptés jusqu’à la 0.32. Une potion ou la charge gobeline n’y touche pas | `sim/core/attack.go`, EV-0334 |
| **Griffure** ignore l’armure, son coup comme ses battements, et ne prend pas les dégâts physiques fixes | `sim/druid/rake.go` |
| **Déchirure** garde les points de son lancer et lit la puissance d’attaque à chaque battement, pour quatre points au plus. Elle ne peut être critique que par ses battements | `sim/druid/rip.go` |
| **Morsure féroce** compte l’énergie qui reste. Sans Predatory Discipline, elle la vide | `sim/druid/ferocious_bite.go` |
| **Natural Instinct** porte à 2,2 le critique des techniques et des battements. Un coup de patte ou le coup du totem reste à 2 | `sim/druid/talents_feral_combat.go` |
| **Rend and Tear** demande un saignement, le sien ou celui d’un autre. Le dernier battement d’un saignement ne se voit plus lui-même | `sim/druid/feral.go` |
| **Idées claires** vient deux fois par minute, une fois en dix secondes au plus : une chance par seconde de ce qui touche, donc une pour la patte, et trois ou quatre pour l’arme tenue hors de la forme. Elle part avec toute technique payante, même manquée. Lucioles, Shifting Power et les formes la laissent. Payer avec elle garde la remise de dix points de la première technique | `sim/druid/omen_of_clarity.go`, `sim/druid/poised.go` |
| **Shifting Power** rend 40 points d’énergie, 45 avec Wolfshead Helm, pour 684 points de mana, toutes les huit secondes, jamais à 100 d’énergie | `sim/druid/shifting_power.go`, `sim/druid/items.go` |
| **La règle des cinq secondes** commence au paiement même : la mana regagnée jusqu’à cet instant compte d’abord en entier | `sim/core/mana.go` |
| **Innervation** fait quitter la forme. Le coup que la patte avait commencé tombe avec l’arme en main, et Forme de félin ne rend que la part d’énergie de Furor | `sim/core/cast.go`, `sim/druid/forms.go` |
| **Lucioles** partage sa place avec la Malédiction de témérité. Gratuite en forme, elle part de loin avant la course, puis quand elle finit | `sim/druid/faerie_fire.go` |
| **Idol of Primal Attraction** prolonge Griffure sans toucher au rythme de ses battements : une fin qui tombe entre deux en donne un entier | `sim/druid/item_idols.go`, `sim/core/dot.go` |
| **Wildheart à cinq pièces, Feralheart à quatre** : quatre points d’énergie par seconde pendant cinq secondes, une fois par minute, sur un coup de patte ou celui du totem. Une nouvelle laisse payer la seconde qui s’achève au même instant. Hors de la forme, ils sont perdus | `sim/common/forever/items_sets.go` |
| **La mana des pièces** : un bijou qui en rend attend que tout tienne dans la barre. Alchemist’s Stone ajoute un cinquième à une potion, rien à une rune | `sim/common/shared/spell_data_energize.go`, `sim/common/shared/consumable_potion.go` |
| **Potions, runes et bijoux** partent entre deux techniques, un explosif pendant la recharge globale | `sim/core/major_cooldown.go` |
| **Devant la cible**, elle pare 14 % des coups et en bloque 5 %. Un coup bloqué n’est jamais critique | `sim/core/target.go` |
| **Un effet sans type de défense** (Cloak of Fire, Stratholme Holy Water, Fertile Bulb) touche toujours et n’a que le critique de base de la classe, 1,8 %. La charge gobeline peut rater. La marque de Blackhand’s Breadth ne compte que sur la première cible | `sim/core/spell_outcome.go` |

### Ses limites

- Il ne bouge pas, sauf pour la course du début, et ne frappe que la première cible. Fureur du tigre n’est pas dans la liste de sa page : il ne s’en sert pas.
- **Manual Crowd Pummeler** : la page de WoWSims la garde dans une tenue de rechange, portée le temps de s’en servir. DeltaSim compare une seule tenue et n’en change pas en combat : cette rechange est vide des deux côtés. Portée comme arme, la masse compte avec son effet.
- **« Un effet n’est pas compté »** s’affiche pour 20 pièces :
  - neuf font venir quelqu’un, dont les dégâts comptent si le joueur les entre : Dog Whistle, les deux Barov Peasant Caller, Defender of the Timbermaw, Defender of the Barkskin, Vanquished Tentacle of C’Thun, Deceit, Parachute-Priest Pager et Zarla’s Snack Pouch ;
  - cinq ont une fréquence que personne n’a mesurée : The Jackhammer, Vilerend Slicer, Baron Charr’s Sceptre, Searing Dagger et Scalding Staff ;
  - six ne sont pas simulées par WoWSims non plus : Six Demon Bag, Electromagnetic Gigaflux Reactivator, Seal of Ascension, Mirage Mirror, Mysticbloom Seed et Ravenlock’s War Horn.
- **Trois ensembles** sont annoncés de même : Rotmender’s Raiment à quatre pièces, Blood Tiger Harness et Bloodvine Garb, dont le bonus demande un métier.
- **Les pièces des lanceurs de sorts** : en félin, il n’a que Lucioles. Ce qui attend un sort nuisible lui vaut moins de 0,2 DPS, et la fiche de la pièce le dit.
- **Barbaric Belt** : WoWSims l’active et y perd une seconde et demie de recharge globale, pour de la rage dont un chat n’a pas l’usage. DeltaSim la laisse, et lui donne 0,6 % de plus.
- **Ce que WoWSims ne joue pas, et que DeltaSim compte** : l’effet de dix-neuf armes de bas niveau, comme pour les autres classes qui frappent, jusqu’à 4,5 DPS pour Cobalt Crusher. Rien ne le confirme.

### Ce qu’il reste à mesurer en jeu pour le Chat

De vrais félins en montée de niveau ont déjà répondu : Griffure ignore bien l’armure (3 383 coups, 0,98 fois le calcul), un battement critique vaut 2,21 fois avec deux points de Natural Instinct (583 coups), et Idées claires vient 1,8 fois par minute de coups.

- Les cinq points d’énergie de Wolfshead Helm : son infobulle ne dit pas tout.
- Qu’une charge gobeline parte bien en félin, et pas une dynamite.
- Le nom français de Shifting Power, de Predatory Discipline et des autres talents nouveaux.
- Le rythme d’un vrai joueur, avec « Mes vrais combats ».

## L’Ours

Au niveau 60, l’Ours tient le boss des pages de WoWSims, qui le frappe toutes les trois secondes : [les coups du boss](CLASSES.md#les-coups-du-boss) disent comment, et ce que vaut un combat. Il lit de combien une pièce le ferait tenir plus longtemps sans soins, « +2,3 % survie », et avec Maj ce qu’elle change à sa menace et à son DPS. **Ton but**, dans les Réglages, dit laquelle des trois mesures juge une pièce. Avant le niveau 60, il lit [sa survie](AVANT-60.md#les-trois-tanks), ou [ses dégâts](AVANT-60.md#les-dégâts-dun-tank) contre deux élites d’un donjon s’il choisit ce but.

**Pourquoi le moteur du Chat.** Les deux partagent la patte, ce que fait une arme en forme, Idées claires, le totem Furie-des-vents, Lucioles, les idoles, les ensembles et la fiche, déjà justes chez le Chat. Celui du Guerrier aurait apporté des postures, deux mains et une garde dont un ours n’a que faire. `DruidCatCombat.lua` garde l’horloge et ce qui est commun ; `DruidBear.lua` apporte la rage, ses techniques, sa liste, sa peau et les coups du boss.

**Chat ou Ours ?** Les talents hybrides sont les mêmes au point près : aucun calcul ne les sépare. L’addon suit donc, dans l’ordre : le rôle que le joueur a choisi (Réglages, barre du bas ou `/dsim role ours`), la tenue enregistrée qu’il porte si son nom dit « Ours », « Bear » ou « Tank », la destination de ses talents, puis ses talents, qui ne disent Ours que s’ils ressemblent plus au bâti de sa page. Sans rien de tout cela, un hybride est un Chat. Passer de l’un à l’autre ne garde rien du précédent (`roles`, `tests/druid_tank.py`).

### Ses écarts

En moyenne et au pire, contre 5 000 combats de WoWSims par cas, 12 000 pour les pièces (`python tests/tank_check.py DRUID`). DeltaSim joue 3 000 combats par cas, 1 500 d’une durée tirée, 1 000 pour un talent ou une habitude, 300 pour une pièce.

| | Cas | Ce qu’il encaisse | Menace | Dégâts |
| --- | ---: | ---: | ---: | ---: |
| Ses deux bâtis, seul, en raid, préparé, de 45 s à 5 min | 26 | 0,09 %, 0,30 % | 0,07 %, 0,28 % | 0,07 %, 0,27 % |
| Les mêmes, durée tirée | 26 | 0,11 %, 0,27 % | 0,15 %, 0,52 % | 0,15 %, 0,55 % |
| Deux, trois et quatre cibles | 6 | 0,06 %, 0,09 % | 0,05 %, 0,11 % | 0,07 %, 0,09 % |
| Personne d’autre ne fait saigner le boss : une à quatre cibles, 15 s, 45 s et 3 min, seul, puis 3 min en raid | 32 | 0,11 %, 0,31 % | 0,20 %, 0,51 % | 0,19 %, 0,49 % |
| Un talent, une habitude ou un peuple à la fois | 60 | 0,18 %, 0,36 % | 0,17 %, 0,52 % | 0,13 %, 0,44 % |
| Une pièce, un enchantement ou les pièces d’un ensemble à la fois | 164 | 0,15 %, 0,36 % | 0,17 %, 0,33 % | 0,05 %, 0,24 % |

Le pire de la deuxième ligne, 0,66 %, est la chance de sa référence : rejouée deux fois sur 80 000 combats, elle est à 0,1 % d’ici.

La quatrième ligne manquait : sa page suppose toujours qu’un autre fait saigner le boss, ce qui cachait un Rend and Tear trop généreux, jusqu’à 2,5 % de dégâts et 2,7 % de menace en trop contre trois ennemis. Deux règles plus petites ont été corrigées avec elle : ce qu’il fait en arrivant, et l’ennemi que frappe le totem.

Tout ce qui change quelque chose dans WoWSims le change ici dans le même sens : pièce, talent, habitude ou peuple, à 0,1 point de survie près en moyenne.

Son premier bâti est celui de sa page, l’autre celui du Chat hybride. Sa page n’a qu’une tenue pour chacun, d’avant les raids : la seconde est la nôtre, avec les pièces de tank des raids.

### Ses combats

**Sa liste** est la seule de sa page (`apls/adaptive.apl.siml`) : Lucioles et Rugissement démoralisant dès qu’ils manquent, Primal Bite dès qu’il est prêt, Lacérer jusqu’à cinq points puis pour les entretenir, et Mutiler quand il lui reste de quoi payer Primal Bite. Contre deux ennemis il fait saigner les deux, contre trois il entretient le premier et passe à Balayage. Sans Lacérer, Balayage prend sa place.

| | Rage | Recharge | Dégâts avant l’armure | Menace |
| --- | ---: | ---: | --- | ---: |
| Mutiler | 15 | coup suivant | la patte et 128 | 1,2 fois ses dégâts |
| Primal Bite | 20 | 6 s | la patte et 77 | 2,1 fois |
| Lacérer | 15 | | un cinquième de la patte par point, puis 15 par point toutes les trois secondes | 1,5 fois, 2,3 pour les battements |
| Balayage | 20 | | 83 et 3 % de la puissance d’attaque, trois cibles | 1,75 fois |
| Rugissement démoralisant | 10 | | 205 de puissance d’attaque en moins, 30 s | 48 par cible |
| Lucioles | | 6 s | 505 d’armure en moins | 120 |

Sa forme multiplie le tout par 2,15. Un point de rage que lui rend un talent, une potion ou Enrager vaut cinq de menace ; celle des coups, donnés ou reçus, aucune.

**Ses règles à ne pas reperdre**, contrôlées une par une par `tests/druid_tank.py` :

- **Sa peau** multiplie par 4,6 l’armure de ses pièces, les 60 points par rang de Peau épaisse et le point qu’elle ajoute à chaque point de défense. L’armure d’un ensemble, d’une potion, d’un buff ou de son Agilité reste telle quelle (`sim/druid/forms.go`, `sim/core/character.go`). En raid, la tenue de sa page arrête 71 % d’un coup, 75 % quand un soigneur l’inspire : c’est le plafond, [trois quarts d’un coup au plus](CLASSES.md#les-coups-du-boss).
- **Il esquive, sans parer ni bloquer.** Il part de 0,9 % d’esquive, Vivacité farouche et Natural Reaction en ajoutent.
- **Sa rage** : quatre points et demi par seconde de sa patte, qui frappe toutes les deux secondes et demie, le double pour un coup critique, rien pour un Mutiler ; celle d’un coup reçu suit ce qu’il aurait fait avant l’armure. Une technique manquée rend quatre cinquièmes de son prix, Balayage rien.
- **Enrager** part dix secondes avant le combat : dix points tout de suite, deux par seconde ensuite. Wolfshead Helm en ajoute cinq, Enraged Idol un par seconde. L’armure qu’il enlève est revenue au premier coup. La charge farouche raccourcit la course, contre cinq de rage.
- **Lacérer** garde ses points jusqu’à sa propre fin, quinze secondes après le dernier, même si son dernier battement est passé. Un point de plus ne change pas le rythme des battements.
- **Lucioles** n’enlève de l’armure qu’à la première cible.
- **Rend and Tear se compte ennemi par ennemi.** Le premier Lacérer ne trouve pas encore de saignement. Balayage n’en trouve un que sur l’ennemi qui saigne, sauf quand un autre les fait tous saigner (`sim/druid/feral.go`).
- **Le coup du totem Furie-des-vents** tombe sur l’ennemi dont le coup l’a appelé, donc parfois sur un ennemi sans Lucioles (`sim/core/buffs/drivers.go`).
- **Sa patte arrive avant lui** : elle touche à cinq mètres, un mètre avant la fin de sa course, et rien d’autre ne part avant qu’il s’arrête (`sim/core/movement.go`, `sim/druid/feral_charge.go`).
- **Feralheart à 4 pièces, Wildheart à 5** : un coup reçu sur trente rend dix points de rage.
- **Idol of the Ursine Twins** : un Lacérer qui touche a une chance sur dix de rendre Primal Bite prêt.

**Ses habitudes**, dans la salle Adversaire : laisser Lucioles ou Rugissement à un autre (l’addon ne les montre que si le groupe choisi ne les met pas déjà), se passer de Lacérer ou d’Enrager, une cible qui saigne déjà, une cible qui ne peut pas saigner.

**Sa préparation** est celle de sa page : potions, repas, élixirs d’armure et de force, avec le groupe qu’elle lui donne, dont Épines et l’Aura de vindicte.

### Ce qui n’est pas compté

En plus de [ce qui ne l’est pour aucun tank](CLASSES.md#les-coups-du-boss) :

- **Régénération frénétique et Écorce**, que sa liste garde pour une vie basse : elles dépendent de son soigneur. Grovekeeper Rage à 5 pièces, qui rend Écorce plus tôt, est « à vérifier ».
- **Six bijoux que sa liste garde pour une vie basse** (Vigilance Charm, Defiler’s Talisman, Arathor’s Talisman, Adaptive Combat Assistant, Smoking Heart of the Mountain, Arena Grand Master) partent ici dès qu’ils sont prêts, comme chez les autres tanks, des deux côtés de la comparaison.
- **41 pièces** portent « Un effet n’est pas compté » : celles du Chat, et celles dont la référence ne joue pas ce qu’elles font pour qui est frappé. Eskhandar à 4 pièces et les deux ensembles contre les morts-vivants à 3 sont dits de même.
- **Une idole absente de la base de WoWSims**, Mark of Urs’endris, trouvée en montant de niveau (+4 % d’armure) : elle se compare sans son effet.

### Ce qu’il reste à mesurer en jeu pour l’Ours

- Les 0,9 % d’esquive de départ et le plafond des trois quarts : la feuille de personnage donne les deux.
- La menace de Lacérer et de Primal Bite : `/dsim` ne la lit pas, un addon de menace oui.
- Que Lacérer entretenu à cinq points passe bien avant Balayage contre une seule cible.
- Les noms français de Primal Bite, de Natural Reaction et des autres techniques nouvelles.

## Restauration

Au niveau 60, un Druide qui soigne lit des **HPS** : les soins par seconde que sa mana peut tenir jusqu’à la fin du combat. C’est ce que ses sorts peuvent soigner, pas ce qu’affichera un compteur ([ce que vaut une pièce pour un soigneur](CLASSES.md#les-soins)). Il soigne avec le moteur d’Équilibre : `Healers.lua` pour ce que tous les soigneurs partagent, `DruidHeal.lua` pour lui.

**Aucun simulateur de référence ne le soigne.** WoWSims lui donne une page vide et aucun soin. Sa preuve est donc faite ici, [contre de vrais raids](#ses-soins-à-côté-de-vrais-raids), et le « ? » à côté d’une réponse le dit au joueur.

En HPS, chaque durée à un cinquième près :

| | 15 s | 45 s | 180 s | 300 s |
| --- | ---: | ---: | ---: | ---: |
| Une personne, en raid | 1 300 | 1 257 | 937 | 817 |
| Un groupe, en raid | 1 557 | 1 949 | 1 518 | 1 297 |
| Une personne, tenue de raid | 1 541 | 1 433 | 1 117 | 966 |
| Un groupe, tenue de raid | 1 765 | 2 238 | 1 818 | 1 515 |

Seul, sans aucune aide, 1 140 en quarante-cinq secondes sur une personne et 616 en trois minutes. En quinze secondes, ses soins sur la durée n’ont pas fini leur travail : c’est là qu’un groupe lui rapporte le moins.

**Ses tenues et ses talents** sont ceux de vrais Druides : les talents les plus pris et, à chaque emplacement, la pièce la plus portée par 274 d’entre eux (`tools/ours/druid_healer_pre_raid.gear.siml`). La tenue des premiers raids est composée ici, avec ce que vaut un point pour lui (`druid_healer_raid.gear.siml`).

**Ce que vaut un point**, en points de soin. « 1,4 » : un point d’Intelligence soigne autant qu’un point et quatre dixièmes de soin. À 0,05 près au plus pour l’Intelligence et l’Esprit, à 0,1 pour la mana, à un point pour le critique.

| | Durée | Intelligence | Esprit | Mana par 5 s | 1 % de critique |
| --- | --- | ---: | ---: | ---: | ---: |
| Une personne | 15 s | 0,2 | 0,1 | 0 | 11 |
| | 45 s | 0,6 | 0,3 | 0,2 | 11 |
| | 180 s | 1,4 | 1,5 | 2,5 | 10 |
| Un groupe | 45 s | 0,6 | 0,4 | 0,2 | 9 |
| | 180 s | 1,4 | 2,0 | 2,6 | 9 |
| | 300 s | 2,2 | 3,0 | 4,2 | 11 |

**L’Esprit** compte plus pour lui que pour tout autre soigneur : il rend de la mana, et Floraison en rend la totalité, en vie, à la fin de chaque Récupération et de chaque Rétablissement. DeltaSim ne se sert pas de ces points pour répondre : il joue les combats avec la pièce.

### Comment il compte sa mana, et d’où vient son ordre

Douze soins au choix, rangs bas compris : aucune liste écrite à la main ne convient à toutes les durées. Il donne donc **un prix à sa mana**. À ce prix, un soin vaut ce qu’il rend, moins ce qu’il coûte, divisé par le temps qu’il prend.

- **Prix nul** : les soins les plus rapides. Toucher guérisseur et Rétablissement au dernier rang, Croissance sauvage, Prompte guérison.
- **Le prix monte** : Récupération rang 8 et Rétablissement rang 6, des Croissance sauvage plus petites, puis Récupération rang 1, qui coûte 25 de mana et dont Floraison fait presque tout.
- **Au bout**, il attend.

Une centaine de prix, de 5 % en 5 %, sont calculés au premier combat, sur le personnage tel qu’il est habillé. Avant chaque soin, il prend le plus rapide que paient sa mana, ce qui lui reviendra (potion, rune, bijou, Innervation) et le temps qui reste. Entre deux soins qui attendent leur tour, celui qui revient le plus tôt passe d’abord.

- **Innervation** part sous un cinquième de sa mana, sur lui. Donnée à un autre, elle ne lui rend rien.
- **Rapidité de la nature** sert à Toucher guérisseur.
- **Tranquillité** ne sert que dans un groupe.
- **À la fin**, un soin sur la durée ne vaut que ce qu’il a le temps de rendre.
- **Il attend trois dixièmes de seconde** la fin du soin de quelqu’un plutôt que d’en lancer un moins bon. Sans cela, une hâte infime lui faisait perdre 0,7 % de ses soins : le soin suivant finissait juste avant le dernier battement.

**Ce que vaut cet ordre.** Un calcul sans début, sans fin ni hasard donne ce que la même mana permettrait au mieux. De deux à cinq minutes, il en atteint 98 % au moins. Sur un groupe en quarante-cinq secondes, 90 % : une partie de ses soins n’a pas fini de soigner. Trente-quatre ordres changés au hasard n’ont rien trouvé de meilleur en moyenne. Les huit nombres de cette règle ont été déplacés un par un : aucun ne rapporte 1 % à la fois sur une personne et sur un groupe.

### Ses soins à côté de vrais raids

`tests/heal_druid.py` rejoue 168 combats de raid de 58 Druides Restauration de niveau 60, soit 559 minutes, relevés en décembre 2026. Leurs talents, leur fiche et chacun de leurs soins, au bon rang et au bon moment, sont donnés au moteur, qui compte ce qu’ils rendent. Le total est comparé à celui du journal, excès de soin compris.

| | Ce que rend le moteur, pour 100 réels |
| --- | ---: |
| Le combat du milieu | 99,5 |
| La moitié des combats | 98,2 à 101,0 |
| Tous ensemble | 100,4 |
| À moins d’un dixième | 96 combats sur 100 |
| Récupération, 39 % des soins | 100,3 |
| Rétablissement, 26 % | 100,7 |
| Croissance sauvage, 15 % | 99,8 |
| Floraison, 14 % | 100,4 |
| Prompte guérison, 5 % | 102,5 |
| Toucher guérisseur, 1 % | 101,2 |

**Sa mana** au dernier soin est à 6,3 % de la barre sous la vraie, au milieu. L’élixir de mana, qu’un journal ne montre pas, vaut plus que cela : avec lui, 0,6 % au-dessus. Trois Druides sur cinq qui sont morts en combat, et ont perdu toutes leurs aides d’un coup, le portaient.

**Ce que ces 95 000 soins ont mesuré**, et que la référence ne disait pas :

- **Un rang bas** garde (32 + le dernier niveau où ce rang se lance − 60) vingtièmes de sa part de puissance de soin, jamais moins d’un dixième. Trente et un rangs suivent cette règle.
- **Prompte guérison** rend tout ce que rendrait le plus gros des deux soins, avec toute la puissance de soin, même posé au rang 1. Il reste en place.
- **Floraison** rend tout l’Esprit, même pour une Récupération rang 1 : 62 fois sur 62.
- **Croissance sauvage** baisse d’un septième de son nombre à chaque seconde, aux trois rangs.
- **Idol of Synthesis** rapproche Prompte guérison d’une seconde par soin sur la durée de la cible, Idol of Swiftness de trois.

**Et les vrais Druides ?** Celui du milieu rend 856 HPS bruts, soit 62 % de ce que DeltaSim lui annonce pour un groupe ; un sur dix dépasse 85 %. Ils lancent dix-huit soins par minute, notre ordre près de trente : personne n’a toujours quelqu’un à soigner. C’est pourquoi l’écran dit « ce que tu peux soigner, pas ce qu’affichera un compteur ».

`tools/heal_raids.py` lit ces combats. Ce qui est lu reste hors du dépôt, qui ne garde que [ce que dit la comparaison](../tests/heal_druid_results.json) : ni nom, ni code de rapport, ni combat. Sans eux, la suite contrôle ce résultat, et les empreintes du moteur disent s’il a bougé depuis.

### Ses règles à ne pas reperdre pour les soins

`tests/druid_heal.py` les vérifie sur des combats lus événement par événement.

- **Un seul Récupération et un seul Rétablissement par personne**, quel que soit le rang. Un soin sur la durée renouvelé trop tôt perd sa Floraison.
- **Un battement lit la puissance de soin au moment où il arrive**, pas quand le soin est lancé.
- **Idées claires** vient deux fois par minute de temps d’incantation, une fois toutes les dix secondes au plus. Croissance sauvage tente sa chance pour chacun des cinq (`EV-0020`).
- **Don de la nature** ne touche ni Prompte guérison ni Tranquillité, ce que ses lignes de sorts feraient croire (`EV-0274`).
- **`DruidHeal.lua` change le moteur d’Équilibre** : il se retire avant que celui du Chat prenne la place (`Roles.lua`, [les deux côtés d’un moteur](CLASSES.md#ce-quil-faut-à-une-classe-étape-par-étape)).

Un combat de trois minutes coûte deux fois celui d’un Prêtre : 1,5 ms pour une personne, 2 ms pour un groupe, où dix soins battent à la fois.

### Ce qui n’est pas compté pour lui

- **Dreamwalker à 2 pièces**, qui rend de la mana à un autre, et à 6, qui donne de la vie ; **Teachings of the Furbolgs à 2**, une chance de gagner de l’Intelligence : ils sont dits « à vérifier », comme [ce que rien ne mesure chez les soigneurs](PRETRE.md#ce-qui-nest-pas-compté).
- **L’excès de soin**, les blessés, les déplacements, la mort, et les coups qui retardent une incantation.
- **Onze pièces** portent « Un effet n’est pas compté ».

**À mesurer en jeu.** Tranquillité est-elle critique aussi souvent que ses autres soins ? Les huit pièces du Dreamwalker rendent-elles bien 30 % du prix d’un Toucher guérisseur critique ? Aucun des 58 Druides ne les portait. Et combien soigne-t-il seul dans un donjon, où personne n’a encore été relevé ?

## Avant le niveau 60

**Avec la bêta** ([AVANT-60.md](AVANT-60.md)), chaque sort prend le dernier rang appris :

- **Équilibre** : Éclat lunaire, Essaim d’insectes, puis Feu stellaire dès le niveau 20. Avec Éclipse, Colère la déclenche et Feu stellaire en profite. Sans elle, Feu stellaire tout le temps : une créature prend 6 à 10 % de temps en moins qu’avec Colère.
- **Ours**, quand son but est les dégâts : Mutiler, Balayage, Lacérer dès le niveau 25, Primal Bite au 40, et Lucioles.
- **Chat**, dès le niveau 20 qui lui apprend sa forme : Griffe, Griffure, Déchirure, Morsure féroce, Shifting Power, et Lucioles au niveau 30. Lambeau demande le dos de la créature : seul, il ne l’a pas.

Ses quatre rôles ont chacun leur ligne dans `Path.lua` (`DRUID.cat`, `DRUID.bear`, `DRUID.balance`, `DRUID.restoration`). Les nombres viennent des rangs de sorts de la référence à chaque niveau et de ses mesures en jeu, avec une tenue de quêtes et de donjons. Ils trient les pièces et ne s’affichent jamais.

| Rôle | Ce qui pèse | D’où vient le nombre |
| --- | --- | --- |
| Chat | 1 dégât/s de l’arme : 10,5 de puissance d’attaque. Force 2,1, Agilité 1,6 | La patte frappe avec les dégâts par seconde de l’arme, quelle que soit sa vitesse (`sim/druid/forms.go`, 218 coups sur 218 dans EV-0268) : 14 de puissance pour un coup, moins avec Griffure, Déchirure et Morsure féroce, qui ne lisent que la puissance |
| Chat avant le niveau 20 | 1 dégât/s : 14. Agilité 0,6 | C’est un ours qui se bat, et l’Agilité ne lui donne pas de puissance |
| Ours | 1 d’Endurance vaut 29 d’armure avant le niveau 20, puis 15, 12 au niveau 30 et 8 à partir du 40. Un point de défense vaut 0,33 d’Endurance au niveau 20, 0,79 à 50. Force 0,45 | [Le calcul de sa survie](AVANT-60.md#les-trois-tanks). L’ours compte 2,8 fois l’armure des pièces, 4,6 fois à partir du niveau 40 (EV-0037), et Peau épaisse ajoute 3 d’armure par point de défense, plus une armure à elle qui grandit avec le niveau (`sim/druid/talents_feral_combat.go`) |
| Équilibre | 1 dégât des sorts vaut 1,7 de Nature, 2,5 des Arcanes ou d’Intelligence | Colère fait l’essentiel des coups. Un pour cent de toucher y vaut deux fois moins qu’à une Boule de feu |
| Restauration | 1 d’Intelligence vaut 0,55 soin, puis 0,65 au niveau 30, 1 d’Esprit 1,2, puis 1,6, et 0,9 de plus avec le talent Bloom, 1 mana par 5 s 3,1, puis 3,7, et 4 dégâts des sorts 1 | [Le calcul](PROGRESSION.md#ce-que-vaut-la-mana-dun-soigneur). L’Esprit rend de la mana et, avec Bloom, soigne à la fin d’une Récupération (EV-0274) |

**Ses trois voies de talents** finissent sur les talents du raid, dans [un ordre mesuré](PROGRESSION.md#lordre-mesuré). Équilibre : Nature’s Reach dès le niveau 15 et Essaim d’insectes au 25, les cinq points de Genesis juste avant la forme de sélénien. Le chat, à partir du niveau 20 : Furie sauvage et Griffes aiguisées avant Attaques lacérantes, le Chef de la meute au 30.

Un nombre est supposé : le critique par point d’Agilité avant le niveau 60, une droite entre les deux bouts que donne Classic. `tests/experts/DRUID.json` garde 37 choix attendus, des niveaux 12 à 59.
