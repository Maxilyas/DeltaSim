# Le moteur de combat

Comment un combat est joué et mesuré, pourquoi, et ce qui reste incertain. Ici, « avant » veut dire avant la 0.24.0, dont ce moteur date. Les mesures se refont avec `tests/engine.py`.

En bref : deux tenues comparées partagent maintenant leur chance, un combat coûte moins de temps et presque aucune mémoire, et la marge affichée tient même si le nombre est relu plusieurs fois.

## Une chance par décision

Avant, un combat lisait une seule suite de tirages. Dès qu’une pièce ajoutait un coup, tous les tirages suivants se décalaient : les deux combats comparés n’avaient plus rien en commun. L’écart mesuré contenait surtout du hasard.

Chaque décision a maintenant sa propre suite, nommée d’après ce qu’elle décide (`"mh hit"`, `"20007mh mh"`) et jamais d’après son ordre d’arrivée.

- **Générateur.** Lehmer, module 2^35 − 31, multiplicateur 185852 (L’Ecuyer, 1999). Les produits restent sous 2^53 : les nombres de Lua sont exacts.
- **Départ.** Le combat *i* d’une graine donne ses propres départs. Il ne dépend ni des combats précédents ni du découpage entre deux images. Une série interrompue reprend au même point.
- **Un tirage, une décision.** Les coups ratés sont en bas de l’intervalle, les critiques en haut. Un peu plus de toucher ou de critique ne change donc que les coups concernés.
- **Effets.** Ce qui reste du tirage qui a déclenché un effet décide de son résultat. L’écart type d’une différence passe de 11,99 à 11,77 DPS chez le Voleur.
- **Plusieurs cibles.** Les autres cibles ont leurs propres suites. Pour le Voleur, les coups et les poisons sur la cible principale sont les mêmes au dernier chiffre avec une ou plusieurs cibles (`tests/encounter.lua`).

Deux idées ont été mesurées puis abandonnées, faute de gain : consommer les tirages d’un coup raté, et séparer les suites par technique.

### Ce que cela change

Écart type de la différence entre deux tenues, par combat, en DPS. Moyenne quadratique sur 960 comparaisons : armes, bijoux, anneaux, armures, ensembles et enchantements, dans trois combats (45 s sans raid, 180 s en raid, 90 s contre trois cibles).

| | Voleur avant | après | Chasseur avant | après | Paladin avant | après |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Arme | 67,1 | 24,1 | 40,5 | 14,3 | 60,5 | 35,2 |
| Bijou | 67,6 | 8,5 | 38,9 | 9,8 | 57,5 | 10,9 |
| Anneau | 45,9 | 8,7 | 31,5 | 10,6 | 43,0 | 12,3 |
| Armure | 54,9 | 14,2 | 32,9 | 11,7 | 42,2 | 13,9 |
| Ensemble | 55,0 | 14,3 | 38,1 | 13,6 | 42,3 | 14,1 |
| Enchantement | 52,5 | 6,0 | 27,4 | 4,8 | 43,8 | 5,9 |
| **Tout** | **58,5** | **14,3** | **35,4** | **11,2** | **49,7** | **19,3** |

À précision égale, il faut environ 17 fois moins de combats au Voleur, 10 fois moins au Chasseur et 7 fois moins au Paladin. Le gain est le plus faible pour les armes : une autre vitesse déplace tous les coups.

Les moyennes n’ont pas bougé. Sur 54 profils et 300 combats de chaque côté, l’ancien et le nouveau tirage diffèrent de 0,83 erreur type en moyenne quadratique, 1,99 au plus.

## Un combat écrit d’un seul tenant

Le combat d’un profil est préparé une fois, puis rejoué. Son état tient dans des variables locales au lieu de tables. La rotation est générée par `tools/rotation.py`, sans les branches que le profil n’utilise pas.

### Ce que coûte un combat

En millisecondes, selon la façon de jouer : Lua 5.1, une machine au repos, la meilleure de plusieurs mesures le même jour (`tests/engine.py`).

| | 15 s | 45 s | 180 s | 180 s, 4 cibles | Mémoire perdue |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 0,21 à 0,23 | 0,61 à 0,70 | 2,00 à 2,60 | 1,99 à 3,42 | moins de 0,2 Ko |
| Chasseur | 0,18 à 0,21 | 0,44 à 0,87 | 1,29 à 1,83 | 1,15 à 1,92 | rien |
| Paladin Vindicte | 0,09 à 0,10 | 0,30 à 0,37 | 1,07 à 1,29 | 1,13 à 1,42 | rien |
| Guerrier Armes, Fureur | 0,15 à 0,23 | 0,41 à 0,65 | 1,51 à 2,40 | 2,17 à 3,13 | moins de 0,2 Ko |
| Mage | 0,10 à 0,18 | 0,27 à 0,58 | 0,75 à 2,04 | 1,38 à 1,98 | moins de 1 Ko |
| Démoniste | 0,14 à 0,20 | 0,36 à 0,51 | 1,34 à 1,79 | 2,15 à 2,76 | rien |
| Prêtre Ombre | 0,10 | 0,24 | 0,86 | 0,86 | rien |
| Prêtre qui soigne (une personne ou cinq) | 0,04 à 0,10 | 0,11 à 0,30 | 0,67 à 1,25 | | rien |
| Chaman Élémentaire | 0,14 | 0,35 à 0,36 | 1,22 à 1,23 | 1,52 à 1,56 | rien |
| Chaman Amélioration | 0,20 | 0,48 | 1,57 | 1,97 | rien |
| Druide Équilibre | 0,11 | 0,32 | 1,14 | 1,55 | moins de 1 Ko |
| Druide Chat | 0,12 à 0,13 | 0,39 à 0,40 | 1,49 à 1,53 | 1,36 à 1,51 | rien |

