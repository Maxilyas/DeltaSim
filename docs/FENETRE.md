# La fenêtre de DeltaSim

Une seule fenêtre et cinq pages, dans la matière du jeu. Ce document dit ce que montre chaque page, comment une réponse est construite et écrite, et comment dessiner la suite.

![Ce que tes sacs contiennent de mieux](media/equipement.jpg)

## Cinq pages

| Page | Question à laquelle elle répond | Fichiers |
| --- | --- | --- |
| Équipement | Qu’est-ce que je possède de mieux ? Et pour un emplacement, qu’est-ce qui existe ? | `Essential.lua` |
| Objectifs | Où trouver mieux, du plus facile au plus dur ? | `Goals.lua`, [règles](OBJECTIFS.md) |
| Combat | D’où viennent mes dégâts ? Que vaut chaque statistique ? Ai-je progressé ? | `Fight.lua`, `Review.lua` et [`Logbook.lua`](CARNET.md), `History.lua` |
| Rôle, à la place de Combat quand rien ne se bat pour le personnage | Comment est-ce que je joue, et qu’est-ce qui compte alors ? | `Roles.lua`, `Fight.lua`, [les neuf classes](CLASSES.md) |
| Atelier | Et si je changeais ceci ? | `Workshop.lua`, [les cinq salles](ATELIER.md) |
| Réglages | Quand et comment être prévenu ? | `Essential.lua` |

**La rangée des emplacements** surmonte la page Équipement et celle d’un emplacement : ce que porte chacun, et le plus grand gain connu parmi les affaires du joueur et ce qui est à sa portée (`G.top`). En couleur, il est établi. Sans combat ni points, aucun nombre : seul le point faible porte un mot, « à changer » ou « à remplir ». Personne n’a à deviner que le personnage se clique. Sur la page d’un emplacement, la pièce du joueur se tient à zéro, à gauche : tout lui est comparé.

**Une pièce tenue par la souris** se dépose n’importe où sur la fenêtre (`L.drop`). Elle reçoit sa réponse, ou va à l’essai dans la salle Pièces. Le curseur est vidé : la pièce n’a jamais quitté son sac.

La fenêtre s’accroche à celle du personnage (`Dock.lua`). Les emplacements du jeu répondent alors à la place du mannequin. Sans cadre du personnage, sans place à l’écran ou en cas d’erreur, elle s’ouvre seule, avec son mannequin, et se déplace. Quand le personnage montre une autre page, réputation ou monnaies, elle s’ouvre seule aussi, et s’accroche dès que l’équipement revient.

**Une fenêtre du jeu déjà ouverte n’est jamais chassée.** À l’hôtel des ventes, chez un marchand, à la banque ou devant une quête, DeltaSim n’ouvre pas la fenêtre du personnage : le jeu fermerait l’une des autres pour lui faire de la place, l’hôtel des ventes lui-même sur un écran étroit (`crowded`). Il s’ouvre seul, avec son mannequin, à droite de ce qui est ouvert quand l’écran le permet (`K.aside`). Sinon il en couvre le moins possible. Là où le joueur l’a déplacé, il reste.

**Deux fenêtres de DeltaSim ne se mélangent jamais** : la dernière ouverte ou cliquée passe entière devant l’autre (`front`, `Widgets.lua`). Celle qui s’ouvre d’elle-même, une carte de niveau ou des récompenses, s’écarte quand le joueur ouvre une page depuis elle, et revient ensuite.

`Dock.lua` ouvre la fenêtre du personnage par `ShowUIPanel`, jamais par `ToggleCharacter` : appelée par un addon, cette fonction laisse une marque que le jeu relit au moment de toucher la barre de vie, dont la valeur est cachée aux addons. Il s’arrêterait alors sur une erreur, à l’ouverture puis à chaque changement de vie.

### Sur une pièce portée

Dans un sac, une flèche verte veut dire « cette pièce est mieux ». Seule sur l’épée qu’il porte, elle se lit pareil, et c’est l’inverse : un joueur a cru que son arme était la bonne (29 décembre 2026). L’emplacement montre donc la meilleure pièce qu’il possède, en petit dans le coin, avec la flèche contre elle (`mark.better` ; `owned`, `Expedition.lua` ; `b.other`, `Dock.lua`). Son bord a la couleur de sa rareté : un bord vert se lirait « inhabituelle ». Le survol dit son nom et son gain. Un compromis garde son signe seul, et le survol dit de quelle pièce il parle. Une pièce à l’essai cache celle qui est portée : son image suffit.

### Sous le niveau du personnage

Quand quelque chose combat pour le personnage, au niveau 60 ou dans la bêta, `K.tag` écrit ce que vaut la tenue portée dans le combat choisi. Le petit cadre est un enfant de `PaperDollLevelInfo`, posé sous le texte du jeu : il part avec lui quand la fiche du familier prend sa place. Rien n’est écrit sur les cadres du jeu, rien n’est créé en combat, et sans nombre il n’existe pas. Le nombre est le dernier total de la tenue portée (`S.worth`), gardé avec l’équipement, les talents, le combat et la version qui l’ont donné : il se tait dès que l’un d’eux change. **Réglages**, **Alertes**, **Sur ta fiche de personnage** le coupe.

### Le GearScore, en bas à gauche

