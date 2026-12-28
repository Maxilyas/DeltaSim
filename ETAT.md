# DeltaSim • état du projet

La **0.44.0** accompagne les neuf classes du niveau 1 au niveau 60. Au niveau 60, elle simule les combats de tous leurs rôles. Le [Guerrier](docs/GUERRIER.md#protection), le [Paladin Protection](docs/VOLEUR-CHASSEUR-PALADIN.md#le-paladin-protection) et le [Druide Ours](docs/DRUIDE.md#lours) se battent : le temps qu’ils tiennent, leur menace, leurs dégâts. Le [Prêtre Discipline ou Sacré](docs/PRETRE.md#discipline-et-sacré), le [Paladin Sacré](docs/VOLEUR-CHASSEUR-PALADIN.md#le-paladin-sacré), le [Chaman](docs/CHAMAN.md#le-chaman-restauration) et le [Druide Restauration](docs/DRUIDE.md#restauration) aussi : les soins par seconde que leur mana peut tenir. Dès le niveau 10, les rôles qui se battent ont [un DPS à leur niveau](docs/AVANT-60.md), en bêta, les trois tanks [leur survie](docs/AVANT-60.md#les-trois-tanks) ou, s’ils le demandent, [leurs dégâts](docs/AVANT-60.md#les-dégâts-dun-tank), et les quatre soigneurs [leurs soins](docs/AVANT-60.md#les-quatre-soigneurs). Tout tient dans l’infobulle, et rien ne s’ouvre sans être demandé. Ce que chaque version a apporté est dans [l’historique](ROADMAP.md#historique).

## Mesures

L’écart avec [WoWSims Forever](https://github.com/wowsims/forever), sur les mêmes personnages et les mêmes combats. Ce tableau est écrit par `python tools/status.py` à partir des fichiers de résultats.

<!-- mesures:debut -->
| Classe | Cas à une cible | Écart absolu moyen | Maximum | Objectif | Erreur sur les changements de pièce | Plusieurs cibles | Maximum | Durée 180 ± 5 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,12 % | 0,35 % | 0,30 % | — | 0,14 % | 0,23 % | — |
| Chasseur | 35 | 0,21 % | 0,56 % | 0,50 % | 0,76 DPS | 0,23 % | 0,57 % | 0,23 % |
| Paladin | 14 | 0,24 % | 0,50 % | 0,50 % | 0,50 DPS | 0,34 % | 0,68 % | 0,19 % |
| Guerrier | 46 | 0,17 % | 0,53 % | 0,50 % | 0,77 DPS | 0,13 % | 0,31 % | 0,19 % |
| Mage | 72 | 0,18 % | 0,55 % | 0,50 % | 0,70 DPS | 0,18 % | 0,41 % | 0,20 % |
| Prêtre Ombre | 35 | 0,13 % | 0,40 % | 0,50 % | 0,49 DPS | 0,04 % | 0,07 % | 0,12 % |
| Prêtre Châtiment | 35 | 0,13 % | 0,55 % | 0,50 % | 0,34 DPS | 0,19 % | 0,29 % | 0,12 % |
| Chaman Élémentaire | 28 | 0,11 % | 0,35 % | 0,50 % | 0,25 DPS | 0,13 % | 0,17 % | 0,13 % |
| Druide Équilibre | 23 | 0,12 % | 0,49 % | 0,50 % | 0,49 DPS | 0,08 % | 0,16 % | 0,12 % |
| Démoniste | 75 | 0,13 % | 0,51 % | 0,50 % | 0,49 DPS | 0,14 % | 0,51 % | 0,13 % |
| Chaman Amélioration | 28 | 0,12 % | 0,37 % | 0,30 % | 0,52 DPS | 0,09 % | 0,25 % | 0,14 % |
| Druide Chat | 50 | 0,08 % | 0,25 % | 0,30 % | 0,30 DPS | 0,06 % | 0,15 % | 0,05 % |

Familiers du Chasseur, écart moyen sur le total de dix-neuf familles : 0,20 %.

Pires cas à une cible, pour le Chasseur, le Paladin et le Guerrier : Survie mêlée · pré-raid · 45 s, en raid, +0,56 % ; Fureur, arme à deux mains · pré-raid · 45 s, en raid, +0,53 % ; Horion sacré · pré-raid · 45 s, en raid, +0,50 % ; Armes · phase 1 · 45 s, seul, -0,49 % ; Horion sacré · bijou retiré · 180 s, en raid, +0,48 %.

Pires changements de pièce, DeltaSim contre WoWSims, en DPS : Armes · arme remplacée, +10,1 contre +12,3 ; Fureur, deux armes · arme gauche remplacée, +13,6 contre +11,5 ; Survie mêlée · torse retiré, -27,6 contre -29,6 ; Fureur, arme à deux mains · arme remplacée, +19,4 contre +21,0.

Révision de référence : `a04b1478e8bd6305b8d318d51195fcb369f7fe2c`. 1 000 combats par cas et par moteur, sauf les familles de familiers (500), les références du Guerrier (5 000), celles des classes qui lancent des sorts (4 000 à 10 000), le Chaman Amélioration (3 000, et 5 000 à 10 000 pour ses références) et le Druide Chat (3 000, et 4 000). Hors jeu, sous Lua 5.1.
<!-- mesures:fin -->

Chaque cas est dans [VALIDATION.md](VALIDATION.md). Ceux des soigneurs, en soins par seconde, sont dans les pages [du Prêtre](docs/PRETRE.md#ses-écarts), [du Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md#ses-écarts) et [du Chaman](docs/CHAMAN.md#ses-soins-à-côté-de-la-référence). Le Druide Restauration n’a pas de référence : il est comparé à [168 combats de vrais raids](docs/DRUIDE.md#ses-soins-à-côté-de-vrais-raids). Une bonne moyenne ne suffit pas : les plus grands écarts, leurs causes connues et ce que personne n’a compris sont dans la page de chaque classe : [Voleur, Chasseur et Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md#où-lécart-reste-le-plus-grand), [Guerrier](docs/GUERRIER.md#limites), [Mage](docs/MAGE.md#écarts-mesurés), [Démoniste](docs/DEMONISTE.md#écarts-mesurés), [Prêtre](docs/PRETRE.md#écarts-mesurés), [Chaman](docs/CHAMAN.md#écarts-mesurés), [Druide Équilibre](docs/DRUIDE.md#écarts-mesurés) et [Druide Chat](docs/DRUIDE.md#ses-écarts).

## Vu en jeu

Presque tout est joué dans un client simulé. Dans le vrai client, 1.60.1, des captures et des vidéos du 21 au 28 décembre 2026 ont montré, toutes en anglais :

- **un Voleur de niveau 60** : la fenêtre accrochée, ses cinq pages, les infobulles, un essai depuis un emplacement, la fenêtre de quête, les listes et les tenues de l’Atelier. Sa tenue vaut 1 024 DPS à l’écran et 1 021,7 hors jeu, et chaque technique tombe à 1 ou 2 DPS près ;
- **un Paladin des niveaux 38 à 41**, avec la 0.30 : l’infobulle, la page d’un emplacement, l’Atelier, les récompenses d’une quête proposée puis d’une quête à rendre, la carte du niveau 40 et les trois pages où elle mène ;
- **le même au niveau 42, avec la 0.38.2** : la bêta allumée, 105,4 ± 1,1 DPS, l’infobulle avec une ligne pour chacune de ses deux tenues, une pièce déjà dans une tenue, un bouclier refusé à côté d’une arme à deux mains, un talent retiré pour voir. Et trois diagnostics, avec la 0.38.2 puis la 0.38.3 : aucune erreur, aucun appel refusé, et deux images de plus de 100 ms sur le deuxième ([d’où elles viennent](docs/ATELIER.md#la-longue-liste-se-lit-en-plusieurs-images)) ;
- **le même, filmé avec la 0.38.3** : ses sacs et sa banque dans Bagnon, Maj, les cinq pages, les arbres de talents, le passage à son rôle de soigneur. C’est ce film qui a montré [la tenue rangée à la banque](docs/TENUES.md#une-tenue-rangée-à-la-banque) prise pour perdue ;
- **le Voleur de niveau 60, filmé deux fois avec la 0.38.3** : Maj dans les sacs, les cinq pages et leurs infobulles, les tenues de l’Atelier, les quatre combats du bas. Ces films ont montré ce que nos dessins cachaient : des paragraphes plus serrés, une infobulle transparente posée sur ce qu’on lit. [La 0.39.0 y répond](docs/FENETRE.md#une-seule-infobulle), et n’a encore été vue par personne.
- **le Paladin de niveau 42 et le Voleur de niveau 60, avec la 0.41.0**, le 28 décembre : les cinq pages, les sacs et la banque, l’Atelier en entier, sans une erreur ni une image au-dessus de 50 ms. Ces films ont montré ce que [la 0.42.0](ROADMAP.md#historique) corrige : un effet dit « non compté » qui l’était, une flèche verte à côté d’une perte de DPS, une page « Sur l’ennemi » que personne ne pouvait remettre comme avant.
- **le même Paladin, avec la 0.44.0** : ses vrais combats, lus et comparés tout seuls après chaque combat, avec la durée, les sorts lancés, les coups blancs et le numéro de chaque amélioration. Ses diagnostics ont montré que l’estimation oubliait [ce qu’il portait du monde](docs/ATELIER.md#comme-en-ce-moment), un quart de son DPS, et qu’un combat de soigneur se lit en dégâts quand le compteur lui donne peu de soins.

La bêta des autres classes n’a encore été vue par personne.

De vrais combats des neuf classes, des niveaux 10 à 58, ont été comparés à [la bêta](docs/AVANT-60.md#ce-qui-le-prouve). Au niveau 60, 1 116 combats de vrais raids [l’ont été aussi](docs/MOTEUR.md#de-vrais-raids).

## À essayer en jeu

La liste complète est dans [tests/README.md](tests/README.md#liste-de-contrôle-sur-le-client).

**Le plus simple d’abord : [le diagnostic](docs/DIAGNOSTIC.md).** Tuer deux créatures, ouvrir **Réglages**, puis **Un souci ?**, copier le texte et l’envoyer. Il répond à lui seul à une bonne part de ce qui suit : le compteur, les événements, les rangs, la compétence d’arme, le familier, les munitions, le personnage nu, les largeurs de texte. Un texte par classe suffit.

**Puis l’infobulle de la 0.39.2**, dans un sac et sur chaque page de la fenêtre : Maj, puis relâcher. Les petites images (flèche, pièce portée, techniques) sont-elles nettes et posées sur la ligne du texte ? Les lignes sont-elles aérées, le filet et la barre vont-ils d’un bord à l’autre, le bas se referme-t-il quand Maj est relâchée ? Dans la fenêtre, son fond est-il opaque, et s’ouvre-t-elle à côté de la page ?

Ensuite, le plus utile :

1. **L’infobulle de deux lignes et son DPS**, dans n’importe quelle classe dès le niveau 10 : une arme, une pièce, un anneau. Combien de secondes avant le premier nombre ? Le jeu ralentit-il ? Tuer trois créatures seul, puis lire « Mes vrais combats » : à combien de pour cent de l’estimation, et où, parmi les vrais joueurs de la classe ? L’éteindre dans les réglages : tout redevient-il comme avant ? Un Chaman ou un Druide qui change de rôle : le DPS suit-il ? Un Démoniste sans son démon, puis avec : lequel est joué ?
2. **Mes vrais combats et le carnet.** `C_DamageMeter` et `PLAYER_SWING` répondent chez un Paladin de niveau 42, et chez lui seul. Avec un bonus du monde (Rallying Cry, Might of Stormwind, Warchief’s Blessing), le diagnostic copié après un combat dit-il `gap none` ? Comparer le total au compteur du jeu, voir si les coups du familier ont leurs lignes, enchaîner deux combats, tomber sur une valeur cachée. Compter à la main les coups d’un combat, et les comparer à la colonne « Fois ». Copier les mesures : la case garde-t-elle tout le texte ? Au niveau 60, contre Ancient of Decay ou Chillhowl, la barre verte des vrais joueurs apparaît-elle ? Le numéro que le jeu donne à ces boss est déduit de celui des rapports. Puis simuler un vrai boss de donjon : la page dit-elle « avec ce que tu avais sur toi », ou les deux bouts quand elle l’ignore ? Enfin, dans **Atelier › Préparation › Sur l’ennemi**, changer un affaiblissement, puis **Remettre le raid habituel** : seul l’ennemi change-t-il ?
    **Un soigneur, à tout niveau** : « Mes vrais combats » donne-t-il ses soins, avec le bon nombre de lancers pour chaque sort ? Lancer un soin sur quelqu’un déjà guéri : le total monte-t-il ? Copier ensuite le diagnostic : que vaut `over` ? La mana de la fin est-elle la bonne ? Une créature a-t-elle son nom quand il ne regarde que ses amis ?
3. **La barre avant le niveau 60**, dans une infobulle, sur la page Équipement, un jet de butin et une récompense : la couleur arrive-t-elle au bon côté du repère, la phrase tient-elle sur une ligne ? Maj montre-t-elle le reste ? Cliquer sur une ligne de la carte de niveau, fermer la fenêtre : la carte revient-elle ?
4. **Une première installation** (déplacer le fichier de réglages de DeltaSim suffit) : la phrase du chat se voit-elle parmi celles du jeu ? La ligne grise du rôle élargit-elle l’infobulle ? Le bouton de la fenêtre du personnage est-il bien sous les onglets ?
5. **Tes tenues** : en enregistrer deux dans la fenêtre du personnage, une pour frapper et une pour tenir ou soigner. L’onglet du jeu marche, mais à partir de quel niveau ? Chaque ligne de l’infobulle a-t-elle la bonne image, le bon nom, et la réponse que donne la même pièce une fois cette tenue portée ? Le rôle suit-il quand tu en changes ? Une tenue de pêche est-elle ignorée ? La flèche bleue se distingue-t-elle de la verte dans un sac ? Ranger une tenue à la banque et fermer la banque : ses pièces disent-elles « Déjà dedans » ? En vendre une, et relire : la page Tes tenues dit-elle combien il en manque ? ([ce que l’addon attend](docs/TENUES.md#ce-que-le-client-doit-répondre)).
6. **Les flèches dans les sacs**, ceux du jeu ou ceux de Bagnon, BetterBags, ElvUI ou Baganator ([comment elles les trouvent](docs/FENETRE.md#dans-les-sacs)) : sont-elles sur la bonne pièce, au bon coin, entières ? Partent-elles au début d’un combat, reviennent-elles après ? Tant qu’un sac est ouvert, elles se calculent maintenant à 5 ms par image au lieu de 2 : combien de secondes avant la dernière, et le jeu ralentit-il ? Le code de Baganator n’a pas pu être lu. **Sur les fenêtres du jeu** : une quête à plusieurs récompenses, proposée puis rendue, et un jet de butin. Est-elle sur la bonne image, au bon coin, et part-elle avec la fenêtre ? Gagner un niveau : le bouton « du nouveau » est-il en haut de la page Équipement ?
7. **Gagner un niveau, accompagné** (`/dsim guide on`), avec une pièce, un point de talent et une technique en attente ([ce qu’il faut regarder](docs/PROGRESSION.md#à-vérifier-en-jeu)). Rendre une quête à récompense unique. Voir un jet de butin.
8. **Choisir une récompense d’un clic sur sa carte** : est-elle cochée dans la fenêtre du jeu, et « Terminer la quête » la donne-t-il ? « Voir le détail », puis fermer la page : la fenêtre des récompenses revient-elle, entière ?
9. **Une autre classe.** Le rôle suit-il les talents ? Les pièces proposées peuvent-elles être portées ? Que veut dire un refus de `C_PlayerInfo.CanUseItem` sur des mailles ou des plaques ? Sans réponse, l’addon écrit « Armure à vérifier » ([pourquoi](docs/RAPPELS.md#la-réponse-du-client)). Un Chasseur avant le niveau 60 : la page Combat lit-elle ses munitions et son carquois ?
10. **Un Guerrier ou un Paladin Protection, un Druide Ours de niveau 60.** Aucun tank n’a encore vu ses combats en jeu. L’infobulle dit-elle « survie », jamais un DPS qui serait sa réponse ? Maj donne-t-elle la menace et les dégâts, à gauche s’ils montent, à droite s’ils baissent ? Changer **Ton but** dans les Réglages : tout suit-il ? Un bijou de tank dit-il ce qu’il fait, ou « à vérifier » ? Pour le Paladin, trois points que seul le jeu tranche : [à mesurer](docs/VOLEUR-CHASSEUR-PALADIN.md#à-mesurer-en-jeu-pour-le-paladin-protection). Pour le Druide, passer de Chat à Ours et revenir : les deux réponses restent-elles les leurs ? Et [ses mesures](docs/DRUIDE.md#ce-quil-reste-à-mesurer-en-jeu-pour-lours).
    **Et un tank du niveau 10 au 59** : lit-il « ≈ … % survie », avec la barre du bon côté ? Une pièce qui échange de la vie contre de l’armure dit-elle « Incertain » et, avec Maj, que ça dépend de son soigneur ? **Ton but**, sur **Dégâts** : tout passe-t-il en DPS, et revient-il à la survie sur **Tenir** ? Après un donjon, « Mes vrais combats » le place-t-il parmi les vrais tanks ?
    **Et un soigneur du niveau 10 au 59** : lit-il « ≈ … % de soins » ? Une pièce qui échange des soins contre de l’Esprit dit-elle « Incertain » et, avec Maj, ce qu’elle change en danger et pour ses pauses ? Est-ce ce qu’il sent en donjon ?
11. **Un Prêtre Discipline ou Sacré, un Paladin Sacré, un Chaman ou un Druide Restauration de niveau 60.** Aucun soigneur n’a encore vu ses combats en jeu non plus. L’infobulle dit-elle « HPS », jamais « DPS » ? Passer de Donjon à Raid : l’Intelligence et l’Esprit montent-ils ? Une potion de mana ou une rune en préparation change-t-elle la réponse ? Un Chaman ou un Paladin qui passe à un autre rôle, puis revient soigner, retrouve-t-il « Un groupe » ? Un Druide : le « ? » dit-il que personne d’autre ne simule ses soins ?
12. **Changer de talents** chez le maître, puis dans une seconde spécialisation : la page Équipement et l’infobulle suivent-elles dès le premier point placé ? Éteindre le compteur de dégâts dans les options du jeu : « Un souci ? » le dit-il, et les combats se lisent-ils encore ?
13. **La fenêtre** : Échap, le clic droit sur une pièce essayée, une pièce glissée dessus, la fluidité pendant un calcul, la mémoire que donne `/dsim perf` après un quart d’heure de jeu, les signes de la banque quand tu tournes une page (le client 1.60.2 change cette fenêtre), les images des lieux ([le reste](docs/FENETRE.md#à-confirmer-en-jeu)).
14. **Un autre joueur** : lire sa tenue de près, de loin, avec la fenêtre d’inspection ouverte. Partager une réponse en groupe, puis taper une commande protégée comme `/cible`.
15. **Les noms et les pièces** : les techniques en français ([Guerrier](docs/GUERRIER.md#à-mesurer-en-jeu), [Mage](docs/MAGE.md#à-mesurer-en-jeu), [Démoniste](docs/DEMONISTE.md#à-mesurer-en-jeu), [Prêtre](docs/PRETRE.md#à-mesurer-en-jeu), [Chaman](docs/CHAMAN.md#à-mesurer-en-jeu), [Druide Équilibre](docs/DRUIDE.md#à-mesurer-en-jeu), [Druide Chat](docs/DRUIDE.md#ce-quil-reste-à-mesurer-en-jeu-pour-le-chat)), les pièces « absentes du catalogue » avec leur identifiant, les verts à suffixe, l’arme en main gauche avant de savoir en manier deux. Le type et le niveau des quêtes, que le client donne : une quête de donjon doit quitter « Quêtes » pour « Quêtes à plusieurs ».
16. **Le bonus d’un lieu** : l’infobulle de l’objet 19120 à Hyjal et ailleurs, l’ensemble d’Eskhandar de jour et de nuit, ce que comptent les sous-zones d’un raid.
17. **Un plantage du jeu** a été signalé deux fois dans `Wow_loader.dll`, un fichier du client : le 22 décembre 2026, avant la 0.23.1, et le 23 avec la 0.30. Le second rapport montre un débordement de pile, dans un fil d’exécution du jeu qui n’exécute aucun addon. D’autres joueurs le décrivent sans addon ([sujet](https://eu.forums.blizzard.com/en/wow/t/wow-forever-%E2%80%93-frequent-error-132-accessviolation-crashes-%E2%80%93-wowloaderdll-%E2%80%93-extensive-troubleshooting-completed/642117)). Rien ne le relie donc à DeltaSim, mais l’essai avec et sans l’addon n’a pas été fait.

## Un DPS avant le niveau 60, en bêta

Les neuf classes l’ont, allumé d’office : [ce qu’il joue, ce qui le prouve, ce qui reste incertain](docs/AVANT-60.md). La suite :

1. **Le voir en jeu** : la première ligne de la liste ci-dessus.
2. **Refaire les mesures** avec les combats que les joueurs partagent : [comment les partager](docs/CARNET.md).

Dès le niveau 50, l’addon répond déjà pour plus tard : ce que la pièce vaudra [au niveau 60](docs/PROGRESSION.md#au-niveau-60-dès-le-niveau-50).

## À faire dans le code

- **La mémoire** : le client a affiché 73 puis 127 Mo avec la 0.39.0. L’addon en garde 12 à 23, le reste est [ce que ses calculs laissent](docs/DIAGNOSTIC.md#ce-que-dit-memory) jusqu’à ce que le client le ramasse. Ouvrir la fenêtre et tourner les pages en laissent maintenant quatre à vingt fois moins, une pièce changée deux fois moins. Le client n’a pas encore montré son nouveau nombre. Ce qui en laisse le plus : la préparation des combats au niveau 60, et la double recherche des objectifs avant.
- **Un sort retardé par les coups reçus**, dans la bêta : [il baisse le total, presque jamais le choix d’une pièce](docs/AVANT-60.md#ce-qui-reste-incertain). Pas prioritaire.
- **Le Prêtre Châtiment** joue une liste cherchée ici, faute d’une liste de WoWSims : [d’où elle vient](docs/PRETRE.md#doù-vient-sa-liste). Le jour où WoWSims en publie une, les comparer. Et lire les combats des quelques Prêtres qui montent avec ses talents : il n’a pas encore de place parmi les vrais joueurs.
- **La menace d’un tank avant le niveau 60.** Il y lit [combien de temps il tiendrait](docs/AVANT-60.md#les-trois-tanks), ou [ses dégâts](docs/AVANT-60.md#les-dégâts-dun-tank) s’il choisit ce but. Sa menace sortirait des mêmes combats, mais rien ne l’a encore comparée à WoWSims ni à de vrais tanks à ces niveaux.
- **Le Druide Restauration** joue un ordre cherché ici, et des tenues que portent de vrais Druides : [comment il compte sa mana](docs/DRUIDE.md#comment-il-compte-sa-mana-et-doù-vient-son-ordre). Le jour où WoWSims le soigne, les comparer.
- **Le Paladin Sacré** joue une liste cherchée ici, comme le Châtiment : [comment il compte sa mana](docs/VOLEUR-CHASSEUR-PALADIN.md#comment-il-compte-sa-mana). Lire les combats de vrais Paladins le jour où il y en a.
- **Le Chaman Restauration** joue une liste et des tenues faites ici : [comment il compte sa mana](docs/CHAMAN.md#comment-il-compte-sa-mana). Ses petits rangs, mesurés sur de vrais Chamans, [ne lui rapportent rien](docs/CHAMAN.md#les-rangs-quil-ne-lance-pas).
- **Le Voleur, le Chasseur et le Paladin** : les pièces [dont l’effet n’est pas compté](docs/VOLEUR-CHASSEUR-PALADIN.md#les-effets-qui-ne-sont-pas-comptés).
- **Les renforts et la pause** de l’adversaire suivent des règles que personne n’a pu comparer.