La ligne du Prêtre qui soigne vient d’une machine occupée, où l’Ombre demandait au même moment 0,11, 0,27 et 0,78 ms.

Ces nombres servent à comparer les classes entre elles : le client du jeu a sa propre vitesse, et l’addon travaille quelques millisecondes par image. Avant la version 0.24, le Voleur demandait deux fois plus de temps et laissait 12 à 25 Ko derrière chaque combat.

La réécriture n’a changé aucun résultat : 500 profils tirés au sort par classe donnaient les mêmes échantillons et les mêmes dégâts par technique, au dernier chiffre, que la version simple du moteur. Des règles ont été corrigées depuis.

En contrepartie, préparer une série coûte plus cher : de 0,1 à 0,4 ms par profil selon la classe, et 70 à 130 Ko. Une série très courte gagne donc moins. Une série qui s’arrête puis repart (6, 24, 60, 200 combats) ne doit pas le payer à chaque fois : les trois dernières finies gardent leur combat préparé (`E.Forget`, `E.Follow`), et une série qui a déjà tous ses combats ne prépare rien. Le détail par technique n’est calculé que si quelqu’un le lit. À la connexion d’un Voleur 60 avec 26 pièces en sac, la mémoire laissée derrière est passée de 61 à 47 Mo.

## Ce que vaut un combat