Des joueurs se le demandent pour former un groupe. Il ne sert donc que s’il est le même que celui des autres addons : `GearScore.lua` reprend la formule publique de GearScoreLite, de Mirrikat45, dont GearScore Forever et TacoTip disent partir.

- **Une pièce** vaut (niveau d’objet − A) / B × place × 1,8618 × rareté, arrondi vers le bas, jamais sous zéro. Jusqu’au niveau d’objet 120, A et B valent 0,2 et 1,629 pour une épique, 0,75 et 1,8 pour une rare, 8 et 2 pour une inhabituelle. Une légendaire compte comme une épique × 1,3, le reste comme une inhabituelle × 0,005.
- **Un Chasseur** multiplie ensuite ses deux mains par 0,3164 et son arme à distance par 5,3224. Le total est arrondi vers le bas à la fin.
- **Une épique ne suit pas GearScoreLite.** Sa formule, écrite pour des pièces d’un autre niveau, y donne moins à une épique qu’à une rare : 54 pour un plastron de niveau 61. GearScore Forever donne 69. Un joueur a lu 735 ici et 762 là-bas avec la même tenue, le 2 janvier 2027 : les quinze rares avaient le même nombre, enchantées ou non, et les deux épiques faisaient tout l’écart. La droite des épiques vient de ce que GearScore Forever montre pour douze d’entre elles, des niveaux 40 à 84, et une légendaire. Toutes celles qui donnent ces treize nombres donnent les autres à un point près. Son code n’a pas été lu.
- **Un enchantement ne compte pas**, ici comme là-bas.
- **Pas encore comparé** : la tenue d’un Chasseur.
- **D’où viennent les nombres** : le niveau d’objet, la rareté et la place de chaque pièce portée sont ceux du client (`C_Item.GetItemInfo`), jamais ceux de notre catalogue. Tant qu’il manque une pièce, ou si le client en cache une, aucun total : le nombre attend `GET_ITEM_INFO_RECEIVED`.
- **Sa couleur** change tous les 200 points, sans teinte entre les deux : gris, blanc, vert, bleu, violet, orange (`K.color`). 762 est bleu dans GearScore Forever. En dessous, « iLvl » : le niveau d’objet moyen des pièces portées, une arme à deux mains comptée une fois.
- **Une canne à pêche ne compte pas.** Un Paladin lisait 474 en pêchant, et 580 avec son épée. Sa dernière arme prend la place de la canne, ici et dans toutes les réponses (`M.angler`, `state.hands`). Rangée dans les sacs, cette arme reste ce qu’il porte : ni flèche, ni réponse, ni conseil d’huile (`L.mine`) ; un combat mené canne en main n’est comparé à rien.
- **Où** : le petit cadre est un enfant de `PaperDollItemsFrame`, sous les brassards et à gauche des armes. Il part avec la page de l’équipement et laisse passer les clics. Le client n’est interrogé qu’à l’ouverture de cette page et quand une pièce change.
- **Il se tait** quand un autre addon chargé l’affiche déjà, reconnu à son dossier (« gearscore » ou « tacotip »). Un module de Titan Panel écrit dans sa propre barre : il ne compte pas. **Réglages**, **Alertes**, **GearScore** le coupe, et dit quel addon l’affiche.
- **Il n’entre nulle part** : aucun verdict, aucun tri, aucun texte ne le lit, et `tests/gearscore.py` refuse qu’un autre fichier en parle.

## À l’hôtel des ventes

`Auction.lua` ajoute une case sous la liste du jeu, « Seulement ce qui m’améliore ». Une flèche se pose devant le prix et le gain au bout de la ligne : des DPS, des soins ou de la survie, selon le rôle.

- **La liste reste celle du jeu.** Elle lit une table de résultats qu’elle remplit elle-même (`AuctionHouseFrame.BrowseResultsFrame.browseResults`). Case cochée, cette table garde les pièces qui améliorent le personnage, le plus grand gain d’abord, puis la moins chère de deux qui se valent. Case décochée, c’est la table du jeu, entière.
- **« Trier par gain »** est cochée au départ (`ranked`). Un clic sur une colonne du jeu, comme le prix, la décoche : la liste suit la dernière chose cliquée (`host.SetSortOrder`). Sous une souris qui bouge, aucune ligne ne change de place : les nouvelles arrivent en bas. L’ordre se fait quand elle quitte la liste, ou s’y arrête une seconde une fois tout lu. Un effet à lire n’a pas de nombre : il vient après.
- **Seulement un gain sûr, et portable aujourd’hui.** L’estimation doit sortir de sa marge ; une pièce au-dessus du niveau du personnage, d’une armure qu’il ne porte pas ou déjà sur lui reste cachée. « Et les effets à lire » ajoute celles dont un effet n’est pas compté.
- **Le même nombre que l’infobulle.** Une réponse par pièce et par suffixe : la somme de ses statistiques (`Estimate.lua`), la comparaison de son niveau, ou ses points. Dès que son infobulle a joué ses combats, la liste reprend son nombre (`K.heard`). Avant le niveau 60, les gains à l’écran jouent les leurs une fois la liste rangée, quarante au plus. Un joueur a lu +5,4 dans la liste et +6,9 dans l’infobulle de la même hache. Pendant qu’il lit, rien ne bouge : l’ordre attend que la souris parte, et une pièce qui n’est finalement pas un gain part avec elle.
- **Quand elle s’oublie.** La réponse s’oublie quand la tenue, le rôle ou le but changent, et la liste se refait.
- **Au niveau 60, deux tours.** Trente combats par statistique écartent ce qui est loin d’être un gain. Ce qui reste en attend deux cents : avec trente, un Prêtre Sacré lisait 10 gains sur 25. La première recherche d’une tenue se trie en 7 à 30 secondes, les suivantes en trois. Les clairs gains sont là dès les premières. Jamais en combat.
- **Sa place.** Avec un prix à trois chiffres d’or, il ne reste que 27 points devant lui : la flèche seule y tient. Un long nom n’en laisse aucun après lui. La colonne de la quantité, un seul chiffre pour une pièce, en a toujours quarante.
- **Rien n’est cherché ni acheté.** Le jeu envoie ses résultats par paquets, et n’en demande la suite que près du bas de la liste. Avec trois lignes gardées, cette fin est toujours proche, et le jeu redemandait à chaque dessin. Case cochée, l’addon s’en charge : la suite de la recherche du joueur, une fois par seconde au plus, jamais avant la réponse précédente (`hold`).
- **L’onglet d’un autre addon**, comme celui d’Auctionator, a sa propre liste : le filtre n’y est pas. L’infobulle d’une pièce y répond toujours.
- **Une limite.** Case cochée, la liste du jeu lit une table de l’addon. Tant que l’hôtel des ventes est ouvert, le jeu peut donc refuser un clic protégé dans les sacs, comme la pierre de foyer. Personne ne l’a encore essayé. Case jamais cochée, rien n’est touché.

