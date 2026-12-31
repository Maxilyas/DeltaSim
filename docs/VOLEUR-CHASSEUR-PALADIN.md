# Le Voleur, le Chasseur et le Paladin

Les trois premières classes dont DeltaSim simule les combats, au niveau 60. Le Paladin se bat dans ses trois rôles : Vindicte, [Protection](#le-paladin-protection) et [Sacré](#le-paladin-sacré), qui a son propre moteur. Leurs règles viennent de [WoWSims Forever](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim), à la révision épinglée. Aucun nombre n’a été ajusté pour rapprocher un résultat. Ce qui sert à toutes les classes est dans [MOTEUR.md](MOTEUR.md). Le [Mage](MAGE.md) et le [Guerrier](GUERRIER.md) ont leur page.

| Fichier | Ce qu’il contient |
| --- | --- |
| `Abilities.lua`, `Extras.lua` | Le combat du Voleur, puis les effets rares, les bijoux et les pouvoirs des peuples |
| `Rotation.lua` | Les priorités du Voleur, compilées par `tools/rotation.py` |
| `ManaEngine.lua`, `ManaProfiles.lua` | L’horloge, le mana et les fiches du Chasseur et du Paladin |
| `HunterCombat.lua`, `PaladinCombat.lua` | Leurs techniques et leurs priorités |
| `PaladinTank.lua` | Ce que Protection y ajoute : sa fiche, ses techniques, sa liste, sa menace. Les coups du boss sont dans `Foe.lua` et `FoePieces.lua`, communs aux tanks |
| `PaladinHeal.lua` | Le Paladin qui soigne : ses sorts, sa façon de compter sa mana, ses pièces |

Les écarts avec WoWSims sont dans [VALIDATION.md](../VALIDATION.md), cas par cas.

## Règles à ne pas reperdre

Chacune a été trouvée dans le code ou les combats de la référence, après un écart. Le code les commente, avec le fichier qui les justifie. `tests/rogue.py`, `tests/hunter_melee.py`, `tests/hunter_pets.py` et `tests/paladin_vindicte.py` en rejouent une partie.

**Pour les trois.**

- **Don d’Arthas** ajoute 8 dégâts à un coup physique direct, après ce qui multiplie l’attaquant, avant le critique et l’armure. Rien sur un sort ni sur un saignement.
- **Un saignement, un poison ou une brûlure de pièce** peut rater, et une nouvelle application remet ses battements à zéro. Chacun peut être critique, sauf ceux de cinq effets. Cinq saignements rencontrent l’armure, entière ou au dixième (`E.wounds`, dans `Engine.lua`).
- **La blessure qu’ouvre une arme** compte comme une technique de la main droite : elle peut rater et être esquivée. Après un coup blanc de cette main, elle relance une fois tout ce que porte l’arme, enchantement et huile compris. Six armes en ouvrent de plus profondes sous 25 % de vie.
- **Une hâte qui commence ou finit** raccourcit ou étire ce qui reste du coup d’arme déjà en route, celui de chaque main et celui du familier (`sim/core/attack.go`, `rescaleSwing`). Un tir ne bouge pas : seul son temps de visée change. Le familier prend la hâte de son maître, cote de hâte comprise, au battement suivant, un toutes les 5,25 secondes ; sa Frénésie l’accélère aussitôt.
- **Un lancer peut relancer le coup d’arme** (`sim/core/attack.go`, EV-0334). L’Huile d’immolation et le lasso d’Infernal Lasso font repartir de zéro le coup de la main droite, et de la moitié celui de la gauche. Une potion de mana, une grenade, une dynamite et Serpentbane Crown n’y touchent pas : la ligne de chaque sort le dit (`restarts`). Jusqu’à la 0.32, l’huile valait 19 DPS à tout le monde. En raid, elle en rapporte 7 à un Voleur Estropier et 2 au Chasseur en mêlée, et elle en coûte 5 à un Voleur à deux armes, 1 à 11 au Paladin.
- **Un effet qui touche toujours** peut quand même être critique, aux seules chances de la classe (`critOnly`, dans `ManaEngine.lua`).
- **Une amélioration** commence 10 ms après le coup qui la donne. La frappe de Furie-des-vents du même instant n’en profite pas. Felstriker fait exception : tout de suite, et 3,01 s.
- **Un sort d’objet** rate selon les niveaux seuls, 17 % contre un boss avant le toucher. La compétence d’arme n’y change rien.
- **Les dégâts plats du personnage** prennent ses multiplicateurs, ceux que la cible subit en plus non. Aucun effet de pièce ne les reçoit.
- **Une bombe qui étourdit** ne fait rien à un boss, dégâts compris. La fenêtre le dit.
- **Un objet lancé à 8 mètres au moins**, comme Linken’s Boomerang, ne sert à rien au corps à corps.
- **Rumination frappe encore**, une fois sur deux, quand un coup blanc de sa main manque. Cette frappe-là ne réveille pas le Totem Furie-des-vents (`sim/common/forever/items_weapons.go`).
- **Blade of Hanna compte chaque coup de la main droite**, évité ou non, et celui qu’une technique remplace, Frappe héroïque ou Attaque du raptor. Au trentième, 490 dégâts, puis 20 points de chaque caractéristique.
- **Blackblade of Shahram** : son esprit lance un de ses six sorts, deux à trois secondes après le coup. Deux d’entre eux ne servent à rien ici (`sim/common/forever/items_blackblade_of_shahram.go`).
- **Un effet qui frappe plusieurs ennemis** en touche autant que son sort le dit : une chaîne perd de sa force à chaque saut, une explosion partage ou non ses dégâts (`E.reach`, dans `Engine.lua`, que `tests/data_check.py` compare aux lignes de la référence).
- **Deux objets à activer s’attendent s’ils partagent un temps de recharge**, et seulement alors. Eluvi’tor ou Shard of the Fallen Star partent avec le premier bijou.
- **Une créature qu’appelle une pièce** frappe comme chez le Voleur (`Extras.lua`). Le cri du poulet de combat accélère les coups et le familier, jamais les tirs.

**Voleur.**

- **Garrot, Rupture et Exposer l’armure**, en se posant, déclenchent le poison et les effets de l’arme, jamais ceux des autres pièces. **Marque de mort** ne déclenche que le Totem Furie-des-vents.
- **Déluge de lames** recopie aussi la frappe de ce totem, moins [ce que perd une copie](CLASSES.md#ce-qui-est-fait-dun-coup) contre un boss.
- **Le plafond de Marque de mort** lit le critique de la fiche. La pierre de la main droite y compte, celle de la main gauche non (`sim/rogue/death_mark.go`).
- **Ses poisons sont des effets de l’arme.** Aucune pièce qui attend un sort ne les entend, ni Farraki Kris, ni Galgann’s Firehammer, ni Prism of Duality. Seul Wrath of Cenarius lance son dé à chaque poison, posé ou non. Leurs battements, eux, réveillent Bolt’s Charged Eyeball.
- **Qui entend quoi.** Garrot et Rupture qui se posent réveillent aussi Blazefury Medallion, Darkmoon Card: Maelstrom et Badge of the Swarmguard. Le reste attend des dégâts.
- **Les premiers coups** partent dans les 10 ms du temps de réaction. Une épée de 2,5 secondes frappe 72 fois en trois minutes, pas 73.
- **Une technique qui revient dans moins de 0,4 seconde est gardée** pour cet instant : rien de moins urgent ne passe devant.
- **Ce qui n’a pas de recharge globale**, un bijou, Préméditation, Sang froid ou le pouvoir d’un peuple, attend quand même la fin de celle en cours. Seul un explosif part pendant (`sim/core/apl_actions_casting.go`, `majorCooldownWaits`).
- **Deux techniques à la suite** : la première part quoi que coûte la seconde, qui est perdue sans énergie. Un Orc perd ainsi son Déluge de lames derrière Fureur sanguinaire. Si la seconde est encore en recharge pour moins de 0,4 seconde, elle est attendue, et rien ne passe entre les deux.
- **Un saignement qui finit avec Marque de mort** lui donne encore son dernier battement. Les autres dégâts de cet instant n’y entrent pas (`sim/core/aura.go`, `advance`).
- **Rien ne part au dernier instant** du combat.
- **Lumière d’Élune** attend Poussée d’adrénaline. Sans ce talent, la référence oublie la condition et la lance dès qu’elle est prête : l’Elfe de la nuit y perdait 1,4 % (`tools/rotation.py`).
- **Disparition** se lance quand la recharge globale est prête, après le Garrot que permet Frappe fantomatique. Plus tôt, elle est perdue.

**Chasseur.**

- **Ce qui marque la première cible ne sert que sur elle** : les 90 points de puissance de la Marque du chasseur, et le critique de Blackhand’s Breadth. Les autres cibles de Flèches multiples, de Salve, des morsures et du piège n’en profitent pas. Expose Prey non plus ne s’ouvre que sur la cible marquée (`sim/hunter/mongoose_bite.go`).
- **Une vague de Salve** est un sort déclenché : ses critiques ne réveillent aucun talent, pas même Ingéniosité (`sim/hunter/volley.go`).
- **Un battement de Morsure de serpent** se tire comme un tir : contre un boss, il perd 4,8 points de critique, dont 1,8 sur ce qui vient des pièces et des améliorations.
- **Tir rapide** part au premier regard après cinq secondes, jamais au milieu d’une recharge globale ni d’une Salve.
- **Il marche au début du combat** : la première morsure met 0,63 seconde à voler, une morsure de la deuxième seconde 0,51, les suivantes 0,3.
- **Le tir suivant est chronométré avant que le tir en cours touche.** Une hâte qu’il déclenche ne sert qu’aux tirs d’après. Un projectile encore en vol à la fin du combat ne compte pas.
- **Tir rapide** accélère aussi la mêlée, de 40 %.
- **L’Huile d’immolation** brûle à 5 mètres : seul le Chasseur en mêlée s’en sert, et l’Atelier ne la propose qu’à lui. Jusqu’à la 0.32, qui tire en tirait 19 DPS.
- **Le piment du dragon** souffle une fois toutes les dix secondes au plus, sur chaque ennemi. Jusqu’à la 0.30, le Chasseur et le Paladin soufflaient à chaque chance, sur un seul.
- **Chaque attaque supplémentaire** peut réveiller Quick Strikes chez celui qui se bat au corps à corps, la frappe du Totem Furie-des-vents comprise (`sim/hunter/aspects.go`, EV-0136). Sans elle, il lui manquait 0,6 % de dégâts.
- **L’effet d’un arc, d’une arbalète ou d’un fusil** se tire à chaque tir, et quand la Morsure de serpent part, pas quand elle ronge.
- **Un battement de Morsure de serpent ou de piège** réveille Bolt’s Charged Eyeball, comme pour le Voleur.
- **Un tir ne réveille pas une pièce qui attend la mêlée**, comme Darkmoon Card: Maelstrom ou Blazefury Medallion. La référence le dit pour chaque pièce, avec le masque de son déclencheur : Heart of Wyrmthalak, Cursed Murloc Eye et Right Tusk of Umbrinoth entendent aussi l’arc (`bowWhite`, `bowSpecial`). **Ce qui brûle autour du porteur**, Everlook Pathcarver, Thunderbrew’s Boot Flask et Cloak of Fire, n’atteint personne de loin (`near`). Le canon de Cannonball Runner reste où il a été posé : hors de portée aussi pour qui va et vient (`planted`).
- **Un piège** s’arme 0,8 à 1,6 seconde après avoir été posé. Ses battements peuvent être critiques.
- **Le pouvoir de sa race** part avec les bijoux : Fureur sanguinaire, Berserker et Lumière d’Élune. Les dégâts de plus d’un Troll ou d’un Nain contre une bête, et d’un Skyborne contre un élémentaire, comptent aussi.
- **Une machine ne se piste pas** : aucun talent de pistage ne sert contre elle.
- **La potion de mana** attend que tout ce qu’elle peut rendre tienne dans la barre, avec cinq secondes de régénération. Elle part avec un regard sur la rotation, avant le sort choisi, sauf au milieu de la séquence des faucons. **Courroux bestial** sans mana attend aussi, au lieu de sauter deux minutes. Le Paladin boit la sienne selon la même règle.
- **Une pièce qui rend du mana**, Second Wind, Earthen Sigil, Mindtap Talisman ou Warmth of Forgiveness, sert dès que tout ce qu’elle rend tient dans la barre, avec un regard sur la rotation. Jusqu’à la 0.30, DeltaSim les disait sans effet : un Paladin en raid y perdait jusqu’à 49 DPS.
- **L’Intelligence et l’Esprit qui changent pendant le combat** prennent ses multiplicateurs, talents et race compris, et entraînent ce qui vient d’eux : la barre, la puissance et le critique des sorts, Careful Aim. Golden Banana, Mindtap Talisman.
- **Le mana revient par dixièmes de seconde**, et jusqu’à l’instant où un sort se paie (`sim/core/mana.go`, `creditManaRegen`). Deux points perdus à chaque lancer retardaient un sceau de deux secondes au bord de la panne sèche, et tout le combat changeait. De même pour le Paladin.
- **La hâte raccourcit la recharge globale d’un sort** : morsure de serpent, piège, marque, et tous les sorts du Paladin. Un tir, un coup ou une Frappe sacrée la gardent à une seconde et demie (`sim/core/cast.go`, `IgnoreHaste`).
- **Qui frappe avec la Survie se place selon ses armes**, au niveau 60 : deux armes restent au contact, une arme à deux mains vient pour un coup entre deux tirs (`D.detect`, `ManaProfiles.lua`). Strider Kick, Lacerating Strikes ou Predator’s Edge disent seulement qu’il frappe. Sur 673 Chasseurs, la place choisie laisse 0,9 % en moyenne à la meilleure des trois, contre 2,6 % quand les talents décidaient seuls. Au pire 22 % au lieu de 28 % : un tireur sans aucun de ces trois talents, avec deux armes rapides en main. Un Survie à distance gagnerait encore 4 à 6 % à venir frapper entre deux tirs : sa page tire de loin, DeltaSim la suit, et « Régler ma façon de jouer » le dit.
- **Plus le combat est court, plus venir frapper paie.** Sur 235 Chasseurs soutenus par un raid, la place choisie laisse 0,7 % en 180 secondes, 3,0 % en 45 et 4,0 % en 15. C’est presque toujours un tireur qui gagnerait 6 à 7 % à venir donner un coup entre deux tirs. Sans raid, 1,3 % en 45 secondes. DeltaSim ne l’y envoie pas : où se tient un Chasseur est son choix, et ses listes de tir ne changent pas avec la durée.
- **Le style hybride** marche vraiment : tir à 13,19 mètres, coup à 4,99, et le Tir automatique repart une vitesse d’arme après le coup.
- **En mêlée contre cinq cibles ou plus**, Salve passe avant l’approche.
- **L’armure que le Chasseur ignore, son familier la rencontre en entier** (`sim/core/spell_resistances.go`).
- **L’Intelligence d’une amélioration** nourrit aussi Careful Aim, le temps qu’elle dure.
- **Renataki’s Charm of Beasts** attend qu’un des quatre tirs qu’il remet à neuf soit en recharge.
- **Le familier** part de la place du Chasseur, et chaque famille a son départ : le Sanglier charge, le Chien du Magma n’a pas de course. Un félin frappe toutes les deux secondes, ou plus vite selon la bête apprivoisée : DeltaSim lit sa vitesse hors combat (`petSpeed`). C’est lui que la créature regarde quand elle fait face, sinon le Chasseur sans familier.
- **Barrage** renforce Visée, Flèches multiples et Salve. **Strider Kick** partage la recharge de Visée et de Flèches multiples : 71 fois sur 71 dans de vrais combats. **Frappes sauvages** sert aussi ce coup de pied et la Coupure d’ailes. **Efficacité** baisse le coût de ses techniques de mêlée autant que celui de ses tirs, jamais celui des pièges ni de la Marque : l’oublier retirait 1,4 % à qui a ce talent en mêlée.
- **La Marque du chasseur s’éteint** au bout de deux minutes quand il n’a plus de mana pour la relancer.
- **Ce qu’un ensemble donne** en puissance d’attaque ou en critique sert aussi ses tirs.
- **Contre plusieurs ennemis, sept familles ont une technique de plus**, qu’elles gardent pour ce moment-là (`MaxTargets`, `sim/hunter/pets.go`) : Déchirure sauvage du Raptor, Balayage de l’Ours sur trois ennemis, Pincement, Démembrement, Déchirure de tendon, « À moi ! » et Piétinement du Gorille sur quatre. Ce dernier n’en touche qu’un dans la référence : son code lit la zone dans la mauvaise colonne, alors que les fichiers du jeu et son propre commentaire en disent quatre. Le Souffle de lave en touche deux.
- **Un tireur se tient à 12 mètres.** Une flèche, une balle et l’effet d’un arc volent jusqu’à la cible avant de la toucher.
- **Un faucon** arrive une seconde après le lancer, frappe aussitôt et reste 18 secondes. Deux au plus : le troisième prend la place de celui qui partirait le premier (EV-0127). Il lit quatre cinquièmes de la puissance d’attaque à distance de la fiche, plus 14 points par dégât par seconde de la **main droite** (EV-0073). La Marque du chasseur n’y est pas : c’est la cible qui la porte, pour les tirs seulement.
- **Son rythme** suit ce qui n’accélère que les tirs : le carquois, Quick Shots et Tir rapide. Ni le score de hâte ni la vitesse d’attaque ne l’atteignent (EV-0302).
- **Son plongeon** ne rate jamais. Un rang d’Unleashed Fury y ajoute 3 points, un rang de Ferocity 2, sans rien changer à ses chances de critique. Mortal Shots ne le touche pas : ses critiques font le double.

**Paladin.**

- **Un sort vaut ses points du niveau 60.** Trois infobulles donnent ceux du niveau 65.
- **Le Jugement d’autorité** peut rater, jamais être esquivé. **Marteau de courroux** a une recharge globale d’une seconde.
- **Un Jugement atterrit comme un sort à part**, quoi que fasse le sceau : une pièce qui attend un sort offensif lance son dé une fois de plus (EV-0094). Sept pièces : Energetic Rod, Galgann’s Firehammer, Lord Sakrasis’ Scepter, Draconic Infused Emblem, Left Tusk of Umbrinoth, Soulrip Staff, Kindling Stave. Prism of Duality veut des dégâts et ne l’entend pas.
- **Sans les cinq points de Champion de la Lumière**, le Marteau de courroux prend jusqu’à une seconde à lancer et fait repartir le coup blanc de zéro : il ne part que dans les deux dixièmes de seconde qui suivent un coup. Jusqu’à la 0.31, le moteur l’ignorait au niveau 60 et donnait à ces arbres 1 à 14 % de DPS de trop. Vingt combats les tiennent maintenant à 0,31 % de WoWSims au pire (`python tests/low_paladin.py --detail`).
- **Sans Jugement du Croisé**, il pose son sceau avant d’engager et le juge en arrivant. Avec Horion sacré, il commence par Consécration.
- **Le Sceau de piété** laisse rouler les effets de l’arme, pas ceux des bijoux, des talents ni du totem. Warblade of Caer Darrow et Thorncursed Grips, qui réagissent à tout, l’entendent aussi.
- **La frappe du totem et une attaque de plus** ne donnent ni ne prennent d’Écho (Courroux descellé). Une attaque de plus est un coup blanc, et tout coup peut l’accorder sauf elle-même.
- **Ce qu’un coup déclenche vient 10 ms après lui** : les améliorations, puis les frappes du sceau, qui en profitent, puis la charge de Vengeance, dont elles ne profitent pas encore.
- **Terre consacrée** marque l’ennemi : ses 10 % s’ajoutent à tout ce qu’un coup du Sacré lui inflige, la part du Jugement du Croisé comprise (`sim/paladin/consecration.go`). Jusqu’à la 0.33, cette part en était exclue, et l’Horion sacré perdait 0,8 % dans un combat de 45 secondes.
- **Un battement critique de l’Huile d’immolation** donne une charge de Vengeance, celui d’une Consécration non (`sim/paladin/talents_retribution.go`).
- **Un saignement de pièce** prend les multiplicateurs du Paladin, Vengeance comprise. Un effet physique qui touche toujours prend aussi le talent des armes à deux mains (`own.scale`).
- **La frappe du Totem Furie-des-vents** réveille les effets que porte l’arme, comme un coup de cette main.
- **Ses bijoux** attendent qu’il ait marché jusqu’à la cible, 3,6 secondes environ. Serpentbane Crown s’incante une seconde et demie : elle passe avant tout le reste et retient sa liste, pas son arme (`own.casts`, dans `PaladinCombat.lua`).
- **En chemin**, il regarde sa liste toutes les 150 à 350 ms : le premier regard à portée lance le Jugement, et le sceau suit une réaction plus tard, tout de suite avec l’Horion sacré.
- **Un sort mis en file** part à la fin de son temps de recharge, sans que la liste soit relue : Consécration passe alors avant un sceau devenu possible entre-temps, et la Frappe sacrée avant un jugement que la mana permet à peine (`sim/core/spell_queueing.go`). À court de mana, il lit sa liste aussi pendant ces quatre dixièmes de seconde : sans cela, le jugement passait d’abord et rendait plus de mana qu’il n’en coûte, le Sceau d’autorité revenait une seconde plus tôt et partait 1,4 % trop souvent.
- **Ses librams et ses gants de joueur contre joueur** changent un sceau, un jugement ou l’Horion sacré : `D.read`, dans `PaladinCombat.lua`, les nomme un par un.
- **Précision divine** ne rend plus sûrs que les sorts qu’elle nomme : Frappe sacrée, Consécration, Horion sacré et Exorcisme. Ni un sceau, ni un jugement, ni le Marteau de courroux n’en profitent.
- **Le tueur de démons**, l’enchantement (912), ne frappe que les démons.
- **Révélation**, l’enchantement, rend sûr le critique du sort suivant ; **Perspicacité** double son Esprit dix secondes. Aucun sort de Chasseur ne réveille la première en jeu, la seconde lui sert.
- **Le premier sceau** dure trente secondes à partir de son vrai lancer, avant le combat.
- **Consécration**, relancée dès qu’elle est prête, garde le dernier battement de la précédente.
- **Les sceaux et les Échos se lisent avec un temps de réaction**, 150 à 350 ms, comme le ferait un joueur.

**À court de mana, une rotation bascule** pour quelques points. Le Paladin Vindicte le mieux équipé, en raid, fait 727 DPS, 735 avec 10 points de mana en moins au départ, 714 avec 40 en plus (700 combats). Au Chasseur Précision, c’est une incantation de plus ou de moins de Sniper Shot. Avant de conclure sur un écart, décaler `p.mana` de quelques points.

## Le Voleur avant le niveau 60

Sans [la bêta](AVANT-60.md), aucun combat, aucun DPS : la page compare des statistiques ([PROGRESSION.md](PROGRESSION.md#quelles-pièces-proposer)). Les nombres d’ici choisissent seulement quelles pièces sont proposées et dans quel ordre (`basis`, dans `Path.lua`). La bêta remplace ceux qui servent à tuer.

**Avec la bêta**, le moteur joue au niveau du joueur, de face, avec les rangs qu’il a appris (`RogueRanks.lua`, écrit par `tools/rogue_ranks.py`). La créature pare et bloque : ni Attaque sournoise, ni Embuscade, ni Disparition. Un coup d’arme bloqué touche en entier, mais n’est jamais critique. Ce qui revient en deux minutes ou plus n’est pas joué. Débiter ne l’est qu’au rang 2, avec trois points de son talent : ailleurs, il fait perdre 5 à 17 %. Riposte ne l’est pas : de vrais Voleurs en tirent 0,8 % de leurs dégâts. Quand il pare un coup, celui de sa main droite part plus tôt : 0,4 % de DPS. Barman Shanker blesse deux fois moins de face, Toofbreaker frappe deux fois plus, et quatre pièces Defias n’y font rien.

**Comment ils ont été mesurés.** Trois fois, de trois façons qui ne se connaissent pas.

- Un petit modèle : un Voleur tue des monstres de son niveau, l’un après l’autre, avec les rangs de ce niveau, les talents de sa voie, un poison, la marche et le repas entre deux monstres. On ajoute un peu d’une statistique, et on cherche combien de puissance d’attaque raccourcirait autant le tour. Il a servi une fois, il n’est pas dans le dépôt.
- Les combats du niveau 60 de DeltaSim, mesurés contre WoWSims : des tenues des niveaux 45 à 59, vingt secondes contre un monstre de son niveau, sans aucune aide.
- Le petit combat d’[une autre étude](AVANT-60.md), aux niveaux 20 à 50.

En points de puissance d’attaque, avec une épée ou avec une dague :

| Un point de | 10 | 20 | 30 | 40 | 50 | 59 | Combats, 60 | Autre étude, 20 à 50 | Retenu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agilité | 1,4 | 1,4 à 1,6 | 1,5 à 1,6 | 1,6 à 2,2 | 2,1 à 2,3 | 2,3 à 2,4 | 1,5 à 1,7 | | 1,6, puis 1,7 |
| 1 % de critique | 2 | 5 | 7 | 10 à 11 | 13 à 14 | 18 | 16 à 25 | 4 à 12 | 2 à 17 |
| 1 % de toucher | 2 | 3 à 4 | 5 | 8 | 10 | 6 | 8 à 14 | 3 à 8 | 1 à 12 |
| 1 % d’expertise, de face | 3 | 7 | 10 | 15 | 22 | 28 | | 6 à 17 | 2 à 19 |
| 1 % d’expertise, dans le dos | 2 | 4 | 5 | 8 | 12 | 15 | 6 à 15 | | 2 à 19 |
| 1 dégât/s à droite | 10 | 8 à 9 | 8 à 9 | 8 | 8 à 9 | 8 à 9 | 7 à 9 | 9 à 10 | 10 |
| 1 dégât/s à gauche | 2 à 3 | 2 à 3 | 3 | 3 à 4 | 3 à 4 | 3 à 4 | 2 à 5 | 3 à 4 | 2,4 ou 3,6 |

**Une seule ligne suffit**, avec des dagues ou des épées. Les combats du niveau 60, par technique :

| Coup principal | Agilité | 1 % de critique | 1 dégât/s à droite | 1 dégât/s à gauche |
| --- | ---: | ---: | ---: | ---: |
| Attaque pernicieuse | 1,6 | 18 | 9,3 | 3,5 |
| Attaque sournoise | 1,5 | 16 | 7,5 | 4,6 |
| Estropier | 1,7 | 25 | 6,8 | 3,4 |
| Hémorragie | 1,6 | 18 | 9,2 | 1,8 |
| Marque de mort | 1,6 | 16 | 9,2 | 1,7 |

- **Seule la main gauche change**, et un talent le dit : Spécialisation Ambidextrie double ses coups. Elle passe de 2,4 à 3,6 quand ses deux points sont appris.
- **À droite, une arme lente.** Attaque pernicieuse prend tout le coup de l’arme : à dégâts par seconde égaux, 2,8 secondes valent mieux que 1,8. À gauche, c’est l’inverse à partir du niveau 20 : une arme rapide pose son poison plus souvent.
- **L’effet d’une arme** compte presque en entier à droite, et pour plus d’une fois et demie à gauche, comparé aux dégâts de la même main : l’armure n’arrête pas la plupart des effets. Ces nombres viennent de 2 163 essais d’armes dans ces combats.
- **Le type d’arme compte avec un talent**, Hack and Slash. DeltaSim lit ses points appris (`types`, `Path.lua`), et la page le dit sous les statistiques de l’arme : « Hack and Slash : une masse ignore 15 % de l’armure de l’ennemi » (`craft`). Ce que les cinq points apportent, en part des dégâts :

| Arme | À droite | À gauche |
| --- | ---: | ---: |
| Masse, une seule fois pour les deux mains | 4,9 % | 4,9 % |
| Arme de pugilat, dague | 3,6 % | 0,6 % |
| Épée, hache | 1,6 % | 1,0 % |

- **L’Endurance et l’armure** ne raccourcissent presque rien. Elles gardent un petit poids, pour la survie. L’armure s’écrit en gris.
- **Un arc ou une arme de jet** ne compte que par ses statistiques : ses dégâts sont en gris, sa compétence ne coûte rien.

**La dague est une question de techniques, pas de nombres.** Attaque sournoise et Embuscade demandent une dague en main droite. DeltaSim regarde les talents, ceux de la destination d’abord : Estropier, Puncturing Wounds ou Embuscade améliorée font un Voleur à dagues (`W.dagger`).

- **Vers l’arme de sa voie**, le changement est montré avec ses nombres et ce qu’il coûte : « Sans Attaque sournoise ni Embuscade », ou « Pour Attaque sournoise et Embuscade ». Il n’est jamais un gain simple, jamais la pièce choisie pour lui.
- **Dans l’autre sens**, la réponse reste « Type d’arme différent » et l’arme n’est pas proposée.
- Sans aucun de ces talents, l’arme lente est la voie : seul, face à l’ennemi, Attaque sournoise ne se place pas.

**La voie des talents**, « Combat, pour monter de niveau », prend chaque talent le jour où il s’ouvre : Riposte au niveau 20, Agression au 25, les deux armes au 30, Flash of Steel au 35, Poussée d’adrénaline au 40, puis Assassinat. Un point de Spécialisation Ambidextrie apporte de 4 à 7 % de dégâts, un point d’Agression de 4 à 6 %, un point de Flawless Execution de 3 à 4 %, dans le modèle. Les autres en apportent moins. [Mesuré](PROGRESSION.md#lordre-mesuré), aucun autre ordre essayé ne fait gagner plus de 0,3 % du temps. Elle est écrite dans `tools/generate.py` (`ROADS`).

**Les poisons de son niveau.** L’Instantané vient au niveau 20, avec une quête de l’entraîneur, le Mortel au 30. L’Atelier ne montre que les rangs de ce niveau. Un poison et une pierre vont ensemble. Quand une arme est nue, la page Équipement dit lequel poser, puis quelle pierre (`Tips.lua`). Dès le niveau 30, c’est le Mortel à droite et l’Instantané à gauche. Au niveau 60, en DPS de plus, en moyenne sur quatre tenues :

| Droite et gauche | 15 s | 25 s |
| --- | ---: | ---: |
| Mortel, Instantané | 39 | 47 |
| Mortel, Mortel | 36 | 45 |
| Instantané, Mortel | 36 | 42 |
| Instantané, Instantané | 34 | 32 |

Avec un rang plus ancien du Mortel, la première paire et la dernière se valent sur 15 secondes, et la première garde neuf points d’avance sur 25.

**Ses quêtes de classe** : une dague au niveau 10, une bague au 23, une épée vers le 30, une cape au 45, puis Ebon Mask, Whisperwalk Boots ou Duskbat Drape au 50. L’épée est montrée même à qui n’a pas appris les épées. La bague demande de finir seul une course de niveau 23 au donjon d’Ombrecroc : sa lettre arrive au niveau 20.

**Ce qui est supposé** : que la voie des dagues se lit dans les talents, et que les combats du niveau 60 jugent bien les niveaux 45 à 59. Plus bas, seul le modèle parle. L’Esprit rend un peu de vie entre deux combats et n’est pas lu pour un Voleur.

**Jugé par les combats**, sur quatre tenues à chacun des niveaux 45, 50, 55 et 59, une pièce à la fois et sans les bijoux : la première pièce proposée donne en moyenne 93 % de ce que donne la meilleure, et 97 % si l’on met à part Dragon’s Call, dont le dragonnet n’est pas compté avant le niveau 60. Parmi les trois premières, 95 et 100 %. C’est une approximation : les formules sont celles du niveau 60.

`tests/experts/ROGUE.json` garde 38 choix attendus.

## Le Chasseur avant le niveau 60

Sans [la bêta](AVANT-60.md), aucun combat, aucun DPS : la page compare des statistiques ([PROGRESSION.md](PROGRESSION.md#quelles-pièces-proposer)). Les nombres d’ici choisissent seulement quelles pièces sont proposées et dans quel ordre (`basis`, dans `Path.lua`). La bêta remplace ceux qui servent à tuer.

**Avec la bêta**, chaque technique prend le dernier rang appris, les siennes et celles de son familier (`HunterRanks.lua`, écrit par `tools/hunter_ranks.py`). La façon de jouer est celle de 166 vrais Chasseurs (`D.solo`) : son mana part dans la première moitié du combat, et le familier paie Grondement. Il tire de 19 mètres, là où se tiennent les vrais. Ses flèches et son carquois sont lus dans ses sacs ; sans réponse du client, ce que vendent les marchands de son niveau. Celui qui a Strider Kick est joué en mêlée tant qu’il n’a pas choisi sa destination.

WoWSims ajoute 9 points à Visée et à Flèches multiples, mesurés en novembre : ils ont disparu des vrais combats de décembre, la bêta ne les joue pas. Le niveau 60 les garde, comme la référence : environ 0,1 % du DPS.

**Comment ils ont été mesurés.** Deux fois, de deux façons qui ne se connaissent pas.

- Un petit modèle : un Chasseur et son familier tuent des monstres de leur niveau, l’un après l’autre, avec les rangs de sorts connus à ce niveau, les talents d’une voie courante, les munitions et le carquois d’un marchand, la marche et la boisson entre deux monstres. On ajoute un peu d’une statistique, et on cherche combien de puissance d’attaque raccourcirait autant le tour. Il a servi une fois, il n’est pas dans le dépôt.
- Les combats du niveau 60 de DeltaSim, mesurés contre WoWSims : des tenues du niveau 59, vingt secondes contre un monstre de son niveau, sans aucune aide.

Qui tire, Maîtrise des bêtes et Précision ensemble, en points de puissance d’attaque à distance :

| Un point de | 10 | 20 | 30 | 40 | 50 | 59 | Combats, 60 | Retenu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agilité | 2,2 | 2,1 à 2,3 | 2,4 | 2,5 à 2,6 | 2,5 à 2,7 | 2,6 à 2,7 | 2,6 à 2,8 | 2,4 |
| Intelligence, avec Careful Aim | | 1,0 | 1,1 | 1,3 | 1,2 à 1,4 | 1,3 à 1,6 | 1,0 | 1,2 |
| 1 % de critique | 4 | 7 à 8 | 12 à 13 | 19 à 22 | 25 à 31 | 31 à 40 | 31 à 40 | 4 à 33 |
| 1 % de toucher | 4 | 8 à 10 | 13 | 19 à 20 | 25 à 28 | 31 à 35 | 28 à 38 | 4 à 33 |
| 1 dégât/s de l’arc | 8 | 11 | 8 à 9 | 8 à 11 | 8 à 11 | 8 à 9 | 10 | 9 |
| 1 dégât/s de l’arme de mêlée | 0,4 | 0,4 | 0,4 à 1,9 | 0,4 à 1,9 | 0,3 à 1,9 | 0,3 à 1,9 | | 0,4 ou 1,9 |

- **Le critique et le toucher valent plus de deux fois le compte habituel** : le familier les reprend en entier, avec un dixième de la puissance d’attaque (`sim/hunter/pets.go`).
- **L’arc compte moins qu’une arme de mêlée pour un Guerrier**, 9 au lieu de 14 : la puissance d’attaque nourrit aussi le Tir des arcanes, la Morsure de serpent et le familier, qui ne lisent pas l’arc.
- **La vitesse d’un arc ne change pas l’ordre.** À dégâts par seconde égaux, de 1,8 à 3,4 secondes, elle déplace ses dégâts de −14 à +20 %, dans un sens ou dans l’autre selon le niveau et les talents. Un arc lent donne une plus grosse Visée, un arc rapide déclenche plus souvent la hâte de Quick Shots. Et une incantation ne fait perdre aucun tir automatique : il se prépare pendant ce temps (`sim/core/attack.go`). L’effet d’un arc compte pour ce qu’il inflige, de 2 à 11 % de ses dégâts, sur les dix-neuf dont la référence donne les dégâts et la fréquence (`tools/gear.py`).
- **Deux voies de talents**, dans [un ordre mesuré](PROGRESSION.md#lordre-mesuré). Maîtrise des bêtes : Summon Hawk au niveau 25, Courroux bestial au 40. Précision finit sur les talents du raid : Careful Aim avant les morsures, Rapid Recuperation et la spécialisation des armes à distance avant Tir des Arcanes amélioré, Sniper Shot au 40.
- **Deux talents changent les poids dès qu’ils sont appris.** Cinq points de Careful Aim font de chaque point d’Intelligence un point de puissance d’attaque. Les faucons de Summon Hawk frappent avec ce que l’arme de mêlée ajoute à cette puissance (`sim/hunter/summon_hawk.go`).
- **La Force et l’expertise s’écrivent en gris** pour qui tire. « +14 puissance d’attaque » s’écrit une fois : le nombre vaut pour les coups et pour les tirs.
- **Une arme de mêlée porte des statistiques.** Son effet ne compte pas pour qui tire : il attend un coup. Avec une arme à deux mains, chaque arme à une main se lit avec la meilleure seconde arme que l’on puisse prévoir, à partir du niveau 20. Une seconde arme qu’il n’a pas encore compte pour les trois quarts.
- **Son carquois et ses munitions** apportent plus que la plupart des pièces, et aucune liste de pièces ne les montre. La page Combat les dit, sous « Tes tirs » : aucun carquois dans les sacs, ou de meilleures munitions chez les marchands. Le client donne l’objet de la case des munitions et la classe de chaque sac (`C.Shots`, `Character.lua`). La référence donne ce que chaque flèche et chaque balle ajoute. Le niveau de celles des marchands vient de deux guides de WoW Forever. Quand le client ne répond pas pour un sac, la page rappelle la règle et n’annonce aucun manque.
- **Les mailles attendent le niveau 40**, comme chez l’entraîneur. Avant, elles sont annoncées dans « Plus tard ».

**Qui frappe avec la Survie** a sa propre ligne, une pour chaque façon de jouer. DeltaSim la choisit d’après la destination des talents, « Survie en mêlée » ou « Survie hybride », sinon d’après les talents appris : Predator’s Edge, Strider Kick ou Lacerating Strikes. En points de puissance d’attaque des deux sortes :

| Un point de | Mêlée, combats | Retenu | Hybride, combats | Retenu |
| --- | ---: | ---: | ---: | ---: |
| Force, puissance d’attaque de mêlée | 0,60 à 0,64 | 0,65 | 0,31 à 0,39 | 0,4 |
| Puissance d’attaque à distance | 0,36 à 0,40 | 0,35 | 0,61 à 0,69 | 0,6 |
| Agilité | 1,8 à 2,0 | 1,9 | 2,3 à 2,4 | 2,2 |
| 1 % de critique, au niveau 60 | 23 à 28 | 23 | 20 à 22 | 22 |
| 1 % de toucher, au niveau 60 | 34 à 37 | 29 | 18 à 20 | 22 |
| 1 dégât/s de la main droite | 7 à 9 | 8 | 4,5 à 5,7 | 6 |
| 1 dégât/s de la main gauche | 2,5 | 2,5 | 0 | 0,1 |
| 1 dégât/s de l’arc | 2 | 2 | 5 à 6 | 5 |

- **Un bonus à distance seulement**, comme les 3 % de toucher de Trueaim Gauntlets, vaut la moitié d’un bonus complet pour les deux.
- **La vitesse compte pour eux.** L’hybride entre pour un seul coup entre deux tirs : c’est le poids de ce coup qui compte, pas sa fréquence, et aucune paire d’armes ne lui est proposée. À dégâts égaux, une arme à deux mains de 2,8 secondes y perd deux cinquièmes de ses dégâts sur une de 3,8. En mêlée, moins d’un dixième. Un arc de 3 secondes laisse le temps d’aller et de revenir.
- **Une arme rapide en main gauche.** Elle frappe aussi avec la puissance d’attaque, et ses coups ouvrent plus souvent Mongoose Bite. Dans les combats, à dégâts égaux, une arme de 1,5 seconde y vaut 54 points de plus qu’une de 2,4. Black Menace et Coldrage Dagger passent devant les épées de leur niveau. En mêlée, deux armes et une arme à deux mains se valent à peu près : de −3 à −62 points pour l’arme à deux mains, dans le modèle, avec un quart de dégâts par seconde de plus.

**Ce qui est supposé** : le critique par point d’Agilité avant le niveau 60, une droite entre les deux bouts que donne Classic, 3,5 points pour 1 % au niveau 1 et 53 au niveau 60, et la part des coups de mêlée d’un Chasseur qui tire, un vingtième. Plus bas, la bêta joue ses combats à chaque niveau.

**Jugé par les combats**, sur quatre tenues à chacun des niveaux 45, 50, 55 et 59, une pièce à la fois et sans les bijoux : la première pièce proposée donne en moyenne 91 % de ce que donne la meilleure en Maîtrise des bêtes, 92 % en Précision, 92 % en mêlée, 90 % en hybride. Parmi les trois premières, 95 à 100 %. C’est une approximation : les formules sont celles du niveau 60.

`tests/experts/HUNTER.json` garde 28 choix attendus.

## Où l’écart reste le plus grand

1 000 combats par cas, les séries enregistrées dans `tests/`.

- **Chasseur hybride** : +0,8 % sans aide de raid, à court de mana, et +0,6 % contre quatre ennemis, où il pose un piège de plus tous les quatre combats.
- **Paladin à Horion sacré** : jusqu’à +0,5 % en raid. **Courroux descellé** contre quatre ennemis : +0,7 %.
- **Chasseur en mêlée contre huit cibles** : la seconde Salve part dans 51 % des combats, et dans 58 % des 140 lus dans la référence.
- **Familiers** : 0,19 % sur le total des dix-neuf familles, 0,44 % au pire. Contre trois ennemis, 0,16 % et 0,39 %, sans le Gorille, qui frappe exprès plus d’ennemis que dans la référence.
- **Une pièce changée** : le sens est toujours le bon, l’ampleur à 2,3 DPS près. Chasseur en mêlée sans bijou, −14,7 contre −15,8 ; sans torse, −27,6 contre −29,6.
- **Voleur** : 0,35 % au pire, les deux Combat en raid avec la meilleure tenue.
- **Quarante personnages tirés au hasard**, pièces, enchantements, groupe, boissons et adversaire : 0,33 % en moyenne pour le Chasseur comme pour le Paladin. Deux Chasseurs dépassent 1 % : un hybride contre quatre ennemis, pour les pièges, et un Maîtrise des bêtes à court de mana, avec Golden Banana (`python tests/any_check.py HUNTER 40`).
- **Un petit gain** : Deathbringer en main gauche avec Croisé donne +1,1 ± 0,6 DPS sur 8 000 combats, et −0,3 ± 2,4 dans la référence sur 2 000. Elle ne tranche pas. `python tests/loot_reference.py --offhand` refait la mesure.

## Les effets qui ne sont pas comptés

DeltaSim répond alors « À vérifier », ou « Au moins » quand l’effet ne peut qu’ajouter. Au niveau 60, cela concerne 24 pièces du Voleur, 35 du Chasseur et 34 du Paladin, et quelques enchantements, dont Grand Crusader. WoWSims ne dit pas non plus ce qu’elles valent.

| État | Voleur | Chasseur | Paladin | Ce qui manque |
| --- | ---: | ---: | ---: | --- |
| Fréquence à renseigner | 8, et Grand Crusader | 13 | 12 | La référence ne dit pas combien de fois l’effet se déclenche |
| Dégâts à mesurer | 9 | 9 | 8 | Ceux de la créature qu’elle invoque |
| Non simulé | 7 | 13 | 14 | La règle elle-même |

Pour le Voleur, [EFFETS.csv](../EFFETS.csv) passe en revue 392 effets, un par ligne, avec leur état.

**Donner sa mesure.** Dans l’Atelier, salle **Pièces**, l’emplacement demande la fréquence ou les dégâts d’une invocation entière. Sans réponse, l’effet vaut zéro. Avec une réponse, la pièce reste « À vérifier », et l’hypothèse est écrite. Les dégâts d’une créature sont répartis sur sa durée, sans marche ni mort. Celle de Grand Crusader vaut pour les deux armes, chacune avec ses tirages. Aucun taux n’est déduit de Croisé.

**Pour lever une alerte**, il faut des combats réels : les coups de chaque main, les déclenchements et leurs instants, ou les dégâts d’une invocation entière, avec la cible et la durée.

`python tests/c3_reference.py --without` compare quatorze effets à la référence, un par un : leurs dégâts à 4 % ou 0,25 DPS près, le total à 2 %. Fingerbreaker Stamp suppose que le porteur saigne pendant tout le combat.

## Les pièces du Voleur, une par une

Chaque pièce qui a un effet, chaque enchantement et chaque huile d’arme, chaque ensemble jusqu’à chacun de ses paliers : 799 changements, joués un par un dans WoWSims, à la place de ce que porte le profil. Trois façons de jouer, en raid pendant 180 secondes : Hémorragie et Marque de mort avec les talents et les épées d’un joueur, deux armes avec Débiter, et Estropier. `tests/rogue_wear_refs.json` garde les nombres, `python tests/rogue_check.py` les compare.

Celles dont la règle surprend, avec Hémorragie, en DPS : le gain contre la pièce du profil, puis ce que l’effet fait lui-même. Jusqu’à la version 0.27.0, la plupart étaient fausses sans que la fenêtre prévienne.

| Pièce | WoWSims | DeltaSim | Son effet, WoWSims | DeltaSim | La règle |
| --- | ---: | ---: | ---: | ---: | --- |
| Gnomish Battle Chicken | +18,8 | +19,0 | 14,8 | 14,8 | Sa furie : dix secondes deux fois plus vite, avec 100 dégâts de plus par coup |
| Scented Runewood Brooch | −11,2 | −12,2 | 0 | 0 | Elle ne pique que les Furbolgs |
| Ragged John’s Neverending Cup | −11,2 | −12,2 | · | · | WoWSims ne la boit pas, elle coûte Force et Agilité |
| Barman Shanker, main droite | −8,9 | −9,3 | 12,7 | 12,6 | Son saignement est double quand on frappe de dos |
| Bolt’s Charged Eyeball | +17,1 | +16,5 | 28,9 | 28,7 | Il réagit aussi aux dégâts sur la durée |
| Prism of Duality | −6,0 | −7,1 | 0 | 0 | Un poison n’est pas un sort lancé |
| Highborne Research Tablet | +1,0 | +0,4 | 12,5 | 12,6 | De même |
| Darkmoon Card: Maelstrom | +4,7 | +3,8 | 16,1 | 16,1 | Elle réagit aussi à Garrot, Rupture et Marque de mort qui se posent |
| Gut Ripper, main droite | −33,1 | −33,2 | 7,1 | 7,2 | Sa blessure est plus profonde sous 25 % de vie |
| Vis’kag the Bloodletter, main droite | +40,9 | +40,4 | 11,7 | 11,5 | De même |
| Demonfork, main droite | −1,0 | −1,3 | 5,5 | 5,4 | Ses battements ne sont jamais critiques |
| Torturing Poker, main droite | −79,0 | −80,1 | 12,2 | 12,2 | Un sort d’objet rate selon les niveaux seuls |
| Everlook Pathcarver | −6,6 | −9,5 | 2,7 | 2,7 | L’armure réduit son coup |
| Sword of Zeal, main droite | +15,9 | +14,3 | · | · | Ses 10 dégâts prennent les multiplicateurs du personnage |
| Felstriker, main droite | +10,3 | +10,7 | · | · | Son effet commence avec le coup |
| Shadow Oil, main droite | −8,0 | −12,2 | 4,7 | 4,7 | L’huile gagne des dégâts à chaque niveau |
| Book of the Dead, main gauche | −361,0 | −361,8 | 15,9 | 15,9 | Le squelette rate et érafle selon son niveau, pas celui du personnage |

Les ensembles qui changent un combat comptent tous, dont Defias Leather (4 pièces), Spider’s Kiss (2), Teachings of the Furbolgs (2), Wildheart Raiment (5) et Bonescythe Armor (4 et 8).

**L’écart.** 1 500 combats par changement dans DeltaSim, 800 à 8 000 dans WoWSims. Le combat entier est à 0,22 % en moyenne, 0,88 % au pire, et aucun gain de plus de 5 DPS n’a le mauvais signe. L’effet de chaque pièce que WoWSims joue est à 0,06 DPS en moyenne, 0,69 au pire.

**Ce que WoWSims ne joue pas, et que DeltaSim compte.** L’effet de douze armes trop faibles pour le niveau 60, dont Sliverblade, Darkwater Talwar et Iron Knuckles : leur fréquence et leurs dégâts viennent des données du jeu, au plus 5 DPS. Rien ne les confirme.

**Ce que personne n’a mesuré en jeu**, WoWSims compris : la fréquence de Wildheart Raiment, les 5 % par point de combo de Bonescythe Armor, et les seules attaques qu’il rend critiques.

## Les pièces du Chasseur et du Paladin

Chaque pièce qui a un effet que le moteur joue, une à la fois, en raid pendant 180 secondes, à la place de ce que porte le profil : 490 changements. Un arc va au Chasseur qui tire, une arme à une main à celui qui se bat au corps à corps, une arme à deux mains à l’hybride. Le Paladin a son arme à deux mains. `tests/class_wear_refs.json` garde les nombres, `python tests/class_check.py --all` les rejoue, `tools/class_wear.py` les refait. L’effet d’une pièce est ce qu’elle fait elle-même. 1 500 combats par pièce de Chasseur dans DeltaSim, 300 pour le Paladin, 2 000 dans WoWSims.

| | Pièces | Combat entier, écart moyen | Au pire | Leur effet, écart moyen |
| --- | ---: | ---: | ---: | ---: |
| Paladin Vindicte | 200 | 0,30 % | 1,10 % | 0,12 DPS |
| Chasseur en mêlée | 154 | 0,26 % | 0,83 % | 0,03 DPS |
| Chasseur hybride | 48 | 0,18 % | 0,39 % | 0,10 DPS |
| Chasseur Précision | 88 | 0,35 % | 1,08 % | 0,01 DPS |

Celles qui valent le détour, avec leur gain contre la pièce du profil. Jusqu’à la version 0.30.0, la fenêtre répondait « À vérifier ».

| Pièce | Pour qui | WoWSims | DeltaSim | Son effet |
| --- | --- | ---: | ---: | --- |
| Black Grasp of the Destroyer | Paladin Vindicte | +23,7 | +25,7 | 8 points de mana à chaque coup qui touche |
| Gnomish Battle Chicken | Chasseur en mêlée | +20,9 | +22,1 | Le poulet frappe pour 15 DPS, et son cri accélère les coups |
| Gnomish Battle Chicken | Paladin Vindicte | +17,7 | +16,9 | De même |
| Rumination | Chasseur en mêlée | +16,2 | +16,7 | Frappe encore après un coup raté : 13 DPS |
| Hexcalibur | Paladin Vindicte | +14,4 | +17,3 | 50 points de puissance des sorts pendant 10 s |
| Nightfall | Paladin Vindicte | +7,7 | +6,7 | 15 % de dégâts des sorts en plus sur la cible, qui servent aussi au groupe |
| Black Grasp of the Destroyer | Chasseur Précision | +3,6 | +2,0 | De la mana à chaque tir |

Celles dont la règle surprend, et ce que leur effet fait lui-même, en DPS. Jusqu’à la version 0.28.0, il était faux sans que la fenêtre prévienne.

| Pièce | Pour qui | WoWSims | DeltaSim | La règle |
| --- | --- | ---: | ---: | --- |
| Iceblade Hacker | Chasseur en mêlée | 47,9 | 48,1 | Un coup qui touche toujours peut être critique, et la frappe du totem réveille l’arme |
| Iceblade Hacker | Paladin Vindicte | 58,8 | 58,7 | Comme pour le Chasseur |
| Warblade of Caer Darrow | Paladin Vindicte | 27,6 | 27,5 | Son talent des armes à deux mains compte aussi pour l’effet |
| Torturing Poker | Chasseur en mêlée | 9,6 | 9,6 | La frappe du totem réveille l’arme |
| Thorncursed Grips | Paladin Vindicte | 1,6 | 1,6 | Il réagit aussi aux battements de Consécration |
| Bolt’s Charged Eyeball | Chasseur en mêlée | 6,9 | 6,9 | Il réagit aussi aux dégâts sur la durée |
| Bolt’s Charged Eyeball | Chasseur Précision | 5,0 | 5,0 | Chaque battement d’une morsure peut le réveiller |

**Le gain d’une pièce** est à 3 DPS près en moyenne chez le Paladin, à 1 ou 2 DPS près chez le Chasseur. Le Paladin finit à court de mana : cinq gants à la place d’une pièce de son ensemble valent 5 DPS de trop.

**Les arcs, les arbalètes et les fusils.** Leur effet n’était pas compté du tout. Les plus forts, avec le gain contre l’arc du profil :

| Arme | WoWSims | DeltaSim | Son effet, WoWSims | DeltaSim |
| --- | ---: | ---: | ---: | ---: |
| Dwarven Hand Cannon | +4,8 | +6,0 | 9,8 | 9,8 |
| Featherstorm Longbow | +18,7 | +19,4 | 8,7 | 8,7 |
| Shell Launcher Shotgun | −0,3 | −1,1 | 7,1 | 7,0 |
| Bow of Searing Arrows | −12,4 | −12,0 | 6,7 | 6,7 |
| Buriza-Do Kyanon | +20,4 | +21,7 | 6,5 | 6,6 |
| Cremation Longbow | −8,7 | −8,2 | 6,5 | 6,4 |
| Dark Iron Rifle | −6,4 | −6,0 | 6,2 | 6,2 |
| Blunderflame Bone Bow | −8,8 | −9,1 | 5,4 | 5,4 |
| Galgann’s Fireblaster | −15,5 | −15,1 | 5,4 | 5,4 |
| Hurricane | −3,7 | −2,9 | 5,3 | 5,3 |

**Ce que WoWSims ne joue pas, et que DeltaSim compte** : l’effet d’armes de bas niveau, comme pour le Voleur, jusqu’à 6 DPS pour Excavator’s Brand. Rien ne le confirme.

**Un bijou à activer qui rend de la mana** change ce que lance un personnage à court de mana. Le sens est le bon, l’ampleur à 2 DPS près : Golden Banana, +3,6 contre +5,2 pour le Chasseur Précision.

## Le Paladin Protection

Au niveau 60, il se bat contre le même boss que le Guerrier Protection, qui le frappe toutes les trois secondes : [les coups du boss](CLASSES.md#les-coups-du-boss) disent comment, et ce que vaut un combat. Il lit de combien il tiendrait plus longtemps sans soins, et avec Maj ce que la pièce change à sa menace et à son DPS. **Ton but**, dans les Réglages, dit laquelle des trois mesures juge une pièce.

Avant le niveau 60, il lit [sa survie](AVANT-60.md#les-trois-tanks), ou [ses dégâts](AVANT-60.md#les-dégâts-dun-tank) contre deux élites d’un donjon s’il choisit ce but.

**Ses écarts contre WoWSims**, en moyenne et au pire (`tests/tank_check.py`). DeltaSim joue 3 000 combats par cas, 1 500 d’une durée tirée, 1 000 pour un talent ou une habitude, 300 pour une pièce.

| | Cas | Ce qu’il encaisse | Menace | Dégâts |
| --- | ---: | ---: | ---: | ---: |
| Les deux bâtis de la page, seul, en raid, préparé, de 45 s à 5 min | 26 | 0,18 %, 0,85 % | 0,15 %, 0,86 % | 0,13 %, 0,67 % |
| Les mêmes, durée tirée | 26 | 0,18 %, 0,81 % | 0,12 %, 0,77 % | 0,12 %, 0,65 % |
| Deux, trois et quatre cibles | 6 | 0,07 %, 0,20 % | 0,08 %, 0,22 % | 0,09 %, 0,19 % |
| Un talent, une habitude ou un peuple à la fois | 74 | 0,12 %, 0,42 % | 0,09 %, 0,35 % | 0,10 %, 0,36 % |
| Une pièce, un enchantement ou les pièces d’un ensemble à la fois | 213 | 0,24 %, 0,77 % | 0,27 %, 0,59 % | 0,30 %, 0,67 % |

Ce qu’un changement apporte s’écarte en moyenne de 0,21 point pour la tenue et de 0,13 point pour le reste. Aucun changement de plus de 0,75 % n’a le mauvais signe. Le pire vient de ses combats de 45 secondes au bâti équilibré, où il encaisse 0,3 à 0,6 % de moins que dans WoWSims, sur 100 000 combats. De la cinquième à la quinzième seconde, la référence donne l’Inspiration de son soigneur un peu moins souvent que plus tard : c’est environ un quart de l’écart. Le reste n’est pas expliqué.

**Sa rotation** est la liste de la page de la référence (`default.apl`). Il engage avec le Sceau du croisé et le juge aussitôt, puis garde le Sceau de fureur. Le jugement part dès qu’il est prêt, hors du temps de recharge global. Ensuite, dans l’ordre : Consécration, Horion sacré s’il l’a, Bouclier sacré, Frappe sacrée, Exorcisme contre un mort-vivant ou un démon. Templar’s Bulwark part tout de suite.

| | Mana | Recharge | Ce que cela fait |
| --- | ---: | ---: | --- |
| Sceau de fureur | 200 | 30 s | 29 et 8,2 % des dégâts des sorts à chaque coup qui touche. Avec un bouclier, il absorbe autant |
| Jugement de fureur | 91 | 10 s, 8 avec le talent | 125 à 137 et 35 % des dégâts des sorts |
| Consécration | 565 | 8 s | Tous les ennemis, et la marque de Terre consacrée |
| Bouclier sacré | 240 | 10 s | 30 % de blocage en plus, quatre charges. Chaque blocage rend 181 et 6,5 % des dégâts des sorts, menace 20 % plus forte |
| Frappe sacrée | 20 | 10 s, 6 avec Shieldsworn | La moitié de cette somme : l’arme, 81 à 105, 43 % des dégâts des sorts |
| Shieldsworn | | avec Frappe sacrée | 181 et 6,5 % des dégâts des sorts tant que Bouclier sacré a une charge, menace 20 % plus forte |
| Templar’s Bulwark | 110 | 5 min | Absorbe autant que toute sa vie, 8 s |

Fureur vertueuse multiplie sa menace par 1,8, et encore par 1,9 ce qui est du Sacré : Consécration, sceau, jugement et bouclier en font donc presque deux fois plus que le même coup de masse.

**Sa mana borne sa menace.** Avec une barre pleine sans fin, il ferait 29 % de menace de plus, seul. En trois minutes, WoWSims lui compte 3,7 Consécrations seul et 18,7 en raid, pour 22 possibles : c’est la première chose qu’il ne peut plus payer. Le Jugement de sagesse d’un autre Paladin vaut 8 % de menace au bâti équilibré et 19 % au bâti de menace. Une potion ou une rune de mana compte donc dans sa préparation, et l’Intelligence comme la mana par cinq secondes se pèsent sur la page Combat quand son but n’est pas de tenir. Une rune coûte de la vie : ce n’est pas compté.

**Le Sceau de piété fait plus de menace que le Sceau de fureur**, dans WoWSims aussi : 6 % de plus au bâti équilibré, 9 % au bâti de menace, pour 2,6 % de survie en moins, celle qu’absorbait l’autre sceau. L’habitude est dans la salle Adversaire. La page de la référence garde le Sceau de fureur, l’addon aussi.

**Ses habitudes**, dans la salle Adversaire : le sceau, engager sans Sceau du croisé (15 % de menace en moins), laisser Consécration de côté (12 % en moins).

**Sa préparation** est celle de sa page, sans charge de sapeur, et son groupe est le sien : le Cri démoralisant d’un Guerrier, mais ni Malédiction de faiblesse ni Justification ; Épines, l’Aura de vindicte qu’il porte, Jugement de sagesse.

**Ses règles à ne pas reperdre.**

- **Rétribution** garde jusqu’à quatre coups, pour un blocage ou un critique reçu. Le coup blanc suivant, même raté, les donne tous au même instant, et chacun réveille le sceau et l’arme. Une frappe du Totem Furie-des-vents les dépense pour rien.
- **Le sceau frappe 10 ms après le coup**, et ni lui ni Shieldsworn ne réveillent une pièce. La pose de Consécration, elle, compte comme un sort qui touche chaque ennemi : Jugement de sagesse et les pièces l’entendent, ses battements non.
- **Frappe sacrée avec Shieldsworn** part du bouclier : elle ne réveille jamais le Totem Furie-des-vents.
- **Ce qui absorbe se vide dans l’ordre** : la bulle d’une pièce, Templar’s Bulwark, puis celle du Sceau de fureur. Une bulle nouvelle remplace la précédente, elles ne s’ajoutent pas.
- **Le Sceau du croisé accélère de 40 %** celui qui le porte avant l’engagement. Le sceau qui le remplace au départ étire ce qui reste du premier coup, de 50 millisecondes en moyenne. Une fois sur cinquante, un coup du boss tombe alors après Templar’s Bulwark plutôt que dessous : 0,1 % de ce qu’il encaisse en 45 secondes.
- **Iron Creed** baisse ce qu’il prend pendant six secondes après chaque Frappe sacrée, qu’elle touche ou non.

**Ses ensembles et ses reliques.** Sont joués : Battlegear of Eternal Justice à 3 pièces (100 points de mana, un jugement sur cinq), Justice Armor à 5 (Horion sacré une seconde plus tôt), Justice Battlegear à 5 (le jugement une demi-seconde plus tôt), Justice Battleplate à 4 (expertise), Lightforge et Soulforge, The Gladiator, Deathbone, Bloodmail. Steadfast Libram renforce son bouclier de 30 % tant que Bouclier sacré est actif, Libram of Fervor le Jugement du Croisé. The Darksoul ne donne sa défense qu’à un forgeron : elle est comptée, et l’infobulle le dit. Sont dits et non comptés : Redemption Armor à 2 et 4 pièces, Chain of the Scarlet Crusade à 4 et 6, Libram of Hope, Libram of Divinity, et 2 % de dégâts contre les morts-vivants de quatre petits ensembles.

**Ce qui n’est pas joué**, en plus de [ce qui ne l’est pour aucun tank](CLASSES.md#les-coups-du-boss) : le Jugement de lumière, les soins qu’il lance, Imposition des mains, le Jugement du Croisé d’un autre Paladin sur les autres créatures, et la Forme de pierre du Nain, que la référence garde pour quand sa vie tombe bas.

### À mesurer en jeu pour le Paladin Protection

- **Ce qu’une potion, une rune ou le Jugement de sagesse lui rend** fait une demi-menace par point dans la référence. Un compteur de menace le dirait en un combat.
- **Le Sceau de piété contre le Sceau de fureur**, trois minutes chacun, à la même tenue : « Mes vrais combats » a les dégâts, pas la menace.
- **Les noms français** de Templar’s Bulwark et de Shieldsworn. Le nom du client passe avant celui de l’addon.

## Le Paladin Sacré

Au niveau 60, un Paladin qui soigne lit des **HPS** : les soins par seconde que sa mana peut tenir jusqu’à la fin du combat. C’est ce que ses sorts peuvent soigner, pas ce qu’affichera un compteur ([ce que vaut une pièce pour un soigneur](CLASSES.md#les-soins)). Il a son propre moteur, celui des lanceurs de sorts, à côté de celui qui frappe : `Healers.lua` pour ce que tous les soigneurs partagent, `PaladinHeal.lua` pour lui. Vindicte n’a pas bougé, à la décimale près.

Avec la tenue d’essai de WoWSims, puis une tenue de raid, en HPS, chaque durée à un cinquième près :

| | 15 s | 45 s | 180 s | 300 s |
| --- | ---: | ---: | ---: | ---: |
| Une personne, en raid | 1 645 | 1 211 | 710 | 631 |
| Un groupe, en raid | 1 738 | 1 218 | 711 | 632 |
| Une personne, tenue de raid | 2 234 | 1 860 | 1 207 | 1 108 |
| Un groupe, tenue de raid | 2 314 | 1 877 | 1 207 | 1 108 |

Seul, sans aucune aide, 704 en quarante-cinq secondes et 301 en trois minutes. Un groupe ne change presque rien : il n’a qu’un sort qui soigne plusieurs personnes, et il coûte cher. Oath of Light, posé sur celui qui prend les coups, ajoute 350 à 600 points à chacun de ses soins sur lui : sans ce talent, il perd 42 % de ses soins en trois minutes.

**Ce que vaut un point**, en points de soin, sur une personne. « 2,3 » : un point d’Intelligence soigne autant que 2,3 points de soin. À 0,4 près au plus pour l’Intelligence et l’Esprit, à 0,7 pour la mana, à deux à dix points pour le critique.

| | Durée | Intelligence | Esprit | Mana par 5 s | 1 % de critique |
| --- | --- | ---: | ---: | ---: | ---: |
| Tenue d’essai | 15 s | 0,4 | 0 | 0 | 19 |
| | 45 s | 3,6 | 0,2 | 1 | 38 |
| | 180 s | 2,3 | 0,9 | 4 | 25 |
| Tenue de raid | 45 s | 1,6 | 0,1 | 0 | 42 |
| | 180 s | 1,8 | 0,4 | 2 | 30 |

Le critique vaut le double de ce qu’il vaut à un Prêtre : Illumination rend 70 % du prix de chaque soin critique, et Infusion of Light en fait partir un autre plus vite. DeltaSim ne se sert pas de ces points pour répondre : il joue les combats avec la pièce.

### Comment il compte sa mana

L’Éclair lumineux rang 5 est son sort le plus économe : il reçoit tout ce qu’Oath of Light ajoute, pour 115 de mana. C’est aussi celui qu’il répète. Les trois allures du Prêtre, qui opposent un sort fort à un sort économe, lui feraient perdre des soins. Il compare donc ce qu’il peut dépenser chaque seconde jusqu’à la fin, potions prêtes et mana qui revient comprises, à ce que coûte la chaîne de ce rang :

| Ce qu’il a | Ce qu’il fait |
| --- | --- |
| Trois fois assez, et un groupe | Light’s Vigil, puis l’Horion sacré qui la déclenche |
| Un quart de trop | Lumière sacrée sous Infusion of Light, sinon Horion sacré, sinon Éclair lumineux au dernier rang |
| Presque assez (0,85), avec une potion ou une rune qui reviendrait avant la fin | la même chose : elle part plus tôt, et resservira |
| Moins | Éclair lumineux rang 5 |
| Moins de la moitié | il se repose d’une traite, jusqu’à ce que sa mana ait un dixième d’avance sur le combat, ou qu’une potion revienne |

**Faveur divine** va à l’Horion sacré quand il est à l’aise : critique à coup sûr, il ouvre quinze secondes de Lumières sacrées rapides. Sinon elle attend une Lumière sacrée déjà rapide.

Chaque seuil a été déplacé, sur soixante combats différents (15 secondes à 7 minutes, seul ou en raid, deux tenues) : aucun autre ne fait mieux de plus de 0,3 % en moyenne. Boire tôt rapporte jusqu’à 5 % d’un combat de trois minutes. Une seule autre façon ferait mieux : vider sa mana, puis ne plus soigner personne pendant une minute entière, 7 à 11 % de plus seul pendant trois à sept minutes. Aucun soigneur ne joue ainsi, et DeltaSim ne le compte pas.

Ses réponses ne vont pas et viennent avec la durée : sur 56 pièces et dix durées, d’une minute à cinq et demie, aucune réponse nette ne s’inverse quand le combat dure trente secondes de plus. Deux passent une seule fois de « moins bien » à « mieux », parce que la mana finit par compter plus que la force.

**D’où vient cette liste.** WoWSims n’en publie pas. La sienne s’appelle « Holy Testing » : elle change de sort à 80 et à 50 % de mana, sans regarder combien de temps le combat dure encore, et vise au hasard. Le même personnage soigne avec elle 943 HPS en quarante-cinq secondes et 596 en trois minutes, contre 1 215 et 719 avec celle de DeltaSim. Le « ? » à côté d’une réponse le dit au joueur.

### Ce qui est simulé

- **Ses sorts** : Lumière sacrée au dernier rang, et le rang du livre à cocher dans l’Atelier, Éclair lumineux aux rangs 5 et 6, Horion sacré, Light’s Vigil, Faveur divine. Oath of Light est sur celui qui prend les coups avant le premier.
- **Ses talents** : tous ceux qui changent un soin, dont Illumination, Infusion of Light, Holy Power, Lumière guérisseuse, Boundless Light, Reverence.
- **La mana**, comme pour le Prêtre : l’Esprit et la règle des cinq secondes, la potion, la rune, le totem, Innervation. Ses bénédictions, Sagesse et Rois, sont dans la préparation du raid.
- **Ses pièces** : ses librams, ses gants d’Éclair lumineux, les cinq pièces de Lightforge et de Soulforge, Freethinker’s, Justice, Green Dragon Mail, et tout ce qui sert à n’importe quel soigneur. **L’ordre de deux bijoux à activer** est mesuré pour lui.

### Ses écarts

Les mêmes personnages, avec la même liste écrite pour WoWSims (`tests/heal_paladin.py`), 3 000 combats de chaque côté, d’une seule durée :

| | Cas | Écart moyen | Le plus grand |
| --- | ---: | ---: | ---: |
| Une personne : 15 à 300 s, seul ou en raid, deux tenues | 7 | 0,08 % | 0,18 % |
| Un groupe de cinq, de même | 7 | 0,20 % | 0,45 % |
| Un talent, un autre peuple, une aide du raid, le livre | 24 | 0,26 % | 0,50 % |
| Un bijou, un libram, un enchantement, une pièce | 28 | 0,25 % | 0,48 % |
| Un ensemble | 5 | 0,19 % | 0,33 % |

Ce qu’un changement rapporte, en pour cent du total : à 0,10 point près en moyenne sur 57 changements, 0,34 au pire. Aucun changement d’au moins 1 % n’a le mauvais signe. Deux, presque nuls, n’ont pas le même des deux côtés : Green Dragon Mail (+0,03 contre −0,10 %) et le retrait de Horion sacré avec ce qui en dépend (+0,15 contre −0,04 %).

### Ses règles à ne pas reperdre

`tests/paladin_holy.py` les vérifie sur des combats lus événement par événement.

- **Oath of Light** ajoute ses points avant ce qui multiplie le soin, et sans les tirer au hasard.
- **Holy Power** ne renforce que la part critique d’un soin (`EV-0290`).
- **Illumination** rend 70 % du prix écrit, avant toute remise.
- **La charge de Faveur divine** s’en va un instant après le soin : un Horion sacré lancé aussitôt derrière une Lumière sacrée est critique lui aussi.
- **Une potion qui revient finit son repos**, même s’il la boit à l’instant même.
- **Talisman d’ascension** ne monte qu’avec les soins partis après lui.

### Ce qui n’est pas compté

- **Jugement et Sceau de Lumière ou de Sagesse** : ils rendent vie et mana à ceux qui frappent, et ce soigneur ne frappe pas. Un Paladin qui s’approche pour juger soigne donc plus que ne le dit l’addon.
- **Imposition des mains**, une fois par heure pour toute sa mana, et les coups qui retardent une incantation (Spiritual Focus ne vaut rien ici).
- **Illumination sur Light’s Vigil** : le texte du talent la nomme, mais son soin n’a pas de prix. Rien n’est rendu, comme dans la référence.
- **Des pièces annoncées « à vérifier »** : Libram of Divinity, les six pièces de Redemption (Holy Power, dont le sort ne dit ni la force ni la durée), les deux de Teachings of the Furbolgs, et [celles de tous les soigneurs](PRETRE.md#ce-qui-nest-pas-compté). Deux pièces de Redemption renforcent Jugement de Lumière : sans effet ici, puisqu’il ne juge pas.
- **L’excès de soin**, les blessés, les déplacements, la mort.

**À mesurer en jeu.** Un Horion sacré lancé aussitôt après une Lumière sacrée sous Faveur divine est-il critique lui aussi ? Light’s Vigil soigne-t-elle tout le groupe, et rend-elle l’Horion sacré à l’instant ? Que donne Holy Power de Redemption ? Et comment un vrai Paladin de ce niveau se repose-t-il ?

## Le Paladin avant le niveau 60

Sans [la bêta](AVANT-60.md), aucun combat, aucun DPS avant le niveau 60 : la page compare des statistiques ([PROGRESSION.md](PROGRESSION.md#quelles-pièces-proposer)). Les nombres d’ici choisissent seulement les pièces proposées et leur ordre. La bêta de Vindicte remplace ceux qui servent à tuer. Chacun de ses trois rôles a sa ligne dans `basis` (`Path.lua`).

**Avec la bêta**, chaque sort de Vindicte prend le dernier rang appris (`PaladinRanks.lua`, écrit par `tools/paladin_ranks.py`). Horion sacré s’apprend au niveau 30. Ce que donne un ensemble en statistiques compte, ses autres effets non, et l’addon le dit. Une créature qui bloque retire un seul point de dégâts : 456 blocages sur 456 dans de vrais combats, là où le boss de WoWSims en retire 54. Quand il pare un coup, le sien part plus tôt : 1 à 2 % de DPS (`DeltaSimGrowth.parry`).

**Vindicte.** Un petit modèle, qui a servi une fois et n’est pas dans le dépôt, fait tuer à un Paladin seul des monstres de son niveau, l’un après l’autre : rangs des sorts, points de vie, armure et dégâts des monstres de la référence, sceau, jugement, Frappe sacrée, bénédiction de puissance ou de sagesse, soins et repas, marche. On ajoute un peu d’une statistique et on cherche combien de puissance d’attaque raccourcirait autant le tour complet.

| Un point de | 10 | 20 | 30 | 40 | 50 | 59 | Retenu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Force | 2,0 | 2,0 | 2,0 | 2,0 | 2,2 | 2,2 | 2 |
| Dégâts des sorts | 2,6 | 2,0 | 1,7 | 2,0 | 2,1 | 2,0 | 2,2, puis 1,7 au niveau 20 et 2 au 40 |
| Dégâts du Sacré | 2,0 | 1,4 | 1,4 | 1,8 | 2,0 | 1,9 | 1,9, puis 1,4 et 1,8 |
| Agilité | 0,8 | 0,9 | 1,0 | 1,2 | 1,2 | 1,3 | 0,9, puis 1,2 au niveau 40 |
| Intelligence | 0,5 | 0,3 | 0,2 | 1,1 | 1,2 | 1,2 | 0,3, puis 1 au niveau 38 |
| Endurance | 0,9 | 0,8 | 0,7 | 0,6 | 0,6 | 0,6 | 0,7 |
| Armure | 0,05 | 0,06 | 0,05 | 0,05 | 0,04 | 0,03 | 0,05, en gris |
| 1 % de critique | 3 | 5 | 8 | 12 | 17 | 20 | 2 à 20 |
| 1 % de toucher | 4 | 8 | 11 | 18 | 25 | 29 | 3 à 29 |
| 1 dégât/s de l’arme | 14 | 14 | 14 | 14 | 14 | 14 | 14 |

- **Les dégâts des sorts valent presque la Force.** Sceaux, jugements et Frappe sacrée sont du Sacré, qu’aucune armure n’arrête. Au niveau 60, avec sa tenue de raid, WoWSims publie 2,4 pour la Force, 1,46 pour les sorts, 1,11 pour l’Intelligence. DeltaSim comptait 1,2 pour les sorts.
- **L’Intelligence** ne vaut que son mana jusqu’à Champion de la Lumière, pris aux niveaux 35 à 39 : cinq points en font 60 % de dégâts des sorts.
- **La formule commune des pourcentages** était trop basse pour lui, sauf pour la hâte : 1,4 fois pour le critique, 2 pour le toucher, 2,8 pour l’expertise, qui évite deux parades et esquives à la fois.
- **Le toucher à distance** ne sert qu’au Marteau de courroux et aux jugements de piété et de fureur : 1 % en vaut **2**, 0,3 Endurance pour qui tient. WoWSims publie 1,9 au niveau 60, contre 33,6 pour 1 % de toucher. Compté comme le toucher, il mettait Trueaim Gauntlets, des gants d’archer, en tête de ses conseils au niveau 55.
- **La vitesse d’une arme à deux mains** compte à partir du niveau 20. Le Sceau d’autorité frappe sept fois par minute pour 70 % d’un coup, si long que soit le coup. À dégâts par seconde égaux, une seconde de plus vaut 14 à 19 % des dégâts de l’arme : Corpsemaker (3,8) passe devant Morbid Dawn (2,9). Le Sceau de piété, lui, suit la vitesse.
- **L’effet d’une arme compte entier**, quand les autres classes en comptent la moitié : les coups que donnent ses sceaux et sa Frappe sacrée tirent l’effet de nouveau (`sim/paladin/seal_of_righteousness.go`). Un dégât par seconde d’effet a valu 1,1 à 1,7 dégât par seconde de l’arme entre les niveaux 20 et 39.
- **Une arme à une main et un bouclier** allongent son tour de 15 % à niveau égal. Une arme à deux mains tenue, DeltaSim ne lui en propose plus d’autre sorte à partir du niveau 20.

**Sacré.** Il lit [combien de vie il rendrait](AVANT-60.md#les-quatre-soigneurs) en plus ou en moins. Trente-trois donjons entiers de vrais Paladins disent ce que vaut son Intelligence : un demi-point de soin, 0,45 au niveau 10, 0,5 au niveau 30, 0,6 au niveau 40, critique et Illumination compris. DeltaSim disait 1 à 2. Un point fait quinze points de mana, mais une seule fois par barre pleine, et il boit. L’Esprit vaut 1 à 1,5, la mana par 5 s 2,6 à 3,3. Ses soins rendent moins que ceux des autres sans aucune pièce : un point de soin lui apporte plus.

**Protection**, en Endurance. Ce qui sert à tenir a les poids du [Guerrier Protection](GUERRIER.md#avant-le-niveau-60), mesurés sur les deux avec le calcul de [sa survie](AVANT-60.md#les-trois-tanks). Ceux d’avant, comptés avec un soigneur et sa menace, disaient trois fois trop de la défense et de la valeur de blocage au niveau 50. Le reste est sa menace, que font surtout ses dégâts du Sacré :

| Un point de | 10 à 19 | 20 | 30 | 40 | 50 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Force | 0,25 | 0,25 | 0,25 | 0,35 | 0,35 |
| Dégâts des sorts | 0,3 | 0,3 | 0,3 | 0,3 | 0,3 |
| Agilité | 0,1 | 0,2 | 0,26 | 0,31 | 0,34 |

Au niveau 60, un raid le soigne et attend sa menace : les dégâts des sorts et le toucher pèsent plus. Les pièces des trois tenues que la référence donne à ses tanks valent alors 82 % de la meilleure de leur emplacement, contre 67 % avec les nombres du niveau 50 et 77 % avec la ligne commune d’avant.

**Ses librams** n’ont qu’un effet. `W.relic` en garde l’ordre pour chaque rôle, avec une phrase. Avant le niveau 52, seuls les enchanteurs en portent, faits pour eux-mêmes.

**Ses voies pour monter de niveau.** Celle de Vindicte finit sur les talents de la spé de raid : rien à défaire au niveau 60. Dans l’ordre de haut en bas, le Sceau d’autorité attendait le niveau 24. Il vient au 20, après cinq points de Bénédiction, trois de Jugement sanctifié et deux de Jugement amélioré, qui rendent ou épargnent la mana : le modèle compte 8 à 10 % de temps en moins d’un monstre à l’autre entre les niveaux 20 et 23, presque rien ensuite. Les trois guides lus prennent aussi ce sceau aux niveaux 20 à 22. Celle de qui soigne en donjon, « Sacré, pour monter de niveau », suit la même règle : Lumière guérisseuse au niveau 15 au lieu de 20, Illumination finie au 24 au lieu de 31, les cinq points de Force après.

`tests/experts/PALADIN.json` garde 40 choix attendus, des niveaux 10 à 59. `tests/progression.py` rejoue un Paladin de niveau 39 (`paladin`).

## Limites

- **Sans référence** : le Chasseur hybride avec le faucon, avec le Tir de précision, avec deux armes ou sans arme à distance ; les renforts et la pause de l’adversaire. Les règles sont raisonnables, rien ne les confirme.
- **La distance de tir** du Chasseur est estimée. Elle pèse sur les combats courts.
- **Un combat qui finit sans mana** est plus sensible qu’un autre. La page Combat dit vers quel moment elle est presque vide.