Une comparaison ne lit qu’un nombre par combat, `samples`. Pour qui fait des dégâts, ce sont ses dégâts par seconde. Un moteur peut en donner un autre par `c.worth(somme, durée)` : c’est ce qu’il faut à un tank. Un soigneur garde le compte ordinaire : [ses sorts soignent](CLASSES.md#les-soins) là où d’autres frappent. Les recherches, les listes et les marges n’ont rien à savoir de plus.

Certaines réponses ne se lisent pas combat par combat. Un tank tient sa vie divisée par ce qu’il prend en une seconde : la moyenne de ces divisions s’envole dès qu’un combat chanceux ne lui prend presque rien. `c.settle(samples, beside, n)` est alors appelé une fois tous les combats joués, et récrit `samples` depuis ce que chaque combat a gardé. Pour un tank ([les coups du boss](CLASSES.md#les-coups-du-boss)), chaque combat y prend sa place sur une droite autour de la moyenne : leur moyenne est le nombre affiché, et deux tenues se comparent toujours combat par combat. Une série reprise repart des nombres bruts, donc donne le même résultat.

Ce qu’il veut montrer à côté va dans `c.beside`, une table de nombres que chaque combat remplit, toujours avec les mêmes noms : la menace ou les dégâts reçus, par exemple. `E.Run` rend `beside[nom].mean` et `beside[nom].samples`, rangés comme `samples` : deux séries se comparent donc de la même façon, avec `S.pairedDiff`.

## Une marge qui résiste aux relectures

Une comparaison est relue à mesure que ses combats arrivent. L’ancienne règle (1,96 erreur type à chaque lecture), appliquée au moteur actuel, déclare différentes deux pièces strictement égales **27 % du temps** en six lectures, de 12 à 1 000 combats, et jusqu’à 56 % pour certaines pièces.

`S.pairedDiff` réunit deux raisons de douter :

1. chaque lecture se fait à 99 %, avec la loi de Student (99,5 % quand la meilleure de deux places est gardée) ;
2. une réserve d’un combat et demi. Deux combats appariés sont souvent presque identiques, puis l’un d’eux tourne tout autrement. Une série courte peut ne pas avoir encore rencontré celui-là.

Part de fausses annonces entre deux pièces égales, sur l’ensemble des lectures :

| Lectures | Voleur | Chasseur (deux profils) | Paladin | Pire pièce |
| --- | ---: | ---: | ---: | ---: |
| Infobulle : 12, 24, 60, 200, 600 | 3,2 % | 3,5 et 2,3 % | 2,9 % | 6,5 % |
| Atelier : 6, 24, 200 | 1,6 % | 1,8 et 1,1 % | 1,5 % | 4,1 % |
| Objectifs et tenues : 60, 200 | 1,7 % | 1,8 et 1,3 % | 1,6 % | 3,7 % |

La limite visée de 5 % est tenue en moyenne, pas pour chaque pièce : quelques-unes la dépassent sur l’infobulle. La pire connue, Burst of Knowledge chez un Mage Arcanes qui se bat seul 45 secondes, atteint 10 % : neuf combats sur dix elle ne change presque rien, puis elle rapporte beaucoup, et douze combats peuvent n’en rien voir.

**Un doute de l’Atelier s’arrête à soixante combats quand l’écart dépasse sa marge d’un quart.** Sinon il va jusqu’à 200, et personne ne voit ce nombre intermédiaire. Mesuré sur un profil par classe : les fausses annonces passent de 1,9 à 2,0 % pour le Voleur et de 1,2 à 1,3 % pour le Mage, l’épaisseur du trait, et une ligne demande 20 et 14 % de combats en moins. S’arrêter dès que l’écart dépasse sa marge en épargnerait davantage (27 et 22 %), mais les ferait monter à 2,6 et 1,5 %.

**Et contre de vraies différences.** 272 remplacements de six classes, combat de 45 s en solo, chaque réponse relue sur 4 800 autres combats : elle est fausse quand elle dit « mieux » ou « moins bien » et qu’ils disent l’inverse ou rien.

| | Réponses | Fausses, avant ces arrêts | Fausses, avec eux | Combats en moins |
| --- | ---: | ---: | ---: | ---: |
| Sacs : 24, sinon 60 | 10 880 | 4 | 4 | 23 % |
| Atelier : 24, 60 de loin, sinon 200 | 3 264 | 5 | 5 | 17 % |

Aucune n’est dans le mauvais sens : ce sont des écarts que 4 800 combats ne départagent pas.

**Une réserve plus grande pour les classes qui lancent des sorts** : deux combats et demi (`reserve`, `CasterProfiles.lua`). Leurs coups sont rares et lourds, et un sort qui ne rate plus déplace toute la suite du combat. Avec un combat et demi, quelques pièces étaient annoncées à tort jusqu’à 14 fois sur cent pour le Démoniste, 12 pour le Mage et le Prêtre, 9 pour le Druide. Avec deux et demi, aucune ne dépasse 8 fois sur cent, et la moyenne va de 2 à 3.

**Cinq combats pour un soigneur** (`Healers.lua`). Ses combats se ressemblent tant qu’un seul soin de plus avant la fin compte davantage que tout ce qui les sépare : 50 HPS sur 45 secondes. Avec deux et demi, six pièces sur cent quatre-vingts étaient annoncées à tort plus de 8 fois sur cent, et la pire 10 fois. Avec cinq, la pire est à 7 et la moyenne va de 2 à 3. Ces nombres comptent ses durées [à un cinquième près](CLASSES.md#les-soins) : avec des combats de 45 secondes exactement, la pire montait à 21.

Marge moyenne (quadratique) selon le nombre de combats, en DPS :

| Combats | 8 | 12 | 24 | 40 | 60 | 100 | 200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Voleur, avant, telle qu’affichée | 40,3 | 33,1 | 23,4 | 18,2 | 14,8 | 11,5 | 8,1 |
| Voleur, avant, avec la règle actuelle | 72,4 | 52,8 | 33,7 | 25,2 | 20,2 | 15,4 | 10,8 |
| **Voleur, après** | **20,0** | **14,3** | **8,8** | **6,4** | **5,1** | **3,8** | **2,7** |
| Chasseur, avant, telle qu’affichée | 24,5 | 20,1 | 14,2 | 11,0 | 9,0 | 6,9 | 4,9 |
| Chasseur, avant, avec la règle actuelle | 44,1 | 32,1 | 20,4 | 15,2 | 12,3 | 9,3 | 6,5 |
| **Chasseur, après** | **15,4** | **11,0** | **6,8** | **5,0** | **3,9** | **3,0** | **2,1** |
| Paladin, avant, telle qu’affichée | 34,7 | 28,4 | 20,1 | 15,5 | 12,6 | 9,8 | 6,9 |
| Paladin, avant, avec la règle actuelle | 62,7 | 45,4 | 28,9 | 21,4 | 17,2 | 13,1 | 9,2 |
| **Paladin, après** | **25,6** | **18,4** | **11,6** | **8,5** | **6,8** | **5,2** | **3,6** |

La ligne du milieu est la comparaison juste : la même règle des deux côtés. La ligne « telle qu’affichée » était trop optimiste.

## Le nombre d’un gagnant

La meilleure pièce parmi quarante a souvent eu de la chance pendant les combats qui l’ont choisie. Relire ces combats la flatte. Son nombre vient donc de combats nouveaux (`S.makeSeries(…, fresh)`), pour les Objectifs, la tenue idéale, les finalistes des tenues, [les talents](ATELIER.md#mes-meilleurs-talents) et les habitudes.

| | Avant : choix sur 12 combats | | Après : choix sur 6 combats | |
| --- | ---: | ---: | ---: | ---: |
| | mêmes combats | combats nouveaux | mêmes combats | combats nouveaux |
| Voleur | +3,63 DPS | +0,10 | +0,48 | −0,07 |
| Chasseur | +2,23 | −0,19 | +0,44 | 0,00 |
| Paladin | +3,16 | −0,51 | +0,81 | 0,00 |

Mesure sur un profil par classe, 45 s sans raid, nombre lu sur 60 combats.

## Longueur des séries

| Usage | Avant | Maintenant |
| --- | --- | --- |
| Infobulle et sacs, première réponse | 12, 24 puis 60 | 12, 24 puis 60 |
| Infobulle, écart net dès 24 combats | plus de 45 DPS et 4 marges | plus d’une marge et demie, et l’emplacement connu : les sacs s’arrêtent là, le nombre va jusqu’à 60 sous la souris |
| Infobulle, prolongée | 200 si l’écart est sous 2 marges, puis 1 000 | 200 si l’écart est sous 1,5 marge, puis 600 |
| Atelier | 12, 60, 200 | 6, 24, 200, ou 60 quand ils suffisent de loin |
| Objectifs, premier choix | 8 à 24 pour chaque pièce | une estimation, puis 6 à 48 combats pour ce qu’elle laisse ouvert |
| Objectifs, nombre affiché | 60, puis 200 | 24 combats nouveaux si l’écart dépasse 1,5 marge, sinon 60, puis 200 |
| Tenues, premier tri | 12 (36 en recherche approfondie) | 8 (24) |
| Tenues, les cinq finalistes | 200 | 60, puis 200 pour ceux que le premier ne bat pas nettement |

**Aucune différence en 24 combats n’est pas une égalité.** Un enchantement de 5 d’Agilité donne à un Paladin 0,3 % de coups critiques : 5 à 15 % du temps, vingt-quatre combats n’en voient aucun, et la page écrivait « = » pour un gain de 2 DPS. Si quelque chose que le combat lit sépare les deux profils (`Q.alike`, `Estimate.lua`), l’Atelier va jusqu’à 200 combats, une infobulle aussi. Ce que le combat ne lit pas, 5 de défense pour qui frappe, garde son « = » tout de suite.

**Ce qui accélère l’arme demande plus de combats.** Chaque coup se décale, et la marge vaut trois fois celle d’une statistique : ± 23 DPS après 24 combats, ± 8 après 200. Le contrepoids d’un forgeron, + 14 DPS sur une arme lente en 3 000 combats, était estimé entre − 4 et + 20, et la liste pouvait le laisser au douzième rang sans l’avoir joué. Dans une liste de 48 lignes ou moins, une ligne aussi vague se bat dès qu’elle peut être parmi les douze premières, puis 200 fois si elle peut être parmi les quatre premières : il sort entre le quatrième et le sixième rang, qui est le sien. Les longues listes d’armes n’ont pas cette règle, toutes leurs lignes sont aussi vagues : cinq fois plus de combats pour presque rien. `tests/workshop.py small` garde les deux.

Six combats choisissent maintenant au moins aussi bien que vingt-quatre auparavant. Perte moyenne par rapport à la vraie meilleure pièce, en DPS, pour huit cas :

| | 24 combats, avant | 6 combats, après | 12 combats, après |
| --- | ---: | ---: | ---: |
| Voleur Combat, 45 s / 180 s | 5,62 / 1,71 | 3,72 / 0,11 | 2,09 / 0,01 |
| Chasseur Précision, 45 s / 180 s | 2,12 / 1,69 | 1,32 / 1,67 | 0,86 / 0,77 |
| Chasseur hybride, 45 s / 180 s | 2,24 / 3,40 | 1,34 / 0,68 | 0,87 / 0,25 |
| Paladin, 45 s / 180 s | 1,54 / 2,68 | 0,90 / 1,79 | 0,61 / 1,16 |

**Deux emplacements possibles.** Un bijou qui change les tirages, comme Hand of Justice, donne une marge de 12 à 15 DPS sur 60 combats : la meilleure des deux réponses peut désigner le mauvais emplacement. DeltaSim compare donc aussi les deux emplacements entre eux. Tant que leur écart reste dans leurs deux marges réunies, la série se prolonge, comme ci-dessus.

L’Atelier donne sa couleur au nombre dès 24 combats au lieu de 60. Sur ces huit cas, la première ligne d’une liste est flattée de 1,5 DPS en moyenne et de 4,3 au plus, contre 3,8 et 6,6 avant. La pièce choisie perd 0,5 DPS sur la meilleure, contre 1,3.

## Des combats courts et une durée qui varie

Les boutons Solo et Donjon jouent 15 et 45 secondes, à 5 près. Jusqu’à la 0.32, leur durée était exacte, et le dernier instant décidait : en quinze secondes pile, une arme de 3,6 s place un coup de plus qu’une arme de 3,2 s. Pour un Paladin en Solo, l’écart affiché entre deux armes se trompait de 3,1 % en moyenne et de 8,2 % au pire ; pour un Guerrier Armes, de 2,6 et 6,0 %, puis de 0,8 et 2,5 % en Donjon. Un réglage resté sur une de ces durées exactes passe à 5 secondes près, une seule fois (`d.lengths`, `UI.lua`). Le joueur peut toujours en choisir une.

`python tests/short.py` compare chaque build publié de chaque classe à 20 000 combats de WoWSims, en Solo, en Donjon et dans les trente premières secondes d’un raid : 204 combats. Un combat court montre ce qu’un long cache.

- **Seul, le monstre fait face.** En Solo, il pare, il bloque un point et il frappe toutes les deux secondes. Jusqu’à la 0.32, DeltaSim plaçait tout le monde dans son dos : un Voleur à l’Attaque sournoise y était surestimé de 14 à 15 %, à l’Hémorragie de 7 à 9 %, un Guerrier Armes sous-estimé de 3 à 11 %, faute de rage et de parades. En Donjon et en Raid, un autre tient la cible. La salle Adversaire laisse choisir. Un Chasseur laisse son familier devant : c’est lui qui est paré et bloqué, et le Chasseur y perd de 0,5 à 1,4 % en Solo. Sans familier, la créature le regarde : s’il frappe entre deux tirs, il y perd 1,9 %, et s’il ne fait que tirer, rien.
- **Un bijou qui ne donne que du toucher** ne sert à rien contre une créature de son niveau, que plus aucun sort ne rate. Un lanceur de sorts active alors l’autre bijou de la même famille : le Prêtre Ombre passe de -3,0 à -0,1 % de WoWSims.
- **Rien ne se décide au tout dernier instant** : ce qui serait choisi là part hors du combat (`sim/core/spell_queueing.go`). Le Chasseur y gagnait un Tir des arcanes, 5 % en quinze secondes.

## Deux bijoux à activer

Deux bijoux d’une même famille ne s’activent pas ensemble : le premier bloque l’autre pendant 10 à 30 secondes. WoWSims active d’abord celui de l’emplacement 1. Un joueur active d’abord le plus utile, et l’emplacement n’a alors aucune importance. DeltaSim s’écarte ici volontairement de sa référence.

`tools/use_order.py` mesure ce que perd chaque bijou quand son premier usage attend 20 secondes, avec les mêmes combats des deux côtés, sur les profils pré-raid de la classe. Le plus pénalisé passe en premier. Certains gagnent au contraire à attendre, surtout chez le Paladin : ils passent en dernier. Une valeur n’est retenue que si elle dépasse deux fois sa marge et si aucun profil ne la contredit. Les valeurs sont dans `DeltaSim/UseOrder.lua`, de 0,3 à 5,8 DPS, et les mesures dans [`tests/use_order.json`](../tests/use_order.json).

Un seul bijou à activer, ou deux recharges séparées : rien ne change. C’est le cas des profils comparés à WoWSims, sauf ceux des lanceurs de sorts : leur comparaison suit donc l’ordre des emplacements. `python tests/use_order.py` contrôle l’ordre.

## L’estimation

Faire combattre chaque pièce coûte cher : 6 606 combats pour les Objectifs d’un Voleur en raid. L’équipement porté n’y comptait que pour 132 : le rejouer moins souvent n’aurait rien changé. `Estimate.lua` donne donc un nombre à chaque pièce avant ses combats, et les combats vont là où ce nombre ne suffit pas.

**Un pas.** Le profil porté avec un seul changement : 100 points de puissance d’attaque, 1 ou 3 % de toucher, une arme plus lente à dégâts par seconde égaux, un effet de plus. Il joue contre le profil porté avec la même chance. Six combats de raid suffisent, vingt-quatre combats courts, et un tiers pour un effet, parce que le reste du combat ne bouge pas. Le toucher d’un lanceur de sorts en demande trois fois plus : un sort sur cent qui touche ou non ne se voit qu’une douzaine de fois en quarante-huit combats.

**Une pièce** devient une somme de pas : la différence entre deux profils déjà construits. Les plafonds, les ensembles, les talents et les améliorations y sont donc comptés comme en combat. Un effet perdu avec la pièce portée est mesuré une fois pour toutes ses remplaçantes. Passer d’une à deux mains est un pas aussi, un par type d’arme. Ce qui monte les deux critiques d’un Chasseur est un seul pas : son familier prend le plus grand des deux, et le compterait deux fois.

**Ce qui ne s’additionne pas** n’a pas d’estimation : d’autres talents, d’autres habitudes, une amélioration d’arme qui frappe. Ces profils combattent. Un nombre du profil que le fichier ne connaît pas n’est pas ignoré : il est mesuré tel quel. La pénétration des sorts aussi, quand elle passe la ligne sous laquelle elle ne rend rien (1 % des résistances, 5 points).

**L’erreur.** L’estimation porte deux erreurs types de ses pas, une réserve de 0,5 DPS et de 6 % de la somme, et une part du DPS quand le rythme de l’arme change : 1,2 % pour le Voleur, 2 % pour le Guerrier, 2,5 % pour le Chasseur, le Paladin et le Chaman Amélioration, le double pour un changement de prise. L’arme qu’un Chasseur ne porte que pour ses statistiques n’a pas cette part : elle ne frappe pas. L’estimation s’écrit en gris, avec « ≈ ». Elle classe et elle annonce. Elle n’est jamais un verdict.

Quarante pièces du catalogue tirées au sort par classe, combat de raid de 45 secondes, contre 200 combats (`tests/estimate.py`) :

| | Écart moyen de l’estimation | Ce que valent ces pièces | Dans les marges |
| --- | ---: | ---: | ---: |
| Voleur | 0,26 % du DPS | 4,0 % | 40 sur 40 |
| Chasseur | 0,11 % du DPS | 2,0 % | 40 sur 40 |
| Paladin | 1,00 % du DPS | 4,3 % | 37 sur 40 |
| Mage | 0,08 % du DPS | 2,3 % | 40 sur 40 |
| Prêtre Ombre | 0,11 % du DPS | 2,8 % | 37 sur 40 |
| Chaman Élémentaire | 0,10 % du DPS | 3,8 % | 40 sur 40 |
| Chaman Amélioration | 0,21 % du DPS | 2,0 % | 40 sur 40 |
| Druide Équilibre | 0,17 % du DPS | 4,4 % | 40 sur 40 |
| Druide Chat | 0,16 % du DPS | 2,7 % | 40 sur 40 |
| Guerrier | 0,82 % du DPS | 4,9 % | 39 sur 40 |

Chez le Paladin, presque tout l’écart vient de trois armes à une main contre son arme à deux mains : l’estimation dit 248 à 326 DPS de moins, les combats 195 à 226. Elle se trompe sur la taille d’une perte, pas sur la réponse.

### Ce que la recherche y perd

Une pièce que l’estimation laisse loin derrière est écartée sans combat. Pour mesurer la perte, chaque candidate a joué 120 combats dans 42 cas : quatorze personnages de cinq classes, en solo, en donjon et en raid. La recherche est comparée à ce classement complet.

| | Cas | Perte sur la meilleure pièce d’un lieu | Au pire | Perte sur les trois meilleures d’un emplacement | Combats en raid |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 12 | 0,05 % | 0,7 % | 0,03 % | 907 à 1 648 |
| Chasseur | 9 | 0,03 % | 0,6 % | 0,04 % | 1 362 à 1 840 |
| Paladin | 6 | 0,15 % | 2,3 % | 0,10 % | 1 970 à 2 298 |
| Mage | 6 | 0,10 % | 0,8 % | 0,03 % | 1 184 à 1 382 |
| Guerrier | 9 | 0,20 % | 1,7 % | 0,13 % | 1 336 à 3 352 |

Les pertes sont en part du DPS. Le lieu conseillé suit la même règle qu’avant sur ces nombres. Une fois sur 42, la recherche n’a rien conseillé alors qu’un lieu apportait 2,7 DPS à un Voleur déjà équipé pour les raids.

Deux pièces à moins de 0,2 % l’une de l’autre sont tenues pour égales : les départager demandait jusqu’à un tiers de combats en plus, sans rien changer aux pertes.

Pour le même Voleur, de la page ouverte à froid jusqu’à la fin :

| | Avant | Carte dessinée | Carte finie | Tout, lieux hors de la carte compris |
| --- | ---: | ---: | ---: | ---: |
| Solo, 45 s | 8 652 combats | 1 496 | 3 026 | 3 548 |
| Donjon, 90 s | 6 126 | 1 496 | 2 588 | 2 996 |
| Raid, 180 s | 6 606 | 372 | 1 293 | 1 708 |

## Le total de la tenue portée

`Worth.lua` tient un seul nombre : le DPS de l’équipement porté dans le combat choisi, jamais celui d’un essai. `S.worth()` le rend avec sa marge, son nombre de combats et `rough` tant qu’il bouge.

- **Il revient tout de suite.** Les quatre derniers nombres sont gardés d’une session à l’autre, chacun avec son profil et son combat. Un autre profil n’en reçoit aucun. Une nouvelle version les oublie.
- **Il arrive par étapes** : 12, 24, 60, puis 200 combats. Les 60 premiers passent avant les sacs et les Objectifs.
- **Il travaille fenêtre fermée.** Hors combat, quatre secondes après la connexion ou dès que l’équipement change, à 2 ms par image. Viennent ensuite les pièces des sacs, au rythme de la fenêtre tant qu’un sac est ouvert, puis les Objectifs. Un combat dans le jeu arrête tout. Le réglage « Chercher où trouver mieux » le coupe.
- **Le total de la fenêtre repart de ces combats** et rend les siens. Les huit derniers totaux finis ont leur propre mémoire : les recherches ne les chassent plus, et changer de page ne relance rien.

- **Puis ce que le personnage peut faire sans nouvelle pièce** (`Tips.lua`), en tout dernier : les quatre paires de poisons face à celle qui est vraiment sur les lames, les deux armes échangées, et pour chaque pièce sans enchantement ceux que liste l’Atelier. Un premier regard en 24 combats, un second en 60 pour ce qui pourrait être le meilleur, puis 200 pour le meilleur de chaque question, tant qu’il peut être un gain. Les meilleurs enchantements combattent enfin ensemble : leurs gains ne s’ajoutent pas. Une pièce qu’aucun n’améliore n’est pas citée. Les deux côtés partagent leur hasard. Rien n’est dit avant que le gain dépasse sa marge. Les réponses sont gardées avec le total. Les poisons d’une fiche restent ceux d’un raid préparé : seul ce conseil lit ceux du jeu, et il se tait quand il n’y en a aucun.

Un total que personne n’a demandé par un clic passe avant les listes pendant deux secondes et demie au plus, assez pour deux cents combats sur la plupart des ordinateurs. Ensuite il laisse passer les autres entre deux combats, puis reprend (`AHEAD`, dans `UI.lua`). Un calcul demandé par le joueur garde le moteur jusqu’au bout.

## Écart avec WoWSims

L’écart de chaque classe est dans [VALIDATION.md](../VALIDATION.md#en-bref), cas par cas, et le petit « ? » de la fenêtre le dit au joueur (`DeltaSim/Proof.lua`). Les règles, les plus grands écarts et leurs causes sont dans la page de chaque classe.

- **Une graine par cas.** Deux profils joués avec une même graine partagent leur chance. Une seule graine pour tous les cas ferait monter ou descendre tous les écarts ensemble : chaque cas a donc la sienne, tirée de son nom (`luck`, dans `tests/check.py`). Les bancs de WoWSims, eux, jouent tous leurs cas avec une seule : la moyenne de cinquante cas garde sa chance, et un seul cas de 40 000 combats tranche mieux ([un exemple](DRUIDE.md#ses-écarts)).
- **Le hasard pèse encore dans ces nombres.** Avec 1 000 combats de chaque côté, il explique à lui seul 0,1 à 0,4 % d’écart selon la classe. Pour savoir si un écart est vrai, rejouer le cas avec dix fois plus de combats des deux côtés et trois graines.
- **Un écart se cherche technique par technique** : d’abord le nombre de lancers, puis l’instant de chacun, puis les dégâts d’un lancer. Une règle juste peut en cacher une fausse : trois erreurs du Chasseur se compensaient ([ses règles](VOLEUR-CHASSEUR-PALADIN.md#règles-à-ne-pas-reperdre)).

## De vrais raids

WoWSims dit si les règles sont bien recopiées. De vrais combats disent si le nombre ressemble à ce que fait un joueur : 1 116 combats de raid de décembre 2026, lus dans les rapports publics de Warcraft Logs, puis rejoués avec la tenue, les talents, les améliorations et la durée de chaque joueur (`tools/raids.py`).

- **Deux boss seulement**, Ancient of Decay et Chillhowl : une seule cible, et rien qui change la cadence du joueur. Well of Sorrow se bat seul aussi, mais double les coups de ses adversaires : 78 joueurs sur 100 y dépassent la simulation, 4 sur 100 chez les deux autres. Il est laissé de côté, ici comme à l’écran.
- **Aucun bonus du monde.** Rallying Cry, Might of Stormwind et les autres ne font rien dans une instance de raid : aucun des 1 291 joueurs lus n’en portait un au départ, et la cadence des coups blancs n’y montre aucune hâte. Ces nombres n’en dépendent donc pas, à l’inverse de ceux [d’avant le niveau 60](AVANT-60.md#contre-de-vrais-combats).
- **La fiche est juste.** Chez sept joueurs sur dix, la Force, l’Agilité, l’Intelligence et l’Esprit tombent au point près. Beaucoup des autres portent une pièce à suffixe, un plat ou un totem que le rapport ne nomme pas.
- **Les coups sont justes.** Sur 94 techniques et 100 000 coups directs, la moitié tombe à moins de 4 % du jeu, neuf sur dix à moins de 13 %. Les plus grands écarts viennent des familiers du Chasseur, et de coups que le joueur donne autrement : une Éviscération à un point de combo, par exemple.
- **La cadence fait l’écart.** Avec ce qu’il avait sur lui, le joueur du milieu fait 0,78 fois le DPS simulé : il lance moins souvent, s’écarte, hésite. L’écart change avec le rôle, de 0,61 en Givre à 0,86 en Affliction.
- **Face au DPS affiché en raid**, qui suppose toute la préparation, le milieu descend entre 0,53 et 0,78 selon le rôle.

L’addon s’en sert de deux façons (`B.raid`, `B.raiders` et `B.lone`, dans `Beta.lua`), pour les 21 rôles qui ont au moins 20 combats :

- **Mes vrais combats** place le joueur parmi les vrais, avec la barre verte de [la bêta](AVANT-60.md) : sur ces deux boss, une seule cible, et un combat d’une minute au moins pour la phrase. Les autres boss gardent la seule simulation.
- **Le DPS de raid** porte une phrase : entre quels nombres se tient la moitié des vrais joueurs du même rôle, ramenés à l’équipement de celui qui lit.

### Les tanks

Un tank est jugé sur ce qu’il encaisse. C’est donc ce qui a été relu, coup par coup : 41 938 coups de treize boss, dans 706 combats de décembre 2026 (`tools/raid_tanks.py`). Un rapport dit ce que devient chaque coup, l’armure du tank à cet instant et ce qu’il a sur lui.

- **La table des coups est juste.** Sur cent coups de onze boss, 31 075 en tout :

| | Ratés | Esquivés | Parés | Bloqués | Critiques | Écrasants | Normaux |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| En vrai | 9,3 | 16,8 | 10,4 | 33,7 | 1,0 | 9,6 | 19,2 |
| La table de `Foe.lua` | 8,8 | 17,1 | 10,7 | 34,2 | 1,0 | 9,8 | 18,4 |

- **Les ratés en plus** sont ceux d’Essaim d’insectes : deux points de plus tant qu’il est sur le boss, un quart du temps là où il a été relevé.
- **Ce qui reste d’un coup est exact.** 21 706 coups encaissés : armure, posture, Iron Creed, critique doublé, écrasant une fois et demie. 96 sur cent tombent à moins de 1 % de la formule. Un bouclier retire 77 points à un Guerrier, 76 dans l’addon ; 82 et 79 à un Paladin.
- **Le tout ensemble, techniques comprises**, sur Ancient of Decay, le boss dont l’addon joue les coups. D’un coup, un Ours laisse passer 24,2 %, 24,1 dans nos combats ; un Guerrier 23,2 contre 21,9 ; un Paladin 22,9 contre 20,7.
- **« % survie » range bien les tanks.** Ceux qui doivent laisser passer le moins, d’après l’addon, sont ceux qui laissent passer le moins : du premier au dernier tiers, 20,5, 22,4 et 26,5 % pour les Guerriers, 21,0, 22,8 et 24,7 pour les Paladins, 21,9, 22,9 et 27,9 pour les Ours.
- **Leurs coups sont justes, leur cadence fait l’écart**, comme chez les autres. Une technique fait en vrai 97 à 101 % de ce que dit l’addon. Avec ce qu’il avait sur lui, le tank du milieu fait 0,67 fois les dégâts simulés chez les Guerriers (96 combats), 0,73 chez les Paladins (48), 0,64 chez les Ours (29). Seuls comptent ceux qui ont tenu un des deux boss d’un bout à l’autre.

Deux boss sont à part. L’un fait rater un coup sur cinq à tout le monde. **Ancient of Decay** se fait esquiver 2,6 points de moins que prévu et parer 1,6 de moins, sur 4 785 coups. Un point vient du totem de Grâce aérienne : l’armure du tank montre qu’il en sort souvent. Le reste n’est pas expliqué. C’est à peu près ce qui sépare les Guerriers de nos combats, et la moitié de ce qui en sépare les Paladins : leur Bouclier sacré est levé pour 76 coups sur cent, contre 92 ici. Aucun nombre du moteur n’a été changé pour ce boss.

### Les soigneurs

Un soigneur ne décide pas de ce qu’il y a à soigner. Ce qui a été relu est donc ce que compterait le jeu, soins en trop exclus, à côté de ce que sa mana permettait dans le même combat, avec ce qu’il avait sur lui et un groupe de cinq : 736 combats de décembre 2026, un à sept minutes, dix personnes au moins (`tools/heal_raids.py more`, puis `stand`).

| | Joueurs | Combats | La moitié du milieu, sur ce que la mana permet | Leurs soins tombés sur quelqu’un déjà guéri |
| --- | ---: | ---: | ---: | ---: |
| Druide Restauration | 60 | 176 | 28 à 46 % | 36 à 55 % |
| Chaman Restauration | 67 | 213 | 29 à 47 % | 20 à 40 % |
| Prêtre Sacré | 50 | 144 | 40 à 62 % | 21 à 41 % |
| Prêtre Discipline | 20 | 60 | 42 à 68 % | 15 à 30 % |
| Paladin Sacré | 50 | 143 | 37 à 55 % | 17 à 37 % |

Celui du milieu finit avec un quart de sa mana. L’addon montre les deux colonnes sur un boss de raid (`B.raid`, `heal` ou l’arbre d’un Prêtre), sans jamais classer : [le combat d’un soigneur](CARNET.md#le-combat-dun-soigneur).

### Ce qu’ils ne disent pas

Un rapport tait le plat mangé, le peuple et les totems des voisins. L’outil les déduit des statistiques du joueur. Et ceux qui publient leurs combats jouent peut-être mieux que les autres.

## Vérifier

~~~sh
python tests/engine.py --class ROGUE     # puis les huit autres
python tests/engine.py --class ROGUE --margins
python tests/engine.py --class ROGUE --since HEAD~1   # les combats changés, et l’effet que porte chacun
python tests/estimate.py                 # les estimations, pour les neuf classes
~~~

Sont contrôlés : la qualité des suites et leur indépendance deux à deux, les suites partagées par accident, l’identité au bit près, la reprise d’une série, les fausses annonces, la vitesse et la mémoire. `--save` refait les empreintes de `tests/engine_prints.json` : à n’utiliser que pour un changement voulu du modèle, une fois lu ce que `--since` a trouvé.

**Rien n’est passé sous silence.** `tests/data_check.py` relit la référence : chaque pièce et chaque enchantement auxquels elle donne une règle est compté, ou sa page dit qu’il ne l’est pas. 618 pièces et 35 enchantements y passent, pour les onze moteurs. Une seule pièce manquait, Legwraps of Gathering Flame.

Trois vieux enchantements d’arme (249, 853 et 854) ajoutent 2 ou 6 points à chaque coup et à chaque sort contre les Bêtes ou les Élémentaires, une seule fois même aux deux mains (`M.hunt`, `Profiles.lua`).

## Limites

- Le gain de vitesse n’atteint pas deux dans tous les cas : les combats de 15 secondes et le Chasseur hybride restent parfois en dessous.
- Les vitesses sont mesurées avec Lua 5.1 hors du jeu. Le client WoW n’a pas été essayé.
- **La première ligne d’une liste de l’Atelier reste un peu flattée**, d’environ 1,5 DPS : elle est classée et lue sur les mêmes combats. Lui donner des combats nouveaux, comme aux Objectifs, supprimerait ce biais.
- L’estimation suppose que les différences s’ajoutent. Deux effets qui se renforcent, ou une arme qui change la rotation, s’en écartent. Le Guerrier y perd le plus : sa rage rend chaque combat plus différent du suivant.
- La marge couvre le hasard des combats, pas les erreurs du modèle. L’écart avec WoWSims donne une idée des secondes.
- Un Chasseur à court de mana peut basculer d’une technique à l’autre pour une petite différence. L’alignement l’aide moins.
- Le DPS d’une seule tenue garde sa marge simple à 95 % : elle décrit un nombre lu seul, pas une comparaison.
