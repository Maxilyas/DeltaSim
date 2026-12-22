# Le Mage, première classe qui se bat avec des sorts

Au niveau 60, le Mage a un moteur : Arcanes, Arcanes et Feu, Feu, Givrefeu et Givre, comme les joue [WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/mage) à la révision épinglée. Avant le niveau 60, il garde les statistiques des autres classes ([CLASSES.md](CLASSES.md)).

En bref : l’écart moyen avec WoWSims est de 0,20 % sur 72 cas à une cible, un combat coûte moins cher que celui du Voleur, et presque tout ce qui a été écrit sert aux quatre autres lanceurs de sorts.

## Les fichiers

| Fichier | Ce qu’il contient | À qui il sert |
| --- | --- | --- |
| `Casters.lua` | les nombres : sorts, talents, améliorations, ensembles, bijoux, enchantements, consommables | tous, sauf `S.class`, propre au Mage |
| `CasterProfiles.lua` | une fiche entre, un profil sort : statistiques, préparation, avertissements, effets en mots, ce que montrent les pages | tous |
| `CasterEngine.lua` | le combat : mana, temps d’incantation, recharges, canalisations, projectiles, brûlures, résistances, effets des pièces, plusieurs cibles | tous |
| `MageCombat.lua` | les sorts et les talents du Mage, ses cinq listes de priorités, ses habitudes, ses icônes | Mage |

`tools/caster_bench.go` produit les références, `tests/casters.py` compare, `tests/mage.py` contrôle les règles.

## Ce qui est simulé

- **Les listes de priorités** de WoWSims, une par façon de jouer. Elles suivent les talents, ou le choix du joueur dans l’Atelier. Chaque habitude se coupe à part : Brûlure, Trait de feu, Déflagration des Arcanes, Présence spirituelle, Cône de froid, Javelot de glace, Barrière de glace, Blizzard, Évocation, gemmes. Le dernier rang de trois sorts vient d’un livre : le client dit s’il est appris.
- **Le temps** : incantation, recharge globale d’une seconde au moins, hâte arrondie à la milliseconde, distance de vol, temps de réaction du joueur, file d’attente des sorts.
- **Les dégâts** : part de la puissance, écart autour de la moyenne, critiques, ratés (17 % sur un boss, 4 à 6 % en dessous), pénétration, Malédiction des éléments.
- **Le mana** : Esprit et règle des cinq secondes, Armure du mage, Méditation des arcanes, Évocation, quatre gemmes, potions, runes, Totem de vague de mana, Innervation, Jugement de sagesse, Maître des éléments, Idées claires.
- **Le Feu** : Enflammer qui se cumule, cinq cumuls de Brûlure, Puissance du feu, Combustion, Explosion pyrotechnique renforcée, brûlures des trois grands sorts.
- **Le Givre** : Froid hivernal pris par Cône de froid, Doigts de givre, Fracasser, Morsure de givre, Javelot de glace, Barrière de glace, Morsure de glace.
- **Les Arcanes** : charges de Déflagration, Barrage de projectiles, Pouvoir des Arcanes, Présence spirituelle, Courroux des Arcanes.
- **Les pièces** : 13 effets qui se déclenchent, 29 pièces à activer, 4 enchantements d’arme, 21 ensembles de statistiques et 7 bonus d’ensemble qui changent le combat. Les peuples que le Mage peut jouer, avec leurs pouvoirs : six sont comparés à WoWSims.
- **La préparation** : la fiche du niveau 60 et le bouton « Raid complet » mettent les améliorations, les boissons, l’huile et le parchemin de la page de WoWSims, un parchemin par façon de jouer.
- **Plusieurs cibles**, comme WoWSims : Blizzard à partir de trois ennemis et Cône de froid sur tous pour le Givre. Les autres listes frappent une seule cible.

## Écarts mesurés

1 000 combats de DeltaSim par cas, 4 000 de WoWSims. Statistiques de la fiche : égales au dernier chiffre sur les 254 cas.

| | Cas | Écart moyen | Maximum |
| --- | ---: | ---: | ---: |
| Une cible, 45, 180 et 300 s | 72 | 0,20 % | 0,93 % |
| Deux à huit cibles, 180 s | 30 | 0,20 % | 0,40 % |
| Durée tirée à ± 5 s | 72 | 0,19 % | 0,58 % |