## Ce qui est à l’essai

![La barre dorée](media/essai.jpg)

Le retour à son équipement doit se voir sans le chercher. Dès que la fiche diffère du personnage (`W.trying`), la barre du bas change de couleur sur les cinq pages (`trial`, dans `Essential.lua` et `Expedition.lua`).

- Le total et l’écart, puis une image par changement : un clic ne retire que lui.
- « Reprendre ma tenue » retire tout (`W.reset`). Pour des talents seuls : « Reprendre mes talents ».
- « Essayer » devient « Remettre la mienne » tant que cette pièce est à l’essai. « Revenir en arrière » défait le dernier changement, et n’est là que pendant un essai.
- **L’enchantement suit.** Une pièce essayée reprend celui de la pièce qu’elle remplace, et le nombre affiché le compte déjà : une seule règle, `L.enchant` dans `Loot.lua`. S’il ne va pas dessus, l’essai et le nombre se font sans lui, et la page le dit (`V.charm`). Il attend alors de côté (`M.follow`) : la pièce suivante le reprend, même après un emplacement laissé vide. `tests/goals.py` clique chaque « Essayer » et compare le profil obtenu à celui qui a été mesuré.
- Sur le personnage, l’emplacement essayé ou vidé porte « essai », et le clic droit remet la pièce (`W.back`). Partout ailleurs, le clic droit reste celui du jeu.
- Une arme à deux mains emmène l’autre main, un anneau unique qui a changé de doigt emmène l’autre doigt (`W.mine`).

## Règles d’écriture

- **Un compromis dit son prix.** « Incertain » à côté de « +0,7 DPS » laissait croire que DeltaSim doutait de son nombre. Quand le nombre sort de sa marge, le mot devient « Compromis · -10 Endurance » : ce qui pèse le plus de l’autre côté (`V.traded`). « Incertain » reste quand le nombre lui-même est indécis, ou quand deux techniques de Voleur s’échangent.
- **Un nombre nul s’écrit en lettres** : « même DPS », jamais « +0,0 DPS ». Une perte et un gain dont le nombre tient dans sa marge donnent « Trop proche », comme au niveau 60.
- **La réponse avant les chiffres.** `V.answer` donne un signe, un mot et une couleur, jamais plus affirmatifs que le verdict : un écart plus petit que sa marge est « Trop proche ». Le texte seul suffit, la couleur n’est jamais la seule information.
- **Chaque nombre s’explique.** « Surtout : … » nomme les techniques qui portent l’écart (`V.because`). « Au moins » signale un effet qui n’est pas compté et ne peut qu’ajouter (`L.limits`). Le petit « ? » dit d’où vient le nombre : combats, conditions, marge, écart avec WoWSims (`V.origin`, `Proof.lua`).
- **Aucun DPS sans moteur, ni avant le niveau 60 hors de [la bêta](AVANT-60.md).** Les pages montrent alors des écarts de statistiques. Une phrase qui parle de combats a sa version `plain.` dans `Texts.lua`, que `S.text` choisit pour une classe sans moteur.
- **Une page n’est jamais vide.** Sans pièce à comparer, elle nomme l’emplacement qui a le plus à gagner. Sans fiche complète, elle dit ce qui manque et mène à la correction.
- **Un signe par sorte de réserve.** `V.badge` choisit entre « = » (trop proche ou pareil), « ± » (compromis) et « ? » (un effet n’est pas compté). Le même dessin sert dans la fenêtre, sur les emplacements du jeu et dans les sacs.
- **Les noms sont ceux du jeu.** `Names.lua` demande au client les objets, les quêtes, les créatures et les factions affichés, et redessine quand ils arrivent. Une créature inconnue du serveur garde son nom anglais après trois lectures.

## Le verdict

