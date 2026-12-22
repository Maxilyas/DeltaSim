# Le Voleur, le Chasseur et le Paladin Vindicte

Les trois premières classes dont DeltaSim simule les combats, au niveau 60. Leurs règles viennent de [WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim), à la révision épinglée. Aucun nombre n’a été ajusté pour rapprocher un résultat. Ce qui sert à toutes les classes est dans [MOTEUR.md](MOTEUR.md). Le [Mage](MAGE.md) et le [Guerrier](GUERRIER.md) ont leur page.

| Fichier | Ce qu’il contient |
| --- | --- |
| `Abilities.lua`, `Extras.lua` | Le combat du Voleur, puis les effets rares, les bijoux et les pouvoirs des peuples |
| `Rotation.lua` | Les priorités du Voleur, compilées par `tools/rotation.py` |
| `ManaEngine.lua`, `ManaProfiles.lua` | L’horloge, le mana et les fiches du Chasseur et du Paladin |
| `HunterCombat.lua`, `PaladinCombat.lua` | Leurs techniques et leurs priorités |

Les écarts avec WoWSims sont dans [VALIDATION.md](../VALIDATION.md), cas par cas.

## Règles à ne pas reperdre

Chacune a été trouvée dans le code ou les combats de la référence, après un écart. Le code les commente, avec le fichier qui les justifie. `tests/hunter_melee.py`, `tests/hunter_pets.py` et `tests/paladin_vindicte.py` en rejouent une partie.

**Pour les trois.**

- **Don d’Arthas** ajoute 8 dégâts à un coup physique direct, après ce qui multiplie l’attaquant, avant le critique et l’armure. Rien sur un sort ni sur un saignement.
- **Un saignement ou une brûlure de pièce** peut être critique à chaque battement, sauf trois effets (`E.noTickCrit`).

**Voleur.**

- **Garrot, Rupture et Exposer l’armure**, en se posant, déclenchent le poison et les effets de l’arme, jamais ceux des autres pièces. **Marque de mort** ne déclenche que le Totem Furie-des-vents.
- **Déluge de lames** recopie aussi la frappe de ce totem.
- **Ses poisons** ne déclenchent ni Farraki Kris ni Galgann’s Firehammer, qui attendent un sort lancé.
- **Disparition** se lance quand la recharge globale est prête, après le Garrot que permet Frappe fantomatique. Plus tôt, elle est perdue.

**Chasseur.**

- **Le tir suivant est chronométré avant que le tir en cours touche.** Une hâte qu’il déclenche ne sert qu’aux tirs d’après. Un projectile encore en vol à la fin du combat ne compte pas.
- **Tir rapide** accélère aussi la mêlée, de 40 %.
- **Un piège** s’arme 0,8 à 1,6 seconde après avoir été posé. Ses battements peuvent être critiques.
- **Le style hybride** marche vraiment : tir à 13,19 mètres, coup à 4,99, et le Tir automatique repart une vitesse d’arme après le coup.
- **En mêlée contre cinq cibles ou plus**, Salve passe avant l’approche.
- **Le familier** part de la place du Chasseur, et chaque famille a son départ : le Sanglier charge, le Chien du Magma n’a pas de course.

**Paladin.**

- **Un sort vaut ses points du niveau 60.** Trois infobulles donnent ceux du niveau 65.
- **Le Jugement d’autorité** peut rater, jamais être esquivé. **Marteau de courroux** a une recharge globale d’une seconde.
- **Le Sceau de piété** laisse rouler les effets de l’arme, pas ceux des bijoux, des talents ni du totem.
- **La frappe du totem et une attaque de plus** ne donnent ni ne prennent d’Écho (Courroux descellé).
- **Consécration**, relancée dès qu’elle est prête, garde le dernier battement de la précédente.
- **Les sceaux et les Échos se lisent avec un temps de réaction**, 150 à 350 ms, comme le ferait un joueur.

**À court de mana, une rotation bascule** pour quelques points. Le Paladin à Horion sacré fait 588 DPS avec 10 points de mana en moins au départ, 559 avec 10 en plus (1 000 combats). Avant de conclure sur un écart, décaler `p.mana` de quelques points.

## Où l’écart reste le plus grand

1 000 combats par cas, les séries enregistrées dans `tests/`.

- **Chasseur hybride contre plusieurs cibles** : +1,5 % sur trois, +2,1 % sur cinq et sur huit. La cause n’est pas trouvée.
- **Chasseur en mêlée contre huit cibles** : la seconde Salve part dans 55 % des combats, et dans 11 des 24 lus dans la référence. C’est trop peu pour conclure. La hâte pendant cette canalisation n’a pas été vérifiée.
- **Familiers** : 0,21 % sur le total des dix-neuf familles. Les faucons en meilleure tenue et les attaques de zone des familles n’ont pas été regardés à part.
- **Une pièce changée** : le sens est toujours le bon, l’ampleur moins. Chasseur Précision sans torse, −31 DPS contre −26 ; nouvelle arme en mêlée, +6,5 contre +9,3 ; Paladin à Horion sans bijou, −8,3 contre −6,2.
- **Paladin sans aide de raid**, sur 180 secondes : −0,8 % avec Horion sacré, −0,7 % avec Courroux descellé. Ce dernier, préparé, sur 45 secondes : +1,2 %, un cas sensible au hasard.
- **Voleur à Marque de mort et Débiter, sans raid** : −0,6 et −0,8 %. Il dépense un peu moins d’énergie que la référence.
- **Un petit gain** : Deathbringer en main gauche avec Croisé donne +1,1 ± 0,6 DPS sur 8 000 combats, et −0,3 ± 2,4 dans la référence sur 2 000. Elle ne tranche pas. `python tests/loot_reference.py --offhand` refait la mesure.

