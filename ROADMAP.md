# DeltaSim • feuille de route et historique

## Ce qui vient

Sans date. L’ordre peut changer avec les retours des joueurs.

1. **Les retours des joueurs.** La 1.0 est la première version stable sur [CurseForge](https://www.curseforge.com/wow/addons/deltasim) : ce qu’ils trouvent est corrigé dans une 1.0.1, une 1.0.2. Une bonne part des écrans n’a été vérifiée que dans un client simulé : [ce qui reste à voir en jeu](ETAT.md#à-essayer-en-jeu).
2. **La version 1.60.2 du jeu**, sur le royaume de test. L’addon s’y charge déjà, et tout ce qu’il demande au client y existe (relu le 26 décembre 2026, client 1.60.2.71567). Le jour où elle sort, il reste à [l’annoncer à CurseForge](docs/PUBLIER.md#4-publier).
3. **Sortir de la bêta le DPS d’avant le niveau 60**, quand assez de joueurs de chaque classe l’auront comparé à [leurs vrais combats](docs/CARNET.md).

Le reste du travail est dans [ETAT.md](ETAT.md#à-faire-dans-le-code). Une idée ou un défaut se signale dans les [demandes GitHub](https://github.com/Maxilyas/DeltaSim/issues).

## Historique

Les mêmes notes en anglais, version par version, sont dans [la fiche CurseForge](docs/CURSEFORGE.md).

### 1.0.1 · 1er janvier 2027 · Premiers retours sur la 1.0

Le journal d’un Chasseur de niveau 47, sans aucune erreur et chacun de ses tirs à 1 à 6 % de ce que l’addon calcule, une capture à l’hôtel des ventes, et un GearScore trop bas.

- **DeltaSim ne se pose plus sur l’hôtel des ventes.** Quand une fenêtre du jeu est déjà ouverte, il s’ouvre seul pour ne pas la fermer, mais au milieu de l’écran, sur la liste. Il se met maintenant à sa droite quand il y a la place ([pourquoi il s’ouvre seul](docs/FENETRE.md#cinq-pages)).
- **Le GearScore est celui de GearScore Forever.** Une pièce violette y comptait trop peu : 735 au lieu de 762 pour un Voleur. Les enchantements n’y sont pour rien. Sa couleur change aussi tous les 200 points, comme là-bas ([ce qui a été comparé](docs/FENETRE.md#le-gearscore-en-bas-à-gauche)).
- **Le Chasseur nu** avait trop d’Agilité et d’Intelligence, d’un à trois points du niveau 44 au 49 : sa fiche, lue aux niveaux 46 et 47, corrige ces six niveaux, et d’un point le 41. Le DPS affiché baisse d’environ 0,5 % contre une créature, davantage contre un groupe, où sa mana compte.
- **« Jamais lancé ici : Summon Hawk » n’est plus dit à qui lance Tir des arcanes.** Les deux partagent leur recharge et se valent : à son niveau, l’un ou l’autre passe devant selon la durée du combat, jamais de plus de 5 %. L’estimation de « Mes vrais combats » joue celui qu’il a lancé.

### 1.0.0 · 31 décembre 2026 · La première version stable

DeltaSim quitte la bêta : l’application CurseForge le propose maintenant à tout le monde, plus seulement à qui accepte les bêtas. Avant le niveau 60, le DPS reste annoncé comme une bêta dans l’addon.

Cette version suit WoWSims du 26 au 31 décembre (révision `e8b25690`). Ces règles viennent de combats lus par WoWSims dans les journaux du jeu.

- **Mage Feu** : Enflammer brûle moins contre un boss de raid, 8,4 % au niveau 63. Son DPS baisse de 0,9 %, celui de Givrefeu de 1,2 %. De même pour ce que recopient Déluge de lames, Attaques circulaires et Bane of Havoc, et pour la plaie de Lacerating Strikes ([la règle](docs/CLASSES.md#ce-qui-est-fait-dun-coup)).
- **Totem of the Maelstrom** compte bien moins : un Éclair instantané donne une charge une fois sur huit, pas une fois sur trois.
- **Guerrier Fureur et Armes** : leurs nouvelles listes de techniques. Avec leur nouvelle tenue de départ, le DPS de leur page monte de 2,9 % à deux armes et de 1,4 % pour Armes. **Chaman Élémentaire** : un Éclair part pendant que Chaîne d’éclairs finit sa recharge, +1,4 %.
- **Paladin** : son Jugement réveille aussi les pièces qui attendent un sort offensif. **Voleur** : cinq pièces de Grimstitch changent quand il lance Éviscération, et la pierre de sa main droite relève le plafond de Marque de mort.
- **Démoniste** : cinq pièces de Demonheart multiplient Connexion améliorée.
- **Left Tusk of Umbrinoth** a un taux mesuré et compte contre les démons. Robes of Insight et Burst of Knowledge comptent pour qui lance des sorts ou soigne. Galgann’s Firehammer, Farraki Kris et Prism of Duality ont un taux corrigé.
- De nouvelles tenues de départ pour le Guerrier, le Chaman Amélioration, le Chat et le Paladin tank.

### 0.49.0 · 31 décembre 2026 · Toutes tes combinaisons, du meilleur au moins bon

- **Atelier, Tenues, « Combinaisons ».** Tu coches des bijoux, des anneaux, des armes, à toi ou non, et DeltaSim joue chaque façon de les porter ensemble, puis les classe : jusqu’à 500 tenues, 1 000 ou 5 000 combats pour les premières. Demandé par des joueurs ([comment](docs/ATELIER.md#combinaisons)).
- **Hôtel des ventes : la liste et l’infobulle disent le même nombre.** Une hache avait +5,4 dans l’une et +6,9 dans l’autre. Rien ne bouge sous la souris pendant que tu lis.
- **Page d’un emplacement** : la pièce que tu regardes joue jusqu’à 600 combats. Un totem affichait +7,2 à 5,9 près pour un vrai gain de 3.
- **Infobulle avec Maj** : la ligne d’images des techniques commence par « Vient surtout de ». Un joueur demandait ce que ces sorts faisaient là.
- **Druide** : changer de rôle puis rouvrir ses potions dans l’Atelier affichait une page d’erreur. Trouvé par un essai qui clique au hasard.
- La fiche CurseForge ne montre plus que de vraies captures du jeu.

### 0.48.4 · 31 décembre 2026 · Un soigneur est un soigneur, un donjon est un donjon

- **Un Prêtre qui soigne pouvait être répondu en Ombre.** Un rôle choisi un jour, un modèle de talents suivi, ou le rôle d’une vieille tenue, survivait à de nouveaux talents : dix-huit combats de soin ont été gardés en dégâts. De nouveaux talents effacent maintenant un rôle choisi avant eux, une tenue dont il ne porte presque plus rien ne décide plus ([la règle](docs/TENUES.md)), et la page Équipement rappelle un rôle choisi contre ses talents, avec un bouton pour les suivre.
- **« Mes vrais combats » au niveau 60, hors d’un raid** : la créature qui était là, le temps où il s’est battu, et une longue recharge seulement s’il s’en est servi. Chaque combat de donjon était comparé à un boss de raid ([le détail](docs/CARNET.md#au-niveau-60-hors-dun-raid)).
- **« Jamais lancé ici » ne vise plus un horion** quand un autre a été lancé : ils partagent leur recharge.
- **Chaque source a sa ligne** : l’effet d’une arme, d’un bijou ou d’un ensemble manquait parfois du côté de l’estimation, jusqu’à 14 % du total avec Iceblade Hacker. La baguette n’en a plus deux.
- **Page Combat** : « ≈ » devant un nombre qui n’a pas encore tous ses combats.
- Avec Maj, sous une arme moins bonne : « comptée au maximum », au lieu de « ce gain suppose une compétence pleine ».

### 0.48.3 · 30 décembre 2026 · Ce que coûte une arme pas encore montée

- **Une compétence d’arme loin du maximum coûte bien plus que le jeu ne le dit, et c’est mesuré.** Un Paladin a pris une masse à 176 sur 225 et envoyé 42 combats. À trente points de retard sur la créature, un coup simple ne vaut presque plus rien, et son DPS était de moitié. L’infobulle disait « -1,8 % de toucher et de critique au début ». Elle dit maintenant « bien plus faible au début, à monter », et avec Maj ce que perdent les attaques auto ([la mesure](docs/PROGRESSION.md#compétences-darmes)). La réponse sur une pièce ne change pas : les deux armes y sont toujours comptées au maximum.
- **« Mes vrais combats » rejoue le combat avec la compétence qu’il avait**, et dit ce que l’estimation serait une fois l’arme montée.
- **La page Équipement dit contre quelles créatures la monter** sans presque rien perdre : celles dont le niveau est un cinquième de la compétence.
- **« Copier mes mesures »** donnait encore tout le carnet après une mise à jour suivie d’un `/reload` : une session commence maintenant au premier combat.

### 0.48.2 · 29 décembre 2026 · Tu as mieux, et voici quoi

- **Sur une pièce portée, la meilleure que tu possèdes se montre.** Une flèche verte sur ta propre épée se lisait « cette épée est mieux », alors qu’elle voulait dire l’inverse. Une petite image de l’autre pièce est maintenant dans le coin, la flèche contre elle, et le survol dit son nom et ce que tu y gagnes : « Tu as mieux : Bigger Rock on Bigger Stick ≈ +10 DPS » ([comment](docs/FENETRE.md#sur-une-pièce-portée)).
- **À l’hôtel des ventes, le plus grand gain d’abord.** La liste filtrée se range par ce que chaque pièce t’apporte, puis par prix. « Trier par gain » se décoche seule quand tu cliques sur une colonne du jeu, et rien ne bouge sous ta souris pendant le tri ([comment](docs/FENETRE.md#à-lhôtel-des-ventes)).
- **Les Réglages ne disent plus qu’aucun combat n’est simulé avant le niveau 60**, au-dessus d’un DPS qui vient justement de combats simulés. La phrase datait d’avant la bêta, comme celle de la visite guidée. Un test parcourt maintenant toutes les pages à la recherche d’une phrase de ce genre.

### 0.48.1 · 29 décembre 2026 · La compétence d’arme ne compte plus

- **Une arme vaut le même nombre pour tout le monde, quelle que soit la compétence du moment.** Un Chasseur de niveau 45 lisait « Moins bien, -13 DPS » sous un arc qui ajoute 7 dégâts par seconde à son fusil, parce que ses Arcs étaient à 150 sur 225. À compétence égale, il lui rapporte 6 DPS. Un Paladin de niveau 45, une masse à 175 sur 225 en main, lisait « Mieux, +52 DPS » sous une épée bien plus faible : elle lui en coûte 9. Les deux côtés sont maintenant comptés au maximum, comme au niveau 60, dans toutes les classes ([comment](docs/PROGRESSION.md#compétences-darmes)).
- **Ce qui reste à monter est dit à côté**, à partir de quinze points : « Compétence Arcs 150/225, à monter ». La page Équipement le dit aussi de l’arme portée, à tout niveau, et « Mes vrais combats » s’en sert pour expliquer un écart.
- **Copier mes mesures** donne d’abord les combats de la dernière session, et tout le carnet avec le bouton **Tout** ([le carnet](docs/CARNET.md#le-carnet)). Un joueur qui sortait d’un donjon copiait ses 211 combats pour en montrer 27.

### 0.48.0 · 29 décembre 2026 · À l’hôtel des ventes, et en plein combat

Une demande et une capture d’écran, le même jour.

- **À l’hôtel des ventes, une case ne montre que ce qui améliore le personnage**, dans son rôle : DPS, soins ou survie. Le gain est au bout de chaque ligne, dans l’ordre du jeu, prix compris. Le joueur cherche et achète lui-même, dans l’onglet du jeu ([comment](docs/FENETRE.md#à-lhôtel-des-ventes)).
- **Une réponse pendant le combat**, pour une pièce aux dés et pour celle sous la souris. Un joueur a lu la sienne après la fin d’un combat de donjon, alors que le jet courait. Le reste attend toujours ([comment](docs/QUETES.md#pendant-un-combat)).
- **Un donjon entier soigné, comparé au calcul**, le premier : deux sorts sur trois tombent juste, Horion sacré soigne un quart de plus que prévu ([les nombres](docs/CARNET.md#ce-que-ces-mesures-ne-disent-pas)).

### 0.47.1 · 29 décembre 2026 · Rien de mieux ? Si

Trois retours de joueurs de niveau 60, le soir même.

- **La page Équipement oubliait de bonnes pièces au niveau 60.** Un Druide Ours en ensemble de donjon lisait « Rien de mieux à trouver », et l’Atelier lui montrait +2 % de survie. L’ordre sur le papier donnait une prime à l’ensemble porté et n’essayait qu’une pièce par lieu. Contre toutes les pièces du jeu, sur vingt façons de jouer : « Rien de mieux » à tort 14 fois avant, plus jamais après ([comment](docs/OBJECTIFS.md)).
- **Une canne à pêche en main arrêtait tout** : « Choisis une arme en main droite », et un GearScore de 474 au lieu de 580. La dernière arme portée prend maintenant sa place, partout, et n’est pas proposée une seconde fois quand elle attend dans les sacs.
- **Le GearScore a sa couleur**, sur l’échelle de GearScoreLite, et le niveau d’objet moyen en dessous.
- **Une compétence d’arme en retard se dit au niveau 60** : « Épées à deux mains 242/300 ». Le DPS affiché la suppose au maximum, et rien ne le disait.

### 0.47.0 · 29 décembre 2026 · Des mots plus justes

Aucune page nouvelle : 12 987 infobulles relues avec l’œil d’un joueur, neuf classes, du niveau 12 au 60.

- **Le DPS d’un Chasseur pesait vingt fois trop peu dans sa réponse, avant le niveau 60.** Une pièce pouvait dire « Mieux, +5 Esprit » au-dessus de « ≈ -2,3 DPS ». Sur 1 500 échanges des niveaux 20, 30 et 40, 105 réponses allaient contre leur propre nombre ; il en reste une ([les poids](docs/VOLEUR-CHASSEUR-PALADIN.md#le-chasseur-avant-le-niveau-60)).
- **« Incertain » ne se dit plus à côté d’un nombre sûr.** Un gain de DPS qui coûte de l’Endurance devient « Compromis · -10 Endurance » : le mot dit le prix, et tu choisis.
- **Un effet que personne ne compte est dit** : « Lis son effet », ou « Lis l’effet de la tienne ». Avant le niveau 60, un effet que les combats jouent n’est plus appelé « non compté ».
- **Avec Maj, ce que vaut chaque statistique**, à côté d’elle : « +3 Force (+0,4 DPS)   -7 critique (-0,4) ». Seulement quand les deux côtés se disputent la réponse, et jamais une ligne de plus ([comment](docs/FENETRE.md#une-seule-infobulle)).
- **Un seul texte pour envoyer un retour** : **Réglages**, **Un souci ?** réunit le diagnostic et tes derniers combats ([ce qu’il contient](docs/DIAGNOSTIC.md)). Pour cela, la tenue et la fiche de tes dix derniers combats sont gardées sur ton ordinateur, carnet allumé ou non. Rien ne part sans toi.
- **Plus court** : un écart nul s’écrit « même DPS », la réponse pour le niveau 60 ne répète plus ses six lignes sous chaque pièce, et « Tu as mieux pour 3 emplacements » compte les emplacements, pas les objets du sac. Un gain dû à une arme que tu maîtrises mal le dit : « Ton arme : Haches 70/100 ».

### 0.46.0 · 29 décembre 2026 · Le GearScore, et un « = » qui n’en était pas un

- **Ton GearScore** est écrit en bas à gauche de la fiche de personnage du jeu, à tout niveau. La formule est celle de GearScoreLite, dont GearScore Forever et TacoTip disent partir ; si l’un d’eux est là, le nôtre se tait. **Réglages**, **Alertes** le coupe. Il sert à entrer dans un groupe, pas à choisir une pièce : aucune réponse de DeltaSim ne le lit ([la formule](docs/FENETRE.md#le-gearscore-en-bas-à-gauche)).
- **Un petit gain n’est plus écrit « = ».** Un enchantement de 5 d’Agilité valait « = » pour un Paladin de niveau 60, une fois sur dix : vingt-quatre combats n’en voyaient aucun effet, par hasard. L’Atelier et les infobulles vont maintenant plus loin avant de le dire ([comment](docs/MOTEUR.md#longueur-des-séries)).
- **Le contrepoids d’un forgeron** (Weapon Counterweight) trouve sa place dans les enchantements d’une arme à deux mains : environ + 14 DPS sur une arme lente, entre la quatrième et la sixième ligne. Il était estimé trop bas, et rangé douzième.

### 0.45.1 · 29 décembre 2026 · Un joueur n’est pas une créature

Une petite version, née des premières heures de jeu avec la 0.45.0.

- **Un combat contre un autre joueur ne se compare plus à rien** : son armure et sa vie lui sont propres, et il s’enfuit. « Mes vrais combats » l’appelle « Un autre joueur », montre tes dégâts, et le laisse hors de ton total ([comment](docs/CARNET.md#ce-que-voit-le-joueur)). Il était comparé comme un combat contre une créature.
- **« Mieux » dit sa vraie raison.** Des bottes en plaques donnaient « Mieux, ≈ +0,1 DPS », à 0,2 près : c’est leur armure qui les rend meilleures. L’infobulle écrit maintenant « Mieux, +173 armure », et « même DPS, à 0,2 près » avec Maj ([comment](docs/AVANT-60.md#ce-que-le-joueur-voit)).
- **Un tiers de mémoire en moins laissée au jeu** pendant une soirée avant le niveau 60, et deux tiers pour une souris qui reste sur une pièce. Aucun nombre ne change ([les mesures](docs/DIAGNOSTIC.md#ce-que-dit-memory)).
- **Corrigé** : une arme changée avec la page Combat ouverte pouvait laisser ses calculs tourner sans fin, avant le niveau 60. L’Atelier jugeait mal une arme dont tu venais de rattraper la compétence. Un Paladin de niveau 43 avait un point de Force et un d’Agilité de trop.

### 0.45.0 · 28 décembre 2026 · Ce qui t’attend déjà

Deux gains gratuits que rien ne disait, vus dans les vrais combats d’un Chasseur. Avant le niveau 60, avec la bêta.

- **« Un rang t’attend »** : la page Équipement nomme la technique dont l’entraîneur t’apprendrait un meilleur rang, et ce qu’il rapporte. Une seule, la plus utile. Le conseil part dès que tu l’as apprise ([comment](docs/AVANT-60.md#un-rang-qui-attend)).
- **Et pour ton familier** : « Griffe (Rang 6). ≈ +8,1 DPS. » Dans les journaux publics, 25 familiers sur 29 sont en retard sur Griffe entre les niveaux 34 et 41.
- **« Sans Aspect du faucon : l’estimation en tire 14 DPS. »** « Mes vrais combats » dit ce que tu avais oublié de mettre sur toi, et dans combien de tes combats : l’aspect et l’aura d’un Chasseur, le cri d’un Guerrier, la Marque du fauve, l’Intelligence des arcanes, l’arme d’un Chaman ([le détail](docs/CARNET.md#ce-quil-avait-oublié-de-mettre-sur-lui)).
- **L’estimation suit un rang appris** tout de suite. Elle gardait l’ancien jusqu’au prochain changement du personnage.
- **L’Atelier s’ouvre plus vite** : la première image d’une longue liste attend un tiers de moins pour un tank, et la recherche des objectifs rend la main plus souvent.

### 0.44.1 · 28 décembre 2026 · Ce que de vrais joueurs avaient sur eux

Les premiers vrais combats envoyés par des joueurs : un Paladin, un Chasseur et un tank. Ils ont montré ce que nos essais ne voyaient pas.

- **« Mes vrais combats » compte ce que tu avais vraiment sur toi** : les bonus du monde (Rallying Cry, Might of Stormwind, Warchief’s Blessing, Songflower et les autres) et le rang exact de chaque amélioration. L’estimation pouvait être trop basse d’un quart, et ton pourcentage trop flatteur ([comment](docs/ATELIER.md#comme-en-ce-moment)).
- **La comparaison ne porte que sur le temps où tu te bats** : ni l’attente, ni le camarade ou le familier qui part devant ([le détail](docs/CARNET.md#ce-que-voit-le-joueur)).
- **« Jamais lancé ici : Holy Shock. L’estimation en tire 33 DPS. »** Une technique que tu connais et que tu n’as pas utilisée est dite, quand elle compte.
- **Les vrais joueurs sont mesurés à nouveau** avant le niveau 60 : la moitié d’entre eux avait un de ces bonus ([les nombres](docs/AVANT-60.md#ce-qui-le-prouve)).
- **Atelier, « Comme en ce moment »** montre tes bonus du monde et permet de les retirer. La plupart ne comptent pas contre un boss de raid : leur texte le dit.
- **Corrigé** : la puissance d’attaque à distance d’un Chasseur avant le niveau 60, 10 points de trop. « Un souci ? » comptait les techniques du Voleur pour toutes les classes. « Mes vrais combats » réclamait Tir rapide à un Chasseur trop jeune pour l’avoir, et à un Démoniste une technique sans son nom.

### 0.44.0 · 28 décembre 2026 · Les vrais combats d’un soigneur

- **« Mes vrais combats » lit les soins de qui soigne**, à tous les niveaux : ses soins par seconde, chaque sort avec combien de fois et combien par lancer, et la mana qu’il lui restait à la fin. Un combat où il a surtout frappé se lit en dégâts, comme avant.
- **Au niveau 60, un clic montre ce que sa mana permettait** dans ce combat, avec ce qu’il avait sur lui. Ce n’est jamais un pourcentage : la simulation suppose toujours quelqu’un à soigner, un vrai combat non, et l’écran le dit.
- **Sur un boss de raid, une barre verte montre de vrais soigneurs du même rôle** : 736 combats de 247 joueurs. Elle dit ce que ces combats demandaient, pas qui soigne le mieux ([les nombres](docs/MOTEUR.md#les-soigneurs)).
- **Le jeu ne dit pas les soins en trop**, et l’addon ne les invente pas : une estimation a été essayée à côté de 686 vrais combats, elle se trompait trop pour deux classes sur quatre ([pourquoi](docs/CARNET.md#le-combat-dun-soigneur)).
- **Le carnet, Ma progression, le partage et le diagnostic** suivent. Les soins ne s’ajoutent jamais aux dégâts.
- **Corrigé** : le carnet laissait de côté tout combat où l’on avait un ami pour cible, donc presque tous ceux d’un soigneur. Hors d’un donjon ou d’un raid, il n’en garde un qu’une fois une créature vue.

### 0.43.0 · 28 décembre 2026 · Le Druide Restauration, et les dégâts des tanks avant le niveau 60

- **Le Druide Restauration a ses combats au niveau 60**, pour une personne ou un groupe : les soins par seconde que sa mana peut tenir. C’était le dernier rôle sans combat. WoWSims ne soigne pas avec un Druide : la preuve vient de 168 combats de raid de 58 vrais Druides, rejoués sort par sort. Celui du milieu rend 99,5 % des soins réels ([comment](docs/DRUIDE.md#restauration)).
- **Un tank peut demander ses dégâts du niveau 10 au 59.** Dans **Réglages › Mon combat**, **Ton but** propose **Tenir** ou **Dégâts**. Avec Dégâts, chaque pièce porte son DPS contre deux élites d’un donjon, et Maj dit ce qu’elle change à sa survie. 210 combats s’écartent de WoWSims de 0,2 % au plus en moyenne, 0,6 % au pire, et 238 vrais tanks le confirment ([les preuves](docs/AVANT-60.md#les-dégâts-dun-tank)).
- **L’Ours du niveau 60 frappait trop fort en Solo** : un talent comptait pour des ennemis qui ne saignaient pas encore. Ses dégâts sont maintenant à 0,34 % de WoWSims au pire contre un ennemi, au lieu de 1,27 % ([les écarts](docs/DRUIDE.md#lours)).
- **Le bouclier retiré se voit tout de suite** : la première estimation d’une arme à deux mains annonçait -1 DPS à un Paladin Protection, au lieu de -80.
- **Les tanks du niveau 60 sont comparés à de vrais raids** : treize boss, 41 938 coups, 706 combats. Sur onze d’entre eux, esquives, parades, blocages et coups écrasants tombent à un point près de la table de l’addon ; Ancient of Decay est esquivé 2,6 points de moins, sans qu’on sache encore pourquoi. 96 coups encaissés sur cent tombent à moins de 1 % de sa formule. « Mes vrais combats » place maintenant un tank parmi les vrais tanks ([les nombres](docs/MOTEUR.md#de-vrais-raids)).
- **Moins de mémoire** : jusqu’à un demi-mégaoctet de moins à la connexion, malgré le nouveau rôle.
- **« Mes vrais combats » ne se perd plus.** Avec le carnet, « Tout le niveau » donnait une erreur Lua après une simulation, dès que la bêta était coupée ou le rôle changé : un défaut de la 0.42. Un combat simulé dans un rôle et relu dans un autre en donnait une aussi, depuis plus longtemps. Un combat comparé à un raid complet par une ancienne version demande à être simulé de nouveau.
- **L’interrupteur de la bêta s’entend partout** chez un tank et un soigneur : coupée, ses nombres restaient dans les infobulles et les listes.
- **Les phrases d’un tank partent avec lui** : passer de Protection à Armes gardait « Tu tiens deux élites ».
- **Relu par quelqu’un d’autre** : ces défauts viennent d’une relecture indépendante, et une nouvelle suite les garde.
- **Et aussi** : une phrase comme « Mieux pour tenir » n’est plus écrite contre le nombre qu’elle accompagne ; « Tout retirer » deux fois de suite s’annule en deux fois ; un ensemble dit combien de pièces il faut au Mage et au Démoniste avant le niveau 60 ; un Druide soigneur dont la tenue de Chat n’a pas de nom n’est plus pris pour un Ours ; un « compromis plutôt favorable » n’est plus écrit au-dessus d’un nombre négatif.

### 0.42.0 · 28 décembre 2026 · Tanks et soigneurs dès le niveau 10, et « Sur l’ennemi »

- **Les trois tanks ont leur nombre du niveau 10 au 59**, en bêta : « ≈ +4 % survie », de combien ils tiendraient de plus sans soins. Le calcul vient de 110 vrais donjons, et WoWSims dit la même chose à 0,2 % près au pire. Quand un soigneur changerait la réponse, elle reste « Incertain » et dit pourquoi ([comment](docs/AVANT-60.md#les-trois-tanks)).
- **Les quatre soigneurs aussi** : « ≈ +3,4 % de soins », mesuré sur 189 vrais donjons. **L’Intelligence comptait deux à quatre fois trop**, et c’était pire depuis la 0.38.3 : un point d’Intelligence vaut entre un demi et trois quarts de point de soins, pas deux ou trois ([d’où cela vient](docs/AVANT-60.md#les-quatre-soigneurs)).
- **« Sur l’ennemi » est refaite.** Les affaiblissements sont rangés par famille, avec leur effet : dans les deux qui baissent l’armure, un seul compte, et un clic remplace l’autre. La page dit si c’est encore le raid habituel, et un bouton le remet sans toucher au reste. **Tout retirer** laissait un raid entier sur l’ennemi en disant « Tu te bats sans aucune aide » : il retire tout, et **Raid complet** remet tout.
- **Mes vrais combats** : un combat dont les améliorations sont inconnues n’est plus comparé à un raid complet. Il est joué deux fois, sans rien puis avec ta préparation, et la page donne les deux bouts.
- **Avant le niveau 60, un effet compté le dit.** Ravager annonçait « effet non compté » à côté d’un DPS qui le comptait. Une arme qui repose sur une telle supposition n’est plus le premier conseil, ni choisie d’office.
- **Une pièce meilleure malgré son DPS dit pourquoi** : ce qui la rend meilleure vient en premier, au lieu de « Mieux · -0,3 DPS ». Dans les listes, ce qui pèse le plus à côté du DPS le suit.
- **Et aussi** : l’arme à la place du « ? » devant les coups blancs, qui tiennent sur une seule ligne ; des mots coupés dans la page des armes ; l’onglet Banque qui restait ouvert, vide, une fois la banque fermée.

### 0.41.0 · 27 décembre 2026 · Les trois tanks, deux soigneurs de plus, et les combats courts

- **Le Paladin Protection et le Druide Ours se battent au niveau 60**, comme le Guerrier depuis la 0.40 : de combien une pièce les fait tenir, puis leur menace et leurs dégâts avec Maj. Le but se choisit dans les Réglages ([le Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md#le-paladin-protection), [l’Ours](docs/DRUIDE.md#lours)). Un Chat et un Ours ont souvent les mêmes talents : le rôle choisi, puis le nom de la tenue, disent lequel jouer.
- **Le Paladin Sacré aussi** : les soins par seconde que sa mana peut tenir. WoWSims n’a qu’une ébauche de liste pour lui ; la sienne a été cherchée ici, et la page le dit ([d’où elle vient](docs/VOLEUR-CHASSEUR-PALADIN.md#le-paladin-sacré)).
- **Le Chaman Restauration aussi**, pour une personne ou un groupe : Remous, Salve de guérison, Vague de soins, son totem d’eau, Bouclier d’eau et Vague de mana. WoWSims n’a pas de tenue pour lui, et ses deux listes ne visent qu’un groupe : ses tenues ont été composées ici, sa liste cherchée ici, et la page le dit ([d’où elle vient](docs/CHAMAN.md#le-chaman-restauration)).
- **Mage et Démoniste jouent une autre liste dans un combat court.** Une Déflagration des Arcanes chère vaut mieux quand la mana n’a pas le temps de manquer, et un fléau qui attend son tour arrive trop tard. En Solo, un Mage Givrefeu passe de 679 à 760 DPS dans WoWSims, un Démoniste Affliction et Destruction de 499 à 610 ([Mage](docs/MAGE.md#ce-qui-est-simulé), [Démoniste](docs/DEMONISTE.md#écarts-mesurés)).
- **Legwraps of Gathering Flame** ne doublait que ses dégâts, pas ses soins : tous les soigneurs, Prêtre compris, la voyaient moins bonne qu’elle n’est.
- **Un seul nombre pour la tenue portée** : sur la page Combat, la carte choisie et le bas de la page pouvaient différer d’un dixième.
- **Un tank de niveau 60** voyait des pourcentages dépasser de leur case, dans Équipement, Objectifs et l’Atelier.

### 0.40.0 · 27 décembre 2026 · Tenir, soigner, et les rôles peu joués

Une demande : que l’addon serve à tout le monde, même aux rôles peu joués, et qu’il pèse moins.

- **Le Guerrier Protection se bat au niveau 60.** Une pièce est jugée sur le temps qu’il tiendrait sans soins : « +4,1 % survie ». Maj donne sa menace et ses dégâts, tirés des mêmes combats. Une pièce meilleure qui lui coûte cher ailleurs le dit. Il choisit son but : tenir, la menace ou les dégâts ([comment](docs/CLASSES.md#les-coups-du-boss)).
- **Le Prêtre Discipline ou Sacré aussi.** Il lit les soins par seconde que sa mana peut tenir jusqu’à la fin du combat : l’Intelligence et l’Esprit comptent donc plus dans un long combat ([comment](docs/CLASSES.md#les-soins)).
- **Le Prêtre Châtiment se bat dès le niveau 10.** WoWSims n’a pas de liste pour lui : la sienne a été cherchée ici, et la page le dit ([d’où elle vient](docs/PRETRE.md#doù-vient-sa-liste)).
- **Les builds que personne ne conseille** ont été tirés au hasard et comparés à WoWSims. Mage, Démoniste, Chaman, Druide et Chasseur jouent maintenant les sorts que portent leurs talents, et mieux contre plusieurs ennemis.
- **Une réponse sûre arrive plus vite** : une pièce nettement meilleure ou moins bonne s’arrête plus tôt et laisse sa place à la suivante. Les combats déjà joués resservent, et les sacs ouverts se remplissent au rythme de la fenêtre ([comment](docs/MOTEUR.md)). Pendant la recherche d’une tenue, l’image la plus longue passe de 19 à 7 ms dans nos essais.
- **Moins de mémoire** : ouvrir la fenêtre en laisse trois fois moins, changer une pièce moitié moins ([les nombres](docs/DIAGNOSTIC.md#ce-que-dit-memory)).
- **Couper la recherche automatique** ne fait plus échouer la page Équipement quand des enchantements avaient déjà été essayés.

### 0.39.2 · 27 décembre 2026 · Des images plutôt que des phrases

Aucun DPS ne change. Une remarque, « il y a beaucoup de texte », et une relecture de chaque écran avec l’œil d’un joueur qui ne connaît pas l’addon.

- **L’infobulle répond d’une flèche, d’un mot et d’un nombre de la même couleur.** L’icône de la pièce portée dit de quelle main, de quel anneau ou de quel bijou il s’agit ([le détail](docs/FENETRE.md#une-seule-infobulle)).
- **Avec Maj**, ce que tu gagnes est à gauche, ce que tu perds à droite. Tes techniques et ton enchantement ont leur icône. Une autre tenue ne montre que ce qui pèse le plus : l’infobulle est deux fois moins haute avec trois tenues.
- **Un tank qui tient une arme à deux mains** lit ce qui lui manque, un bouclier. Une autre arme à deux mains n’est plus un gain sans réserve pour lui.
- **Une pièce pour un autre rôle** dit lequel.
- **Pour plus tard** : les deux pièces qui rapportent le plus, puis la plus proche. « À porter maintenant » montre une pièce par emplacement.
- **Page d’un emplacement** : le signe de chaque pièce est au coin de sa colonne, et chaque grand nombre a son unité.
- **Des mots plus simples** partout : « améliorations de raid », « dég./s », « Revenir en arrière », « à l’essai ».

### 0.39.1 · 27 décembre 2026 · Une relecture contre le vrai code du jeu

Aucune fonction nouvelle, aucun calcul changé. La 0.39.0 a été relue par des yeux neufs, à côté du code de l’interface du jeu.

- **La banque du jeu perdait ses flèches** une image après la page, depuis la 0.38.4 : DeltaSim prenait ses cases pour celles d’un autre addon, dont le sac est inconnu. Bagnon n’était pas touché ([comment](docs/FENETRE.md#dans-les-sacs)).
- **ElvUI** est suivi même quand il démarre avant DeltaSim.
- **La barre de l’infobulle rétrécissait** plusieurs fois par seconde : le jeu vide et remplit l’infobulle tant que la souris y reste. Sa largeur est gardée.
- **« Calcul en cours… »** pouvait rester écrit sur un jet de butin ou une page après l’arrivée de la réponse.
- **Gagner un niveau, sacs ouverts**, n’efface plus les flèches, et une liste de tenues vide un instant ne fait plus oublier les choix du joueur.
- **Une sauvegarde abîmée** ne casse plus une page.

### 0.39.0 · 27 décembre 2026 · L’infobulle, plus légère et la même partout

Aucun calcul ne change. Tout vient de trois films en jeu et d’une remarque : « avec Maj, ça fait un gros pavé », et « le survol dans la fenêtre n’a pas la même tête que dans les sacs ».

- **Maj ne montre plus un pavé.** La réponse et la barre restent en haut, puis une ligne par idée : la marge, ce qui change, ce que ça fait à tes dégâts, les bonus perdus ou gagnés. Rien n’est écrit deux fois ([comment](docs/FENETRE.md#une-seule-infobulle)).
- **La même infobulle partout** : dans les sacs, à la banque, et sur les pages Équipement, Objectifs, Atelier, quêtes, butin et progression.
- **Elle ne cache plus ce qu’on lit.** Dans la fenêtre de DeltaSim, elle a son propre fond, opaque, et s’ouvre à côté de la page quand l’écran a la place.
- **De l’air entre les lignes.** Le client du jeu serre ses paragraphes plus que nos dessins : les textes de la fenêtre et des infobulles ont maintenant l’interligne prévu.
- **De plus petites choses vues dans les films** : le bouton « Donjon » à l’étroit quand « Personnalisé » s’y ajoute, les estimations qui se touchaient sous les emplacements, une même tenue gardée trois fois sous le même nom, et la phrase coupée d’une amélioration d’arme du Chaman.

### 0.38.4 · 27 décembre 2026 · Les flèches dans tous les sacs

Aucune fonction nouvelle : ce que le même joueur a vu avec la 0.38.3.

- **Les flèches des sacs** ne se posaient que sur les sacs du jeu : avec Bagnon, il n’y en avait aucune. Elles suivent maintenant les cases de Bagnon, BetterBags et ElvUI, sans réglage, et ne se posent jamais sur les sacs d’un autre personnage ([comment](docs/FENETRE.md#dans-les-sacs)).
- **Une tenue rangée à la banque** passait pour perdue : le jeu répond ainsi dès que la banque se ferme. DeltaSim disait « Mieux » sur les pièces de cette même tenue, et conseillait de la réenregistrer. Il retient maintenant ce qu’il a vu à la banque ([comment](docs/TENUES.md#une-tenue-rangée-à-la-banque)).
- **Paladin avant le niveau 60** : un objet à activer toutes les deux minutes ou plus partait à chaque créature, ce qu’aucune autre classe ne faisait. Un casque qui lance une boule de feu toutes les cinq minutes valait +23 DPS ; il en vaut 0,2.
- **« Absent du catalogue »** ne s’écrit plus sur une arme ou une armure que la classe ne peut jamais porter.
- **L’Atelier** estimait 600 pièces dans une seule image, un dixième de seconde ou plus. Il les lit en plusieurs images, ce qui est à l’écran d’abord.
- **Le diagnostic** compte les cases et les signes des sacs, et dit le temps que prend le client pour peser les addons : ce temps passait pour une lenteur de DeltaSim.

### 0.38.3 · 26 décembre 2026 · Le premier essai en jeu

Aucune fonction nouvelle : ce qu’un Paladin de niveau 42 a montré avec la 0.38.2.

- **Soigneurs** : l’Intelligence, l’Esprit et la mana valaient trop peu, et « Mieux » était trop affirmatif. Un point d’Intelligence d’un Paladin de niveau 40 rend de 0,1 à 3,1 points de soin, selon qu’il finit ses combats avec de la mana ou sans ([la mesure](docs/PROGRESSION.md#ce-que-vaut-la-mana-dun-soigneur)). La réponse n’est plus nette que si elle tient dans les deux cas. Sinon elle dit « Soigne plus, mais moins de mana », ou l’inverse.
- **Plusieurs tenues** : sous la ligne de la tenue DPS, le détail parlait encore du rôle joué, « Pour soigner -12 PA ». Il parle maintenant du rôle de cette tenue.
- **Talents avant le niveau 60** : un point retiré pour voir disait « ailleurs », comme une erreur. C’est « hors plan », et la page donne ce que ces talents feraient aujourd’hui à la place des tiens, en DPS.
- **Le diagnostic** compte toute la puissance d’attaque, demande une plaque du niveau du joueur, et donne le numéro des améliorations portées et les points de talents achetés.
- **Un point de talent de plus que les 51**, si le jeu en donne un, ne bloque plus les combats du niveau 60.

### 0.38.2 · 26 décembre 2026 · Quatre relectures

Aucune fonction nouvelle. Quatre relecteurs indépendants ont confronté l’addon au vrai code de l’interface du jeu ; chaque défaut a été reproduit avant d’être corrigé, et a maintenant son contrôle.

- **Changer de talents** : après une remise à zéro chez le maître, ou dans une seconde spécialisation, la page pouvait garder les anciens jusqu’à « Reprendre mes talents », et tous les nombres avec. Elle suit maintenant tout de suite.
- **Niveau 10, premier point pas encore placé** : le Guerrier, le Paladin et le Chasseur étaient calculés avec les 51 talents d’un raid, les autres n’avaient aucun DPS. Un arbre vide est maintenant un arbre comme un autre.
- **Avant le niveau 60, après une mise à jour depuis la 0.27 ou la 0.28**, le Démoniste, le Prêtre, le Chaman et le Druide portaient les améliorations d’un raid entier sur leur fiche : jusqu’à 80 % de DPS en trop. Elles partent toutes seules.
- **Le familier d’un Chasseur** est reconnu dans toutes les langues, et le type de la cible aussi.
- **Une canne à pêche occupe les deux mains** : plus aucun bouclier n’est « mieux qu’un emplacement vide » à côté d’elle.
- **L’infobulle** : la réponse arrive aussi quand elle était déjà ouverte à la fin d’un combat, et sur les pièces d’un joueur inspecté. Les petites lignes d’aide ne comptent plus dix fois la même pièce.
- **Les fenêtres** : le DPS ne touche plus les boutons du personnage en 3D, le bon onglet est allumé dès la première ouverture, une quête reçue d’un objet ou d’un lieu ne lance plus de lecture, une récompense en monnaie n’a plus de flèche, et les jets de butin à la manette ont la leur.
- **Tes tenues** : supprimer la seule tenue oublie aussi son rôle.
- **« Un souci ? »** dit quand le compteur de dégâts du jeu est éteint, et où l’allumer. Une fiche abîmée se répare au lieu de bloquer toutes les commandes.

### 0.38.1 · 26 décembre 2026 · Les tenues qui ont vieilli

- **Une tenue date du jour où tu l’as enregistrée.** Si tu as trouvé mieux depuis, dans un sac ou sur toi, l’infobulle dit « Tu as mieux » au lieu de « Mieux », et la flèche bleue reste pour ce qui sert vraiment.
- **Quand la réenregistrer.** Maj et **Réglages**, **Tes tenues** disent combien de pièces manquent ou ont changé.
- **Tu changes de rôle à la main, sans tenue enregistrée ?** Une petite ligne le propose, sur huit objets, puis se tait.

### 0.38.0 · 26 décembre 2026 · Une ligne par tenue

- **Tu joues plusieurs rôles ?** L’infobulle répond pour chaque tenue du gestionnaire d’équipement du jeu : une ligne, une flèche, un mot. Chaque pièce est comparée à celle de cette tenue, même restée dans un sac ou à la banque ([comment](docs/TENUES.md)).
- **Rien à régler.** DeltaSim devine à quoi sert une tenue avec son nom, sinon avec ses pièces. Une tenue de pêche, de monture ou de ville est ignorée. **Réglages**, **Tes tenues** corrige une erreur d’un clic.
- **Changer de tenue change le rôle** dans tout l’addon : l’infobulle, les objectifs, les sacs, les récompenses.
- **Une flèche bleue dans tes sacs** marque ce qui n’améliore pas ce que tu portes, mais une autre de tes tenues : à ne pas vendre.
- Sans tenue enregistrée, ou avec une seule, rien ne change.

### 0.37.0 · 26 décembre 2026 · De vrais raids à côté du calcul

- **Au niveau 60, le DPS de raid dit ce que font de vrais joueurs** de la même classe et des mêmes talents. 1 116 combats de raid ont été rejoués : les coups sont justes, et le joueur du milieu fait les deux tiers du nombre affiché, qui suppose toute la préparation et aucun temps mort ([la mesure](docs/MOTEUR.md#de-vrais-raids)).
- **Mes vrais combats** place le joueur parmi eux sur deux boss, Ancient of Decay et Chillhowl, les seuls où la comparaison est honnête.
- **Les premières infobulles disent pour quel rôle elles répondent**, et Maj le dit toujours. Une première installation explique où est le reste de l’addon.
- **Deux erreurs trouvées grâce à ces raids**, dans « Comme en ce moment » : l’Intelligence de Charge du directeur n’était pas lue sur le joueur, et la Sombre inspiration d’un Prêtre Ombre comptait comme l’aide permanente d’un autre.
- **Chaman Élémentaire avant le niveau 35** : une arme plus forte compte un peu.

### 0.36.0 · 26 décembre 2026 · L’ordre des talents, mesuré

- **Où placer le prochain point** : du niveau 10 au 59, l’ordre des voies faites pour monter de niveau a été comparé à d’autres dans les combats de la bêta. La page Talents et la carte de niveau disent maintenant s’il est mesuré ou seulement proposé ([comment](docs/PROGRESSION.md#lordre-mesuré)).
- **Neuf ordres ont changé** : 4 % de temps en moins pour le Druide Équilibre, 2 % pour le Mage Arcanes et le Chasseur Précision, 1 % ou moins pour le Mage Feu, le Druide Chat et le Guerrier. Les autres étaient déjà à moins de 2 % du meilleur trouvé.
- **Le Guerrier, le Druide et le Chasseur Précision** ont leur voie pour monter de niveau. Elle finit sur les talents du raid : rien à défaire au niveau 60.
- Si tu suis une de ces voies, seuls tes prochains points changent. Rien n’est à reprendre.

### 0.35.0 · 26 décembre 2026 · L’infobulle d’abord

- **Survole un objet, c’est tout.** Deux lignes : mieux ou moins bien, de combien de DPS, et la barre. Maj montre le reste. Un réglage, **Longueur des infobulles**, garde les statistiques à l’écran pour qui les préfère.
- **Ton DPS est là dès le niveau 10**, sans rien allumer, et dès le niveau 20 pour un Druide Chat. Si tu l’avais allumé puis éteint, ton choix est gardé.
- **Plus rien ne s’ouvre tout seul.** Une flèche verte marque la récompense de quête à prendre, à l’offre comme au rendu, et l’objet qui vaut un jet de butin ([comment](docs/QUETES.md#la-flèche-sur-les-fenêtres-du-jeu)). Les nouveautés d’un niveau attendent dans un bouton, en haut de la page Équipement.
- **« Accompagne-moi »** : un seul bouton des Réglages, ou `/dsim guide on`, fait revenir les trois fenêtres de quête, de butin et de niveau. Chacune peut être choisie seule.
- **En combat**, l’infobulle montre la réponse qu’elle connaît déjà. Elle ne disait rien.
- **Ton prochain point de talent** : dans les arbres, chaque talent dit ce qu’un point de plus ajoute à ton DPS. La carte de niveau dit le sien, et celui de l’huile ou du poison de ton arme.
- **Mage et Démoniste** : dans l’Atelier, leur arme avait un onglet réservé au Chaman, et l’ouvrir donnait une page en erreur. Il n’y est plus.
- **WoWSims du 26 décembre** (révision `a04b1478`) : la cote de hâte du Démoniste accélère aussi son démon, jusqu’à 3,5 % de DPS avec Shard of the Defiler en Démonologie Feu. Quel’Shalla et Right Tusk of Umbrinoth ont leur fréquence d’effet, Teebu’s Blazing Longsword et Stalvan’s Reaper la leur corrigée, et Scarlet Judge’s Mace est ajoutée. Un élixir contre les démons sert aussi au familier du Chasseur. Seul le Chasseur en mêlée bouge parmi les tenues de référence, de 0,16 % au plus. L’écart avec WoWSims reste sous 0,6 % à une cible, pour chaque tenue de référence.

### 0.34.0 · 24 décembre 2026 · Les neuf classes ont leur DPS dès le niveau 10

- **Mon DPS (bêta) pour tout le monde** : le Démoniste, le Prêtre Ombre, le Chaman Élémentaire ou Amélioration et le Druide Équilibre ou Chat rejoignent les cinq premières classes. Du niveau 10 au niveau 59, et dès le niveau 20 pour un Chat, qui y apprend sa forme ([ce que chacun joue](docs/AVANT-60.md#le-combat-joué)).
- **Vérifié deux fois** : 760 personnages de plus rejoués contre WoWSims, à 0,10 % près en moyenne au plus. Et 2,47 millions de coups de 1 147 vrais personnages, lus dans des rapports publics ([les mesures](docs/AVANT-60.md#ce-qui-le-prouve)).
- **Où tu te situes**, pour chaque rôle : un Chaman Amélioration se compare aux Chamans Amélioration, un Chat aux Chats. Seul l’Élémentaire attend plus de joueurs.
- **Ton démon ou ton familier est suivi comme ton équipement** : change-le, le DPS change. Un Chasseur aussi, au niveau 60 compris, tant qu’il n’en choisit pas un autre dans l’Atelier.
- **Les enchantements d’arme du Chaman** se comparent à ton niveau dans l’Atelier, avec les rangs que tu as appris.
- **À côté de ton DPS estimé**, l’infobulle dit ce que font vraiment les joueurs de ton rôle : un lanceur de sorts fait près d’un tiers de moins, faute de lancer sans arrêt.
- **Sans nouvelle pièce** : avec la bêta, l’huile, la pierre ou les poisons qui manquent à ton arme disent leur DPS, et deux armes dans la mauvaise main aussi. Un Voleur de niveau 40 qui empoisonne ses lames gagne 13 %.
- **Dégâts d’Ombre ou dégâts des sorts ?** Un lanceur de sorts avant le niveau 60 lisait « incertain » dès qu’une pièce échangeait les uns contre les autres. La réponse est nette, d’après ce que lancent 304 vrais joueurs.
- **Un souci ?** Une page de plus dans les Réglages dit ce que le jeu donne à DeltaSim et ce qu’il ne donne pas, avec un texte à copier dans une demande. Aucun nom n’y est écrit ([ce qu’il dit](docs/DIAGNOSTIC.md)).
- **Avant le niveau 10**, DeltaSim dit quand ton DPS arrivera, au lieu de te renvoyer au niveau 60.
- **Des phrases coupées** ont retrouvé leur fin, surtout en français. Un contrôle les cherche maintenant sur chaque page.
- **Paladin Horion sacré de niveau 60** : avec Terre consacrée, son Horion sacré était compté un peu trop bas, et à court de mana son sceau revenait une seconde trop tôt. Moins de 1 % de DPS à chaque fois.

### 0.33.0 · 24 décembre 2026 · Cinq classes ont leur DPS, et tu te compares aux vrais joueurs

- **Mon DPS (bêta) pour trois classes de plus** : le Guerrier Armes ou Fureur, le Mage et le Chasseur rejoignent le Paladin Vindicte et le Voleur, du niveau 10 au niveau 59 ([comment il est calculé](docs/AVANT-60.md)). L’écart moyen avec WoWSims est de 0,06 à 0,13 %.
- **Où tu te situes** : dans « Mes vrais combats », une barre montre ce que fait la moitié du milieu des vrais joueurs de ta classe, et une phrase te place parmi eux au bout d’une minute de combats. 705 personnages en montée de niveau, 1,57 million de coups lus dans des rapports publics ([les mesures](docs/AVANT-60.md#ce-qui-le-prouve)).
- **Des points de talents en avance** : l’Héritage de ton compte peut te les donner jusqu’à cinq niveaux plus tôt. Une technique apprise ainsi compte dès que tu l’as.
- **Seul au niveau 60, le monstre te fait face.** Il pare, il bloque et il te frappe. DeltaSim te plaçait dans son dos : un Voleur à l’Attaque sournoise y était surestimé de 15 %, un Guerrier Armes sous-estimé de 3 à 11 %. Un Chaman Amélioration qui esquive ou qui pare retrouve sa Frappe-tempête. Dans la salle Adversaire, tu choisis où tu te tiens.
- **Solo et Donjon ne durent plus un nombre exact de secondes** : cinq de plus ou de moins à chaque combat. Un dernier coup, juste avant la fin, faussait la comparaison de deux armes, jusqu’à 8 %. Les 68 builds publiés sont maintenant comparés à WoWSims dans ces combats courts aussi.
- **L’Huile d’immolation fait repartir ton coup d’arme de zéro** : WoWSims l’a mesuré le 24 décembre. Elle passait pour rapporter 19 DPS à tout le monde. En raid, elle en rapporte 7 à un Voleur Estropier et 2 au Chasseur en mêlée, et elle en coûte 5 à un Voleur Combat, 1 à 11 au Paladin.
- **Le butin d’Umbrinoth et de Nythus**, et les nouvelles tenues de WoWSims pour le Paladin, le Prêtre Ombre et le Chaman Amélioration.
- **Chasseur de niveau 60** : Barrage renforce aussi Visée et Salve, Strider Kick partage leur recharge, la vitesse d’un félin se lit sur ton familier, et ce qu’un ensemble donne sert aussi tes tirs. Une arme que tu portes pour ses statistiques a une marge dix fois plus étroite.
- **Lanceurs de sorts** : quand plus aucun sort ne rate, un bijou qui ne donne que du toucher laisse passer l’autre. Un Prêtre Ombre y gagne 3 % en Solo.
- **Guerrier** : un bijou qui appelle une créature ou lance une bombe attend que rien d’autre ne puisse partir, comme dans WoWSims. En combat court, le Dragonnet d’arcanite passait pour rapporter quatre fois trop.
- **Guerrier et Voleur morts-vivants** : leur pouvoir de race peut rater, et il entend les saignements.
- **La bêta du Paladin et du Voleur** : une créature qui bloque retire un point de dégâts, et un coup que tu pares fait partir le tien plus tôt. Le Paladin monte de 2 %.

### 0.32.0 · 24 décembre 2026 · Ton DPS dès le niveau 10, en bêta

- **Un DPS à ton niveau** pour le Paladin Vindicte et le Voleur, du niveau 10 au niveau 59. Un clic sur **Mon DPS (bêta)**, en bas de la page Équipement : chaque pièce dit combien de DPS elle ajoute ou retire, dans l’infobulle, les quêtes, le butin, les objectifs et l’Atelier. Éteint au départ, et les statistiques restent ([comment il est calculé](docs/AVANT-60.md)).
- **Vérifié sur de vrais combats** : 108 personnages en montée de niveau, 346 000 coups lus dans des rapports publics. L’armure et les dégâts de chaque technique tombent à 2 % près ([les mesures](docs/AVANT-60.md#ce-qui-le-prouve)).
- **La même réponse, plus nette** : le DPS remplace le poids de tout ce qui sert à tuer, l’Endurance et l’armure gardent le leur. Une pièce qui gagne deux points de DPS et perd beaucoup de vie reste « incertaine ».
- **Mes vrais combats** place l’estimation du même combat à côté de ton DPS : même créature, même durée, mêmes pièces, les techniques que tu y as lancées.
- **Les rangs que ton maître de classe garde encore** ne sont pas comptés, ni les points de compétence qui manquent à ton arme.
- **Devant une récompense de quête**, un clic sur une carte la choisit dans la fenêtre du jeu, et un petit bouton ouvre le détail. Tu termines toujours la quête toi-même.
- **Deux fenêtres de DeltaSim ne se mélangent plus** : la dernière ouverte passe entière devant l’autre.
- **Paladin de niveau 60** : sans les cinq points de Champion de la Lumière, son Marteau de courroux était compté trop fort, jusqu’à 14 % de DPS. La recherche des meilleurs talents pouvait conseiller un mauvais arbre pour cela, elle ne le fait plus.
- **Voleur de niveau 60, en Solo et en Donjon** : la 0.31 lui faisait manquer la dernière technique du combat. Son total remonte de 0,3 à 4 %, et retrouve WoWSims à 0,4 % près en moyenne dans ces combats courts.

### 0.31.0 · 23 décembre 2026 · Une réponse claire à tous les niveaux

- **Avant le niveau 60, la même barre que le DPS** : vert, c’est mieux ; rouge, c’est moins bien ; ambre, c’est incertain, avec sa marge. Dans l’infobulle, la page Équipement, les quêtes, les jets de butin et la liste de l’Atelier. Un Paladin de niveau 40 lisait « compromis » pour une pièce sur deux, il en reste moins d’une sur quatre ([comment la réponse est pesée](docs/PROGRESSION.md#la-barre-du-verdict)).
- **Une infobulle plus courte** : la réponse, l’écart qui pèse le plus, la barre, puis ce qui compte. Maj montre le reste.
- **Quand on te propose une quête**, la fenêtre des récompenses dit qu’il n’y a encore rien à choisir : elle te conseille, le choix se fait en la rendant.
- **La carte de niveau** se range pendant que tu suis une de ses lignes, et revient quand tu fermes la fenêtre. L’huile de ton arme ouvre la bonne page. Tes points de talents mènent au build le plus proche des tiens, avec un bouton « Choisir ».
- Au niveau 60, des combats simulés pour le [Druide](docs/DRUIDE.md) Chat et le [Chaman](docs/CHAMAN.md) Amélioration, à 0,1 % de WoWSims en moyenne. Il ne reste qu’un rôle de dégâts sans combats, le Prêtre Châtiment.
- **Des pièces sans enchantement ?** La page Équipement montre le meilleur de chacune, son gain, son prix, et ce qu’ils rapportent tous ensemble.
- **Comme en ce moment**, dans la salle Préparation : un clic lit les améliorations, l’élixir, le repas et la pierre que tu as vraiment sur toi, et ton DPS suit ([ce qui est lu](docs/ATELIER.md#comme-en-ce-moment)).
- **Mes vrais combats** compare ton combat à une simulation qui a ce que tu avais sur toi, plus à la préparation de l’Atelier.
- **Tout le combat**, dans Tenues : ta tenue, tes talents, ta préparation et ton adversaire dans un seul texte, à coller sur wowsims.com pour y retrouver ton DPS.
- **Une vidéo d’un joueur**, regardée image par image : dans **Tenues**, la liste défile toujours après un clic, et chaque liste suit la molette sous la souris. Le grand nombre se fixe en une seconde, il est le même sur ta fiche. Une liste garde ses lignes sous la souris pendant qu’elle recalcule. « Plus vite, si tu peux le payer » dit quand un artisan vaut un donjon. Vingt autres défauts de textes, d’icônes, de tris et de cases sont corrigés.
- **Paladin et Chasseur** : 243 pièces répondaient « À vérifier » au niveau 60, il en reste 42. Armes à deux mains, bâtons, mailles, plaques, gants de joueur contre joueur, librams : chacune est jouée contre WoWSims ([le détail](docs/VOLEUR-CHASSEUR-PALADIN.md#les-pièces-du-chasseur-et-du-paladin)).
- **Ce qui rend du mana compte enfin** pour ces deux classes. Second Wind, Mindtap Talisman, Earthen Sigil et Warmth of Forgiveness passaient pour sans effet. Le dernier vaut près de 50 DPS au Paladin le mieux équipé, en raid.
- **Plus près de WoWSims** : l’écart moyen du Paladin passe de 0,38 à 0,29 %, celui du Voleur de 0,18 à 0,12 %, et leur pire cas de 1,2 à 0,5 % et de 0,7 à 0,35 %. Précision divine ne sert qu’aux sorts qu’elle nomme, la hâte raccourcit la recharge globale d’un sort, Marque de mort garde le dernier battement d’un saignement.
- **Contre plusieurs ennemis**, sept familles de familiers ont enfin la technique qu’elles gardent pour ce moment-là, et les effets qui touchent tout le monde le font.
- **Des personnages tirés au hasard**, puis joués ici et dans WoWSims, ont trouvé ce que les cas choisis cachaient : le moment d’une potion de mana, les pouvoirs de race du Chasseur et de l’Elfe de la nuit, un enchantement contre les démons qui frappait tout le monde, le piment du dragon qui soufflait trop souvent. Tout est corrigé.
- Le prix d’une pièce est demandé à Auctionator par son lien, comme sur sa propre infobulle.
- Mage, Démoniste, Prêtre, Chaman et Druide : Legwraps of Gathering Flame donnent aussi les 15 points de dégâts des sorts de qui ne bouge pas, environ 10 DPS. Pour tous, trois enchantements d’arme contre les Bêtes et les Élémentaires comptent.
- Guerrier : Blackblade of Shahram et Blade of Hanna comptent aussi. Lapidis Tankard of Tidesippe est une boisson : elle ne compte plus en plein combat.
- Corrigé : le familier du Chasseur profitait de l’armure que son maître ignore, le Hurlement furieux s’ajoutait au Cri de guerre, et les ensembles d’arène du Chaman Élémentaire oubliaient leurs 2 % de critique.

### 0.30.0 · 23 décembre 2026 · Ton vrai DPS, à tous les niveaux

- **Mes vrais combats** s’ouvre à tous les niveaux et pour tous les rôles : ton DPS tel que le jeu l’a compté, technique par technique, combien de fois et combien par coup.
- **Le carnet de combats**, éteint au départ, garde tes combats dans tes propres fichiers. Il montre la moyenne de ton niveau avec sa marge, et ce que donne chacune de tes armes.
- **Ma progression** montre alors ton vrai DPS, niveau après niveau.
- **Copier mes mesures** donne un texte sans aucun nom, à partager si tu veux aider à calculer un DPS avant le niveau 60 ([ce qu’il contient](docs/CARNET.md#ce-qui-est-gardé)).
- Les coups d’un familier ont leurs propres lignes : ils étaient mêlés à ceux de son maître.

### 0.29.0 · 23 décembre 2026 · Les neuf classes se battent

- Au niveau 60, des combats simulés pour le [Démoniste](docs/DEMONISTE.md), le [Prêtre](docs/PRETRE.md) Ombre, le [Chaman](docs/CHAMAN.md) Élémentaire et le [Druide](docs/DRUIDE.md) Équilibre, à moins de 0,2 % de WoWSims en moyenne. Le Druide Chat, le Chaman Amélioration, le Prêtre Châtiment, les tanks et les soigneurs gardent leurs statistiques.
- Les correctifs du jeu des 22 et 23 décembre comptent pour toutes les classes. Le Mage change le plus : ses sorts frappent de 9 à 19 % plus fort.
- La page Combat prévient quand ton mana est presque vide avant la fin, et dit vers quel moment.
- Chasseur, au niveau 60 : l’effet d’une vingtaine d’arcs, d’arbalètes et de fusils compte enfin, de 2 à 10 DPS. Contre plusieurs cibles, l’écart avec WoWSims passe de 0,8 à 0,3 %, et celui qui se bat au corps à corps est juste.
- Chasseur et Paladin : 355 pièces à effet jouées une par une contre WoWSims ([le détail](docs/VOLEUR-CHASSEUR-PALADIN.md#les-pièces-du-chasseur-et-du-paladin)). Plusieurs bijoux et armes étaient mal comptés.
- Mage, Prêtre, Chaman, Druide et Démoniste : une réponse rapide demande plus de preuves avant de dire « mieux » ou « moins bien ». Pour quelques pièces, elle se trompait jusqu’à 12 fois sur cent.
- La tenue idéale compte aussi ce qui tombe partout dans le monde et s’achète à l’hôtel des ventes.
- Avant le niveau 60, une arme d’un type que tu peux apprendre est proposée quand elle vaut le détour. Quand un talent favorise un type d’arme, la page le dit.
- Corrigé : les signes sur les objets de la banque avec la version 1.60.2 du jeu.

### 0.28.0 · 23 décembre 2026 · Des conseils propres à chaque classe

- Pour chaque classe, les pièces proposées avant le niveau 60 ont été relues, puis corrigées : chaque rôle a ses propres rapports entre statistiques, niveau après niveau ([d’où viennent les nombres](docs/CLASSES.md)).
- « À savoir », sur les pages Rôle et Combat : ce qu’aucune statistique n’écrit. Arme lente ou rapide, baguette, carquois, munitions, poisons, ce qui change à un niveau.
- Avant le niveau 60, l’hôtel des ventes est sur la carte : quel suffixe chercher, emplacement par emplacement. « … du Tigre » ou « … de Courroux de l’ombre » bat souvent ce que donnent les quêtes et les donjons.
- Avant le niveau 60, la page Équipement nomme l’huile, la pierre ou le poison qui manque sur ton arme, avec son prix si Auctionator le connaît.
- La carte de niveau annonce aussi ce que l’entraîneur t’apprend ce jour-là, l’huile ou la pierre qui s’ouvre, et la quête de ta classe quand sa récompense te sert.
- L’effet d’une arme est chiffré quand la référence en connaît la fréquence : « effet ≈ 7,7/s ». Il peut faire proposer l’arme.
- Avec un bâton, une arme à une main se lit avec l’objet de l’autre main. Un tank voit des armes à une main et leur bouclier.
- Les quêtes de groupe, de donjon et de raid ont leur place à part. Deux récompenses d’une même quête portent « une au choix ».
- Les bonus d’ensemble faits de statistiques comptent, à tous les niveaux.
- Au niveau 60, les points s’arrêtent au plafond de toucher et d’expertise, et la page dit où tu en es : « 7 / 8 % ».
- Voleur, au niveau 60 : 760 changements de pièce, d’enchantement et d’ensemble joués un par un contre WoWSims. Plusieurs effets rares étaient mal comptés ou ignorés ; ils sont corrigés, et l’écart moyen passe de 0,24 à 0,17 % ([le détail](docs/VOLEUR-CHASSEUR-PALADIN.md#les-pièces-du-voleur-une-par-une)).
- Chasseur, au niveau 60 : ses faucons frappent selon son arme de mêlée, ses tirs ne réveillent plus les pièces qui attendent la mêlée, et l’Atelier propose les munitions de raid.
- Corrigé : un affaiblissement du boss que tu avais éteint revenait à la reconnexion.

### 0.27.1 · 22 décembre 2026 · Une page qui ne se perd plus

- Corrigé : au niveau 60, « Sur la carte » pouvait perdre la page Objectifs jusqu’au prochain `/reload`.
- Corrigé : passer des points aux DPS, ou atteindre le niveau 60 fenêtre ouverte, perdait la même page un moment.
- Corrigé : la race des Skyborne n’était pas reconnue. Un Voleur lisait « Race inconnue », les autres classes prenaient les statistiques d’un humain.
- Le total de la dernière session revient dès la connexion, même quand le client arrondit les nombres qu’il enregistre.

### 0.27.0 · 22 décembre 2026 · Des réponses sans attendre

- Une estimation d’abord, en gris avec « ≈ », puis des combats pour les seules pièces qui comptent : environ cinq fois moins de combats pour le même conseil ([comment](docs/MOTEUR.md#lestimation)).
- Fenêtre fermée, DeltaSim prépare ton total et tes objectifs. Le plus souvent, tout est là quand tu l’ouvres.
- Combats simulés pour le [Mage](docs/MAGE.md) et pour le [Guerrier](docs/GUERRIER.md) Armes ou Fureur.
- « Raid complet » donne leurs consommables au Chasseur, au Paladin et au Guerrier. Deux élixirs de la même statistique ne s’additionnent plus.
- Trois rôles pour le Paladin : Vindicte, Sacré, Protection.
- Avant le niveau 60, une pièce qui coûte un peu et rapporte clairement plus est proposée. Celles des niveaux suivants ont leur colonne.
- Les poisons du Voleur se comparent par paire, une main avec l’autre.
- « Essayer » garde l’enchantement de la pièce remplacée, et la page le nomme.
- La page Équipement dit ce que tu peux gagner sans nouvelle pièce : poisons, armes échangées, enchantements et talents oubliés.
- Avec Auctionator, l’hôtel des ventes est un lieu de la carte. Les pièces réservées à l’autre faction ne sont plus proposées.

### 0.26.1 · 22 décembre 2026 · Essayer et revenir

- Tant qu’une pièce est à l’essai, la barre du bas est dorée, avec « Reprendre ma tenue ».
- Tous les emplacements sur une rangée, avec ce que chacun peut gagner. Une pièce glissée sur la fenêtre reçoit sa réponse.
- Ton DPS sous ton niveau, sur la fiche du personnage. Des images pour les lieux.
- Corrigé : vider une main puis revenir à sa tenue perdait le poison et la pierre de cette main.

### 0.26.0 · 22 décembre 2026 · Les neuf classes

- Guerrier, Mage, Démoniste, Prêtre, Chaman et Druide, du niveau 1 au niveau 60, comparés par leurs statistiques ([ce que chacun reçoit](docs/CLASSES.md)).
- Le rôle décide des statistiques qui comptent. Il suit les talents, et le joueur peut le changer.
- Une seule table d’objets, 11 484 pièces : l’addon se charge un tiers plus vite.

### 0.25.0 · 22 décembre 2026 · Talents, tenue d’un autre, anglais

- [Mes meilleurs talents](docs/ATELIER.md#mes-meilleurs-talents) et « Régler ma façon de jouer ».
- La tenue d’un autre joueur, lue à la demande et comparée pièce par pièce.
- Partager une réponse dans la discussion. Ma progression, une marche par changement de tenue.
- Toute l’interface en anglais.

### 0.24.0 · 22 décembre 2026 · Une seule fenêtre

- [Cinq pages](docs/FENETRE.md) à côté de la fenêtre du personnage, à la place des neuf onglets d’avant.
- [Les lieux du plus facile au plus dur](docs/OBJECTIFS.md), et la tenue idéale.
- [L’Atelier](docs/ATELIER.md) : chaque pièce, talent, potion et adversaire montre ce qu’il rapporte avant le clic.
- [La progression](docs/PROGRESSION.md) : une carte par niveau, une voie de talents, et dès le niveau 50 les pièces à garder pour le 60.
- [Un moteur refait](docs/MOTEUR.md) : deux tenues comparées partagent la même chance. Il faut 7 à 17 fois moins de combats pour la même précision.

### 0.22 et 0.23 · 22 décembre 2026

- Un nouveau dessin des petites fenêtres, puis une fenêtre principale. Remplacés par la 0.24.0.
- Une quête qui ne donne qu’une récompense est comparée aussi.

### 0.20 et 0.21 · 21 décembre 2026 · Quêtes et pièces oubliées

- [Les récompenses de quête](docs/QUETES.md) comparées à côté du donneur de quête.
- À la montée de niveau, [les pièces déjà possédées](docs/RAPPELS.md) qui deviennent portables et font mieux.
- Les combats se prolongent quand le hasard décidait de l’emplacement d’un bijou ou d’un anneau. Deux bijoux à recharge partagée s’activent dans le meilleur ordre.

### 0.19.0 · 21 décembre 2026 · Du niveau 1 au niveau 60

- Le Voleur, le Chasseur et le Paladin comparent les statistiques des pièces avant le niveau 60, sans DPS inventé.
- 3 500 objets de progression de plus. Solo, Donjon et Raid en un clic.

### 0.18 · 20 et 21 décembre 2026 · Les combats vérifiés

- Les moteurs du Voleur, du Chasseur et du Paladin relus règle par règle contre WoWSims ([ce qu’il faut en retenir](docs/VOLEUR-CHASSEUR-PALADIN.md)).
- Une à huit cibles, la recherche d’une tenue dans les sacs, la comparaison avec un vrai combat.
- L’addon s’appelle DeltaSim. Avant, il s’appelait RogueSim.

### La précision, d’une version à l’autre

Écart moyen avec WoWSims, à une cible :

| | 0.13 | 0.18.0 | 0.18.2 | 0.24 | 0.28 | 0.29 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Voleur | 0,55 % | 0,24 % | 0,24 % | 0,24 % | 0,17 % | 0,18 % |
| Chasseur | 1,12 % | 0,41 % | 0,32 % | 0,30 % | 0,34 % | 0,23 % |
| Paladin | 2,37 % | 0,48 % | 0,38 % | 0,47 % | 0,47 % | 0,38 % |
| Guerrier | | | | | 0,20 % | 0,17 % |
| Mage | | | | | 0,20 % | 0,18 % |

Sous 0,2 %, ce qui reste est surtout du hasard ([pourquoi](docs/MOTEUR.md#écart-avec-wowsims)). Contre plusieurs cibles, le Chasseur est passé de 0,82 % à 0,28 % avec la 0.29.
