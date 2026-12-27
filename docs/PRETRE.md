# Le Prêtre qui se bat : Ombre et Châtiment

Au niveau 60, les rôles **Ombre** et **Châtiment** ont un moteur, le même. L’Ombre joue la page du Prêtre de [WoWSims Forever](https://github.com/wowsims/forever/tree/a04b1478e8bd6305b8d318d51195fcb369f7fe2c/ui/specs/priest/dps) à la révision épinglée : ses talents, sa liste de priorités, sa tenue de raid. WoWSims n’a pas de liste pour le Châtiment : [la sienne](#le-châtiment) a été cherchée dans son moteur. Discipline et Sacré gardent leurs statistiques et leurs points. [Avant le niveau 60](#avant-le-niveau-60), une bêta joue les deux rôles à leur niveau, et les statistiques ont leurs propres poids.

En bref : l’écart moyen avec WoWSims est sous 0,2 % à une cible pour les deux, chaque talent et chaque choix de jeu a été comparé seul, et un combat coûte moins de la moitié de celui du Voleur. Tout ce qui suit parle de l’Ombre, jusqu’au [Châtiment](#le-châtiment).

## Son rôle

Il suit ses talents, comme pour [toutes les classes](CLASSES.md). Tout Prêtre prend Wand Specialization et Spirit Tap pour monter : ces points ne disent rien. Un point dans Power in Light, Holy Precision ou Searing Light, que seuls les dégâts du Sacré justifient, désigne le Châtiment. Au niveau 60, ces deux rôles ont leurs combats. Un clic sur le rôle, en bas de la fenêtre, ouvre le choix des autres : Discipline et Sacré montrent leurs statistiques et leurs points, sans un DPS.

Au niveau 60, la liste jouée suit les talents, comme chez le Mage et le Démoniste : un Prêtre qui choisit Châtiment avec des talents d’Ombre lit les combats d’une Ombre. Avant, où personne n’a encore beaucoup de talents, elle suit le rôle choisi.

## Les fichiers

| Fichier | Ce qu’il contient |
| --- | --- |
| `PriestCombat.lua` | tout ce qui est propre au Prêtre : nombres de ses sorts, de ses talents et de ses ensembles, ses deux listes de priorités, ses choix de jeu, ses icônes |
| `Casters.lua`, `CasterProfiles.lua`, `CasterEngine.lua` | ce que tous les lanceurs de sorts partagent ([le Mage](MAGE.md#les-fichiers)) |
| `Priest.lua` | ses talents, ses tenues connues, ses rôles, écrits par `tools/gear_modules.py`. `fights` y dit que l’Ombre et le Châtiment se battent |
| `tools/kept/smite.siml` | la page du Châtiment, dans le format de WoWSims |

`tools/caster_bench.go` lit la page de WoWSims (`defaults.siml`, un seul fichier), ou `smite.siml`, et produit les références. `RS_EDITS` y change quelques mots, un talent ou une ligne de la liste, pour mesurer chaque chose seule. `tests/priest.py` contrôle les règles de l’Ombre, `tests/smite.py` celles du Châtiment, `tests/casters.py` compare.

## Ce qui est simulé

- **La liste de priorités** : pouvoirs de peuple, dont Dark Sacrifice d’un Mort-vivant à court de mana, bijoux et potions, Mot de l’ombre : Douleur s’il est tombé, Peste dévorante si elle est tombée, Mot de l’ombre : Douleur sur les autres ennemis, Attaque mentale, Mot de l’ombre : Mort, Éclats stellaires s’ils valent mieux que Fouet mental, Focalisation améliorée puis Fouet mental, Fouet mental.
- **Le temps** : une Attaque mentale touche à l’instant où le combat commence. Incantation, recharge globale, hâte, canalisation que la hâte ne raccourcit pas, temps de réaction, dixième à quart de seconde perdu après une canalisation.
- **Les talents** : vingt changent les combats, chacun à son rang. Infusion de puissance part dès qu’elle est prête, en Forme d’Ombre aussi.
- **Plusieurs ennemis** : Mot de l’ombre : Douleur en ronge cinq au plus, un sort pour chacun. Les autres sorts n’en frappent qu’un. Avec la tenue pré-raid, en raid pendant 180 s : 731 DPS contre un ennemi, 810 contre deux, 847 contre trois, 870 contre quatre, 873 contre cinq ou plus. Jusqu’à la 0.32, DeltaSim et la page de WoWSims n’en rongeaient qu’un.
- **Le mana** : l’Esprit et la règle des cinq secondes, Méditation, Sombre inspiration, Focalisation améliorée, une potion sous un quart de la barre, ou sous la moitié contre plusieurs ennemis, une rune, Innervation, Jugement de sagesse, Dark Sacrifice.
- **Ses six peuples**, tous comparés à WoWSims.
- **Les pièces** : tous les effets que lisent les lanceurs de sorts, plus les siens : onze ensembles de statistiques, deux ensembles qui changent un sort, deux qui se déclenchent, et le bonus contre les morts-vivants.
- **La préparation** : l’Atelier et le bouton « Raid complet » mettent les améliorations, les boissons et l’huile de la page. Seul, il a la Prière d’esprit et Mot de pouvoir : Robustesse, qu’il lance lui-même.
- **Cinq choix de jeu**, dans l’Atelier, page Adversaire. Les nombres sont ceux de WoWSims, en raid pendant 180 s avec la tenue pré-raid, qui fait 731 DPS :

| Choix | Au départ | Ce qu’il change |
| --- | --- | --- |
| Fouet mental | entier | Coupé à 2 : le canal s’arrête après deux coups quand Attaque mentale est prête. −5 DPS |
| Mot de l’ombre : Mort | oui | Sans lui, −20 DPS. Il coûte 30 % de la vie à chaque fois, et le calcul ne surveille pas la vie |
| Peste dévorante | oui | Sans elle, −50 DPS |
| Focalisation améliorée | oui | Sans elle, −2 DPS |
| Étreinte vampirique | non | Soigne le groupe et coûte un sort toutes les 30 s : −25 DPS. La recherche des meilleures habitudes ne l’enlève pas à qui la fait |

## Ce que le Mage n’avait pas

Lu dans le code Go de la révision épinglée, puis vérifié sur ses traces.

| Mécanique | Ce que fait le combat | Fichier de WoWSims |
| --- | --- | --- |
| Dégâts sur la durée | Mot de l’ombre : Douleur, huit coups avec son talent, Peste dévorante, huit. Chacun est relancé quand son dernier coup est tombé, jamais avant. Un coup lit la puissance et les critiques du moment, et peut être critique | `sim/priest/priest.go`, `shadow_word_pain.go`, `devouring_plague.go` |
| Canalisation | Fouet mental, trois coups d’une seconde. Avec Fouet mental amélioré, chacun frappe 35 % plus fort que celui d’avant. Un raté ne coûte que la recharge globale | `sim/priest/mind_flay.go`, `sim/core/dot.go` |
| Couper une canalisation | Au coup choisi, et seulement si un autre sort passe avant. Celui que paie Focalisation améliorée va au bout | `sim/core/apl.go`, `defaults.siml` |
| Tissage de l’ombre | Chaque sort d’Ombre qui touche ajoute 3 % aux dégâts d’Ombre, cinq fois, 15 s, un centième de seconde plus tard. Un coup sur la durée n’en ajoute pas. Chaque ennemi a le sien | `sim/priest/talents_shadow.go` |
| Forme d’Ombre | 10 % de dégâts d’Ombre, sorts d’Ombre à moitié prix, critiques qui doublent au lieu d’une moitié en plus. C’est une posture : les bombes et Infusion de puissance partent aussi | `sim/priest/talents_shadow.go`, `sim/core/shapeshift.go` |
| Focalisation améliorée | Fouet mental gratuit et 25 % de critique en plus. Un raté la garde pour le sort suivant. Ses trois minutes repartent à la fin du canal | `sim/core/spelldata/charges.go`, `sim/priest/talents_discipline.go` |
| Sombre inspiration | 15 % d’Esprit pendant 10 s, après Attaque mentale ou le dernier coup d’un Fouet mental. Elle ne s’ajoute pas à celle d’un autre Prêtre | `sim/priest/talents_shadow.go` |
| L’Esprit pendant les sorts | Méditation en garde la moitié. Après cinq secondes sans payer, tout revient, jusqu’à l’instant même du paiement suivant | `sim/core/mana.go` |
| Étreinte vampirique | Elle ne blesse personne : un sort toutes les 30 s, et un fil de plus au Tissage de l’ombre. Ses soins ne sont pas comptés | `sim/priest/vampiric_embrace.go` |
| Spirit Tap | Rien : elle se gagne en tuant, et la cible de ces combats ne meurt pas | `sim/priest/talents_shadow.go` |
| Early Demise | 30 % de critique pour Mot de l’ombre : Mort sur le dernier cinquième du combat | `sim/priest/talents_shadow.go` |

Les sorts propres à un peuple :

| Peuple | Sort | Dans le combat |
| --- | --- | --- |
| Mort-vivant | Dark Sacrifice | 320 mana et un cinquième de l’Esprit toutes les 3 s pendant 15 s, à 2 000 mana ou moins (`sim/priest/dark_sacrifice.go`) |
| Mort-vivant | Toucher de faiblesse | jamais : il répond à un coup reçu (`sim/priest/touch_of_weakness.go`) |
| Elfe de la nuit | Éclats stellaires | quand ils valent mieux que Fouet mental : jamais avec les talents d’un Prêtre Ombre en raid (`sim/priest/starshards.go`) |
| Elfe de la nuit | Grâce d’Élune | jamais : elle fait rater les coups reçus (`sim/priest/elunes_grace.go`) |
| Elfe de la nuit, Gnome | Elune’s Light, Eureka! | quand les deux dégâts sur la durée tiennent encore 10 ou 8 s (`defaults.siml`, `sim/core/racials.go`) |
| Nain | Châtier | jamais : la liste n’en veut pas (`sim/priest/chastise.go`). Un Nain touche 1 % de plus |
| Troll | Garde de l’ombre, Maléfice de faiblesse | jamais : le premier répond à un coup reçu, le second baisse la puissance d’attaque (`sim/priest/shadowguard.go`, `hex_of_weakness.go`) |
| Humain, Gnome | Réaction, Confounding Flash, Contingency Plan | WoWSims ne les simule pas (`sim/priest/feedback.go`, `confounding_flash.go`, `contingency_plan.go`) |

## Écarts mesurés

Façon par façon, dans [VALIDATION.md](../VALIDATION.md#prêtre-ombre) : moins de 0,2 % en moyenne à une cible, 0,4 % au pire. 1 000 combats de DeltaSim par cas, 10 000 de WoWSims. Les statistiques de la fiche sont égales au dernier chiffre sur les 168 cas.

- **Les cinq pires cas** durent 45 secondes, en raid, avec la tenue pré-raid. Ils partagent leur chance : la même graine leur sert à tous. Sur 4 000 combats, leur écart est de −0,16 à +0,10 %.
- **Un talent ou un choix de jeu changé** : 26 cas, 0,1 % en moyenne, 0,3 % au pire (`python tests/priest.py gaps`).
- **Une pièce changée** : 63 cas, 0,5 DPS d’erreur en moyenne, 6,3 au plus. Sans les trois pièces qui donnent de la hâte ([pourquoi](#écarts-voulus)), 0,2 et 0,7. Les 61 qui valent au moins 2 DPS vont dans le même sens dans les deux moteurs.
- **Toutes les pièces à effet**, une seule fois : les 368 qu’un Prêtre peut porter et que cette tenue n’a pas déjà, 4 000 combats chacune. Hors hâte, seules s’écartent celles que DeltaSim annonce comme non comptées : quatre qui invoquent, Chained Essence of Eranikus, Farraki Kris.
- **La recherche de la meilleure tenue**, partie d’une tenue de donjon et ouverte à tout le jeu : 951 DPS contre 954 pour la tenue de raid de WoWSims, avec quatorze pièces en commun. Sans enchantement, sur 1 500 combats, et sans honneur, réputations ni jetons, dont se sert celle de WoWSims.

Pour refaire ces nombres : `python tests/combat_check.py --casters --save`, puis `multi_check.py` et `varied_check.py` avec les mêmes mots. `RS_DETAILS=all` montre le premier technique par technique.

## Règles à ne pas reperdre

Chacune a été trouvée dans le code Go ou dans ses traces, après un écart. `tests/priest.py` en vérifie vingt-huit, chacune sur un combat joué événement par événement.

- **Eureka!** d’un Gnome renforce les sorts directs et le canal, pas les deux dégâts sur la durée, et baisse leur prix de même (`sim/core/racials.go`).
- **Les coups sur la durée et la pénétration** : Fouet mental, Peste dévorante et Éclats stellaires la prennent, Mot de l’ombre : Douleur non.
- **Fouet mental et Mot de l’ombre : Mort** touchent entiers ou pas du tout : six points de pénétration leur valent d’abord un pour cent de toucher.
- **Focalisation de l’ombre** ne sert qu’aux sorts d’Ombre du Prêtre : ni aux Éclats stellaires, ni à ce que lance un objet.
- **Attaque mentale** est le seul sort sans Disciplines jumelles, qui ne renforce que ce qui se lance sans incantation.
- **Révélation**, l’enchantement : le prochain sort direct est critique, ou le prochain coup de Fouet mental, et lui seul.
- **À court de mana**, le mana rendu entre deux dixièmes de seconde compte : il décide si le sort suivant part maintenant ou au regard d’après. Sans lui, un combat de cinq minutes sans raid perdait 0,4 %.
- **L’Esprit** gagne ses pourcentages l’un sur l’autre, et Direction spirituelle le change en puissance pendant le combat aussi.
- **Un objet à courte portée** reste dans le sac : un Prêtre se tient à 20 mètres. Le boomerang prend une demi-seconde, pendant laquelle rien d’autre ne se lance.

## Écarts voulus

- **La hâte et l’ouverture.** La page de WoWSims lance Attaque mentale 1,5 s avant le combat, même avec de la hâte : elle touche alors trop tôt et ses dégâts ne comptent pas. Un joueur attend. DeltaSim fait donc toujours arriver ce premier sort au début du combat. Les quatre pièces avec de la hâte y gagnent ce qu’un sort vaut, 5 à 7 DPS sur trois minutes : Parallax, Inverted Stopwatch, Cloak of Wild Majesty, Shard of the Defiler. Ce sont les plus grands écarts de la comparaison d’équipement.
- **Sans Peste dévorante**, Elune’s Light et Eureka! attendent seulement l’autre dégât sur la durée. La règle de WoWSims ne les lancerait plus jamais.
- **Deux bijoux d’un même temps de recharge** : DeltaSim suit le meilleur ordre (`UseOrder.lua`), WoWSims celui des emplacements. Les comparaisons suivent les emplacements.

## Limites

- **Personne ne bouge, ne se fait frapper ni ne meurt.** Mot de l’ombre : Mort enlève 30 % de la vie à chaque fois, et rien ne vérifie qu’elle revient. Les soins de l’Étreinte vampirique et de la Peste dévorante ne sont pas comptés.
- **La baguette** ne sert jamais, comme dans la liste de WoWSims. Un Prêtre à court de mana attend. En solo, sans raid ni boisson, la tenue pré-raid est vide après une minute et demie : au-delà, un joueur qui tire à la baguette fait mieux que ce nombre.
- **Plusieurs cibles** : Peste dévorante reste sur la première, comme dans WoWSims. La salle Adversaire le dit.
- **« Un effet n’est pas compté »** s’affiche comme pour le Mage ([sa liste](MAGE.md#limites)), moins ce qui ne sert que les soins, et pour deux armes qui volent un peu de vie (Farraki Kris, Spire of Hakkar : moins de 2 DPS dans WoWSims).
- Le mana, la vie et les sorts d’un joueur viennent des rangs du niveau 60 : aucun sort d’Ombre n’a de rang donné par un livre.

## À mesurer en jeu

WoWSims dit ne pas être sûr de ces points (« TODO » dans `sim/priest`, `sim/core`) :

- Direction spirituelle agit-elle en Forme d’Ombre ? Le jeu dit que non, WoWSims la compte ;
- ce que vaut un point de pénétration, et ce que valent les résistances sur un coup sur la durée ;
- un canal en cours garde-t-il Eureka! quand ses huit secondes sont finies ?

Et, propre à DeltaSim : la distance de 20 mètres, le temps de réaction, le quart de seconde après un canal se jugent avec « Mes vrais combats ».

## Le Châtiment

### D’où vient sa liste

WoWSims a publié, du 7 octobre au 26 novembre 2026, des talents et une tenue pour lui, sous le nom « Smite testing », et publie encore ses poids. Il n’a jamais publié d’ordre pour ses sorts. DeltaSim garde les talents et la tenue, et a cherché l’ordre dans le moteur de WoWSims : [`tools/kept/smite.siml`](../tools/kept/smite.siml). Chaque ligne, puis chaque nombre de la liste, a été changé seul, à 15, 45, 180 et 300 secondes, seul, en raid et avec toute la préparation, avec les deux tenues. Ce qui reste est le meilleur trouvé, à moins d’un pour cent près : pour si peu, la règle la plus simple a gagné. Ce n’est pas une preuve qu’il n’en existe pas de meilleure.

1. Mot de l’ombre : Douleur, dès qu’il est tombé et s’il reste six secondes.
2. Peste dévorante, de même, s’il en reste neuf. Focalisation améliorée la paie quand elle est prête.
3. Attaque mentale, puis Mot de l’ombre : Mort.
4. Flammes sacrées, quand la précédente a fini de brûler.
5. Châtiment au rang 8, puis **au rang 2** quand le mana ne suit plus.

Un Elfe de la nuit lance aussi ses Éclats stellaires après Attaque mentale : ce sont eux qui lui valent 9 % de plus qu’à un Humain, avec la tenue pré-raid. Infusion de puissance, les bijoux et les potions partent dès qu’ils sont prêts.

**Son mana décide de tout.** Ses sorts chers rendent à peu près les mêmes dégâts pour leur mana. Le rang 2 de Châtiment, lui, coûte 30 points au lieu de 280 et reçoit 80 % de la puissance des sorts du rang 8 : c’est de loin ce qui rapporte le plus par point de mana. La liste ne lance donc un sort cher que s’il restera ensuite 15 points de mana par seconde jusqu’à la fin du combat, 60 pour un Châtiment au rang 8. En raid pendant trois minutes, avec la tenue pré-raid, il fait ainsi 281 DPS, contre 189 si Châtiment reste au rang 8 et que rien n’est gardé.

**Contre plusieurs ennemis**, Mot de l’ombre : Douleur en ronge cinq au plus. À partir de cinq, Nova sacrée prend la place de Châtiment. Avec la tenue pré-raid, en raid pendant 180 s : 281 DPS contre un ennemi, 311 contre deux, 322 contre trois, 327 contre quatre, 366 contre cinq, 506 contre huit.

### Ce qu’il vaut à côté d’une Ombre

Même tenue pré-raid d’Ombre pour les deux, un seul ennemi, dans les combats de DeltaSim :

| Combat | 15 s | 45 s | 90 s | 180 s | 300 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Seul | 74 % | 56 % | 47 % | 55 % | 59 % |
| En raid | 73 % | 62 % | 54 % | 48 % | 47 % |
| En raid, toute la préparation | 76 % | 68 % | 62 % | 58 % | 56 % |

La fenêtre le dit une fois, là où le joueur choisit son rôle, et ne le répète pas. Contre deux à cinq ennemis il fait les deux tiers d’une Ombre, et autant qu’elle contre huit, grâce à Nova sacrée.

### Ses talents

Ceux de « Smite testing » : 31 points en Discipline, 17 en Sacré, 3 en Ombre. Déplacer un point ne fait gagner nulle part, sur cinq combats différents. Un Prêtre qui soigne et frappe sans changer de talents fait 222 DPS avec ceux de Discipline, 243 avec ceux du Sacré, contre 281.

Ce que chacun rapporte en raid pendant 180 s, avec la tenue pré-raid : Fureur divine 32 DPS, Holy Precision 28, Méditation 26, Power in Light 9, Agilité mentale 8, Searing Light 7, Focalisation améliorée 6, Focalisation de l’ombre 5, Disciplines jumelles 5, Force mentale 4, Infusion de puissance et Spécialisation (Sacré) 3 chacune. Pénitence ne rapporte rien au niveau 60 : à égalité de mana, elle ne vaut pas mieux que les Châtiments qu’elle remplace. L’Atelier permet de la jouer.

Trois choix de jeu, en raid pendant 180 s avec la tenue pré-raid : sans Mot de l’ombre : Mort, −2 DPS ; sans Peste dévorante, −2 ; avec Pénitence, −2.

### Ce que vaut chaque statistique

Un point de dégâts des sorts vaut 1, avec la tenue pré-raid, en raid pendant 180 s :

| | Dégâts du Sacré | Dégâts d’Ombre | Intelligence | Esprit | Mana par 5 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Poids publiés par WoWSims | 0,81 | 0,19 | 0,58 | 0,57 | 1,46 |
| DeltaSim, Châtiment au rang 8 seulement | 0,81 | 0,19 | 0,61 | 0,54 | 1,37 |
| DeltaSim, sa vraie liste | 0,74 | 0,26 | 0,25 | 0,15 | 0,40 |

Les poids publiés sont donc justes, pour qui ne lance que le rang 8. Avec le rang 2, le mana compte deux à quatre fois moins, et la puissance des sorts passe devant tout. Au niveau 60, DeltaSim ne se sert plus de ces poids : il joue chaque pièce.

### Écarts mesurés

Façon par façon, dans [VALIDATION.md](../VALIDATION.md#prêtre-châtiment). Les deux moteurs jouent la même liste.

- **Une cible**, 35 cas et ses six peuples : 0,13 % en moyenne, 0,55 % au pire. Contre deux à huit ennemis, 0,17 % et 0,29 % ; avec une durée tirée au hasard, 0,12 % et 0,39 %.
- **Un talent changé**, 24 cas, et **un choix de jeu**, 4 cas : 0,13 % en moyenne, 0,35 % au pire (`python tests/smite.py gaps`).
- **Une pièce changée** : 63 cas, 0,18 % en moyenne, 1,07 % au pire. Sans les trois pièces qui donnent de la hâte ([pourquoi](#écarts-voulus)), 0,14 % et 0,66 %. Les 49 qui valent au moins 2 DPS vont dans le même sens dans les deux moteurs. La chope Lapidis n’y est pas : WoWSims la boit en plein combat, ce que le jeu refuse.
- `tests/smite.py` vérifie quinze règles, chacune sur un combat joué événement par événement.

### Règles à ne pas reperdre

- **Le Sacré n’a pas de résistance** : la pénétration ne lui donne rien, ni dégâts ni toucher.
- **Holy Precision** ne sert qu’au Sacré, Focalisation de l’ombre qu’à l’Ombre : la salle Adversaire montre deux lignes de ratés.
- **Power in Light** ne compte que si Mot de l’ombre : Douleur ou Flammes sacrées ronge déjà l’ennemi, à l’instant où le sort touche. Elle vaut pour Châtiment et Pénitence, ni pour Flammes sacrées ni pour Nova sacrée.
- **Révélation** ne rend critiques que Châtiment, Pénitence, Attaque mentale et Mot de l’ombre : Mort.
- **Searing Light** : chaque battement de Flammes sacrées a 10 % de chances d’offrir la prochaine Nova sacrée.
- **Les battements et ses sorts tombent au même instant**, à la même cadence : le battement passe d’abord, comme dans WoWSims.
- **Le premier Châtiment** arrive au début du combat, à 8 mètres. Les autres volent.
- **À 8 mètres**, les objets qui éclatent autour de soi servent (Smokey’s Lighter, Thunderbrew’s Boot Flask, Cloak of Fire), et chaque ennemi les prend. L’Ombre, à 20 mètres, les garde dans son sac.
- **Son Infusion de puissance** grandit aussi ce que lancent ses objets. Celle d’un autre Prêtre attend la fin de la sienne : deux ne s’ajoutent jamais.
- **Un Mort-vivant** prend sa potion et sa rune avant Dark Sacrifice, comme dans la référence.

### Limites

- **Personne ne l’a vu en jeu.** Sur 585 Prêtres de raids de niveau 60 dont les talents se lisent, aucun n’avait ceux du Châtiment. Avant le niveau 60, une dizaine sur 292 : leurs combats n’ont pas été lus.
- **Le rang 2 de Châtiment** garde toute la puissance des sorts que dit sa ligne. WoWSims l’a mesuré en jeu sur les bas rangs de dix-sept sorts de dégâts, Flammes sacrées et Nova sacrée compris (EV-0246), mais peu sur Châtiment. Et trois rangs 1, dont Nova sacrée, y perdent un peu quand la puissance monte, sans que personne sache pourquoi. Si c’était son cas aussi, le total serait trop haut avec une très bonne tenue.
- Les mêmes que l’Ombre : il ne bouge pas, ne meurt pas, ne tire pas à la baguette au niveau 60, et Peste dévorante reste sur le premier ennemi.
- **Un peu plus de mana peut faire perdre jusqu’à 0,7 %** dans un combat de 45 secondes sans raid : une seconde Peste dévorante part alors trop tard pour finir. La même règle est la meilleure trouvée partout ailleurs.
- L’ensemble de cinq pièces qui raccourcit Pénitence d’une seconde n’est pas compté.
- WoWSims n’a pas de page pour lui : l’Atelier y envoie sa tenue, pas le combat entier.
- Le jour où WoWSims publie sa liste, la comparer à celle-ci et garder la meilleure.

## Avant le niveau 60

**Avec la bêta** ([AVANT-60.md](AVANT-60.md)), l’Ombre se bat à son niveau, chaque sort au dernier rang appris : Mot de l’ombre : Douleur, Attaque mentale, puis Fouet mental, ou Châtiment avant de l’apprendre. Peste dévorante seulement avec Devouring Contagion. La baguette finit la créature jusqu’à la Forme d’Ombre, qui s’en passe : les huit dernières secondes avant le niveau 30, cinq ensuite. Mot de l’ombre : Mort et Étreinte vampirique sont laissés de côté, alors que 30 à 50 % et 31 à 94 % des vrais en Forme d’Ombre les lancent.

**Le Châtiment** ouvre comme l’Ombre, Mot de l’ombre : Douleur puis Attaque mentale. Ensuite viennent Pénitence, au niveau 30 sur sa voie, Flammes sacrées et Châtiment, toujours au dernier rang appris, puis la baguette : les huit dernières secondes avant le niveau 30, cinq ensuite. Sur vingt secondes, le rang 2 ne sert à rien : le mana suffit. Chaque choix prend le moins de temps par créature, marche et boisson comprises : sans Mot de l’ombre : Douleur, 6 à 14 % de plus, sans Attaque mentale 2 à 8 %, et 5 % de plus sans Pénitence au niveau 30. Flammes sacrées ne changent rien. Mot de l’ombre : Mort en ferait gagner 3 à 7 %, mais coûte 30 % de la vie à chaque fois : laissé de côté, comme pour l’Ombre.

**À côté d’une Ombre**, chacun sur sa voie et avec les mêmes pièces, il tue aussi vite jusqu’au niveau 25, puis prend un cinquième de temps de plus vers le niveau 30. La Forme d’Ombre, au niveau 42, change tout : l’Ombre tue alors 1,7 fois plus vite et boit moins. La fenêtre le dit une fois, là où le joueur choisit son rôle.

Sans la bêta, la page compare des statistiques ([PROGRESSION.md](PROGRESSION.md#quelles-pièces-proposer)). Les nombres du Prêtre choisissent quelles pièces sont proposées et dans quel ordre (`basis`, dans `Path.lua`) :

| Rôle | Ce qui pèse, en dégâts des sorts ou en soins |
| --- | --- |
| Ombre | Esprit 0,7, Intelligence 0,5, 1 dégât/s de la baguette 7, puis 1 au niveau 40 avec la Forme d’Ombre |
| Châtiment | les mêmes, et l’Ombre pour moitié : Attaque mentale |
| Discipline, Sacré | Intelligence 2,2, puis 2,6 au niveau 40, Esprit 1, mana par 5 s 2,5, puis 3 ([le calcul](PROGRESSION.md#ce-que-vaut-la-mana-dun-soigneur)), 1 dégât/s de la baguette 5, puis 3 au niveau 40 |

Un combat dure vingt secondes, dont quinze à la baguette : c’est l’arme principale jusqu’à la Forme d’Ombre. Spirit Tap double l’Esprit après chaque mort : un point y épargne plus de boisson qu’un point d’Intelligence. `tests/experts/PRIEST.json` garde 35 choix attendus, des niveaux 13 à 58.
