# Le Mage, première classe qui se bat avec des sorts

Au niveau 60, le Mage a un moteur : Arcanes, Arcanes et Feu, Feu, Givrefeu et Givre, comme les joue [WoWSims Forever](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/mage) à la révision épinglée. Avant le niveau 60, il compare des statistiques avec [ses propres poids](#avant-le-niveau-60), et la [bêta](AVANT-60.md) joue ses combats à son niveau.

En bref : l’écart moyen avec WoWSims est sous 0,2 % à une cible, un combat coûte moins cher que celui du Voleur, et presque tout ce qui a été écrit sert aux quatre autres lanceurs de sorts : [Démoniste](DEMONISTE.md), [Prêtre](PRETRE.md), [Chaman](CHAMAN.md), [Druide](DRUIDE.md).

## Les fichiers

| Fichier | Ce qu’il contient | À qui il sert |
| --- | --- | --- |
| `Casters.lua` | les nombres : améliorations, ensembles, bijoux, enchantements, consommables, puis les sorts et les talents du Mage | tous, sauf `S.class`, propre au Mage : une autre classe pose les siens dans son fichier |
| `CasterProfiles.lua` | une fiche entre, un profil sort : statistiques, préparation, avertissements, effets en mots, ce que montrent les pages | tous |
| `CasterEngine.lua` | le combat : mana, temps d’incantation, recharges, canalisations, projectiles, brûlures, résistances, effets des pièces, plusieurs cibles | tous |
| `MageCombat.lua` | les sorts et les talents du Mage, ses cinq listes de priorités, ses habitudes, ses icônes | Mage |
| `MageRanks.lua` | chaque rang de ses sorts avant le niveau 60, écrit par `tools/caster_ranks.py` | Mage |

`tools/caster_bench.go` produit les références, `tests/casters.py` compare, `tests/mage.py` contrôle les règles.

## Ce qui est simulé

- **Les listes de priorités** de WoWSims, une par façon de jouer. Elles suivent les talents, ou le choix du joueur dans l’Atelier. Chaque talent compte pour ce qu’il apporte à une liste, environ un point pour un pour cent de dégâts (`carried`, `MageCombat.lua`), et la liste qui en a le plus est jouée : ni la ressemblance avec un modèle, ni le nombre de points d’un arbre ne disent si Éclair de givre ou le Feu a été nourri. La durée du combat, la mana que donne le groupe et le nombre d’ennemis pèsent aussi. Sans Déflagration des Arcanes, celle des Arcanes finit par Éclair de givre, et celle d’Arcanes et Feu lance Brûlure : l’Atelier les nomme ainsi, et le parchemin comme la valeur des pièces suivent l’école qui frappe. Chaque habitude se coupe à part : Brûlure, Trait de feu, Déflagration des Arcanes, Présence spirituelle, Cône de froid, Javelot de glace, Barrière de glace, Blizzard, Choc de flammes, Évocation, gemmes. Le dernier rang de trois sorts vient d’un livre : le client dit s’il est appris.
- **Le temps** : incantation, recharge globale d’une seconde au moins, hâte arrondie à la milliseconde, distance de vol, temps de réaction du joueur, file d’attente des sorts.
- **Les dégâts** : part de la puissance, écart autour de la moyenne, critiques, ratés (17 % sur un boss, 4 à 6 % en dessous), pénétration, Malédiction des éléments.
- **Le mana** : Esprit et règle des cinq secondes, Armure du mage, Méditation des arcanes, Évocation, quatre gemmes, potions, runes, Totem de vague de mana, Innervation, Jugement de sagesse, Maître des éléments, Idées claires.
- **Le Feu** : Enflammer qui se cumule, cinq cumuls de Brûlure, Puissance du feu, Combustion, Explosion pyrotechnique renforcée, brûlures des trois grands sorts.
- **Le Givre** : Froid hivernal pris par Cône de froid, Doigts de givre, Fracasser, Morsure de givre, Javelot de glace, Barrière de glace, Morsure de glace.
- **Les Arcanes** : charges de Déflagration, Barrage de projectiles, Pouvoir des Arcanes, Présence spirituelle, Courroux des Arcanes.
- **Les pièces** : 13 effets qui se déclenchent, 29 pièces à activer, 4 enchantements d’arme, 21 ensembles de statistiques et 6 bonus d’ensemble qui changent le combat. Les peuples que le Mage peut jouer, avec leurs pouvoirs : six sont comparés à WoWSims.
- **La préparation** : la fiche du niveau 60 et le bouton « Raid complet » mettent les améliorations, les boissons, l’huile et le parchemin de la page de WoWSims, un parchemin par façon de jouer.
- **Plusieurs cibles**, à partir de trois ennemis. Le Givre lance Blizzard, et Cône de froid sur tous, comme WoWSims. Les listes de la page ne frappent qu’une cible pour les quatre autres façons de jouer : DeltaSim y ajoute Choc de flammes, dès qu’il retombe sur un sol qui ne brûle plus. Un coup et quatre brûlures sur chacun, un Enflammer par ennemi. Le coup touche ou se résiste en entier, comme Éclair de givre ; Révélation ne vaut que pour lui. Une habitude l’enlève.

## Écarts mesurés

Façon par façon, dans [VALIDATION.md](../VALIDATION.md#mage) : moins de 0,2 % en moyenne à une cible, 0,6 % au pire. 1 000 combats de DeltaSim par cas, 4 000 de WoWSims. Les statistiques de la fiche sont égales au dernier chiffre sur les 254 cas.

- **Une pièce changée** (un bijou, un bâton, un enchantement ou un ensemble entier à la place d’une pièce de la tenue pré-raid) : 70 cas, 0,7 DPS d’erreur en moyenne, 3,0 au plus. Les 68 qui valent au moins 2 DPS vont dans le même sens dans les deux moteurs.
- **Des talents que personne ne conseille.** 1 481 Mages ont joué les cinq listes, 180 secondes contre un ennemi. Le tableau dit ce que la liste choisie laisse à la meilleure des cinq, en moyenne puis au pire. La règle d’avant regardait les points d’un arbre : un Mage Givre de 20/0/31 avec Barrière de glace jouait le Feu, 466 DPS au lieu de 655, et la page Givre sans Éclair de givre amélioré perdait 41 %.

| Mages | Nombre | Avant | Maintenant |
| --- | ---: | ---: | ---: |
| Un modèle auquel il manque un à trois talents | 321 | 2,5 %, 42 % | 0,2 %, 6 % |
| Deux arbres ordinaires, de 31/20 à 26/25 | 580 | 1,6 %, 33 % | 0,5 %, 13 % |
| Talents tirés au hasard | 580 | 1,9 %, 27 % | 1,0 %, 14 % |

- **Le combat compte aussi.** Une liste chère, Déflagration des Arcanes en tête, tient tant que la mana suit. Elle demande 160 points par seconde ; il en a 12 000 à lui, et un groupe lui en rend 73 par seconde. La règle mesure la part du combat qu’il ne peut pas payer, et ce qui manque au combat pour durer une minute. En trois minutes avec un raid, rien n’a changé. La durée lue est celle du combat demandé, jamais celle qui est tirée autour, à cinq secondes près : les deux tenues d’une comparaison jouent la même liste. Le tableau vient de 315 autres Mages, que la règle n’a pas servis à régler.

| Combat | Avant | Maintenant |
| --- | ---: | ---: |
| 15 secondes | 3,5 %, 22 % | 0,8 %, 16 % |
| 30 secondes | 2,0 %, 18 % | 0,5 %, 13 % |
| 45 secondes | 1,6 %, 15 % | 0,5 %, 14 % |
| 120 secondes | 0,9 %, 10 % | 0,9 %, 11 % |
| 180 secondes | 0,6 %, 13 % | 0,6 %, 13 % |
| 300 secondes | 2,5 %, 30 % | 1,5 %, 18 % |
| 180 secondes, seul | 5,6 %, 45 % | 1,1 %, 23 % |
| 300 secondes, seul | 7,0 %, 44 % | 1,4 %, 24 % |

- **Contre plusieurs ennemis**, Blizzard les frappe tous, et sa mana ne suit pas la même pente. Chaque ennemi après le troisième, jusqu’au cinquième, donne huit points au Givre. À partir de trois, qui joue le Givre en trois minutes le garde dans un combat court. Sur 165 autres Mages : 1,6 % puis 1,2 % contre trois ennemis en 45 secondes, 3,0 % puis 1,1 % contre cinq, 6,9 % puis 1,9 % contre cinq en 180 secondes et seul. En 180 secondes avec un raid, 1,1 % puis 1,2 % contre quatre.
- **WoWSims le confirme** sur la page Givrefeu, qui joue maintenant la liste de Feu dans un combat court, avec sa tenue d’avant les raids : Solo, 679 puis 760 DPS ; ouverture d’un raid, 704 puis 733 ; Donjon, 759 puis 788. Avec sa tenue de raid, 11, 4 et 3 % de plus. Sans Enflammer, seule pendant 300 secondes, elle fait 310 DPS avec la liste de Givre et 246 avec la sienne.
- **Ce qu’elle laisse encore** : la page Arcanes et Feu ferait 6 à 7 % de plus avec la liste de Feu contre trois ennemis en 15 secondes, et quelques Mages aux talents tirés au hasard y perdent 10 à 20 %. « Régler ma façon de jouer » essaie toutes les listes. `python tests/lists.py MAGE` refait le contrôle sur 186 arbres, en 180 et en 45 secondes.
- **La recherche de la meilleure tenue**, partie d’une tenue de donjon et ouverte à tout le jeu : 887 DPS contre 885 pour la tenue de raid de WoWSims en Arcanes, 1 015 contre 1 018 en Feu, 929 contre 925 en Givre. Sans enchantement, sur 1 500 combats, et sans honneur, réputations ni jetons, dont se sert celle de WoWSims.

Pour refaire ces nombres : `python tests/combat_check.py --casters --save`, puis `multi_check.py` et `varied_check.py` avec les mêmes mots. `RS_DETAILS=all` montre le premier technique par technique.

## Règles à ne pas reperdre

Chacune a été trouvée dans le code Go ou dans ses traces, après un écart. `tests/mage.py` en vérifie trente, chacune sur un combat joué événement par événement.

- **Un tirage par sort** : les ratés en bas, les critiques en haut. Un second tirage donne l’écart de la base et celui de la part de puissance, ensemble. Les sorts qui font autre chose que des dégâts (Éclair de givre, Cône de froid, Courroux des Arcanes, Givrefeu) ratent un peu moins avec de la pénétration.
- **Barrage de projectiles** se tire à la fin de l’incantation, que le sort touche ou non. Il donne des projectiles toutes les demi-secondes et garde Idées claires.
- **Enflammer** ajoute ce qui restait à brûler et recommence. Contre un boss de raid, il brûle 8,4 % de moins que le talent ne le dit ([pourquoi](CLASSES.md#ce-qui-est-fait-dun-coup)). Un tour de brûlure dû à l’instant même d’une nouvelle application compte encore.
- **Maître des éléments** rembourse une fois par instant, même si deux critiques tombent ensemble.
- **Une recharge** se termine un milliardième de seconde après l’heure prévue pour un sort qui l’attendait. Ce détail décide si un second sort passe avant.
- **Révélation** se déclenche sur un coup simple, jamais sur un critique, une fois par sort, et part avec le sort suivant. Projectiles des Arcanes la garde jusqu’à un critique ou jusqu’à la fin. Chaque seconde de Blizzard est un sort de plus : elle peut la déclencher, sur le premier ennemi touché, et la suivante est alors critique sur tous.
- **Morsure de givre** se tire aussi à chaque seconde de Blizzard, quand Blizzard amélioré ralentit : une fois par ennemi (`sim/mage/talents_frost.go`).
- **Givrefeu, six pièces** : 200 dégâts que rien du Mage ne multiplie, seulement ce que subit la cible.
- **Legwraps of Gathering Flame** : leurs 15 points de dégâts des sorts comptent deux fois pour qui ne marche pas, du début à la fin du combat. De même pour les quatre autres classes qui lancent des sorts.
- **Énigme, cinq pièces** : 5 % de toucher par sort raté, quatre fois.
- **Charges des Arcanes** : la puissance vient de l’Intelligence du moment. Un bijou qui la baisse baisse aussi les charges déjà gagnées.
- **Brûlures** : Explosion pyrotechnique et Givrefeu prennent la pénétration, Boule de feu non. Elles peuvent être critiques, Enflammer non.
- **Élixirs et parchemins** : le plus fort compte par statistique, et l’Intelligence des arcanes ou la Prière d’esprit les couvrent.
- **La marque de Blackhand’s Breadth** n’est que sur la première cible, pour toutes les classes à sorts : les autres ennemis d’un sort de zone et leurs dégâts sur la durée n’en profitent pas (`marked`, `CasterEngine.lua`).
- **Deux bijoux d’un même temps de recharge** : WoWSims suit l’ordre des emplacements, DeltaSim le meilleur ordre (`UseOrder.lua`). Les comparaisons suivent les emplacements.

## Limites

- Personne ne bouge et rien n’interrompt un sort. Au niveau 60, la baguette n’est jamais utilisée, comme dans les listes de WoWSims.
- **Vague explosive, Explosion des arcanes et Nova de givre** ne sont dans aucune liste : elles demandent d’être au contact.
- La cible n’a aucune résistance propre, comme celle de WoWSims : un boss qui résiste au feu n’est pas connu. Le gain de la pénétration vaut sa moyenne au lieu d’être tiré.
- « Un effet n’est pas compté » s’affiche pour : Fire Ruby, Glacial Spike, Major Recombobulator, Skum’s Bucket, Six Demon Bag, Electromagnetic Gigaflux Reactivator, Mirage Mirror, Mysticbloom Seed, Chained Essence of Eranikus, Everlook Pathcarver, Everlook Delivery Bot, Scented Runewood Brooch, Farraki Kris, Spire of Hakkar, Cookie’s Stirring Rod, Zum’rah’s Vexing Cane, Blade of Necromancy, les pièces qui invoquent, et trois bonus d’ensemble (2133 à 4 pièces, 2134 à 4 et 5). Une invocation compte si le joueur entre ses dégâts.
- D’autres effets sont ignorés sans avertissement, car ils ne changent aucun sort dans un combat : la liste `S.idle` de `Casters.lua` dit pourquoi.
- Les améliorations et les ensembles de statistiques viennent d’une mesure faite dans WoWSims, pas de leur texte.

## À mesurer en jeu

WoWSims dit lui-même ne pas être sûr de ces points (`sim/mage`, `sim/core/spell_resistances.go`, « TODO ») :

- ce que vaut un point de pénétration : la constante des résistances au niveau 60, 499, est ajustée sur des journaux ;
- la chance d’Idées claires au début d’un Blizzard, plus faible en jeu que le calcul.

Et, propre à DeltaSim : la distance de départ (20 mètres), le temps de réaction (150 à 350 ms) et le rythme d’un vrai joueur se jugent avec « Mes vrais combats ».

## Avant le niveau 60

**Avec la bêta** ([AVANT-60.md](AVANT-60.md)), chaque sort prend le dernier rang appris, et la liste est celle des vrais Mages de son arbre :

- **Givre** : Éclair de givre, Javelot et Cône à leur moment, Barrière. Trait de feu jusqu’au niveau 30 : la moitié des Mages de Givre le lancent.
- **Feu** : Boule de feu, ou Brûlure avec Brûlure améliorée, Trait de feu, et Explosion pyrotechnique à trois Échauffements.
- **Arcanes** : deux charges, Courroux, Trait de feu. Entre deux, des Projectiles payés : c’est ce que font les vrais Mages, et c’est plus rapide qu’une Boule de feu. Chaque charge ajoute 12 % de l’Intelligence, vérifié sur plus de 14 000 coups réels.

Le DPS d’un combat ne dit pas ce que vaut la mana. En dégâts des sorts, un point vaut, pour le DPS seul puis pour le temps par créature :

| Un point de | Niveau 20 | Niveau 30 | Niveau 50 |
| --- | ---: | ---: | ---: |
| Intelligence, Givre | 0,08 et 0,14 | 0,07 et 0,11 | 0,09 et 0,18 |
| Intelligence, Feu | 0,09 et 0,15 | 0,14 et 0,20 | 0,14 et 0,24 |
| Intelligence, Arcanes | 0,05 et 0,12 | 0,50 et 0,53 | 0,62 et 0,63 |
| Esprit, Givre | 0 et 0,22 | 0 et 0,19 | 0 et 0,81 |
| Esprit, Feu | 0 et 0,27 | 0 et 0,43 | 0 et 0,69 |
| Esprit, Arcanes | 0 et 0,31 | 0 et 0,65 | 0 et 1,17 |

L’Intelligence et l’Esprit gardent donc leur poids à côté du DPS. Des poids qui suivent le niveau ont été essayés : 59 réponses nettes de moins sur 429 échanges, pour 6 petites erreurs évitées.

**Sans la bêta**, aucun combat n’est joué avant le niveau 60, aucun DPS n’est montré : la page compare des statistiques ([PROGRESSION.md](PROGRESSION.md#quelles-pièces-proposer)). Les nombres qui suivent choisissent quelles pièces sont proposées et dans quel ordre (`basis`, dans `Path.lua`).

**Comment ils ont été mesurés.** Un Mage seul tue des monstres de son niveau, l’un après l’autre : quelques sorts, la baguette pour finir, la marche, puis la boisson quand la mana manque. Les sorts, les talents, les monstres, la boisson et la régénération sont ceux de la référence. La mana de base, le critique par point d’Intelligence et la marche avant le niveau 60 sont supposés. Un second calcul le met dans un donjon : 45 secondes de combat sur 65, dix secondes pour boire. On lui ajoute un peu d’une statistique, et on cherche combien de dégâts des sorts auraient fait autant. Ce petit modèle a servi une fois, il n’est pas dans le dépôt.

En dégâts des sorts, seul et en donjon ensemble :

| Un point de | 10 | 20 | 30 | 40 | 50 | 59 | Retenu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Intelligence, Givre et Feu | 0,1 à 0,2 | 0,1 à 0,2 | 0,1 à 0,4 | 0,1 à 0,4 | 0,1 à 0,6 | 0,1 à 0,6 | 0,4 |
| Esprit, Givre et Feu | 0,2 à 0,4 | 0,2 à 0,4 | 0 à 0,5 | 0 à 0,6 | 0 à 0,8 | 0 à 1,2 | 0,4 |
| Intelligence, Arcanes | 0,1 à 0,5 | 0,3 à 0,6 | 0,5 à 0,7 | 0,6 à 0,9 | 0,6 à 1,1 | 0,7 à 1,1 | 0,3, puis 0,5 et 0,6 |
| Esprit, Arcanes | 0,4 à 0,6 | 0,3 | 0,6 à 0,8 | 0,9 à 1,0 | 1,0 à 1,1 | 0,8 à 1,2 | 0,4, puis 0,6 |
| Dégâts de son école | 0,8 à 1 | 0,8 à 1 | 0,8 à 1 | 0,8 à 1 | 0,8 à 1 | 0,9 à 1 | 0,9 |
| 1 dégât/s de la baguette | 4 à 8 | 1 à 5 | 0 à 3 | 0 à 2 | 0 à 1,5 | 0 à 1 | 6, puis 2,5, 1,5 et 1 |

- **La baguette** fait près de la moitié du travail avant le niveau 20 : deux ou trois sorts, puis elle. Ensuite trois ou quatre sorts tuent, et elle ne sert qu’à finir.
- **L’Esprit travaille pendant la marche et la boisson**, et seize fois plus vite pendant Évocation : seul, il vaut deux à six fois l’Intelligence. En donjon, les deux se valent. Un Mage de Givre qui tue des groupes entiers au Blizzard vit de la taille de sa réserve : l’Intelligence y vaut 1,4 à 2,7. Les deux sont donc retenus à égalité, en bas de ce que donne le calcul.
- **Aux Arcanes**, chaque charge de Déflagration des Arcanes change 12 % de l’Intelligence en dégâts des sorts, et Méditation des arcanes garde la moitié de la régénération pendant le combat.
- **Le toucher.** Un sort rate 4 % du temps contre un monstre de son niveau, 6 % deux niveaux au-dessus. Trois points de Précision en rendent 6 : pour le Givre, qui les prend tôt, le toucher ne compte que pour trois dixièmes de la règle commune. **Le critique** compte 1,2 fois pour le Feu, à cause d’Enflammer.
- **Une pièce qui ne donne que de la mana** peut être un but : il passe un cinquième de son temps à boire.
- **Trois voies de talents** pour monter de niveau. Elles commencent par sept points aux Arcanes : la baguette, puis Barrage de projectiles au niveau 16. Un Éclair de givre ou une Boule de feu sur cinq paie alors des projectiles, qui sont tirés deux fois plus vite. Dans ce calcul, le tour d’un Mage de Givre est de 3 à 13 % plus court des niveaux 17 à 45 que sans eux, et il reçoit Javelot de glace au niveau 27 au lieu de 22, la Barrière de glace au 47 au lieu de 42. Ces talents ne disent donc rien de son rôle. [L’ordre est mesuré](PROGRESSION.md#lordre-mesuré) : pour les Arcanes, deux points d’Arcane Subtlety au niveau 17, qui baissent les résistances de la cible (7 % de dégâts à eux deux au niveau 18), et Courroux des Arcanes au 25 ; pour le Feu, Incinération avant Concentration des arcanes.
- **La suite de quêtes de sa classe** donne une baguette de son école. Elle commence au niveau 30, mais demande un livre de la bibliothèque du Monastère écarlate : la baguette est annoncée au 35. Son bâton ou son orbe, « Celestial Power », demande la Sentinelle d’obsidienne d’Uldaman : 39.
- **La couture** a une série de pièces pour chaque école, du niveau 12 au niveau 50. La plupart se lient au tailleur qui les coud : elles ne sont proposées qu’à lui.
- **Vérifié contre une liste faite ailleurs** : l’outil de timesaver.gg nomme une pièce par emplacement, de 10 à 55, avec ses propres poids. Sans aucune pièce portée, la sienne est la première de DeltaSim 45 fois sur cent, parmi les trois premières 67 fois sur cent. Ces poids ressemblent à 0,3 pour l’Intelligence et 0,1 pour l’Esprit : la mana que rend l’Esprit n’y compte pas.

`tests/experts/MAGE.json` garde 40 choix attendus, des niveaux 8 à 53.

## Donner un moteur à un autre lanceur de sorts

1. `tools/caster_bench.go` : ajouter ses destinations à `classes`, puis produire `<classe>_refs.json`, `_varied_`, `_multi_` et `_gear_`.
2. `tools/gear_modules.py` : `engine="caster"` dans `PLAIN`. `CasterProfiles.lua` connaît déjà le personnage nu des cinq classes. Vérifier d’abord les statistiques, avant de regarder les dégâts.
3. Les nombres de la classe, en tête de son propre fichier : `DeltaSimCasters.class={spells=,talents=,auras=}`, comme dans `PriestCombat.lua`. Un sort est une ligne de nombres ; un talent dit quel champ il change. Les pièces et les ensembles qu’elle est seule à porter vont au même endroit.
4. `<Classe>Combat.lua`. Le plus petit fichier possible, quatorze lignes et un seul sort, est dans `tests/mage.py` (`WARLOCK`) : un Démoniste qui ne connaît que Trait de l’ombre se bat, porte ses bijoux et ouvre déjà toutes les pages. Ensuite, sur le modèle de `MageCombat.lua` : `D.fight(c,f,own,k)` décrit les sorts avec `k.spell`, les brûlures avec `k.burn`, les cumuls avec `k.stack`, ce que le personnage porte un temps avec `k.wear`, les pouvoirs avec `k.major`, puis rend une liste de priorités. `D.style`, `D.lists`, `D.habits`, `D.uses`, `D.icon`, `D.cooldowns`, `D.hurts` servent aux pages.
5. `tests/casters.py` : une ligne dans `CLASSES`, et les trois comparaisons suivent. Le nom de la classe s’ajoute aussi au « ? » de la fenêtre (`tools/proof.py`), aux rapports (`tools/package.py`, `tools/status.py`) et à la fiche publique (`docs/curseforge/page.html`, contrôlée par `tests/publish.py`).
6. Une phrase écrite pour quelqu’un qui frappe a une jumelle qui finit par `.caster` dans `Texts.lua` et `TextsEN.lua` : elle la remplace toute seule. Si elle n’est vraie que d’une classe, elle finit par son mot, `.PRIEST`.

Quatre classes ont suivi cette marche, et montrent ce que le Mage n’avait pas :

- le [Prêtre Ombre](PRETRE.md) : des dégâts sur la durée, un canal que l’on coupe ;
- le [Chaman Élémentaire](CHAMAN.md) : des pulsations (`k.pulses`), des copies de sorts (`echo`), les coups d’un totem (`dull`), une potion ou un pouvoir que la liste nomme (`k.take`) ;
- le [Druide Équilibre](DRUIDE.md) : des sorts qui durent sur plusieurs ennemis, sa propre Innervation (`D.innervates`), deux potions côte à côte (`D.thirst`), des pièces qui changent un sort ;
- le [Démoniste](DEMONISTE.md) : un compagnon qui se bat (`D.companion`), des rendez-vous qui reviennent (`k.date`), ce que lit un battement (`k.moment`), ce que la classe ajoute à la fiche (`D.brings`), une vie qu’elle paie et que rien ne compte (`D.toll`).

## Ce qui reste à faire

- `tools/casters.py` n’a jamais tourné : `Casters.lua` est écrit à la main dans la même forme, et `tests/mage.py` compare ses nombres aux lignes de WoWSims. Avant de changer de révision, le finir ou corriger `Casters.lua` là où le test le dit.
- Voir la fenêtre dans le vrai client : noms des techniques, rangs des livres, icônes.