**L’infobulle dit deux lignes** : la réponse, une flèche, un mot et un nombre de la même couleur, puis la barre (`V.lines`). Un anneau, un bijou ou une arme à une main en a une troisième, pour le second emplacement, et chaque ligne commence par l’image de la pièce qui y est portée ; [chaque autre tenue](TENUES.md) a la sienne ; une pièce à garder pour le niveau 60 aussi, parce que la vendre serait une erreur ; une pièce meilleure qui coûte cher à un tank dans une autre mesure aussi (« Mais -12 % de menace », `V.price`). Tout le reste attend Maj, ou le réglage **Longueur des infobulles** (`DeltaSimDB.tips`, `DeltaSimDB.detailed`) : la marge en nombre, les statistiques, ce qui n’est pas compté. Le signe « ≈ », la couleur et la partie sombre de la barre restent, pour qu’une réponse courte ne soit jamais plus sûre qu’une longue. En combat, seule une réponse déjà connue s’affiche, et rien n’est calculé ; une infobulle encore ouverte à la fin du combat reçoit la sienne (`attend`).

### Une seule infobulle

`Hover.lua` compose toutes les infobulles : sacs, banque, équipement porté, pages de la fenêtre, quêtes, butin et progression. Une page ne décrit pas une réponse, elle la donne (`area.answer`), et le bloc a la même tête partout.

- **Avec Maj, des images et des côtés plutôt que des phrases**, dans cet ordre : le combat supposé et la marge, avec l’écart en pour cent au bout de la ligne ; ce qui n’est pas compté ; les deux autres mesures d’un tank ou d’un soigneur, puis les statistiques, ce que tu gagnes à gauche et ce que tu perds à droite (un côté bien plus long que l’autre prend les deux colonnes, `Page:facing`), ou une par ligne avec ses points quand la réponse est en points ; ce que ça fait à tes techniques, une icône et un nombre ; les bonus d’ensemble perdus ou gagnés ; l’icône et le nom de l’enchantement compté.
- **Ce que vaut chaque statistique**, « +3 Force (+0,4 DPS)   -7 critique (-0,4) », avec Maj (`Shares.lua`). Un joueur se demandait si 3 points de Force valaient plus qu’un demi-point de critique. La valeur ne s’affiche que là : quand ce qui sert à frapper va dans les deux sens, et que le petit côté pèse au moins un cinquième du grand. Elle ne prend **jamais une ligne de plus** : si elle ne tient pas, « DPS » s’en va, puis les valeurs. Au niveau 60 elle remplace les techniques, une seule explication à la fois. Rien non plus quand la somme ne tombe pas à 15 % près sur le nombre affiché, à cause d’un effet ou d’un ensemble, ni tant qu’une valeur est trop floue. Une arme reçoit ce qui reste : si ce reste tient dans la marge de ses combats, ou s’il va contre ses dégâts, aucune valeur. Une tenue à l’essai n’en a pas non plus, car elles sont mesurées autour de la tenue portée. Elles viennent des mêmes combats que [les estimations](MOTEUR.md) ; ceux qui manquent se jouent en arrière-plan. Un tank qui veut tenir et un soigneur lisent leur propre nombre, sans ces valeurs.
- **Avant le niveau 60 et pour un tank ou un soigneur**, une épée, un bouclier, un sort de soin ou une potion devant les statistiques dit ce qu’elles servent à faire (`Emblems.sides`).
- **Une autre tenue** montre la pièce qu’elle porterait à la place, puis les deux changements qui pèsent le plus de chaque côté. « … » dit qu’il y en a d’autres.
- **Ce qui n’y est pas** : ce que la flèche, la couleur ou la barre disent déjà ; ce que le jeu écrit lui-même, le type et la vitesse d’une arme ; ce qui ne compte pas pour ton rôle. Le nombre de combats et la liste entière restent dans la fenêtre. La phrase pour la discussion garde tous ses mots, parce qu’elle n’a pas d’images.
- **Une ligne qui contient déjà des couleurs n’en reçoit pas une de plus** : le client ne sait pas les emboîter.
- **Largeur** : une ligne trop longue passe à la suivante, jamais plus de 290 unités. Quand un autre addon élargit l’infobulle du jeu, le filet et la barre s’élargissent avec elle à l’image suivante (`fit`, `Auto.lua`).
- **Air** : le client pose ses lignes à 0,97 fois leur taille, plus serré que nos dessins qui comptent 1,18. Les textes de plusieurs lignes et nos infobulles reçoivent la différence (`SetSpacing`, `Widgets.lua`).
- **Dans la fenêtre**, l’infobulle est celle de DeltaSim (`DeltaSimPreviewTooltip`), jamais celle du jeu, qui reste libre pour le reste de l’écran, et son fond est opaque. Les addons qui écrivent dans toutes les infobulles d’objet, un prix ou un lieu, y écrivent aussi. Une pièce s’ouvre à côté de la page ; le reste aussi, dès que la zone est à moins de 40 unités d’un bord et que l’écran a la place (`outside`).

`tests/hover.py` relit tout cela sur un Voleur de niveau 60 et un Paladin de niveau 42, dans les deux langues : chaque ligne tient dans sa largeur, le filet et la barre à deux unités près, rien n’est dit deux fois, et le bloc est le même dans les sacs et dans la fenêtre. `--draw` le dessine.

### Les petites lignes d’aide

