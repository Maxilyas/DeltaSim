# Un DPS avant le niveau 60

Les neuf classes ont un DPS à leur niveau, du niveau 10 au niveau 59, dans chaque rôle qui fait des dégâts. Une exception : un Druide Chat attend le niveau 20, où il apprend sa forme. C’est une **bêta**, allumée d’office depuis la 0.35 : **Réglages › Mon combat** l’éteint, et le choix d’un joueur est gardé (`DeltaSimDB.beta`). Un tank lit à la place [combien de temps il tiendrait](#les-trois-tanks), ou [ses dégâts](#les-dégâts-dun-tank) s’il choisit ce but, un soigneur [combien de vie il rendrait](#les-quatre-soigneurs), dans la même bêta. Un personnage plus jeune compare ses statistiques ([PROGRESSION.md](PROGRESSION.md#quelles-pièces-proposer)).

![Moins bien, mieux, compromis, en DPS](media/beta-infobulles.png)

## Ce que le joueur voit

- **Chaque pièce porte son DPS**, « ≈ +4,2 DPS », avant ses statistiques : infobulle, page Équipement, quêtes, butin, Objectifs, Atelier, et le conseil qui s’affiche quand les sacs n’ont rien de mieux. L’infobulle s’arrête à la barre, qui montre la marge ; avec Maj, la marge a son nombre et la bêta est nommée.
- **Avec ce que tu portes déjà, il ne se tait pas non plus** : l’huile, la pierre ou les poisons qui manquent à son arme, et deux armes dans la mauvaise main, disent ce qu’ils rapporteraient ([lesquels](PROGRESSION.md)). Un Voleur de niveau 40 aux lames nues y gagne 17 DPS sur 132.
- **Un rang qui l’attend** s’y ajoute : [une technique qu’il connaît, dont un meilleur rang est ouvert à son niveau](#un-rang-qui-attend).
- **Son prochain point de talent** : dans les arbres, chaque talent où un point peut aller aujourd’hui dit ce que ce point ajouterait, sur sa route ou non (`R.worth`, `RoomTalents.lua`). Un talent qui ne rapporte rien dans ce combat ne porte aucun nombre : il peut servir ailleurs.
- **La réponse ne vient pas que de lui.** Le DPS remplace le poids de tout ce qui sert à tuer. L’Endurance, l’armure et la mana gardent le leur : une pièce peut gagner 2 DPS et rester un compromis ([la barre](PROGRESSION.md#la-barre-du-verdict)). Quand l’écart de DPS est dans sa marge et qu’autre chose pèse plus, c’est cette autre chose qui se lit à côté de « Mieux » : « +173 armure », puis, avec Maj, « même DPS, à 0,2 près » (`V.against`, `Verdict.lua`).
- **Son total est en bas de la fenêtre**, « ≈ 93 DPS à ton niveau (bêta) », et la page Combat le détaille technique par technique.
- **Mes vrais combats** place le DPS mesuré par le jeu à côté de l’estimation du même combat : même créature, même durée, mêmes pièces, [ce qu’il avait sur lui](ATELIER.md#comme-en-ce-moment), et la même façon de jouer. Une barre verte y montre la moitié du milieu des vrais joueurs de la classe, ou du rôle quand elle en a deux (`B.real`), et une phrase le situe parmi eux. Un Chaman Élémentaire n’a pas cette barre : sept vrais joueurs ne disent pas assez. Un Prêtre Châtiment non plus : ses vrais combats n’ont pas été lus. Elle attend une minute de combats : un seul combat court, c’est surtout de la chance.
- **Au niveau 60, rien n’en reste** : les combats simulés d’avant prennent la suite, au dernier chiffre près.

## Le combat joué

Seul contre une créature du même niveau, une vingtaine de secondes (`Beta.lua`). Elle porte l’armure de son niveau. Qui frappe l’a de face : elle pare, elle bloque, et elle frappe toutes les deux secondes ; un coup que le joueur pare fait partir le sien plus tôt. Le familier d’un Chasseur la retient. Ses pièces, ses talents, les rangs qu’il a appris, et une [compétence d’arme](PROGRESSION.md#compétences-darmes) au maximum : elle monte en jouant. Sans un seul point placé, un arbre vide ; avec des talents que personne ne peut lire, aucun nombre. Ni amélioration de groupe, ni consommable.

| Classe | Ce qu’il joue | Ce qu’il laisse de côté |
| --- | --- | --- |
| Paladin | Sceau et Jugement d’autorité (de piété avant le niveau 20), Frappe sacrée, Marteau de courroux | Le Jugement du Croisé en ouverture, la Consécration sur un seul ennemi, et ce qui revient en deux minutes ou plus |
| Voleur | Attaque pernicieuse ou sa technique de talent, Éviscération, Shank, ses poisons | L’ouverture camouflée, Débiter avant le niveau 42, Riposte, et ce qui revient en deux minutes ou plus |
| Guerrier | Charge, Frappe héroïque, Pourfendre, Fulgurance, Exécution et sa technique de talent. Fureur passe en posture berserker au niveau 36 et lance Sanguinaire avant Tourbillon | Fracasser armure, Coup de tonnerre, Ivresse de la victoire, Rage berserker, et ce qui revient en deux minutes ou plus |
| Mage | L’école de ses talents : Éclair de givre et Javelot de glace ; Boule de feu ou Brûlure, Trait de feu et Explosion pyrotechnique ; deux charges des Arcanes, Projectiles et Courroux. Puis la baguette | Évocation, les gemmes, et ce qui revient en deux minutes ou plus |
| Chaman Amélioration | Langue de feu, puis Furie-des-vents au niveau 30. Horion de terre, Frappe-tempête, Éclair à cinq charges, ses totems. Horion de flammes et Totem incendiaire avant le niveau 30 | Nova de feu, Bouclier de foudre, et ce qui revient en deux minutes ou plus |
| Druide Chat | Griffe, Griffure, Déchirure, Morsure féroce, Shifting Power, Lucioles à partir du niveau 30 | Lambeau, qui demande le dos de la créature, l’ouverture camouflée, et ce qui revient en deux minutes ou plus |
| Démoniste | Bane of Agony, Corruption, Siphon de vie, Immolation, puis Trait de l’ombre. Wrack remplace les deux derniers. Douleur brûlante avec la Marque démoniaque, Conflagration et Brûlure de l’ombre en Destruction. Puis la baguette, avant le niveau 40 | Les malédictions, Drain de vie, et ce qui revient en deux minutes ou plus |
| Prêtre Ombre | Mot de l’ombre : Douleur, Attaque mentale, puis Fouet mental, ou Châtiment avant de l’apprendre. Peste dévorante avec son talent. Puis la baguette, sauf en Forme d’Ombre | Mot de l’ombre : Mort, Étreinte vampirique, et ce qui revient en deux minutes ou plus |
| Prêtre Châtiment | Mot de l’ombre : Douleur, Attaque mentale, Pénitence avec son talent, Flammes sacrées, Châtiment. Peste dévorante avec son talent. Puis la baguette | Mot de l’ombre : Mort, et ce qui revient en deux minutes ou plus |
| Chaman Élémentaire | Horion de flammes, Chaîne d’éclairs, Éclair. Avant le niveau 30, aussi Horion de terre et Totem incendiaire | Ses coups d’arme ([ce qui en est compté](#ce-qui-reste-incertain)), ses autres totems, et ce qui revient en deux minutes ou plus |
| Druide Équilibre | Éclat lunaire, Essaim d’insectes, puis Feu stellaire dès le niveau 20. Avec Éclipse, Colère la déclenche et Feu stellaire en profite | Lucioles, Ouragan, et ce qui revient en deux minutes ou plus |
| Chasseur | Morsure de serpent, Tir des arcanes ou ses faucons, Visée, dans la première moitié du combat ; puis son arc et son familier. En mêlée avec Strider Kick, ses coups et ses pièges | Coupure d’ailes, Sniper Shot, et ce qui revient en deux minutes ou plus |

« Ce qui revient en deux minutes ou plus » vaut aussi pour ce que l’on porte : un casque qui lance une boule de feu toutes les cinq minutes ne la lance pas à chaque créature. L’infobulle le dit avec Maj (`B.rare`), et `tests/beta.py rare` joue chacune de ces pièces avec et sans son pouvoir, pour chaque rôle.

Ces choix sont ceux de vrais joueurs, sauf pour le Prêtre Châtiment, que personne n’a pu lire : les siens sont ce qui prend [le moins de temps par créature](PRETRE.md#avant-le-niveau-60). Seuls contre une créature, la moitié des Paladins n’ont mis que 0,3 % de leurs dégâts, ou moins, dans la Consécration. Ils ont raison : elle et le Croisé ajoutent 13 à 15 % de DPS en vingt secondes, mais la mana y passe. Sans eux, une créature prend 13 à 17 % de temps en moins, marche et boisson comprises. À partir de trois créatures, la Consécration vaut sa mana. Si le joueur la lance dans un de ses propres combats, l’estimation de ce combat-là la lance aussi (`B.played`).

Un Voleur qui ouvre par un Garrot camouflé fait plus que son estimation : 14 à 21 % en vingt secondes entre les niveaux 18 et 30, 7 à 11 % ensuite. L’ordre de ses pièces reste le même calcul. Débiter lui ferait perdre 5 à 17 % avec les talents conseillés.

**La baguette finit la créature** : les huit dernières secondes d’un Mage avant le niveau 20, cinq jusqu’au niveau 39, quatre ensuite. Un Prêtre la garde huit secondes avant le niveau 30, cinq ensuite, et s’en passe en Forme d’Ombre ; un Démoniste, cinq secondes avant le niveau 40, sauf avec Wrack ou la Marque démoniaque. C’est ce qui prend le moins de temps par créature, marche, eau et repas compris. S’en passer coûte 1 à 8 % à un Mage.

**Un Démoniste se bat avec le démon qui est à côté de lui**, un Diablotin quand il n’en a pas. Deux nombres viennent des vrais combats, parce que WoWSims ne les a pas : cinq points de critique de plus pour le démon, sur 27 000 coups, et 2,44 secondes entre deux traits du Diablotin.

**Sans Éclipse, un Druide Équilibre lance Feu stellaire** tout le temps : une créature prend 6 à 10 % de temps en moins qu’avec Colère. Les vrais se partagent entre les deux. Qui joue Colère garde Colère dans l’estimation de ses propres combats.

**Un Chasseur ne vide pas son mana.** Une morsure, deux tirs, une visée, puis l’arc et le familier finissent : c’est ce que font 166 vrais Chasseurs, et cette liste est à 0 à 6 % de la meilleure, marche et boisson comprises. La liste entière de WoWSims prend jusqu’à 14 % de temps en plus par créature. Ses flèches, son carquois, ce que sait son familier et la vitesse d’un félin se lisent dans le jeu.

**Un talent qui apprend une technique** la donne dès qu’il est pris. Avec l’Héritage du compte, c’est jusqu’à cinq niveaux avant son premier rang, que le combat joue alors avec ses points de base.

**D’où vient le nombre d’une pièce.** Le DPS de chaque statistique est mesuré autour de la tenue portée, puis additionné (`Estimate.lua`) : la réponse arrive tout de suite. Une arme, un effet et ce qui reste trop proche jouent leurs propres combats, et les deux résultats se combinent selon leur précision. La marge ajoute au hasard 15 % de ce que la pièce change, pour ce qu’aucun calcul ne sait de la façon de jouer.

**L’Ombre et les dégâts des sorts font le même travail.** Une pièce qui donne 17 points de l’une et en reprend 14 des autres en change trois, pas trente et un. Ce qui garde un doute, c’est la part de cette école dans les sorts lancés. 304 vrais lanceurs de sorts l’ont dite : elle s’écarte du calcul de 5 % chez un Démoniste et un Druide, de 9 % chez un Mage et un Chaman, de rien chez qui ne lance qu’une école, comme le Prêtre Ombre. La marge compte le double. Une exception : sans Éclipse, certains Druides lancent Colère au lieu de Feu stellaire, et une pièce d’Arcanes ou de Nature y reste incertaine (`changed`, `Beta.lua`).

## Ce qui le prouve

### Contre WoWSims

Une copie de WoWSims accepte un autre niveau (`tools/below60/reference.py` et `paladin.py`) : le personnage nu, les rangs et l’armure de ce niveau. Les deux programmes jouent les mêmes personnages, tirés au hasard, de 12 500 à 60 000 combats chacun.

| Classe | Personnages | Niveaux | Écart moyen | Au pire |
| --- | ---: | ---: | ---: | ---: |
| Paladin | 138 | 10 à 58 | 0,08 % | 0,32 % |
| Voleur | 112 | 1 à 59 | 0,09 % | 0,40 % |
| Guerrier | 134 | 10 à 58 | 0,12 % | 0,66 % |
| Mage | 144 | 10 à 58 | 0,06 % | 0,78 % |
| Chasseur | 175 | 10 à 58 | 0,13 % | 1,28 % |
| Chaman Amélioration | 157 | 10 à 60 | 0,10 % | 0,41 % |
| Druide Chat | 109 | 20 à 58 | 0,05 % | 0,17 % |
| Démoniste | 149 | 10 à 58 | 0,06 % | 0,38 % |
| Prêtre Ombre | 122 | 10 à 58 | 0,05 % | 0,46 % |
| Chaman Élémentaire | 111 | 5 à 58 | 0,04 % | 0,14 % |
| Druide Équilibre | 112 | 5 à 58 | 0,04 % | 0,17 % |

Le hasard seul donne environ 0,1 %. `python tests/low_paladin.py`, `low_rogue.py`, `low_warrior.py`, `low_mage.py`, `low_hunter.py`, `low_enhancement.py`, `low_cat.py` et `low_casters.py` rejouent ces personnages. Le pire cas du Chasseur est un hybride avec Strider Kick, que personne ne joue ; dans les combats de la bêta, c’est 0,45 %. Ce que WoWSims a mesuré en jeu avant le niveau 60 tient aussi : 51 nombres du Sceau de piété, des niveaux 13 à 48, à 0,46 % près en moyenne.

**Ce que coûte la face.** Un joueur seul a la créature devant lui : elle pare et elle bloque. Un Paladin y perd environ 4 % de son DPS, un Voleur Attaque sournoise et Embuscade, un Guerrier d’Armes 2 à 3 % avant le niveau 58, un Chaman Amélioration 3 %, un félin 4 %. Un Guerrier Fureur y gagne 5 % à partir du niveau 40 : les coups reçus déclenchent Enrager.

### Contre de vrais combats

Les 23 et 24 décembre 2026, des rapports publics de [Warcraft Logs](https://www.warcraftlogs.com) ont été lus avec `tools/below60/logs.py` : 1 147 personnages en montée de niveau, des neuf classes, entre les niveaux 10 et 58, et 2,47 millions de coups, avec l’équipement, les talents et la puissance d’attaque de chaque instant. Aucun nom n’a été demandé, et rien de ces rapports n’est dans le dépôt : seulement ce qu’on en tire. Les premières règles de cette table viennent de la première lecture, 108 personnages et 346 000 coups.

| Règle | Coups comptés | Mesuré | Calculé |
| --- | ---: | ---: | ---: |
| Ce que l’armure retient, 400 + 85 × niveau de qui frappe | 28 361 | à un demi-niveau près | |
| Coups ratés avec deux armes, Précision comprise | 12 787 | 19,6 % | 20,5 % |
| Coups ratés avec une arme, créature du même niveau, puis un et deux de plus | 2 801 | 5,2, 5,6 et 6,4 % | 5, 5,5 et 6 % |
| Coups qui éraflent, créature du même niveau, puis un, deux et trois de plus | 5 753 | 13, 23, 28 et 40 % | 10, 20, 30 et 40 % |
| Coup simple du Paladin | 15 310 | 1,00 fois | 1 |
| Sceau d’autorité | 2 688 | 1,01 fois | 1 |
| Jugement d’autorité | 2 959 | 0,99 fois | 1 |
| Jugement de piété | 1 351 | 0,99 fois | 1 |
| Frappe sacrée | 4 911 | 1,02 fois | 1 |
| Attaque pernicieuse, avec son talent | 6 533 | 0,98 fois | 1 |
| Éviscération, à chaque rang et chaque nombre de points | 1 006 | 0,99 fois | 1 |
| Poison instantané sur les deux armes, chez dix-huit Voleurs | 19 465 | 18 %, de 16 à 23 % | 20 % |
| Coups critiques, avant le niveau 40 | 10 377 | 10,4 % | 10,8 % |
| Chaque sort d’un Mage, chez 214 personnages | 116 000 | de 0,99 à 1,02 fois | 1 |
| Un tir de baguette | 7 000 | 0,99 fois | 1 |
| Critiques d’un Mage, créature du même niveau | | 10,9 % | 10,2 % |
| Chaque sort d’un Démoniste et de son démon, chez 156 personnages | 107 000 | de 0,97 à 1,02 fois | 1 |
| Chaque sort d’un Prêtre Ombre, chez 86 personnages | 32 000 | de 0,99 à 1,00 fois | 1 |
| Chaque sort d’un Druide Équilibre, chez 53 personnages | 22 000 | de 0,99 à 1,00 fois | 1 |
| Chaque sort d’un Chaman Élémentaire, chez 13 personnages | 3 800 | de 0,99 à 1,00 fois | 1 |
| Furie-des-vents sur l’arme d’un Chaman, hors de sa pause | 13 461 | 20,6 % | 20 % |
| Charges d’Arme du Maelström | 3 626 | 1,00 fois | 1 |
| Griffure d’un félin, que l’armure ne retient pas | 3 383 | 0,98 fois | 1 |
| Coup d’un familier, chez 67 Chasseurs | 28 188 | 0,995 fois | 1 |
| Flèches multiples, à côté d’un tir blanc du même arc | 10 800 | un point de moins | 0 |
| Tirs qu’une créature bloque | 70 000 | aucun | 0 |
| Ce que retire une créature qui bloque | 6 605 | 1 point, 995 fois sur 1 000 | 1 |
| Ce qui reste du coup d’un Guerrier quand il en pare un | 416 | 76 % de l’attente | 74 % |

**Le DPS entier.** Chaque personnage est rejoué par la bêta avec ses pièces, ses talents et sa puissance d’attaque, puis comparé à ce qu’il a fait contre une seule créature, pendant douze secondes ou plus. En groupe, il n’est de face qu’une partie du temps : ses propres coups parés ou bloqués disent laquelle.

**Le temps se mesure comme dans le jeu** : du premier au dernier de ses sorts et de ses coups, sans les longues pauses (`acting`, dans `logs.py` et dans `Review.lua`) : celles qui dépassent un coup de son arme la plus lente, plus une seconde et demie ([le détail](CARNET.md#ce-que-voit-le-joueur)). Un journal date aussi chaque tic d’un poison, que le jeu tait à un addon : ce qui agit seul compte donc aussi longtemps qu’il agit. Les deux mesures d’un même combat s’accordent à 0 à 4 % près selon la classe, 8 % pour un Mage, et les parts ci-dessous sont celles de la mesure du jeu.

**Son niveau n’est pas dans un journal.** Il se déduit de ses points de talents, mais un joueur sur trois en a de un à cinq d’avance : l’Héritage de son compte les lui donne plus tôt (« Talented »). Ce que l’armure retient à ses coups blancs et à ses tirs dit alors le vrai ; pour un lanceur de sorts, les rangs qu’il lance et ce que ses pièces exigent (`logs.level`, `spells.py`). C’est le seul talent d’Héritage qui touche au combat.

| Classe | Tenues | Au milieu | La moitié des joueurs |
| --- | ---: | ---: | ---: |
| Paladin Vindicte | 126 | 0,97 fois l’estimation | de 0,84 à 1,07 |
| Chasseur | 161 | 0,84 fois | de 0,74 à 0,93 |
| Voleur | 201 | 0,79 fois | de 0,72 à 0,86 |
| Guerrier qui tue | 34 | 0,77 fois | de 0,67 à 0,92 |
| Mage | 143 | 0,76 fois | de 0,65 à 0,88 |
| Démoniste | 111 | 0,74 fois | de 0,64 à 0,86 |
| Druide Équilibre | 20 | 0,73 fois | de 0,65 à 0,85 |
| Prêtre Ombre | 23 | 0,72 fois | de 0,69 à 0,84 |
| Druide Chat | 23 | 0,70 fois | de 0,63 à 0,81 |
| Chaman Amélioration | 44 | 0,68 fois | de 0,61 à 0,78 |
| Chaman Élémentaire | 7 | 0,67 fois | trop peu pour le dire |

- **Un joueur sur deux se battait avec un bonus du monde** : Rallying Cry sur 33 à 41 % des coups selon la classe, Might of Stormwind ou Warchief’s Blessing sur 33 à 53 %. La puissance d’attaque d’un journal les compte déjà ; le critique et la hâte n’y sont écrits nulle part, et l’estimation les ignorait jusqu’à la 0.44.0. Elle était trop basse, et les parts de ceux qui frappent trop hautes de 0,02 à 0,14. Rallying Cry se lit sur chaque coup. La hâte se lit à la cadence des coups blancs : deux coups de la même main tombent à la vitesse de l’arme, ou 1,15 fois plus près, et presque jamais entre les deux. Ce qui le confirme : une fois ces bonus comptés, ceux qui les ont et ceux qui n’en ont pas sont à peu près à la même part de leur estimation, 0,79 et 0,78 chez le Voleur, 0,85 et 0,84 chez le Chasseur, 0,94 et 0,99 chez le Paladin, 0,80 et 0,75 chez les 34 Guerriers. Les lanceurs de sorts étaient déjà rejoués avec leur critique et leur vitesse.
- **Un Paladin fait ce que dit l’estimation**, à tous les niveaux : 0,93, 0,98, 1,02, 0,96 et 0,95 fois, par tranche de dix.
- **Un Voleur fait un cinquième de moins** : la créature meurt souvent avant ses cinq points, et il éviscère deux fois moins que le calcul.
- **Un Guerrier un peu plus.** Il gagne la rage prévue et frappe aussi fort que prévu, mais il lance douze techniques par minute quand la liste en lance dix-neuf, et en groupe cinq de plus vont à autre chose qu’aux dégâts.
- **Un Mage fait un quart de moins.** Il ne lance rien pendant un cinquième du temps : pendant qu’il agit, c’est près de 0,9 fois. Ses sorts, eux, frappent comme le calcul.
- **Un Chasseur fait un sixième de moins**, un quart avant le niveau 20, un vingtième après le 50. Son familier fait presque ce qui est calculé ; lui marche, et tire huit fois en vingt secondes au lieu de dix.
- **Un félin et un Chaman Amélioration font un tiers de moins**, à tous les niveaux. Leurs coups frappent comme le calcul : c’est leur rythme qui est plus lent.
- **Les autres lanceurs de sorts font, comme le Mage, un quart de moins.** Leurs sorts frappent comme le calcul : ce qui manque, c’est surtout le temps où ils ne lancent rien, 11 à 61 % selon la classe et le niveau. Rejoués à leur façon, ils sont à 0,74 à 0,80 fois l’estimation.
- **Le jeu a changé le 5 décembre 2026.** Le Voleur frappe plus fort depuis, de la main gauche, avec Éviscération et Attaque pernicieuse. DeltaSim a les nombres d’aujourd’hui : un combat de novembre donne moins.

## Un rang qui attend

« Claw (Rank 6). Un rang pour ton familier. ≈ +8,1 DPS. » Le jeu ne prévient pas quand une technique a un meilleur rang. La page Équipement le dit, sous « Avec ce que tu portes déjà » (`ranks`, `Tips.lua`) :

- **Une technique, la plus forte**, et une pour le familier d’un Chasseur. Jamais une liste.
- **Le nombre vient des combats de son niveau**, la même fiche avec ce rang et sans lui (`b.taught`). Il n’est dit qu’au-delà de sa marge, et d’un demi-DPS.
- **Le client doit dire non, et oui à un rang plus bas** (`B.waiting`, `Beta.lua`). Un client qui répond non à tout ne dit rien, et une technique dont le joueur ne connaît aucun rang est un choix. Un clic l’écarte : ce rang n’est plus proposé.
- **Dès qu’il l’apprend**, le client le dit, l’estimation change et le conseil s’en va. Tant que la carte de niveau nomme cette technique à l’écran, la page se tait.
- **Pour le familier**, seul compte ce qui est prouvé : son niveau à lui, les techniques de sa famille, et les points d’entraînement qui lui restent (`C_PetInfo.GetPetTrainingPoints`). La fenêtre de l’entraîneur du client montre ce prix, et le texte de Beast Training dit qu’il faut d’abord savoir enseigner ce rang. Où l’apprendre n’est écrit nulle part pour WoW Forever : l’addon ne le dit pas.

**C’est fréquent.** Dans les journaux publics, 16 à 48 % des joueurs lancent une technique à un rang dépassé, selon la classe, parfois par choix : un petit rang coûte moins de mana. Le client, lui, dit ce qui n’est pas appris. Les familiers sont plus en retard : entre les niveaux 34 et 41, 25 sur 29 n’ont pas le rang de Griffe que leur maître pourrait leur apprendre. Pour qui aurait un rang de retard partout au niveau 43, le plus utile vaut 2 DPS à un Paladin et 23 à un Chaman Amélioration.

## Ce qui reste incertain

- **La façon de jouer.** C’est le plus grand écart, et de loin : la moitié des joueurs s’éloigne de plus d’un dixième.
- **Une créature n’est pas l’autre.** Une élite porte plus d’armure, un lanceur de sorts moitié moins : le total bouge de 10 à 20 %, l’ordre des pièces presque pas.
- **La mana** manque rarement en vingt secondes, et le DPS ne voit pas les pauses pour boire : seul, il se tromperait une fois sur quatre entre des dégâts et de la mana. Elle garde donc le poids de sa statistique. Sur 733 échanges d’un Mage, la page n’est contredite que 6 fois, de moins de 1 %.
- **Les coups reçus retardent les sorts**, ce que la bêta ne joue pas. Si la créature reste au contact, tuer prend plus de temps : 8 à 19 % pour un Mage, 8 à 11 % pour un Démoniste, 8 à 21 % pour un Chaman Élémentaire, 19 à 21 % pour un Prêtre avant Fouet mental, 21 à 29 % pour un Druide Équilibre. En groupe, les vrais lanceurs de sorts y perdent 1 à 6 % de leur temps d’incantation ; seuls, ils sont trop peu dans les rapports pour le dire. Le choix d’une pièce ne change presque pas : essayé sur six façons de jouer, un point de dégâts des sorts y perd la même part que le DPS, à trois points près. C’est le total qui est trop haut.
- **Un Chaman Élémentaire frappe aussi avec son arme** : 10 à 24 % de ses dégâts avant le niveau 30, 6 % au niveau 34, presque rien ensuite. Cinq vrais joueurs seulement le disent. Ils frappent après un horion ou un totem, quand ils économisent leur mana, jamais entre deux Éclairs. La bêta lance ses sorts sans pause et dépasse déjà ces joueurs : elle n’ajoute pas ces coups au total. Jusqu’au niveau 34, elle compte 14 % des dégâts par seconde qu’une autre arme ajoute ou retire, à 14 % près : de « il ne frappe jamais » à « il frappe comme eux ». Une arme plus forte et sans statistiques reste donc incertaine.
- **Les sorts critiquent un peu plus en vrai** chez un Démoniste et un Prêtre : 14,1 % des battements au lieu de 12,4, et 11,6 au lieu de 9,5. L’aide du groupe en explique peut-être une part.
- **Le niveau du familier** est supposé celui de son maître. Cinq Chasseurs sur 160 en ont un de 3 à 6 niveaux de moins. La mana d’un démon et les rangs qu’il a appris sont supposés aussi.
- **Un point de compétence d’arme qui manque** : bien plus que ce qu’écrit la page du client. À trente points sous la défense de la créature, un coup simple ne vaut presque plus rien ([mesuré](PROGRESSION.md#compétences-darmes)). La réponse sur une pièce n’en dépend pas : les deux armes sont comptées au maximum. Un vrai combat, lui, est rejoué avec la compétence qu’il avait.

## Les trois tanks

Un Guerrier ou un Paladin Protection et un Druide Ours lisent « ≈ +4 % survie » du niveau 10 au niveau 59 : combien de temps en plus ils tiendraient **sans soigneur**, comme [au niveau 60](CLASSES.md#les-coups-du-boss), dans un donjon de leur niveau. Même ligne, même barre, même marge que le DPS, et aucun DPS nulle part tant que son but est de tenir. `B.sides` (`Beta.lua`) dit quel côté a sa réponse, `F.outlasts` (`Foe.lua`) la donne, `F.brings` lit ce qu’ajoute chaque classe.

**Aucun combat n’est joué.** La table des coups donne la moyenne exacte de ce qui reste d’un coup : la réponse arrive tout de suite, sans hasard. C’est la fiche du niveau 60 (`F.sheet`), avec le personnage nu et les scores de son niveau. Ses talents, ses pièces et ce que donnent ses ensembles comptent ; un effet qui part sur un coup n’y est pas, et se lit à côté.

**Ce qui frappe** vient de 110 donjons de vrais joueurs, des niveaux 13 à 55, un tank par groupe ([Warcraft Logs](https://www.warcraftlogs.com), décembre 2026) :

| Niveau du tank | 10 à 19 | 20 à 29 | 30 à 39 | 40 à 49 | 50 à 59 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ennemis qui le frappent à la fois | 1,6 | 1,9 | 2,1 | 2,3 | 2,6 |
| Le temps que durerait sa vie, au milieu | 44 s | 52 s | 53 s | 54 s | 66 s |
| Combats où il meurt | 1,2 % | 1,0 % | 1,6 % | 2,2 % | 0,9 % |

Le calcul prend deux créatures trois niveaux sous lui, un coup toutes les deux secondes. Une élite frappe 1,5 fois comme la table des créatures simples, 2,3 fois quand elle a elle-même le niveau 40 : de 37 à 39, elle frappe 1,52 fois plus fort sur un tank de 40 à 42 (4 989 coups). Un sixième de ce qu’il prend est un sort, que l’armure n’arrête pas (11 à 22 % en vrai).

**La marge est ce que personne ne sait du prochain combat**, une chose à la fois, puis ensemble comme des erreurs indépendantes :

- des créatures six niveaux sous lui, ou un au-dessus ;
- des coups de créatures simples, ou un cinquième plus forts ;
- un vingtième de sorts, ou trois dixièmes ;
- un cinquième d’esquives et de parades en moins ;
- la moitié des blocages que ses techniques ajoutent, ou six dixièmes de plus.

Et jamais moins que l’écart avec **qui monte seul** : une créature simple, un niveau au-dessus de lui, qui lance peu de sorts. Il lit donc la même phrase, et le [plafond du niveau 60](CLASSES.md#les-coups-du-boss) ne s’applique jamais ici.

**Un soigneur peut retourner la réponse.** Il rend des points de vie, pas une part de la barre : avec lui, l’armure compte plus et l’Endurance moins. Quand la réponse changerait de sens s’il rendait la moitié des dégâts, elle est « Incertain », et Maj dit « Vie contre protection : ça dépend de ton soigneur ». C’est 7 échanges sur 100. Le nombre affiché reste celui sans soigneur.

**Le reste de la pièce compte toujours.** Le nombre remplace le poids de tout ce qui sert à tenir. La Force, les dégâts des sorts et l’arme gardent le leur, sans jamais retourner la réponse. Une arme qui frappe un vingtième plus fort et tient moins reste un compromis. L’Agilité compte des deux côtés : ses esquives dans le nombre, ses critiques à côté.

**Ce qui le prouve.**

- **WoWSims.** 72 tanks aux niveaux 12, 20, 35 et 50, trois tenues chacun, contre une créature trois niveaux dessous et une d’un niveau au-dessus : ce qu’un coup leur prend est à 0,19 % près au pire, leur vie à 0,01 % (`tools/below60/tank.py`, `tests/low_tank.py`). Ce contrôle a trouvé une erreur : l’armure de Peau épaisse grandit avec le niveau de l’Ours.
- **Les règles, dans de vrais coups.** L’armure retient ce que dit la formule, la Posture défensive un dixième. Le bouclier retire un nombre fixe, après l’armure, à 3 % près chez 26 tanks sur 28. Un point d’Endurance donne 15 points de vie depuis le 1er décembre 2026.
- **Les coups critiques.** Le jeu a changé début décembre : 0 à 0,6 % avant, 4,0 % depuis (62 948 coups, à 0,2 point près). La règle en dit 4,7 au même mélange de niveaux. Par écart de niveau avec la créature, de −9 à +4, ce sont 4,0 à 5,4 %, sans pente nette : la règle reste.
- **L’esquive par point d’Agilité** est celle de la règle : la pente mesurée chez 49 tanks vaut 1,00 fois la sienne. Le total, lui, est plus bas : 6,5 % d’esquives au lieu de 7,4, et 4,7 % de parades au lieu de 6,0. Une part vient sans doute des coups reçus de dos. La marge le compte.
- **Ce que les techniques ajoutent au bouclier** : 13 points de blocage à un Guerrier (30 tanks) ; à un Paladin 13 avec Redoute (17 tanks), 23 avec Bouclier sacré en plus (13), rien sans (6).

**Ce que cela change.** Sur 4 959 échanges de vraies pièces, des niveaux 12 à 59, chacun a son nombre. La réponse ne va jamais contre lui. Les poids des statistiques, qui rangent encore les listes, viennent du même calcul : au-delà de la marge, ils mettaient deux pièces dans le mauvais ordre 6,2, 7,3 et 4,4 fois sur cent (Guerrier, Paladin, Ours), et 0,9, 1,5 et 1,1 fois depuis.

**Ce qui n’y est pas** : les soins qu’il se donne, une potion ou Régénération frénétique, et les étourdissements.

### Les dégâts d’un tank

**Ton but**, dans **Réglages › Mon combat**, a deux réponses avant le niveau 60 : **Tenir**, celle d’office, et **Dégâts**. Avec la seconde, chaque pièce porte son DPS de tank, « ≈ +1,4 DPS », sur la même ligne et la même barre que chez ceux qui frappent. Ce que la pièce change à sa survie se lit à côté, avec Maj, et rend la réponse moins sûre quand il y perd beaucoup ; il ne la retourne jamais. Tout ce que dit cette page des combats de la bêta vaut alors pour lui. Le choix est celui du niveau 60 : « Menace », choisi là-bas, se lit « Tenir » ici.

**Il tient deux élites d’un donjon**, trois niveaux sous lui, pendant une vingtaine de secondes (`F.meets`, `Foe.lua`), et non une créature seul : c’est ce que font les tanks des 110 donjons, et c’est déjà la rencontre de sa survie. Une seule chose change beaucoup avec le nombre d’ennemis : un point de dégâts des sorts vaut deux points de puissance d’attaque à un Paladin seul, plus de quatre avec deux ennemis, jusqu’à six avec trois. La marge en tient compte (`MANY`, `Beta.lua`).

| Classe | Ce qu’il joue | Ce qu’il laisse de côté |
| --- | --- | --- |
| Guerrier | Maîtrise du blocage dès le niveau 16, Vengeance, Heurt de bouclier avec son talent, Pourfendre, Coup de tonnerre, puis Enchaînement, ou Frappe héroïque sur un seul ennemi | Fracasser armure, et ce qui revient en deux minutes ou plus |
| Paladin | Sceau et Jugement de fureur, Frappe sacrée, Consécration, Bouclier sacré avec son talent, son aura | Le Jugement du Croisé, et ce qui revient en deux minutes ou plus |
| Druide Ours | Mutiler, Balayage, Lacérer, Primal Bite, Lucioles | Enrager, Rugissement démoralisant, Charge farouche, et ses propres Épines |

L’ordre vient de la page de chaque tank dans WoWSims, aux rangs de son niveau. Ce que cette page fait pour un boss et qu’un vrai tank ne fait pas en vingt secondes n’y est pas : cinq Fracasser armure, par exemple, dureraient plus que la créature. Un Paladin ou un Guerrier sans bouclier perd les techniques qui en demandent un, et la pièce le montre.

**Ce qui le prouve.**

- **WoWSims.** 210 combats aux niveaux 10 à 58 : trois tenues, des talents au hasard, une créature plus forte ou plus faible, un à trois ennemis, quarante secondes, une habitude à la fois, sans bouclier (`tests/low_tank_dps.py`). L’écart moyen est de 0,13 % (Guerrier), 0,12 % (Paladin) et 0,18 % (Ours), au pire de 0,6, 0,3 et 0,5 %, hasard compris : rejoués 80 000 fois, les cinq plus grands restent sous 0,35 %. Ce contrôle a trouvé trois erreurs : Maîtrise du blocage partait avant d’être apprise ; un Ours elfe de la nuit lançait Elune’s Light, qui ne revient qu’en trois minutes, 8 % de trop ; et Rend and Tear comptait pour des ennemis qui ne saignaient pas encore.
- **De vrais tanks.** 238 personnages depuis le 5 décembre 2026, à côté de l’estimation des mêmes pièces, avec la puissance d’attaque qu’ils avaient et [les bonus du monde](#contre-de-vrais-combats) qu’ils portaient, six sur dix (`tools/below60/tanks.py`) :

| | Vrais tanks | Un quart fait moins que | La moitié | Trois quarts |
| --- | ---: | ---: | ---: | ---: |
| Guerrier Protection | 140 | 0,65 fois | 0,73 fois | 0,82 fois |
| Paladin Protection | 71 | 0,67 fois | 0,74 fois | 0,83 fois |
| Druide Ours | 27 | 0,77 fois | 0,83 fois | 0,95 fois |

Ce sont les écarts des autres classes : un vrai joueur marche, attend, et change de cible. Un Paladin met 15 à 21 % de ses dégâts dans la Consécration, l’estimation 22 % ; ses coups simples, 24 à 56 %, l’estimation 29 %. « Mes vrais combats » le place donc parmi eux.

**Ce qui n’y est pas** : la menace, qui demanderait ses propres preuves à ces niveaux ; les Épines d’un Druide, que l’on ne voit que dans ses vrais combats ; et le groupe, qui donne en vrai deux fois la puissance d’attaque de l’estimation à certains tanks.

## Les quatre soigneurs

Un Prêtre Discipline ou Sacré, un Paladin Sacré, un Chaman et un Druide Restauration lisent « ≈ +3,4 % de soins » du niveau 10 au niveau 59. **1 % de soins, c’est 1 % de vie rendue en plus sur le même donjon, sans une pause de plus.** Même ligne, même barre, même marge que le DPS, ni DPS ni HPS nulle part. `D.answer` (`Dungeon.lua`) la donne, par la même entrée que les tanks (`B.sides`).

**Aucun combat n’est joué.** La force d’un soin, son prix, la barre de mana et ce qui revient se lisent sur la fiche, talents compris : la réponse arrive tout de suite, sans hasard. Reste à savoir ce qui manque au joueur, et la fiche ne le dit pas. La réponse tient donc entre deux bouts :

- **le groupe est en danger** : seule compte la force d’un soin, sauf une fois sur cinq, où sa mana est à bout et où compte aussi ce qu’elle le laisse lancer ;
- **rien ne presse** : il ne sent que ses pauses, et toute la mana du donjon décide de ce qu’il rend.

**Le nombre affiché est leur milieu, et rien de plus.** La marge va jusqu’au bout le plus proche de zéro, ou de l’autre côté, avec l’incertitude des habitudes en plus. Quand les deux bouts ne sont pas d’accord, il n’y a jamais de « Mieux » : la réponse est « Incertain », et Maj dit « Mieux quand ton groupe est en danger, moins bien pour tes pauses », ou l’inverse. C’est 19 échanges sur 100.

**Ses habitudes** viennent de 189 donjons entiers de 160 vrais soigneurs, des niveaux 7 à 57 ([Warcraft Logs](https://www.warcraftlogs.com), décembre 2026). Elles se ressemblent dans les quatre classes :

| | Le calcul | La moitié d’entre eux |
| --- | ---: | ---: |
| Quand sa mana est à bout : barres dépensées depuis la dernière fois qu’elle était pleine | 1,5 | 0,9 à 2,5 |
| Le temps que dure une barre | 66 s | 49 à 97 s |
| La part de ce temps où son Esprit rend tout, cinq secondes après un sort | 30 % | 20 à 37 % |
| Sur le donjon entier : barres dépensées | 11 | 5 à 22 |
| Le temps que dure une barre | 102 s | 79 à 128 s |
| La part où son Esprit rend tout | 44 % | 37 à 53 % |

Quand quelqu’un tombe sous un quart de sa vie, le soigneur ne peut plus payer un gros soin 13 à 30 fois sur cent, et il lance sans arrêt 15 à 36 fois : c’est le « une fois sur cinq ».

**L’Intelligence comptait deux à quatre fois trop.** DeltaSim lui donnait 1 à 2,6 points de soin, le milieu entre un combat de 90 secondes sans manque et le même à sec. Dans un vrai donjon, elle en vaut 0,5 à 0,75. Le bilan de la mana dit pourquoi : ce qu’il a en entrant fait 2 à 3 % de ce qu’il dépense, son Esprit un peu moins de la moitié, et le reste vient de ce qu’il boit et de ce que lui rendent ses sorts, ses talents et son groupe. Quinze points de mana de plus dans la barre ne servent qu’à l’entrée, et à chaque pause où il la remplit.

**Compté deux fois, de deux façons qui ne se doivent rien**, sur les mêmes donjons. Le *rejeu* reprend chaque donjon sort par sort : ce qu’un point de plus aurait laissé quand la mana manquait, et épargné des pauses. Le *bilan* additionne tout ce qu’il a payé, et d’où c’est venu. En points de soin, au milieu des quatre classes :

| Un point de… | | Le rejeu | Le bilan | DeltaSim |
| --- | --- | ---: | ---: | ---: |
| Intelligence | quand sa mana est à bout | 2,8 à 3,7 | 3,3 | 3,2 |
| Intelligence | sur tout le donjon | 0,62 | 0,43 | 0,52 |
| Esprit | quand sa mana est à bout | 1,2 à 1,5 | | 1,1 |
| Esprit | sur tout le donjon | 2,5 | 2,7 | 2,3 |
| Mana par 5 s | quand sa mana est à bout | 4,2 à 4,6 | | 4,0 |
| Mana par 5 s | sur tout le donjon | 6,2 | 6,6 | 6,2 |

`tests/low_healer.py` les tient à un tiers près, classe par classe, et l’Intelligence au milieu des deux bouts aussi. Le critique qu’elle donne y est, l’Illumination du Paladin aussi, qui rend de la mana sur un critique. Un point d’Esprit rend un quart de mana par seconde jusqu’à 50 points, la moitié ensuite ; le talent Bloom en fait aussi des soins.

**Les plus jeunes et les plus vieux.** Il n’y a que 20 donjons des niveaux 10 à 19, presque tous de Prêtres et de Druides, et 14 des niveaux 50 à 57. Une barre y dure 73 et 128 s sur le donjon, au lieu de 102. Avec leurs habitudes à la place des habitudes ordinaires, chacun des 1 681 échanges essayés aux niveaux 14 et 56 reste dans la marge affichée. La suite le vérifie.

**Le reste de la pièce compte toujours.** Le nombre remplace le poids des soins et de la mana. L’Endurance et les dégâts des sorts gardent le leur, sans jamais retourner la réponse.

**Ce que cela change.** Sur 11 075 échanges de vraies pièces, des niveaux 15 à 55, la réponse est nette 60 fois sur cent, contre 69 avec la 0.41.0. Une réponse nette sur quatre devient « Incertain » : c’était surtout de l’Intelligence contre des soins, ou de l’Esprit que l’on ne savait pas compter. Une réponse incertaine sur quatre devient nette. Aucune ne va contre son nombre. La bêta éteinte, les statistiques tranchent plus souvent, 69 fois sur cent, et 0,1 % de ces réponses vont contre le nombre.

**Ce qui n’y est pas** : le suffixe d’une pièce que portaient ces joueurs, qu’un rapport ne nomme pas ; les soins perdus sur une vie déjà pleine ; le choix d’un rang plus bas pour économiser. Le niveau 60 a [ses propres combats](CLASSES.md#les-soins), et ces nombres n’y touchent pas.

## Ce que cela change pour un joueur

**Des réponses un peu plus nettes, jamais contredites.** Sur 180 échanges d’un Paladin aux niveaux 20, 30, 40 et 50, les statistiques seules tranchent 96 fois, la bêta 106 fois. Aucune de ces réponses n’est démentie par mille combats de la même tenue. Ce qui reste ouvert, une fois sur deux, oppose les dégâts à l’Endurance : c’est au joueur de choisir.

**Les pièces proposées restent presque les mêmes.** Une étude d’avant la bêta l’avait mesuré pour le Voleur, hors de l’addon (`tools/below60/study.py`), sur douze tenues par niveau : la première pièce des statistiques est à moins de 0,5 % du DPS de la meilleure 637 fois sur 660. La bêta apporte donc surtout deux choses : un total, et des réponses nettes là où une pièce gagne d’un côté et perd de l’autre.

| Niveau | Perdu en moyenne, main droite | Au pire | Main gauche | Au pire | Autres emplacements |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 0,0 % | 0,0 % | 0,4 % | 0,7 % | 0,0 % |
| 30 | 0,0 % | 0,0 % | 0,1 % | 0,2 % | 0,0 % |
| 40 | 0,2 % | 0,5 % | 0,3 % | 0,6 % | 0,0 % |
| 50 | 0,8 % | 3,3 % | 0,0 % | 0,0 % | 0,0 % |

La même étude a poussé chaque règle encore inconnue jusqu’où elle pouvait aller : le total bougeait de 7 à 10 %, ce qu’apporte une pièce de moins d’un point, et la meilleure pièce restait la même dans les 165 emplacements.

## Ce qu’une classe donne à la bêta

Une feuille `b` passe dans `DeltaSimProfiles.build(b,settings)`, comme au niveau 60. Elle porte en plus :

- `b.at` : le niveau où se jouent les combats. Absent, c’est 60. Jamais `b.level` : un personnage de niveau 52 lit aussi ce que sa pièce vaudra au niveau 60 ;
- `b.lack` : `{[16]=n,[17]=n}`, les points de compétence qui manquent à chaque main. Seuls s’en servent les comparaisons avec WoWSims et un vrai combat, rejoué tel qu’il était (`b.fought`) : la fiche d’un personnage n’en a jamais ;
- `b.unlearned` : `{[sort]=true}`, les rangs que le client dit inconnus ;
- `b.taught` : `{[sort]=true ou false}`, ce qu’une question donne ou retire au joueur, à côté de ce que dit le client ;
- `settings.target` : le niveau de la créature, son armure (`DeltaSimGrowth.creature(niveau)`), et `front`, quand elle fait face. Elle pare, bloque un point et frappe alors toutes les deux secondes. Pour jouer le combat de WoWSims, qui ne frappe pas : `strikes=false`, et `block`, 54 pour un boss ;
- `b.shots` : `{ammo=dégâts par seconde, quiver=pour cent}`, ce qu’un Chasseur porte pour son arc. Absents, ce que vendent les marchands de son niveau, et un carquois de 10 %, 12 % au niveau 30, 13 % au niveau 40.

Ce que chaque classe a, et ce qu’il faudrait à un rôle de plus :

1. **Le personnage nu** à chaque niveau : `Growth.lua` l’a déjà pour les neuf classes, avec le critique d’un point d’Agilité et d’Intelligence. Entre deux niveaux connus, c’est une ligne droite : là où la fiche d’un joueur, lue en jeu, s’en écarte d’un point ou plus, la fiche gagne (`seen`) : un Paladin aux niveaux 42 et 43, un Chasseur aux mêmes, puis aux niveaux 46 et 47. Entre ses fiches, et de là au niveau 50, la ligne passe par elles ; sa mana monte de 30 par niveau. La puissance d’attaque à distance d’un Chasseur vaut 2 × niveau − 20, plus deux par point d’Agilité : sa fiche le dit à ces quatre niveaux, et huit vrais Chasseurs dont toutes les améliorations sont connues, au point près ; aucun ne dit − 10, ce qu’écrit WoWSims au niveau 60, où l’addon le suit.
2. **Ses rangs**, écrits par un outil depuis la référence, comme `tools/paladin_ranks.py` et `tools/rogue_ranks.py` : le niveau qui les apprend, le coût, ce qu’un niveau y ajoute.
3. **Au niveau 60, rien ne bouge** : `tests/engine.py` au dernier chiffre près.
4. **L’écart avec WoWSims** aux niveaux 10 à 50, dans une copie qui accepte ces niveaux (`tools/below60/reference.py`), et une suite `tests/low_….py`.
5. **De vrais combats** : `tools/below60/logs.py`, une fois ses talents nommés dans `logs.json`. Leur numéro dans un journal est celui du talent dans l’arbre du client (`def`, `DeltaSimData.talentTrees`) moins 4 801, ou un autre écart fixe pour les plus récents : 1 472 arbres de vrais joueurs n’en contredisent aucun.
6. **Une façon de jouer qui est celle des joueurs**, puis sa ligne dans `B.real` (`Beta.lua`), dès une vingtaine de tenues. Le Prêtre Châtiment n’a pas passé ces deux dernières étapes : presque personne ne monte ainsi, et la fenêtre ne le situe parmi personne.

Pour une classe à sorts, les rangs s’écrivent avec `tools/caster_ranks.py`, `CasterEngine.lua` et `CasterProfiles.lua` jouent chaque niveau et la baguette, et `tools/below60/spells.py` compare ses vrais sorts à la formule. `b.role` dit la page que le joueur lit : la liste suit son rôle, pas seulement ses talents.

Une classe peut dire elle-même, dans son fichier de combat : `D.first`, le premier niveau d’un rôle qui en demande plus de dix ; `D.solo`, ses habitudes seul contre une créature ; `D.played(p,casts,fights,pet)`, ce qu’un vrai combat dit de sa façon de jouer ; `D.arms(p)`, les armes qui frappent, pour qu’une autre ne se juge qu’à ses statistiques.

## Refaire les mesures

~~~sh
python tests/beta.py                                                  # la bêta contre ses propres combats
python tests/low_paladin.py                                           # les moteurs contre WoWSims, avant le niveau 60
python tests/low_rogue.py
python tests/low_warrior.py
python tests/low_mage.py
python tests/low_hunter.py
python tests/low_enhancement.py
python tests/low_cat.py
python tests/low_tank.py                                              # les trois tanks : leur calcul, puis leurs réponses
python tests/low_healer.py --detail                                   # les quatre soigneurs, à côté de leurs vrais donjons
python tests/low_tank_dps.py                                          # leurs dégâts, puis le choix de leur but
python tests/low_casters.py --class WARLOCK                            # puis PRIEST, SHAMAN et DRUID
python tools/below60/logs.py find 100 --since 2026-12-05              # de vrais combats, avec ta clé Warcraft Logs
python tools/below60/logs.py read ROGUE
python tools/below60/logs.py rules ROGUE
python tools/below60/logs.py dps ROGUE
python tools/below60/logs.py dps SHAMAN.enhancement                   # un des deux rôles d’une classe, ou DRUID.cat
python tools/below60/healing.py read PALADIN                           # les donjons entiers de ceux qui soignent, puis ce qu’ils disent
python tools/below60/healing.py --save
python tools/below60/logs.py schools WARLOCK                          # la part de chaque école dans les sorts d’un vrai joueur
python tools/below60/tanks.py WARRIOR                                 # de vrais tanks à côté de leur estimation, puis --list : ce qu’ils pressent
~~~

La clé de Warcraft Logs se crée sur [leur site](https://www.warcraftlogs.com/api/clients/) et se donne par `WCL_ID` et `WCL_SECRET`. Elle n’est écrite nulle part, et ce qui est lu reste dans `.ref/logs`, hors du dépôt. Un joueur se dit par un numéro, jamais par son nom.

L’étude du début se refait toujours : `evidence.json` garde les 126 nombres que WoWSims a relevés en jeu avant le niveau 60, `fight.lua` un petit combat de Voleur, `study.py` les compare, et `reference.py --make` refait la copie de WoWSims. Il demande Go et la [référence installée](../tests/README.md#la-référence).
