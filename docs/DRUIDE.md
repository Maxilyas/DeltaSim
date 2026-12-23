# Le Druide Équilibre, qui se bat avec des sorts

Au niveau 60, le Druide Équilibre a un moteur : Colère, Feu stellaire, Éclat lunaire et Essaim d’insectes, sous la forme de sélénien, comme les joue [WoWSims Forever](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/druid) à la révision épinglée. Chat, Ours et Restauration gardent leurs statistiques, et les deux premiers leurs points ([les neuf classes](CLASSES.md)). Avant le niveau 60, aucun de ses quatre rôles ne se bat : chacun a [ses propres poids](#avant-le-niveau-60).

En bref : l’écart moyen avec WoWSims est sous 0,2 % à une cible, un combat coûte la moitié de celui du Voleur, et l’horloge est celle du [Mage](MAGE.md).

## Les fichiers

| Fichier | Ce qu’il contient |
| --- | --- |
| `DruidCombat.lua` | tout ce qui n’est qu’à lui : sorts, talents, idoles, ensembles, liste de priorités, habitudes, icônes, ce que sa page boit |
| `CasterEngine.lua`, `CasterProfiles.lua`, `Casters.lua` | l’horloge, la fiche et les nombres que tous les lanceurs de sorts partagent |
| `Druid.lua` | écrit par `tools/gear_modules.py` : rôles, talents, tenues, et `fights`, qui dit qu’Équilibre est le seul à se battre |

`tools/caster_bench.go` produit les références, `tests/casters.py` compare, `tests/druid.py` contrôle les règles et les pages.

## Ce qui est simulé

- **La liste de priorités** de sa page (`ui/specs/druid/balance/defaults.siml`), dans cet ordre : potion, rune et bijoux, Innervation sous 40 % de mana, Ouragan, Éclat lunaire puis Essaim d’insectes là où ils manquent, Feu stellaire tant qu’il reste une charge d’Éclipse, Colère.
- **Ses habitudes**, dans la salle Adversaire : Éclat lunaire, Essaim d’insectes, Feu stellaire et Ouragan se coupent un par un. L’Innervation va sur lui, à un autre ou à personne : donnée, le talent Dreamstate lui en garde un cinquième par point. Le septième rang de Feu stellaire vient d’un livre : le client dit s’il est appris.
- **Le début** : deux Colères avant l’engagement, et la première touche juste après. Un Skyborne du Haut Ordre lit les lignes telluriques avant elles.
- **Ce qui dure** : Éclat lunaire et Essaim d’insectes, sur quatre ennemis au plus. Chaque battement lit la puissance du moment et peut être critique.
- **Les talents** : tous ceux qui changent un sort, la mana ou une statistique. Rapidité de la nature ne sert que hors de la forme de sélénien. Augure de clarté ne demande plus de talent.
- **La mana** : Esprit et règle des cinq secondes, Reflection, Innervation, Jugement de sagesse, totems, potions et runes.
- **Les pièces** : cinq idoles, le collier Pristine Enchanted South Seas Kelp, les ensembles qui changent un sort ou rendent de la mana, et tout ce que `Casters.lua` sait des bijoux, des bâtons et des enchantements.
- **Plusieurs cibles** : Ouragan sur tous à partir de cinq ennemis, ou de quatre qui ont déjà les deux sorts qui durent.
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
- « Un effet n’est pas compté » s’affiche pour 32 pièces : celles qui invoquent, et Robes of Insight, Burst of Knowledge, Major Recombobulator, Skum’s Bucket, Six Demon Bag, Electromagnetic Gigaflux Reactivator, Mirage Mirror, Mysticbloom Seed, Chained Essence of Eranikus, Everlook Pathcarver, Everlook Delivery Bot, Left Tusk of Umbrinoth, Scented Runewood Brooch, Zum’rah’s Vexing Cane, Gloves of Holy Might, Helm of Fire, Twisted Bough of the World Tree et Taldramir, the Whispering Wood. Une invocation compte si le joueur entre ses dégâts.
- **Trois ensembles** sont annoncés de même : Blood Tiger Harness, dont le bonus demande un métier, Rotmender’s Raiment à quatre pièces, Violet Sorcerer’s Vestments à quatre et cinq. Le bonus de Bloodvine Garb, qui demande aussi un métier, est compté, comme pour le Mage.
- Les idoles des autres rôles, le coup d’une arme et ce qui arrive quand il est frappé ne changent rien à ces combats : ces pièces n’affaiblissent aucune réponse.
- L’Innervation ne tire pas les 200 points de mana de Wildheart, une chance sur quarante, une ou deux fois par combat.
- La cible n’a aucune résistance propre. Le gain de la pénétration vaut sa moyenne au lieu d’être tiré.

## À mesurer en jeu

- Si les quatre secondes de Grovekeeper Eclipse à cinq pièces comptent dans la durée qu’Idol of the Wild Court ne dépasse pas. WoWSims le suppose (`sim/druid/item_idols.go`).
- Ce que vaut un point de pénétration, comme pour [le Mage](MAGE.md#à-mesurer-en-jeu).
- Les noms des sorts dans le vrai client, le rang du livre, les icônes, et le rythme d’un vrai joueur, avec « Mes vrais combats ».

## Avant le niveau 60

Ses quatre rôles ont chacun leur ligne dans `Path.lua` (`DRUID.cat`, `DRUID.bear`, `DRUID.balance`, `DRUID.restoration`). Les nombres viennent des rangs de sorts de la référence à chaque niveau et de ses mesures en jeu, avec une tenue de quêtes et de donjons. Ils trient les pièces et ne s’affichent jamais.

| Rôle | Ce qui pèse | D’où vient le nombre |
| --- | --- | --- |
| Chat | 1 dégât/s de l’arme : 10,5 de puissance d’attaque. Force 2,1, Agilité 1,6 | La patte frappe avec les dégâts par seconde de l’arme, quelle que soit sa vitesse (`sim/druid/forms.go`, 218 coups sur 218 dans EV-0268) : 14 de puissance pour un coup, moins avec Griffure, Déchirure et Morsure féroce, qui ne lisent que la puissance |
| Chat avant le niveau 20 | 1 dégât/s : 14. Agilité 0,6 | C’est un ours qui se bat, et l’Agilité ne lui donne pas de puissance |
| Ours | 1 d’Endurance vaut 2,2 de Force, 10 d’armure et 2 de défense, puis 5,5 d’armure et 1 de défense à partir du niveau 40 | L’ours compte 2,8 fois l’armure des pièces, 4,6 fois à partir du niveau 40 (EV-0037), et Peau épaisse ajoute 3 d’armure par point de défense (`sim/druid/talents_feral_combat.go`) |
| Équilibre | 1 dégât des sorts vaut 1,7 de Nature, 2,5 des Arcanes ou d’Intelligence | Colère fait l’essentiel des coups. Un pour cent de toucher y vaut deux fois moins qu’à une Boule de feu |
| Restauration | 1 soin vaut 0,8 d’Intelligence ou de mana, 1 d’Esprit, 4 dégâts des sorts | Dans un donjon la mana manque avant le temps. L’Esprit rend de la mana et, avec le talent Bloom, soigne à la fin d’une Récupération (EV-0274) |

Deux nombres sont supposés : le critique par point d’Agilité avant le niveau 60, une droite entre les deux bouts que donne Classic, et la part de la mana dans la valeur d’un soigneur, trois dixièmes. `tests/experts/DRUID.json` garde 37 choix attendus, des niveaux 12 à 59.

## Ce qui reste à faire

- **Le Chat.** Il frappe : il lui faut un second moteur, avec l’énergie et les points de combo. `class.engine` est un seul mot par classe, et `ManaProfiles.lua` comme `CasterProfiles.lua` remplacent les mêmes fonctions au chargement : il faudrait un mot par rôle, et choisir la fiche au changement de rôle.
- **L’Ours et la Restauration** n’ont pas de DPS à donner : ils tiennent et soignent.