| Une cible | Écart moyen | Maximum |
| --- | ---: | ---: |
| Arcanes | 0,14 % | 0,40 % |
| Arcanes et Feu | 0,17 % | 0,41 % |
| Feu | 0,28 % | 0,93 % |
| Givrefeu | 0,15 % | 0,35 % |
| Givre | 0,11 % | 0,37 % |
| Givre, économe en mana | 0,35 % | 0,58 % |

Technique par technique, sur les mêmes 72 cas : aucun sort ne s’écarte en moyenne de plus de 0,9 DPS, soit 0,13 % du total, et le nombre de sorts lancés diffère de moins de 0,1 par combat.

Changements d’équipement (un bijou, un bâton, un enchantement ou un ensemble entier à la place d’une pièce de la tenue pré-raid) : 70 cas, erreur moyenne de 0,7 DPS, 3,1 DPS au plus. Les 67 changements qui valent au moins 2 DPS vont dans le même sens dans les deux moteurs ; les trois autres sont plus petits que le bruit.

La recherche de la meilleure tenue, partie d’une tenue de donjon, arrive à moins de 1 % de la tenue de raid de WoWSims ou la dépasse : 835 contre 833 DPS en Arcanes, 961 contre 966 en Feu, 890 contre 897 en Givre, sans enchantement, sur 600 combats.

Pour refaire ces nombres : `python tests/combat_check.py --casters --save`, `multi_check.py --casters --save`, `varied_check.py --casters --save`. Pour voir technique par technique, ajouter `RS_DETAILS=all` au premier.

## Vitesse

Millisecondes par combat, Lua 5.1, même machine le même jour (`tests/engine.py`).

| | 15 s | 45 s | 180 s | 180 s, 4 cibles | Mémoire par combat |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur, trois spécialisations | 0,18 à 0,19 | 0,52 à 0,61 | 1,76 à 2,43 | 1,75 à 2,19 | moins de 0,2 Ko |
| Mage, cinq listes | 0,08 à 0,15 | 0,20 à 0,41 | 0,69 à 1,36 | 1,11 à 1,50 | moins de 1 Ko |

## Règles à ne pas reperdre

Chacune a été trouvée dans le code Go ou dans ses traces, après un écart. `tests/mage.py` en vérifie trente, chacune sur un combat joué événement par événement.

- **Un tirage par sort** : les ratés en bas, les critiques en haut. Un second tirage donne l’écart de la base et celui de la part de puissance, ensemble. Les sorts qui font autre chose que des dégâts (Éclair de givre, Cône de froid, Courroux des Arcanes, Givrefeu) ratent un peu moins avec de la pénétration.
- **Barrage de projectiles** se tire à la fin de l’incantation, que le sort touche ou non. Il donne des projectiles toutes les demi-secondes et garde Idées claires.
- **Enflammer** ajoute ce qui restait à brûler et recommence. Un tour de brûlure dû à l’instant même d’une nouvelle application compte encore.
- **Maître des éléments** rembourse une fois par instant, même si deux critiques tombent ensemble.
- **Une recharge** se termine un milliardième de seconde après l’heure prévue pour un sort qui l’attendait. Ce détail décide si un second sort passe avant.
- **Révélation** se déclenche sur un coup simple, jamais sur un critique, une fois par sort, et part avec le sort suivant. Projectiles des Arcanes la garde jusqu’à un critique ou jusqu’à la fin.
- **Givrefeu, six pièces** : 200 dégâts que rien du Mage ne multiplie, seulement ce que subit la cible.
- **Énigme, cinq pièces** : 5 % de toucher par sort raté, quatre fois.
- **Charges des Arcanes** : la puissance vient de l’Intelligence du moment. Un bijou qui la baisse baisse aussi les charges déjà gagnées.
- **Brûlures** : Explosion pyrotechnique et Givrefeu prennent la pénétration, Boule de feu non. Elles peuvent être critiques, Enflammer non.
- **Élixirs et parchemins** : le plus fort compte par statistique, et l’Intelligence des arcanes ou la Prière d’esprit les couvrent.
- **Deux bijoux d’un même temps de recharge** : WoWSims suit l’ordre des emplacements, DeltaSim le meilleur ordre (`UseOrder.lua`). Les comparaisons suivent les emplacements.

## Limites