## Les effets qui ne sont pas comptés

DeltaSim répond alors « À vérifier », ou « Au moins » quand l’effet ne peut qu’ajouter. Au niveau 60, cela concerne 25 pièces du Voleur, 142 du Chasseur et 199 du Paladin, et quelques enchantements, dont Grand Crusader.

Pour le Voleur, [EFFETS.csv](../EFFETS.csv) passe en revue 391 effets, un par ligne, avec leur état :

| État | Pièces | Ce qui manque |
| --- | ---: | --- |
| Fréquence à renseigner | 10, et Grand Crusader | La référence ne dit pas combien de fois l’effet se déclenche |
| Dégâts à mesurer | 9, qui invoquent une créature | Ses dégâts |
| Non simulé | 6 | La règle elle-même |

**Donner sa mesure.** Dans l’Atelier, salle **Pièces**, l’emplacement demande la fréquence ou les dégâts d’une invocation entière. Sans réponse, l’effet vaut zéro. Avec une réponse, la pièce reste « À vérifier », et l’hypothèse est écrite. Les dégâts d’une créature sont répartis sur sa durée, sans marche ni mort. Celle de Grand Crusader vaut pour les deux armes, chacune avec ses tirages. Aucun taux n’est déduit de Croisé.

**Pour lever une alerte**, il faut des combats réels : les coups de chaque main, les déclenchements et leurs instants, ou les dégâts d’une invocation entière, avec la cible et la durée.

`python tests/c3_reference.py --without` compare quatorze effets à la référence, un par un : leurs dégâts à 4 % ou 0,25 DPS près, le total à 2 %. Fingerbreaker Stamp suppose que le porteur saigne pendant tout le combat.

## Douze effets du Voleur mal comptés

110 pièces ont été jouées une par une contre WoWSims, chacune à la place de celle du profil, en raid pendant 180 secondes. Douze ne sont pas justes, et **la fenêtre n’en prévient pas** : EFFETS.csv les dit « Modélisé ». À corriger dans la prochaine version. Le gain est en DPS.

| Pièce | WoWSims | DeltaSim | La règle qui manque |
| --- | ---: | ---: | --- |
| Gnomish Battle Chicken | +17,8 | +3,4 | La furie du poulet : 100 dégâts de plus par coup |
| Scented Runewood Brooch | −12,2 | −0,2 | Elle ne marche que contre les Furbolgs |
| Barman Shanker, main droite | −9,8 | −18,4 | Son saignement est plus fort de dos |
| Ragged John’s Neverending Cup | −12,2 | −19,8 | DeltaSim la boit et y perd Force et Agilité, WoWSims la laisse |
| Prism of Duality | −7,0 | −0,9 | Cause à trouver |
| Bolt’s Charged Eyeball | +16,1 | +11,1 | Il réagit aussi aux dégâts sur la durée |
| Highborne Research Tablet | +0,1 | +3,5 | Cause à trouver |
| Gut Ripper, main droite | −34,1 | −35,5 | Sa blessure est plus profonde sous 25 % de vie |
| Darkmoon Card: Maelstrom | +3,7 | +2,4 | Elle réagit aussi aux techniques sans coup d’arme |
| Demonfork, main droite | −2,0 | −2,6 | Ses battements ne sont jamais critiques |
| Torturing Poker, main droite | −80,0 | −80,4 | Il réagit aussi aux coups sans dégâts |
| Everlook Pathcarver | −7,6 | −7,4 | L’armure réduit son coup |

`python tools/rogue_wear.py` rejoue ces pièces dans la référence, puis `python tests/rogue_check.py` dans DeltaSim.

## Limites

- **Sans référence** : le Chasseur hybride avec le faucon, avec le Tir de précision, avec deux armes ou sans arme à distance ; les renforts et la pause de l’adversaire. Les règles sont raisonnables, rien ne les confirme.
- **La distance de tir** du Chasseur est estimée. Elle pèse sur les combats courts.
- **D’anciennes règles sur des effets rares** restent telles quelles, pour ne pas bouger les résultats des trois classes. L’amélioration que donne une arme compte dès l’instant du coup. La blessure qu’elle ouvre ignore les talents d’arme, ne double pas Don d’Arthas quand elle est critique et n’est pas plus profonde sous 25 % de vie. Un saignement ne rate jamais et garde son rythme quand il est renouvelé. Les huiles reçoivent trop peu de niveaux. Les battements de Demonfork et de Farraki Kris peuvent être critiques. Chez le Voleur, la compétence d’arme change le raté des sorts d’objets. Le [Guerrier](GUERRIER.md#les-règles-qui-ont-compté) a les bonnes règles.
- **Un combat qui finit sans mana** est plus sensible qu’un autre, et DeltaSim ne le dit pas au joueur.
- **La prochaine révision de WoWSims** active l’effet de High Elf’s Recurve pour le Chasseur et sépare les coups sans dégâts pour Swine Fists et Cursed Murloc Eye ([changements](https://github.com/wowsims/forever/compare/a7ab36f97602f194a3e91378d6ad7e82f8ed7527...078a20c8a18bcd53e78900c87c0247fb923b713e)). À rejouer en changeant de référence.