**Une petite ligne grise suit les premières infobulles** (`hint`, `Auto.lua`). Elle apprend une chose à la fois, puis se tait :

- le rôle pour lequel la réponse vaut, sur quinze pièces par rôle et par personnage (`state.told`), et avec Maj toujours, avec d’où il vient (`R.why`). Il se tait quand l’unité le dit déjà, « % survie » ou « TPS », et que ses talents disent le même (`spoken`). Un rôle « par défaut » reste écrit à partir du niveau 10, tant qu’aucun talent ne le confirme : la même pièce ne vaut pas pareil pour qui soigne ;
- « Maj : le détail », sur quinze pièces ou jusqu’au premier appui ;
- « Plusieurs rôles ? Une tenue pour chacun. », sur huit pièces, à qui a choisi son rôle à la main sans avoir [de tenue](TENUES.md) (`lonely`, `DeltaSimDB.outfits`) ;
- « /dsim : objectifs, talents, combat », sur quinze pièces, seulement tant que la fenêtre n’a jamais été ouverte (`DeltaSimDB.tour`).

Le jeu remplit la même infobulle cinq fois par seconde : une pièce ne compte qu’une fois, et garde sa ligne tant qu’elle est survolée (`counted`).

À la première connexion après l’installation, une phrase dans le chat dit où est la réponse et comment ouvrir le reste (`D.since`, `Modes.lua`). Le bouton DeltaSim de la fenêtre du personnage, présent à tous les niveaux, dit ce qu’il ouvre.

### Une réponse est une table

La fenêtre, les infobulles, les petites fenêtres et la phrase pour la discussion la lisent toutes. `V.item` et `V.row` (`Verdict.lua`) la construisent à partir d’un plan de comparaison (`L.plan`), sans rien calculer : une ligne par emplacement possible, des nombres bruts, et un champ inconnu absent, jamais à zéro.

| `status` | Quand | Un nombre |
| --- | --- | --- |
| `gain`, `loss` | L’écart dépasse sa marge. En points, son signe suffit | oui |
| `equal` | Écart et marge nuls | oui |
| `uncertain` | L’écart est dans sa marge, borne comprise | oui |
| `partial` | Un effet n’est pas compté. `warnings` dit lequel | oui |
| `preview`, `stopped` | Moins de 60 combats, ou série interrompue | oui |
| `pending` | Rien encore | non |
| `unusable` | Emplacement, objet unique, limite de catégorie, talents, arme jamais apprise | non |
| `missing` | Talents, suffixe, pièce portée ou enchantement illisibles, erreur du moteur | non |
| `unavailable` | Rien ne répond à ce niveau | non |

`direction` dit ce que valent les nombres seuls : elle colore un nombre sous un statut prudent. `settled` marque une série finie, `least` un écart qui est un minimum, `cause` la raison d’un refus. Un score n’a ni marge ni combats. Les 29 exemples de `tests/verdict_examples.lua` couvrent chaque statut, et `tests/verdict_contract.lua` les mots de chaque infobulle.

**Avant le niveau 60**, ou sans moteur, le plan porte les écarts de statistiques des deux pièces (`Facts.lua`) et la ligne n’a ni unité, ni marge.

