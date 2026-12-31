# Le Chaman

Au niveau 60, ses trois rôles se battent : Élémentaire lance ses sorts, [Amélioration](#le-chaman-amélioration) frappe et en lance aussi, [Restauration](#le-chaman-restauration) soigne. Leurs combats sont ceux de [WoWSims Forever](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/shaman) à la révision épinglée. [Avant le niveau 60](#avant-le-niveau-60), une bêta joue les combats des deux premiers à leur niveau, et les statistiques ont leurs propres poids.

En bref : pour les deux qui font des dégâts, l’écart moyen avec WoWSims est sous 0,2 % à une cible, et un combat coûte moins cher que celui du Voleur. Aucun écart plus grand que le hasard ne reste sans explication.

Les deux moteurs ne sont jamais en place ensemble ([comment](CLASSES.md#ce-quil-faut-à-une-classe-étape-par-étape)) : chacun a ses tables, et ses nombres viennent des mêmes lignes de sorts. Les six parties qui suivent parlent de l’Élémentaire.

## Les fichiers

| Fichier | Ce qu’il contient |
| --- | --- |
| `ShamanCombat.lua` | ses sorts, ses talents, ses totems, les ensembles et les reliques que lui seul porte, sa liste de priorités, ses habitudes, ses icônes, la préparation de sa page |
| `Casters.lua`, `CasterProfiles.lua`, `CasterEngine.lua` | tout ce qu’il partage avec le [Mage](MAGE.md) : la mana, le temps, la fiche, les effets des pièces, les pages |
| `Shaman.lua` | ses rôles, ses destinations et ses pièces, écrits par `tools/gear_modules.py` |
| `Healers.lua`, `ShamanHeal.lua` | [ses soins](#le-chaman-restauration), posés sur le moteur d’Élémentaire |

`tools/caster_bench.go` produit les références, `tests/casters.py` compare, `tests/shaman.py` contrôle les règles.

## Ce qui est simulé

- **La liste de priorités** de sa page (`ui/specs/shaman/elemental/defaults.siml`), la même pour ses deux jeux de talents : Totem de vague de mana ou Focalisation chamanique. Dans l’ordre : la potion et la rune, Totem de vague de mana, les totems tombés, les bijoux, Maîtrise de la foudre et le pouvoir du peuple, Chaîne d’éclairs, Nova de feu à plusieurs cibles, Horion de flammes, Éclair. Sous 20 % de mana, Éclair de rang 8 remplace le dernier rang. Sur une cible, Chaîne d’éclairs n’est jamais attendue : un Éclair part pendant que sa recharge finit. Sans le talent Maîtrise de la foudre, que cette liste suppose, Chaîne d’éclairs part encore sur une seule cible tant que la mana suffit à lancer des Éclairs jusqu’à la fin : 6 % de dégâts de plus en moyenne.
- **Dix habitudes** se coupent à part dans l’Atelier. Horion de flammes de rang 6 vient d’un livre : le client dit s’il est appris.
- **La foudre** : Éclair, Chaîne d’éclairs sur trois ennemis au plus, et leurs surcharges.
- **Le feu** : Horion de flammes et sa brûlure, sur trois ennemis au plus, Totem incendiaire ou Totem de magma, Nova de feu.
- **La mana** : Idées claires, Bouclier d’eau, Fontaine de mana, Vague de mana, Esprit et règle des cinq secondes, puis tout ce que reçoit un lanceur de sorts.
- **Les talents** des trois arbres qui touchent ses sorts, ses totems ou sa mana, Rapidité de la nature et Vivacité d’esprit compris.
- **Les pièces** : 9 totems de relique et 3 autres pièces qui changent un de ses sorts, 12 effets qui se déclenchent, 21 pièces à activer, 4 enchantements d’arme, 54 ensembles. Un bouclier ou un objet tenu se compare dans l’autre main.
- **Les cinq peuples** qu’un Chaman peut jouer, chacun comparé à WoWSims.
- **La préparation** : le niveau 60 et le bouton « Raid complet » mettent les améliorations, les boissons et l’huile de sa page. Le raid ne lui apporte ni Fontaine ni Vague de mana : il pose les siennes.

### Ses totems

Un seul par élément, comme en jeu. Un totem coûte une seconde.

| Totem | Quand il le pose | Ce qu’il lui donne |
| --- | --- | --- |
| Force de la terre, Furie-des-vents | 4 et 3 secondes avant le combat, puis toutes les cinq minutes | rien : il ne frappe pas. Sa page les pose pour le groupe |
| Fontaine de mana | 2 secondes avant, puis de nouveau après Vague de mana | 25 points de mana toutes les 5 s, 30 avec cinq points de Totems de restauration. Avec celle d’un autre Chaman, la plus forte compte seule |
| Vague de mana | sous la moitié de la mana, toutes les cinq minutes | 1 573 points de mana en 13 s. Elle fait tomber Fontaine de mana |
| Totem incendiaire | sur une cible, 1 seconde avant, puis dès qu’il tombe | un coup toutes les 2,4 s, pendant 55 s |
| Totem de magma | à sa place, sur plusieurs cibles | un coup sur chacune toutes les 2 s, pendant 20 s, 40 avec Épreuve du feu |
| Nova de feu | sur plusieurs cibles, toutes les 10 s, 6 avec Épreuve du feu | un coup sur chacune, autour du totem de feu |

Les autres totems ne servent à aucun de ses sorts : ils ne sont pas proposés.

### Ce qui le distingue du Mage

- **Une surcharge** est une copie à moitié dégâts d’Éclair ou de Chaîne d’éclairs, trois fois sur dix avec trois points de talent. Elle ne coûte rien, peut être critique et peut donner Idées claires. Un bijou qui répond à un sort ne l’entend pas. Trois effets l’entendent : l’anneau Wrath of Cenarius et deux enchantements d’arme, Revelation et Insight.
- **Les horions** partagent une recharge. La liste ne se sert que d’Horion de flammes, et le relance quand sa brûlure est finie, jamais avant.
- **Bouclier de foudre** ne frappe que celui qui le touche. Personne ne le frappe dans ces combats : il porte Bouclier d’eau.
- **Ses propres enchantements d’arme**, Croque-roc, Langue de feu, Arme de givre et Furie-des-vents, n’agissent que sur un coup d’arme (`sim/shaman/weapon_imbues.go`). Il n’en donne pas : son arme porte une huile.

## Écarts mesurés

Façon par façon, dans [VALIDATION.md](../VALIDATION.md#chaman-élémentaire) : moins de 0,2 % en moyenne à une cible, 0,4 % au pire. 1 000 combats de DeltaSim par cas, 4 000 ou 8 000 de WoWSims. Les statistiques de la fiche sont égales au dernier chiffre sur les 141 cas.

- **Une pièce changée** (une relique, un bijou, une arme, un enchantement ou un ensemble entier) : 71 cas, 0,3 DPS d’erreur en moyenne, 1,4 au plus. Les 69 qui valent au moins 2 DPS vont dans le même sens dans les deux moteurs.
- **La recherche de la meilleure tenue**, partie d’une tenue de donjon et ouverte à tout le jeu : elle retrouve la tenue de raid de WoWSims à une ou deux pièces près, pour les deux jeux de talents : 922 DPS contre 923 avec Totem de vague de mana, 935 contre 936 avec Focalisation chamanique, sans enchantement, sur 1 500 combats. Weakness Analyzer manque parce qu’il se paie en jetons.
- **Ce que la page de WoWSims ne montre pas**, comparé une fois avec 8 000 combats de son côté, sur une et trois cibles : quatre arbres de talents inhabituels (Restauration, Amélioration, presque aucun talent, Arme du Maelström), chaque habitude retirée de la liste, Horion de flammes de rang 6, une cible de niveau 60 et 62, une Bête et un Élémentaire pour les peuples qu’ils concernent. Rien ne s’écarte de plus de 0,12 %, sauf l’arbre d’Amélioration : 0,30 % sur 4 000 combats de DeltaSim, puis 0,09 % sur 24 000. `RS_TALENTS`, `RS_MOB` et `RS_LEVEL` de `tools/caster_bench.go` servent à refaire ces cas.

Pour refaire ces nombres : `python tests/combat_check.py --casters --save`, puis `multi_check.py` et `varied_check.py` avec les mêmes mots. `RS_DETAILS=all` montre le premier technique par technique.

## Règles à ne pas reperdre

Chacune vient du code Go de la révision épinglée. `tests/shaman.py` en vérifie vingt-neuf, chacune sur un combat joué événement par événement.

- **Surcharge d’Éclair** (`sim/shaman/lightning_bolt.go`) : elle se tire quand l’Éclair touche, part à cet instant et met encore une seconde à voler.
- **Surcharge de Chaîne d’éclairs** (`sim/shaman/chain_lightning.go`) : un tiers de la chance pour chaque ennemi touché. Tous les coups sont tirés avant que le premier ne tombe, et les surcharges partent après le dernier. Chacune saute sur autant d’ennemis que le sort.
- **Qui entend une surcharge** (`sim/shaman/electric_spell.go`, `sim/common/forever/enchants.go`) : seulement ce qui peut répondre à un déclenchement.
- **Focalisation élémentaire** (`sim/shaman/talents_elemental.go`) : un tirage par sort lancé, raté compris, et un par surcharge à son départ. Idées claires n’est pas pour le sort qui l’a donnée, ni pour la Chaîne d’éclairs dont la surcharge l’a donnée.
- **Maîtrise de la foudre** (`sim/shaman/talents_elemental.go`) : quinze secondes, Éclair une demi-seconde plus court, Chaîne d’éclairs sans recharge. Aucun sort ne l’use.
- **Horion de flammes** (`sim/shaman/shocks.go`) : sa brûlure lit la puissance à chaque tour et peut être critique.
- **Les coups d’un totem** (`sim/shaman/fire_totems.go`) : ni la pénétration, ni le bonus d’un peuple contre une créature ne les touchent, et aucun effet de pièce ne leur répond. Totem incendiaire frappe 2,2 s après sa pose, puis toutes les 2,425 s. Totem de magma frappe une dernière fois en tombant. Nova de feu est un coup du Chaman : la pénétration et le bonus du peuple y servent, et une pièce l’entend comme une surcharge.
- **Un totem tombé** (`sim/shaman/apl_values.go`) : il le voit avec son temps de réaction, 150 à 350 ms plus tard.
- **Bouclier d’eau** (`sim/shaman/shields.go`) : trois globes, un par critique, 2 % de la mana chacun, 3,5 s entre deux. Il le lance avant le combat, et ne le relance pas.
- **Les prix** : une réduction en points passe avant les pour cent, et les pour cent se multiplient (`sim/core/spell.go`).
- **Un pouvoir qui a sa ligne** (`sim/core/apl.go`, `sim/core/spell_queueing.go`) : la potion, la rune, Maîtrise de la foudre et le pouvoir du peuple passent devant le sort déjà choisi. À moins de quatre dixièmes de seconde de leur retour, il les attend.
- **La mana qui revient** (`sim/core/mana.go`) : elle se compte jusqu’à l’instant du paiement quand les cinq secondes étaient finies, pas jusqu’au dixième de seconde. Les combats enregistrés du Mage gardent l’ancienne règle (`D.settles`, `CasterEngine.lua`).
- **Éclair de rang 8** (`sim/core/aura_helpers.go`, `SpellLevelShare`) : il est de niveau 44. Un effet qui compte les niveaux garde quatre cinquièmes de sa chance.
- **The Elements, cinq pièces, et The Five Thunders, quatre pièces** (`sim/common/shared/item_sets.go`) : 65 dégâts des sorts pendant dix secondes, en moyenne une fois par minute d’incantation. Tout sort qui a un prix peut les donner, totem compris.
- **Stormcaller’s Garb, trois pièces** (`sim/shaman/item_sets.go`) : un sort de foudre ou un horion sur cinq donne 50 dégâts de Nature pendant huit secondes.
- **Un Nain** a 1 % de toucher des sorts en plus (`sim/core/racials.go`).

## Limites

- Personne ne bouge, rien n’interrompt un sort et personne ne le frappe. Il se tient à vingt mètres.
- La cible n’a aucune résistance propre, comme celle de WoWSims.
- Il ne se sert ni d’Horion de terre ni d’Horion de givre : aucune liste de WoWSims ne dit quand un Élémentaire les lance.
- **Arme du Maelström** demande des coups d’arme : avec ce talent, la relique Totem of the Maelstrom est annoncée comme un effet non compté.
- « Un effet n’est pas compté » s’affiche aussi pour Totem of Elders à plusieurs cibles, et pour Gloves of Holy Might, Six Demon Bag, Helm of Fire, Electromagnetic Gigaflux Reactivator, Chained Essence of Eranikus, Major Recombobulator, Zum’rah’s Vexing Cane, Deceit, Twisted Bough of the World Tree, Scented Runewood Brooch, Linken’s Boots of Iron, Skum’s Bucket, Serpentbane Crown, Everlook Pathcarver, Everlook Delivery Bot, Parachute-Priest Pager, Mirage Mirror et Mysticbloom Seed. Une invocation compte si le joueur entre ses dégâts.
- **Un objet à courte portée** reste dans le sac : Thunderbrew’s Boot Flask, Smokey’s Lighter et Cloak of Fire ne brûlent personne à vingt mètres, et leur ligne le dit.
- D’autres effets sont ignorés sans avertissement, car ils ne changent aucun de ses sorts : la fin de la liste `X.idle` de `ShamanCombat.lua` dit pourquoi.
- **Là où DeltaSim compte plus que WoWSims** : Mark of the Dragon Lord et Energy Cloak servent dans le combat, pour moins d’un DPS chacun. Le globe de plus de Totem of Sustaining est compté.
- **Sans Horion de flammes**, DeltaSim se sert de Maîtrise de la foudre dès qu’elle est prête. La liste de WoWSims, qui attend la brûlure, ne s’en servirait jamais.
- **Headmaster’s Charge** s’utilise 5,5 s avant le combat dans les deux moteurs. Son Intelligence est sur la fiche de DeltaSim, pas sur celle de WoWSims.

## À mesurer en jeu

WoWSims dit lui-même ne pas être sûr de ces points (« TODO » de `sim/shaman/fire_totems.go` et `sim/shaman/item_sets.go`) :

- si la pénétration sert aux coups d’un totem ;
- quels sorts tirent l’effet de Stormcaller’s Garb, trois pièces ;
- si les 5 % de Gift of the Gathering Storm multiplient la part de chaque saut ou s’y ajoutent.

Et, propre à DeltaSim :

- **Totem de vague de mana** : WoWSims rend la mana de façon continue, 1 573 points en 13 secondes. Quatre pulsations de 363 en rendraient 1 452.
- **Le nom français de Lightning Mastery** : la page écrit « Maîtrise de la foudre » tant que le client n’a pas donné le sien.
- Horion de flammes de rang 6, le livre : est-il en jeu ?
- La distance, le temps de réaction et le rythme d’un vrai joueur se jugent avec « Mes vrais combats ».

## Le Chaman Amélioration

Il frappe d’une seule arme et lance ses sorts entre deux coups. Dans cette version du jeu, un Chaman ne se bat jamais à deux armes : la sienne se tient à deux mains, ou à une main avec un bouclier ou un objet tenu.

### Ses fichiers

| Fichier | Ce qu’il contient |
| --- | --- |
| `ShamanProfiles.lua` | sa fiche, ses pièces et ses ensembles, ses habitudes, la préparation de sa page, tout ce que demandent les pages de l’addon |
| `ShamanStrikes.lua` | ses sorts et leurs nombres, puis le combat : coups, enchantements de l’arme, totems, mana, liste de priorités |
| `ManaProfiles.lua`, `Extras.lua` | ce qu’il partage avec le Paladin et le Chasseur : l’addition des pièces, puis les effets rares |
| `Shaman.lua` | les effets des armes et des bijoux que tous les combattants lisent, écrits par `tools/striker_effects.py` |

`tools/enhancement_bench.go` et `tools/enhancement_wear.py` produisent ses références, `tests/enhancement_check.py` compare, `tests/enhancement.py` contrôle ses règles, ses nombres et ses pages.

### Ce qui est simulé pour lui

- **La liste de priorités** de sa page (`ui/specs/shaman/enhancement/defaults.siml`), telle quelle. D’abord la potion et la rune, un totem qui tombe, puis les bijoux et les pouvoirs. Sur une cible : Horion de flammes quand sa brûlure est finie, Frappe-tempête, Éclair à cinq charges d’Arme du Maelström, Horion de terre, Nova de feu. Sur plusieurs : Nova de feu, Horion de flammes sur trois ennemis, Frappe-tempête, Horion de terre, Éclair. Chaîne d’éclairs passe devant pour qui a les trois points du talent Elemental Alacrity : sa page ne les prend pas.
- **Ses coups** : la main droite, Frappe-tempête et la marque qu’elle laisse, Rafale, Arme du Maelström, Dévastation élémentaire, Idées claires, les frappes de Furie-des-vents.
- **Son arme** porte un des quatre enchantements qu’il pose lui-même : Furie-des-vents, Langue de feu, Arme de givre ou Croque-roc. L’Atelier les compare, comme les poisons d’un Voleur, et une huile ou une pierre s’y ajoute.
- **Ses totems** : Furie-des-vents ou Grâce aérienne, Force de la terre, Fontaine de mana, Magma ou Incendiaire. Ils sont posés avant le combat, et de nouveau deux secondes avant de tomber. Celui d’un autre Chaman ne s’ajoute pas au sien : le plus fort compte.
- **La mana** : l’Esprit et la règle des cinq secondes, Jugement de sagesse, Improved Stormstrike, Bouclier d’eau, Vague de mana, potions et runes. À court de mana, la liste passe à la ligne suivante.
- **Ses habitudes** se changent une à une dans l’Atelier : l’arme, le totem d’air, celui de feu, le horion, puis chaque sort. Trois livres s’y ajoutent, que le client dit appris ou non.
- **Les talents** des trois arbres qui touchent ses coups, ses sorts, ses totems ou sa mana.
- **Les pièces** : 16 changent un de ses sorts, 149 ont un effet qui se déclenche, 44 s’activent. S’y ajoutent 13 enchantements d’arme et 40 ensembles dont un palier change le combat.
- **Les cinq peuples** qu’un Chaman peut jouer, et les bonus contre un type de créature.
- **La préparation** : le niveau 60 et le bouton « Raid complet » mettent les améliorations, les boissons, l’explosif et la pierre de sa page.

### Ses écarts mesurés

Chaque référence compte 5 000 combats, 10 000 pour la première ligne, 4 000 pour les deux dernières ; DeltaSim en joue 3 000, 1 000 pour les pièces à effet. Le hasard seul explique 0,1 à 0,2 % d’écart, le double dans un combat de 45 secondes.

| | Cas | Écart moyen | Pire cas | Écart sur ce que rapporte le changement |
| --- | ---: | ---: | ---: | ---: |
| Une cible : seul, en raid, tout préparé, 45, 180 et 300 s, deux tenues, cinq peuples, une pièce changée | 28 | 0,13 % | 0,51 % | 0,4 DPS |
| Durée tirée à ± 5 s | 28 | 0,13 % | 0,45 % | — |
| Une à huit cibles, avec ou sans Chaîne d’éclairs | 24 | 0,13 % | 0,57 % | — |
| Armes, bijoux, reliques, enchantements et ensembles, un par un | 44 | 0,10 % | 0,28 % | 1,1 DPS |
| Habitudes, enchantement de l’arme, créatures, un par un | 35 | 0,10 % | 0,23 % | 1,2 DPS |
| Talents, un par un | 31 | 0,11 % | 0,20 % | 0,9 DPS |
| Chaque pièce qui a un effet, une par une | 183 | 0,09 % | 0,27 % | 1,7 DPS |
| Des personnages tirés au hasard : pièces, talents, préparation, créature, nombre d’ennemis | 100 | 0,13 % | 0,69 % | — |

Chaque changement qui vaut au moins 5 DPS a le bon signe. Le pire cas à une cible, sa meilleure tenue, seul, 45 secondes, vient du hasard : avec 40 000 combats de chaque côté, les six cas de 45 secondes restent à 0,13 % au plus.

- **Les statistiques** de ces 190 cas, et de 220 personnages tirés au hasard dans toutes les pièces, tous les talents et toutes les boissons, sont celles de WoWSims au dernier chiffre.
- **Les personnages au hasard** ont montré plus de vingt erreurs que les cas fixes cachaient : 760 autres ont été joués pour les trouver.
- **La vitesse** : un combat de 180 s coûte 1,6 ms, contre 2,0 à 2,5 pour celui du Voleur au même moment, et ne laisse rien en mémoire ([les autres classes](MOTEUR.md#ce-que-coûte-un-combat)).

Pour refaire ces nombres : `python tests/enhancement_check.py all 3000 --parallel --save`. `--case="pre raid 180" --detail` montre un cas technique par technique.

### Ses règles à ne pas reperdre

Chacune vient du code Go de la révision épinglée. `tests/enhancement.py` en joue 31 groupes, événement par événement, et relit chaque nombre et chaque talent dans les lignes de sorts.

- **Furie-des-vents sur l’arme** (`sim/shaman/weapon_imbues.go`) : un coup sur cinq en donne deux de plus, à 333 de puissance d’attaque, une fois par seconde et demie. Frappe-tempête la réveille aussi. Ses deux frappes donnent des charges de Maelström et lancent Rafale. De vrais Chamans en montée de niveau le confirment : 20,6 % de 13 461 coups.
- **Le totem Furie-des-vents** (`sim/core/buffs/drivers.go`) : une frappe de plus, à 246, une fois sur cinq. Elle ne donne aucune charge de Maelström. Le totem et l’enchantement s’ajoutent, vu en jeu le 30 décembre 2026 : les deux frappent dans les mêmes combats.
- **L’enchantement et l’huile** (`sim/shaman/weapon_imbues.go`) : WoWSims les garde ensemble sur la même arme, et sa page joue avec les deux.
- **Langue de feu** (`sim/shaman/weapon_imbues.go`) : 28,1 de feu pour chaque seconde de l’arme, à chaque coup. **Arme de givre** : neuf fois par minute.
- **Arme du Maelström** (`sim/shaman/talents_enhancement.go`) : cinq charges par minute et une de plus par point de talent, comptées sur la vitesse de l’arme : 3 626 charges lues chez de vrais Chamans, 3 610 attendues. Avec Totem of the Maelstrom, un Éclair qui touche en donne aussi, à la moitié de ce rythme mais sur le temps de cet Éclair : une fois sur huit quand il est instantané (EV-0344). Une blessure qu’ouvre l’arme (`sim/common/shared/shared_utils.go`) en donne aussi. Il voit la cinquième un dixième de seconde plus tard.
- **Frappe-tempête** (`sim/shaman/stormstrike.go`) : la marque renforce d’un cinquième le prochain Éclair, Chaîne d’éclairs ou Horion de terre, pendant douze secondes. Ni Horion de givre ni Nova de feu.
- **Idées claires** (`sim/shaman/talents_elemental.go`) : un sort sur dix la donne. L’Éclair à cinq charges ne l’use pas. La première Chaîne d’éclairs qui suit la cinquième charge non plus (Maelstrom Ready!, `sim/shaman/talents_enhancement.go`), ni celle dont la surcharge vient de la donner. Le sort qui part au même instant, lui, l’use.
- **Chaîne d’éclairs** (`sim/core/spell_queueing.go`, `sim/core/gcd.go`) : elle ne part que si elle finit avant le coup suivant, jugé au moment où il la choisit. Ce choix se fait jusqu’à quatre dixièmes de seconde à l’avance, et sous Maîtrise de la foudre avant même que la précédente ne touche. Le coup suivant repart de zéro à la fin.
- **À la fin d’une incantation plus longue que la recharge globale** (`sim/core/gcd.go`), il choisit le sort suivant avant qu’elle ne touche, avec la mana qui lui restera. Une potion ou un bijou passe encore devant, rien d’autre.
- **Une potion et une rune** (`sim/core/apl_actions_casting.go`, `sim/core/spell_queueing.go`) attendent la fin de la recharge globale. Dans les quatre derniers dixièmes de leur propre recharge, elles sont gardées et aucun sort ne part avant elles.
- **Un explosif** (`sim/core/major_cooldown.go`) part pendant la recharge globale. Celui de trois secondes retient le sort suivant, pas le coup.
- **Totem de Vague de mana** passe avant Rapidité de la nature, qui attend sa recharge globale (`sim/shaman/talents_restoration.go`).
- **La recharge des horions** est commune : six secondes, moins Réverbération. **Nova de feu** est un coup du Chaman et demande un totem de feu (`sim/shaman/fire_totems.go`).
- **Un Totem de magma reposé** avant que l’ancien ne tombe garde son rythme (`sim/shaman/fire_totems.go`). Totem of Elders allonge la brûlure sans changer ses battements, et il ne lui reste jamais plus de douze secondes (`sim/shaman/item_totems.go`, `sim/core/dot.go`).
- **Un totem à lui tombe** au bout de cinq minutes si la mana manque pour le suivant (`sim/shaman/totems.go`). Celui du groupe tient tout le combat.
- **Ce qu’un sort réveille** (`sim/core/aura_helpers.go`) : chaque ennemi que touche une Chaîne d’éclairs compte pour un. Une surcharge, un totem et les coups de Nova de feu ne réveillent rien, mais Nova de feu est une incantation pour les pièces qui les écoutent.
- **Le critique contre un boss** (`sim/core/spell_result.go`) : 1,8 point s’enlève de celui des pièces et des talents, jamais de celui de l’Agilité ni du 1,7 que tout Chaman a.
- **La mana des pièces** (`sim/common/shared/spell_data_energize.go`) : une pièce qui en rend attend qu’il y ait la place pour tout.
- **Un lancer relance le coup d’arme** (`sim/core/attack.go`, EV-0334) quand la ligne de son sort le dit : l’Huile d’immolation, le lasso d’Infernal Lasso, Maîtrise de la foudre, un Éclair ou une Chaîne d’éclairs qui s’incante. Serpentbane Crown, une potion, une grenade ou un Éclair sans incantation laissent courir le coup. En raid, l’huile lui coûte 27 DPS, au lieu des 19 qu’elle semblait rapporter jusqu’à la 0.32.
- **Un effet d’arme** qui touche plusieurs ennemis tire sa chance pour chacun, et certains comptent double ou triple contre un type de créature (`sim/common/shared/shared_utils.go`).
- **Les bijoux** : deux bijoux d’une même recharge partent dans l’ordre des emplacements chez WoWSims, dans [le meilleur ordre](CLASSES.md#ce-quil-faut-à-une-classe-étape-par-étape) chez DeltaSim (`UseOrder.lua`). La comparaison suit celui de WoWSims.

### Ses limites

- **Un seul jeu d’armes.** La page de WoWSims garde Manual Crowd Pummeler dans une seconde tenue, et l’échange contre une autre arme au début du combat. DeltaSim compare une tenue portée : ce second jeu reste vide des deux côtés, et la masse se compare comme n’importe quelle arme.
- Personne ne bouge et rien n’interrompt un sort. En groupe, il est derrière sa cible et personne ne le frappe ; [seul, elle lui fait face](MOTEUR.md#des-combats-courts-et-une-durée-qui-varie) et frappe toutes les deux secondes : un coup esquivé ou paré ramène Frappe-tempête, et quand c’est elle qui pare, elle frappe plus tôt. **Bouclier de foudre**, qui répond aux coups reçus, n’est pas compté : il porte Bouclier d’eau quand il a le talent.
- La cible n’a aucune résistance propre, comme celle de WoWSims.
- Il ne pose ni Totem Langue de feu ni les totems qui ne changent aucun de ses dégâts.
- « Un effet n’est pas compté » s’affiche pour Hand of Edward the Odd, Ravager, Spire of Hakkar, Enamored Water Spirit, Zum’rah’s Vexing Cane, Robes of Insight, Six Demon Bag, Burst of Knowledge, Major Recombobulator, Electromagnetic Gigaflux Reactivator, Mirage Mirror, Ravenlock’s War Horn, Mysticbloom Seed, Seal of Ascension, pour les enchantements Insight et Revelation, et pour les derniers paliers de Rotmender’s Raiment, Violet Sorcerer’s Vestments et Partners in Crime.
- **Ce que WoWSims ne chiffre pas** se demande au joueur : la fréquence de Grand Crusader, de Grand Inquisitor, de huit armes et d’un bijou, les dégâts de neuf objets qui appellent une créature. L’effet compte dès que le nombre est entré.
- L’eau et la nourriture qui demandent de s’asseoir ne servent pas en combat. Lapidis Tankard of Tidesippe et Skum’s Bucket sont des boissons : elles ne rendent rien, alors que WoWSims boit la première en plein combat.
- Quatre explosifs ne partent jamais, comme chez WoWSims : Flash Bundle, Magic Candle et Brimstone lancent eux-mêmes la recharge globale, Explosive Runeshard se tire de quarante-cinq mètres.
- **DeltaSim compte trois choses que WoWSims laisse de côté** : la mana d’Energy Cloak, la charge de plus que Totem of Sustaining donne à Bouclier d’eau, et l’effet de la plupart des armes d’avant le niveau 40.

### Ce qu’il faut mesurer en jeu pour lui

- **Son enchantement et une huile tiennent-ils ensemble** sur la même arme ? WoWSims le dit, et une pierre à aiguiser tient : ses 8 points de dégâts se sont ajoutés, et Furie-des-vents a continué de frapper (30 décembre 2026). Une huile n’a pas été vue.
- **Le nom français de Rage of the Farseer** : la page écrit le nom anglais tant que le client n’a pas donné le sien.
- Les trois livres, Horion de flammes de rang 6, Force de la terre de rang 5 et Grâce aérienne de rang 3 : sont-ils en jeu ?

## Le Chaman Restauration

Au niveau 60, un Chaman qui soigne lit des **HPS** : les soins par seconde que sa mana peut tenir jusqu’à la fin du combat. C’est ce que ses sorts peuvent soigner, pas ce qu’affichera un compteur ([ce que vaut une pièce pour un soigneur](CLASSES.md#les-soins)). Il soigne avec le moteur d’Élémentaire : `Healers.lua` pour ce que tous les soigneurs partagent, `ShamanHeal.lua` pour lui. Élémentaire et Amélioration n’ont pas bougé, à la décimale près.

En HPS, chaque durée à un cinquième près :

| | 15 s | 45 s | 180 s | 300 s |
| --- | ---: | ---: | ---: | ---: |
| Une personne, en raid | 1 397 | 1 358 | 726 | 625 |
| Un groupe, en raid | 1 320 | 1 437 | 1 047 | 907 |
| Une personne, tenue de raid | 1 609 | 1 646 | 1 045 | 892 |
| Un groupe, tenue de raid | 1 623 | 1 765 | 1 503 | 1 364 |

Seul, sans aucune aide, 807 en quarante-cinq secondes et 361 en trois minutes. Un groupe compte beaucoup pour lui : Salve de guérison en soigne trois à la fois, et moitié plus sur quelqu’un qui porte son Remous. Sans ce talent, il perd un tiers de ses soins sur un groupe en trois minutes, 7 % sur une personne.

**Ses tenues sont composées ici.** WoWSims n’en publie aucune. Celle d’avant les raids et celle des premiers raids prennent ce que sa base d’objets donne à un Chaman qui soigne, comme les tenues qu’elle publie pour le Prêtre et le Paladin (`tools/ours/shaman_healer_pre_raid.gear.siml`, `shaman_healer_raid.gear.siml`). Ses talents sont ceux de sa page.

**Ce que vaut un point**, en points de soin. « 1,5 » : un point d’Intelligence soigne autant qu’un point et demi de soin. À 0,05 près au plus pour l’Intelligence et l’Esprit, à 0,1 pour la mana, à un point pour le critique.

| | Durée | Intelligence | Esprit | Mana par 5 s | 1 % de critique |
| --- | --- | ---: | ---: | ---: | ---: |
| Une personne | 15 s | 0,2 | 0 | 0 | 11 |
| | 45 s | 1,5 | 0,3 | 0,8 | 11 |
| | 180 s | 1,6 | 1,0 | 2,7 | 10 |
| Un groupe | 45 s | 0,1 | 0 | 0 | 6 |
| | 180 s | 1,4 | 0,6 | 1,7 | 9 |
| Un groupe, tenue de raid | 180 s | 0,8 | 0,3 | 0,9 | 7 |

DeltaSim ne se sert pas de ces points pour répondre : il joue les combats avec la pièce.

### Comment il compte sa mana

Il compare ce qu’il a, et ce qui reviendra avant les quinze dernières secondes (potion, rune, bijou, Vague de mana), à ce que coûterait son soin le plus fort jusqu’à la fin.

| Ce qu’il a | Une personne | Un groupe |
| --- | --- | --- |
| Assez pour huit dixièmes du prix de son soin le plus fort | Vague de soins au dernier rang | Remous, puis Salve de guérison sur qui le porte |
| Moins | Remous dès qu’il revient, à deux rangs différents, et le soin qui donne le plus pour sa mana | Remous sur quelqu’un qui n’en a pas, et Salve de guérison |

- **Les sorts sont choisis à leurs nombres**, sur le personnage tel qu’il est habillé. Vague de soins inférieurs n’est la meilleure que sans les talents de Vague de soins. Sous 600 points de soin environ, Vague de soins soigne plus par seconde que Salve de guérison, même dans un groupe.
- **Vague de mana** part dès qu’il en aura besoin, une fois la potion et la rune parties : elles reviennent plus tôt.
- **Rapidité de la nature** sert le soin le plus fort, seulement quand il peut le payer.
- **Bouclier d’eau** est posé avant le combat, puis de nouveau quand ses trois globes sont partis et que sa mana compte.
- **Son totem d’eau** est Fontaine de mana. L’Atelier propose Totem guérisseur à sa place : 6 % de mieux si les cinq de son groupe sont blessés, 1,5 % de moins pour une personne.

Les deux seuils ont été déplacés. Entre 0,75 et 0,85, rien ne change de plus de 0,1 % ; à 0,9, il perd 0,4 %, à 1, 1,1 %. Cinq ou vingt secondes au lieu de quinze ne changent rien de mesurable.

Ses réponses ne vont pas et viennent avec la durée. Sur 57 pièces, pour une personne puis pour un groupe, d’une minute à cinq et demie, aucune ne change de sens deux fois. Cinq en changent une fois : quatre passent de « moins bien » à « mieux » et une fait l’inverse, parce que la mana finit par compter. Dans un groupe, deux d’entre elles se retournent entre une minute et une minute et demie, quand il cesse d’avoir plus de mana que de temps.

**D’où vient cette liste.** WoWSims en publie deux, « Chain Heal » et « Mana First », pour un groupe seulement. Le même personnage, dans le même moteur, celui de WoWSims, avec la liste de DeltaSim puis avec la meilleure des deux :

| Tenue d’avant les raids | 45 s | 90 s | 180 s | 300 s |
| --- | ---: | ---: | ---: | ---: |
| Une personne, DeltaSim | 1 391 | 919 | 730 | 636 |
| Une personne, WoWSims | 778 | 778 | 615 | 533 |
| Un groupe, DeltaSim | 1 474 | 1 311 | 1 069 | 925 |
| Un groupe, WoWSims | 1 246 | 1 235 | 953 | 811 |

Avec la tenue de raid, l’avance sur un groupe est de 15, 11, 10 et 18 %. En trois minutes, elle vient presque toute de Bouclier d’eau et du totem d’eau, que ces deux listes ne reposent pas : une fois ajoutés, l’écart tombe à 1 %. Le « ? » à côté d’une réponse le dit au joueur : ses tenues et son ordre viennent d’ici.

### Les rangs qu’il ne lance pas

Un soin d’un rang bas garde moins de sa puissance de soin. La référence l’a mesuré en jeu sur le Prêtre (`EV-0243`, 727 soins de 28 rangs) mais ne l’applique pas au Chaman : ses petits rangs y soigneraient presque autant que les grands, pour le quart du prix.

La règle vaut pour lui aussi. Les soins de 24 vrais Chamans de niveau 60, relevés en raid en décembre 2026, le disent :

| | Soins relus | Part gardée | La règle |
| --- | ---: | ---: | ---: |
| Salve de guérison 1 | 276 | 0,849 | 0,85 |
| Salve de guérison 2 | 113 | 0,993 | 1 |
| Salve de guérison 3 | 2 903 | 0,999 | 1 |

Vague de soins 6 et 7, 130 soins, suivent la même règle à 2 % près.

**Il n’y gagne rien.** À la place du rang économe qu’il lance déjà, Vague de soins 7 lui fait perdre 2 % sur une personne en trois minutes, le rang 6 et le rang 1 0,7 %, 4 % avec une tenue de raid. Salve de guérison 1 lui en fait perdre 6 % sur un groupe. Un rang plus bas coûte moins, mais ne rend pas plus pour sa mana. Il garde donc ses rangs : Vague de soins 8 et 9, et le 10 du livre, Vague de soins inférieurs 6, Salve de guérison 2 et 3, Remous 1 à 3. Un Druide, lui, [y gagne beaucoup](DRUIDE.md#comment-il-compte-sa-mana-et-doù-vient-son-ordre) : Floraison ne dépend pas du rang.

### Ce qui est simulé pour lui

- **Ses sorts** : ceux de la liste, Rapidité de la nature, Bouclier d’eau, Fontaine de mana, Vague de mana, Totem guérisseur.
- **Ses talents** : tous ceux qui changent un soin, un totem d’eau ou la mana, Vivacité d’esprit compris.
- **La mana**, comme pour le Prêtre : l’Esprit et la règle des cinq secondes, la potion, la rune, Innervation.
- **Ses pièces** : sept totems de relique, Tidebringer’s Claw, Unmarred Vision of Voodress, Thornrot Treads, Dormant Heart of the Mountain, ses ensembles, et tout ce qui sert à n’importe quel soigneur. **L’ordre de deux bijoux à activer** est mesuré pour lui.

### Ses soins à côté de la référence

Les mêmes personnages, avec la même liste écrite pour WoWSims (`tests/heal_shaman.py`), 3 000 combats de chaque côté, d’une seule durée :

| | Cas | Écart moyen | Le plus grand |
| --- | ---: | ---: | ---: |
| Une personne : 15 à 300 s, seul ou en raid, deux tenues | 7 | 0,08 % | 0,16 % |
| Un groupe de cinq, de même | 7 | 0,06 % | 0,15 % |
| Un talent, un autre peuple, une aide du raid, le livre | 43 | 0,07 % | 0,23 % |
| Un bijou, un totem, un enchantement, une pièce | 34 | 0,09 % | 0,30 % |
| Un ensemble | 10 | 0,06 % | 0,12 % |

Ce qu’un changement rapporte, en pour cent du total : à 0,09 point près en moyenne sur 87 changements, 0,44 au pire. Aucun changement d’au moins 0,5 % n’a le mauvais signe.

**Deux pièces suivent leur texte**, et non la référence, qui ne leur donne rien : Totem of Life (jusqu’à 80 points de plus à Vague de soins inférieurs) et les quatre pièces de l’Earthshatterer (Fontaine de mana rend un quart de plus). La comparaison les met de côté.

### Ses règles à ne pas reperdre pour les soins

`tests/shaman_heal.py` les vérifie sur des combats lus événement par événement.

- **Salve de guérison** : la deuxième personne reçoit la moitié, la troisième le quart. Un Remous sur la première donne moitié plus aux trois, et reste en place.
- **Remous** : cinq soins, trois secondes d’écart, huit secondes entre deux lancers, quel que soit le rang. Deux rangs restent sur la même personne (`EV-0281`).
- **Bouclier d’eau** : un globe par soin critique, un seul toutes les trois secondes et demie, 2 % de la mana.
- **Vague de mana** fait tomber Fontaine de mana ou Totem guérisseur. Il repose le sien douze secondes plus tard.
- **`ShamanHeal.lua` change le moteur d’Élémentaire** : il se retire avant que celui d’Amélioration prenne la place (`Roles.lua`, [les deux côtés d’un moteur](CLASSES.md#ce-quil-faut-à-une-classe-étape-par-étape)).

### Ce qui n’est pas compté pour lui

- **Des pièces annoncées « à vérifier »** : Taldramir, les six pièces de l’Earthshatterer (elles aident un autre que lui), les huit (elles demandent Bouclier de foudre, qui prendrait la place de Bouclier d’eau), et [celles de tous les soigneurs](PRETRE.md#ce-qui-nest-pas-compté).
- **Ancestral Healing**, qui donne de l’armure à qui reçoit un soin critique, et les coups qui retardent une incantation.
- **L’excès de soin**, les blessés, les déplacements, la mort.

**À mesurer en jeu.** Salve de guérison gagne-t-elle encore avec deux Remous sur la même personne ? Totem of Life ajoute-t-il 80 points, ou seulement la part que ce sort garde ? Et quand un vrai Chaman pose-t-il Vague de mana ?

## Avant le niveau 60

**Avec la bêta** ([AVANT-60.md](AVANT-60.md)), chaque sort prend le dernier rang appris, et la liste est celle des vrais Chamans :

- **Amélioration** : Langue de feu sur l’arme, puis Furie-des-vents au niveau 30. Horion de terre, Frappe-tempête, Éclair à cinq charges, ses totems. Horion de flammes et Totem incendiaire avant le niveau 30 seulement. L’Atelier compare les enchantements d’arme qu’il a appris, à leur rang.
- **Élémentaire** : Horion de flammes, Chaîne d’éclairs, Éclair. Avant le niveau 30, aussi Horion de terre et Totem incendiaire. Jusqu’au niveau 34, une arme qui frappe plus fort [compte un peu](AVANT-60.md#ce-qui-reste-incertain).

Langue de feu, rang 2, fait deux points de moins par coup que sa ligne dans le jeu ne le dit : DeltaSim suit les vrais coups.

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
| Restauration | 1 d’Intelligence vaut 0,75 soin, 1 d’Esprit 1,8, 1 mana par 5 s 3,8, et 4 dégâts des sorts 1 | [Le calcul](PROGRESSION.md#ce-que-vaut-la-mana-dun-soigneur). La moitié de ce que rend l’Esprit continue en combat (spell 1223033) |

- **Un bouclier.** Son armure compte pour l’ordre : comme pour un Guerrier quand le Chaman frappe, à peine quand il lance des sorts. Mille points y valent trois de dégâts des sorts.
- **Les armes de la Tempête** (Rage of the Storm, Lightning’s Grasp, Tidebringer’s Claw et le bouclier Elementalist’s Guard) s’annoncent au niveau 30, où leur quête est donnée aux deux camps, et non à 35. Chacune est la meilleure de son rôle à ce niveau.
- **Les totems de relique** n’ont qu’un effet : quatorze ont leur phrase, ceux dont l’ordre est sûr sont rangés pour chaque rôle.
- **Trois voies de talents** pour monter de niveau. Du haut des arbres, les spés de raid apprennent Frappe-tempête au niveau 32 et le Bouclier d’eau au 43 ; ici, chaque talent arrive le jour où il s’ouvre, à 25 et à 20.
- **Vérifié contre une liste faite ailleurs** : l’outil de timesaver.gg nomme une pièce par emplacement, de 10 à 55, avec ses propres poids. Sans aucune pièce portée, la sienne est la première de DeltaSim 40 fois sur cent pour Amélioration (31 avant ces nombres), parmi les trois premières 60 fois sur cent.

`tests/experts/SHAMAN.json` garde 41 choix attendus, des niveaux 12 à 58.