- Personne ne bouge et rien n’interrompt un sort. La baguette n’est jamais utilisée, comme dans les listes de WoWSims.
- La cible n’a aucune résistance propre, comme celle de WoWSims : un boss qui résiste au feu n’est pas connu. Le gain de la pénétration vaut sa moyenne au lieu d’être tiré.
- « Un effet n’est pas compté » s’affiche pour : Robes of Insight, Burst of Knowledge, Fire Ruby, Glacial Spike, Major Recombobulator, Skum’s Bucket, Six Demon Bag, Electromagnetic Gigaflux Reactivator, Mirage Mirror, Mysticbloom Seed, Chained Essence of Eranikus, Everlook Pathcarver, Everlook Delivery Bot, Left Tusk of Umbrinoth, Scented Runewood Brooch, Cookie’s Stirring Rod, Zum’rah’s Vexing Cane, Blade of Necromancy, les pièces qui invoquent, et trois bonus d’ensemble (2133 à 4 pièces, 2134 à 4 et 5). Une invocation compte si le joueur entre ses dégâts.
- D’autres effets sont ignorés sans avertissement, car ils ne changent aucun sort dans un combat : la liste `S.idle` de `Casters.lua` dit pourquoi.
- Les améliorations et les ensembles de statistiques viennent d’une mesure faite dans WoWSims, pas de leur texte.

## À mesurer en jeu

WoWSims dit lui-même ne pas être sûr de ces points (`sim/mage`, `sim/core/spell_resistances.go`, « TODO ») :

- ce que vaut un point de pénétration : la constante des résistances au niveau 60, 499, est ajustée sur des journaux ;
- la chance d’Idées claires au début d’un Blizzard, plus faible en jeu que le calcul.

Et, propre à DeltaSim : la distance de départ (20 mètres), le temps de réaction (150 à 350 ms) et le rythme d’un vrai joueur se jugent avec « Mes vrais combats ».

## Donner un moteur à un autre lanceur de sorts

1. `tools/caster_bench.go` : ajouter ses destinations à `classes`, puis produire `<classe>_refs.json`, `_varied_`, `_multi_` et `_gear_`.
2. `tools/gear_modules.py` : `engine="caster"` dans `PLAIN`. `CasterProfiles.lua` connaît déjà le personnage nu des cinq classes. Vérifier d’abord les statistiques, avant de regarder les dégâts.
3. `Casters.lua` : un bloc `if class.key==... then S.class={spells=,talents=,auras=}`. Un sort est une ligne de nombres ; un talent dit quel champ il change.
4. `<Classe>Combat.lua`. Le plus petit fichier possible, quatorze lignes et un seul sort, est dans `tests/mage.py` (`WARLOCK`) : un Démoniste qui ne connaît que Trait de l’ombre se bat, porte ses bijoux et ouvre déjà toutes les pages. Ensuite, sur le modèle de `MageCombat.lua` : `D.fight(c,f,own,k)` décrit les sorts avec `k.spell`, les brûlures avec `k.burn`, les cumuls avec `k.stack`, ce que le personnage porte un temps avec `k.wear`, les pouvoirs avec `k.major`, puis rend une liste de priorités. `D.style`, `D.lists`, `D.habits`, `D.uses`, `D.icon`, `D.cooldowns` servent aux pages.
5. `tests/casters.py` : une ligne dans `CLASSES`. Les trois comparaisons, le « ? » de la fenêtre et le rapport suivent.
6. Une phrase écrite pour quelqu’un qui frappe a une jumelle qui finit par `.caster` dans `Texts.lua` et `TextsEN.lua` : elle la remplace toute seule.

## Ce qui reste à faire

- [x] Références, statistiques, moteur, écarts, changements d’équipement, plusieurs cibles.
- [x] Pages au niveau 60, en français et en anglais, habitudes, recherches, ordre des bijoux.
- [x] `tests/mage.py`, le Mage dans les comparaisons, dans `engine`, `classes` et `suites.py`.
- [x] Preuve que Voleur, Chasseur et Paladin rendent les mêmes nombres.
- [ ] `tools/casters.py` n’a jamais tourné : `Casters.lua` est écrit à la main dans la même forme, et `tests/mage.py` compare ses nombres aux lignes de WoWSims. Avant de changer de révision, le finir ou corriger `Casters.lua` là où le test le dit.
- [ ] Voir la fenêtre dans le vrai client : noms des techniques, rangs des livres, icônes.