- La pièce portée est la référence, avec son enchantement, son suffixe et ses bonus d’ensemble. Un enchantement inconnu est retiré des deux côtés, et la ligne le dit.
- « Mieux » et « Moins bien » demandent que tous les écarts qui comptent aillent dans le même sens, ou que leur balance reste du même côté quels que soient les poids (`weighed`, [la barre](PROGRESSION.md#la-barre-du-verdict)). Sinon `open` dit pourquoi : `mixed` (incertain), `type` (autre type d’arme), `aside` (rien qui compte), `guard` (seule l’armure diffère), `effect` (un effet non lu pourrait tout changer, ou il est tout ce que la pièce a à dire), `armor`. `unread` dit de quel côté est l’effet : « Lis son effet », « Lis l’effet de la tienne ». Quand des combats sont joués, un effet n’est « non compté » que s’il l’est aussi au niveau 60 (`M.partialItem`).
- Deux exceptions pour les armes. Celle qui frappe un cinquième plus fort que la portée, ou qui dépasse d’un quart un effet que la référence connaît, reste « Mieux » ([pourquoi](PROGRESSION.md#quelles-pièces-proposer)). Pour un tank qui porte une arme à deux mains, une arme à une main est un compromis (`hands`) dont le premier écart est « main gauche libre pour un bouclier ».
- `armor` : le niveau où une classe apprend les mailles ou les plaques n’est pas dans les données. La réponse reste « Armure à vérifier » tant qu’une pièce aussi lourde n’est pas portée, sauf si le client confirme ([sa réponse](RAPPELS.md#la-réponse-du-client)).
- Le niveau requis vient de la base, puis du client pour les 2 272 pièces sur 11 484 qui n’en ont pas. S’il se tait, aucune restriction n’est affirmée.
- Un bonus contre un type de créature et un effet spécial ne sont pas chiffrés. Les munitions, les sacs, les chemises et les tabards n’ont pas d’emplacement à comparer. Avant le niveau 60, la page Combat dit à un Chasseur s’il lui manque [un carquois ou de meilleures munitions](VOLEUR-CHASSEUR-PALADIN.md#le-chasseur-avant-le-niveau-60).
- L’équipement de départ, les objets blancs et les verts à suffixe rejoignent le catalogue sous le niveau 60 seulement (`F.sync`). Quatre de leurs suffixes, 12688 à 12691, n’ont pas de statistiques connues.

**Le combat choisi** (`S.context`, `Modes.lua`). Solo, Donjon et Raid règlent la durée, le niveau et l’armure de la cible, et rien d’autre : jamais la préparation. Les réglages du joueur sont mis de côté (`DeltaSimDB.customContext`) et reviennent avec « Autre ».

## Dans les sacs

`Bags.lua` pose un signe sur les pièces déjà comparées. Il lit des réponses prêtes, n’en calcule aucune, et n’écrit rien sur les cases, qui sont protégées.

- **Les sacs et la banque du jeu** : ses fenêtres donnent la liste de leurs cases.
- **Un autre addon de sacs** : tous font leurs cases avec le modèle du jeu (`ContainerFrameItemButtonTemplate`), et y écrivent la quantité avec la fonction du jeu (`SetItemButtonCount`). C’est elle que DeltaSim écoute, sans rien savoir de l’addon. Vérifié dans le code de Bagnon, de BetterBags et d’ElvUI, qui annoncent tous les trois le client 1.60.1. ElvUI garde cette fonction de son côté dès qu’il démarre : s’il démarre avant DeltaSim, c’est son propre dessin d’une case qui est écouté (`UpdateSlot`). Le code de Baganator n’a pas pu être lu.
- **Leur banque** : une case y dit son onglet (`GetBankTabID`), et n’a pas de sac. Celle d’ElvUI le fait aussi, mais personne ne l’a encore vue en jeu.
- **Le sac d’un autre personnage**, ou une banque de guilde, peut occuper la même case. Un signe demande donc que la case montre l’image de ce qui s’y trouve vraiment, et le même lien quand l’addon le garde (`honest`).
- **Une fenêtre qui se rouvre** ne redessine pas toujours ses cases : un petit cadre à l’intérieur entend l’ouverture (`watch`).
- **En combat**, tous les signes partent et les sacs ne sont pas lus. La pièce sous la souris reçoit quand même [sa réponse](QUETES.md#pendant-un-combat).

`tests/ingame.py` joue les trois façons de faire. Un addon qui n’appelle pas la fonction du jeu n’aura pas de signe, et rien d’autre ne change.

## Partager une réponse

`Share.lua` écrit une phrase courte dans la ligne de discussion du joueur, qui l’envoie ou non. **L’addon n’envoie jamais rien lui-même.**

~~~text
[Hache du tonnerre] au lieu de [Lame du loup] : +31 DPS pour moi en raid, à 4 près. (DeltaSim)
La tenue de Kaelis : +84 DPS pour moi en donjon, à 6 près. Surtout [Hache du tonnerre] (+31) et [Cape du faucon] (+19). (DeltaSim)
[Gants du givre] au lieu de [Gants des ombres], au niveau 27 : +8 Force, +2 Endurance, +41 armure, -5 Intelligence. (DeltaSim)
Le chef de guerre : 402 DPS en 94 s. C’est 55 % de ce que la simulation attend de ma tenue. (DeltaSim)
~~~

- **Où.** Un petit bouton « Partager » : à côté du « ? » d’une réponse, sur la ligne du titre d’une tenue et d’un vrai combat. **Maj + clic** sur le nombre fait la même chose, et son infobulle le dit. Rien sans réponse : ni pendant un calcul, ni pour une pièce d’un niveau trop haut.
- **Les mots suivent le verdict.** Dans la marge : « trop proche pour trancher ». Un effet non compté est dit. L’arrondi ne fait jamais entrer un écart net dans sa marge. Avant le niveau 60 : les statistiques qui changent, jamais un DPS. La phrase est dans la langue de la fenêtre.
- **Les liens sont ceux du client**, tels quels : le serveur refuse les autres. Sans lien, le nom seul. Aucune couleur ni code ailleurs, une seule ligne, et 255 octets visibles au plus, la limite de la ligne du jeu.
- **Comment.** Une ligne déjà ouverte reçoit la phrase là où le joueur écrit, sinon `ChatFrameUtil.OpenChat` l’ouvre. C’est le chemin que le jeu prend pour ses propres liens (`Blizzard_ChatFrameBase/Shared/ChatFrameUtil.lua`, lignes 448, 511 et 612). L’envoi ne part que de la touche Entrée (`Shared/ChatFrameEditBox.lua`, lignes 426 et 451).

## Ma progression

![Ce que chaque changement de tenue a apporté](media/progression.jpg)

La troisième vue de la page Combat. Une marche par tenue portée : le total à gauche, le gain au-dessus, ce qui a changé au survol et en dessous après un clic.

**La sauvegarde ne garde aucun DPS**, seulement ce qui était porté et quand (`state.history`). Un nombre d’hier ne se compare à celui d’aujourd’hui que si le calcul, la préparation et le combat sont les mêmes. Les anciennes tenues combattent donc à nouveau, à l’ouverture de la vue, avec les règles du jour, la préparation du jour et le combat choisi en bas. Une nouvelle version du calcul (`comparisonVersion`), un réglage ou une potion ne passent jamais pour un progrès. Solo, donjon et raid ont chacun leur courbe à partir de la même liste.

- **Un point** quand le total d’une tenue nouvelle est terminé, un par heure au plus, vingt-quatre en tout. La première tenue reste, puis les plus récentes. Une tenue déjà notée ne l’est pas deux fois : changer d’avis entre deux tenues n’est pas un chemin. La tenue portée ferme toujours la courbe, notée ou non.
- **Chaque marche** est mesurée contre la précédente, et le chemin entier contre la première tenue, sur les mêmes combats : les marches s’additionnent exactement. Une marche dans sa marge n’a pas d’étiquette et se dit « trop proche ».
- **Une pièce sans données** ne compte pas : la dernière connue combat à sa place, et la suivante se mesure contre elle. Une tenue que les règles du jour refusent est laissée de côté.
- **L’échelle** ne descend jamais sous 6 % du total : une différence de deux DPS n’a pas l’air d’un bond.
- **Avant le niveau 60** la même vue ne suit pas le DPS, même celui de la bêta. Elle montre, niveau après niveau, le niveau moyen des pièces que le jeu écrit sur la fiche de personnage (`Blizzard_UIPanels_Game/Camelot/PaperDollFrame.lua`, lignes 78 et 1378 à 1404), et les pièces arrivées à ce niveau (`state.levels`). C’est un repère, pas une réponse : ses écarts restent blancs, et la page l’écrit. Au niveau 60, un bouton permet d’y revenir.

## Dessiner une page

`S.essentialModel()` prépare une table, sans rien calculer. `S.essentialView(ui,v)` la dessine. `S.compose` transforme les commandes en une liste, que `Widgets.lua` pose sur des cadres réutilisés. Une fois posées, les commandes servent au dessin suivant (`S.command`, `S.recycle`) : ce qu’une page veut garder d’un dessin à l’autre ne se garde donc jamais dans une commande. Une page qui échoue laisse le cadre et ses onglets : on peut toujours en sortir.

| Champ du modèle | Contenu |
| --- | --- |
| `page`, `navigate(i)` | 1 Équipement, 2 Objectifs, 3 Combat ou Rôle, 4 Réglages, 5 Atelier |
| `title`, `sub`, `message` | Titre, phrase du sous-titre, message passager |
| `items`, `selected`, `advice`, `hint` | Page 1 : la liste, la pièce montrée, ou ce qui la remplace quand il n’y en a pas |
| `chart` | Page 1, un emplacement : l’effort en abscisse, le gain en ordonnée |
| `map` | Page 2 : lieux, lieu choisi, tenue visée |
| `fight`, `real`, `past` | Page 3 : simulation, vrais combats ou progression. `E.face` passe de l’une à l’autre et arrête le travail de celle qui s’en va |
| `back`, `more` | Les boutons de part et d’autre du titre |
| `settings` | Page 4 : `switch`, `choice` ou `note`, une par ligne |
| `marks[slot]` | Ce que montre chaque emplacement du personnage et de la rangée, le gain possible (`best`), et l’effet d’un clic |
| `value`, `gain`, `contexts` | La barre du bas : total, écart avec la vraie tenue, combat choisi |
| `trial` | La barre dorée : `items`, un par changement avec son retour, `label` et `run` pour tout reprendre |

`Native.lua` donne les briques : `window`, `well`, `button`, `tab`, `slot`, `check`, `gauge`, `mark`, `input`, `scroll`, `help`. `medal` met une icône dans un anneau de bronze. Un cadre est coupé en neuf pour changer de taille sans déformer ses coins. Les couches vont de `skin1`, la pierre, à `skin7`, au-dessus des icônes. Leur ordre est écrit une fois, dans `S.layers` (`Widgets.lua`), et les aperçus lisent cette table.

**Largeur des textes.** Les lettres du jeu sont jusqu’à 16 % plus larges que celles des aperçus, d’après une capture du joueur. `F.width` compte cette marge, `F.fit` coupe avec « … », `F.lay` coupe sur plusieurs lignes. Les aperçus stricts refusent un texte qui déborde. Un signe comme « : » reste avec le mot qui le précède.

**Taille.** 80, 90, 100, 115 ou 130 %, réduite d’elle-même si l’écran est trop petit.

## Deux langues

Le français pour un client français, l’anglais pour tous les autres, ou le choix fait dans **Réglages**, **Affichage**, **Langue**. Une seule langue par session : le choix est gardé dans `DeltaSimDB.language` et s’applique au `/reload` suivant.

| Fichier | Contenu |
| --- | --- |
| `Texts.lua` | Tous les textes en français, une clé chacun. C’est la référence |
| `TextsEN.lua` | Les mêmes clés en anglais, et les notes des effets, que les fichiers de données écrivent en français |
| `Language.lua` | Le choix de la langue, et ce qui change avec elle : virgule, milliers, « % », guillemets, pluriel, élision |

- **Un texte nouveau** s’ajoute aux deux fichiers, sous la même clé et avec les mêmes `%s` et `%d` dans le même ordre. Une clé oubliée en anglais s’affiche en français et fait échouer `tests/english.py`.
- **Écrire un nombre** : `S.comma` pour un nombre seul, `S.numbers` pour ceux d’une phrase, `S.whole` pour les milliers, `S.percent`, `S.count` devant un nom de statistique, `S.quote` pour un titre, `S.many` pour choisir le pluriel. Jamais de virgule ni de « % » écrits à la main.
- **Une table de mots gardée par un fichier** se remplit dans `S.language.follow(fonction)`. Les fichiers se chargent avant la sauvegarde : la langue choisie n’est connue qu’à `ADDON_LOADED`, et ces fonctions repassent si elle diffère de celle du client.
- **Ce qui est enregistré avec des mots** (réponses gardées, origine d’une pièce en banque, lieu suivi, destination) est refait ou redit par `S.language.renew` quand la langue change. Un nom tapé par le joueur reste tel quel.
- **Les commandes** françaises et anglaises marchent dans les deux langues (`D.words` dans `Modes.lua`).
- **Restent des données**, comparées et jamais affichées telles quelles : les métiers de `Sources.lua`, les noms de modèles et de familiers de `Hunter.lua` et `Paladin.lua`, les types de créature et les lieux lus dans le client (`Insights.lua`, `Kills.lua`).

## La matière

`tools/forge/forge.py` dessine toutes les pièces en SVG ou les calcule. Rien ne vient des images du jeu. La commande demande Node avec Playwright et Chromium, NumPy et Pillow.

| Texture | Contenu |
| --- | --- |
| `native.tga` | Cadres, boutons, onglets, signes, pastilles, anneau, paysages. Plan dans `NativeAtlas.lua` |
| `native_stone.tga` | La pierre du fond, qui se répète |
| `native_relief.tga` | La carte de la page Objectifs |
| `native_hero.tga` | La silhouette, quand le client ne fournit pas de modèle |

**Les images des lieux et des cibles** (`Emblems.lua`) sont des icônes du jeu : la tête d’Onyxia, le scarabée d’Ahn’Qiraj, une épée du Refuge des Saisons. Chacune figure dans la base de WoWSims Forever, donc dans le client (`tests/data_check.py`). Les aperçus hors du jeu dessinent un symbole à la place.

Un nouveau fichier de texture demande un redémarrage complet de WoW. Un simple `/reload` ne suffit pas.

## Première ouverture

Une nouvelle installation voit une visite de cinq étapes (`Tour.lua`), chacune sur la vraie page : les emplacements, la réponse, essayer et revenir, les lieux, le combat. Ses mots ont leur propre fenêtre (`S.tourFrame`), posée sur le personnage : le bouton « Suivant » reste sous la souris et la page reste visible. Un voile assombrit tout, sauf ce dont l’étape parle. Les réglages permettent de la revoir. Une ancienne sauvegarde reçoit une ligne dans le chat, une seule fois, et garde sa fiche, ses tenues et ses favoris.

## Pour les autres addons

`Api.lua` publie une table `DeltaSimAPI`. Elle lit des réponses déjà calculées et ne lance jamais un combat.

```lua
DeltaSimAPI.GetAnswer(link)  -- "up", "same" ou "down", puis écart, marge, unité, emplacement
DeltaSimAPI.IsUpgrade(link)  -- true, false, ou nil si rien n’est connu
DeltaSimAPI.OnChanged(fn)    -- fn() quand de nouvelles réponses sont prêtes
```

DeltaSim s’inscrit auprès de Baganator quand cet addon propose `RegisterUpgradePlugin`. Ce branchement n’a pas été essayé en jeu.

## Vérifications

- `tests/essential.py` : mots et nombres de la page 1, page vide, pièce déposée, visite guidée, petit écran.
- `tests/display.py`, `tests/progression.py` : navigation, réglages, anciennes sauvegardes, niveaux 1 à 60.
- `tests/dock.py` : accrochage, refus, combat, touches, clic droit sur un essai, DPS sous le niveau, retour à la fenêtre libre.
- `tests/auction.py` : un hôtel des ventes qui fait ce que fait celui du client, ses paquets, chaque réponse contre l’infobulle de la même pièce, et rien d’acheté.
- `tests/gearscore.py` : les nombres de la formule, ce qui manque, l’autre addon, le réglage, la place.
- `tests/explain.py`, `tests/names.py`, `tests/api.py` : explications, noms du client, table publique.
- `tests/social.py` : la tenue d’un autre joueur, les phrases pour la discussion, la progression et ses sauvegardes.
- `tests/english.py` : clés et formats des deux langues, choix de la langue, commandes, et une marche dans toutes les vues en anglais, sans mot français ni texte qui déborde.
- `tests/forge.py` : textures lisibles par le client, plan sans chevauchement, découpes exactes.

## À la manette

Les fenêtres de DeltaSim s’utilisent à la souris. L’infobulle, les flèches des sacs et les jets de butin répondent aussi à la manette ; se déplacer dans ses pages avec elle n’est pas possible.

## À confirmer en jeu

L’ordre des couches avec les sacs ouverts, Échap et les touches quand la fenêtre est accrochée, le clic droit sur un emplacement marqué, les noms demandés au client, le DPS sous le niveau, et le confort à 115 et 130 %. L’entrée du menu d’addons de la mini-carte, la place des petites fenêtres, l’infobulle à côté de celle d’un autre addon, et la langue changée puis `/reload`.

Pour la discussion : la phrase avec une ligne ouverte et fermée, l’envoi en groupe, en guilde et en instance, puis une commande comme `/cible` juste après, puisqu’un addon a ouvert la ligne.

Pour l’inspection : la place du bouton sous les onglets de la fenêtre du jeu, un joueur de l’autre faction, une pièce que le client n’a jamais vue, et la lecture pendant qu’un autre addon inspecte aussi.
