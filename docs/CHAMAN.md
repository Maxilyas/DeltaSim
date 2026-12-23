# Le Chaman Élémentaire

Au niveau 60, le rôle Élémentaire a un moteur : ses combats sont ceux de [WoWSims Forever](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/shaman) à la révision épinglée. Amélioration et Restauration gardent leurs statistiques, et des points quand WoWSims en publie ([les neuf classes](CLASSES.md)). Avant le niveau 60, les trois rôles comparent des statistiques, avec [leurs propres poids](#avant-le-niveau-60).

En bref : l’écart moyen avec WoWSims est sous 0,2 % à une cible. Un combat coûte moins cher que celui du Voleur. Aucun écart plus grand que le hasard ne reste sans explication.

## Les fichiers

| Fichier | Ce qu’il contient |
| --- | --- |
| `ShamanCombat.lua` | ses sorts, ses talents, ses totems, les ensembles et les reliques que lui seul porte, sa liste de priorités, ses habitudes, ses icônes, la préparation de sa page |
| `Casters.lua`, `CasterProfiles.lua`, `CasterEngine.lua` | tout ce qu’il partage avec le [Mage](MAGE.md) : la mana, le temps, la fiche, les effets des pièces, les pages |
| `Shaman.lua` | ses rôles, ses destinations et ses pièces, écrits par `tools/gear_modules.py` |

`tools/caster_bench.go` produit les références, `tests/casters.py` compare, `tests/shaman.py` contrôle les règles.

## Ce qui est simulé

- **La liste de priorités** de sa page (`ui/specs/shaman/elemental/defaults.siml`), la même pour ses deux jeux de talents : Totem de vague de mana ou Focalisation chamanique. Dans l’ordre : la potion et la rune, Totem de vague de mana, les totems tombés, les bijoux, Maîtrise de la foudre et le pouvoir du peuple, Chaîne d’éclairs, Nova de feu à plusieurs cibles, Horion de flammes, Éclair. Sous 20 % de mana, Éclair de rang 8 remplace le dernier rang.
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
- « Un effet n’est pas compté » s’affiche aussi pour Totem of Elders à plusieurs cibles, et pour Gloves of Holy Might, Robes of Insight, Six Demon Bag, Helm of Fire, Electromagnetic Gigaflux Reactivator, Chained Essence of Eranikus, Burst of Knowledge, Major Recombobulator, Zum’rah’s Vexing Cane, Deceit, Twisted Bough of the World Tree, Scented Runewood Brooch, Linken’s Boots of Iron, Skum’s Bucket, Serpentbane Crown, Everlook Pathcarver, Everlook Delivery Bot, Parachute-Priest Pager, Mirage Mirror, Mysticbloom Seed et Left Tusk of Umbrinoth. Une invocation compte si le joueur entre ses dégâts.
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

## Avant le niveau 60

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

## Ce qui reste à faire

**Amélioration** frappe et lance des sorts : il lui faut le moteur des classes de mêlée, et une classe n’en a qu’un aujourd’hui. Ce que cela demanderait :

- `class.engine` et `class.combat` deviennent ceux du rôle, plus ceux de la classe. `Roles.lua` les choisit déjà à chaque changement de rôle (`S.engine`, `S.mana`).
- `CasterProfiles.lua` et `ManaProfiles.lua` remplacent les neuf mêmes fonctions en se chargeant (`M.live`, `M.build`, `M.preset`…) : le dernier gagne. Chacun devrait garder les siennes, et le changement de rôle poser les bonnes. De même pour `E.Prepare` et `E.NewFight`, de `CasterEngine.lua` et de `ManaEngine.lua`.
- Les bonus d’ensemble (`db.sets`), l’estimation et la fiche gardée suivent aussi le moteur : une fiche d’Élémentaire ne se lit pas avec l’autre.

**Restauration** garde ses statistiques, comme les autres soigneurs.
