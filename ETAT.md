# DeltaSim • état du projet

La **0.32.0** accompagne les neuf classes du niveau 1 au niveau 60. Au niveau 60, elle simule les combats de tous les rôles qui font des dégâts, sauf un : le Prêtre Châtiment. Lui, les tanks et les soigneurs se comparent par leurs statistiques, comme tout le monde avant le niveau 60. Cinq classes peuvent y ajouter [un DPS à leur niveau](docs/AVANT-60.md), en bêta : le Paladin Vindicte, le Voleur, le Guerrier qui tue, le Mage et le Chasseur. Ce que chaque version a apporté est dans [l’historique](ROADMAP.md#historique).

## Mesures

L’écart avec [WoWSims Forever](https://github.com/wowsims/forever), sur les mêmes personnages et les mêmes combats. Ce tableau est écrit par `python tools/status.py` à partir des fichiers de résultats.

<!-- mesures:debut -->
| Classe | Cas à une cible | Écart absolu moyen | Maximum | Objectif | Erreur sur les changements de pièce | Plusieurs cibles | Maximum | Durée 180 ± 5 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,12 % | 0,35 % | 0,30 % | — | 0,14 % | 0,23 % | — |
| Chasseur | 35 | 0,19 % | 0,80 % | 0,50 % | 0,74 DPS | 0,21 % | 0,58 % | 0,18 % |
| Paladin | 13 | 0,29 % | 0,54 % | 0,50 % | 0,63 DPS | 0,35 % | 0,56 % | 0,28 % |
| Guerrier | 46 | 0,17 % | 0,53 % | 0,50 % | 0,77 DPS | 0,13 % | 0,31 % | 0,19 % |
| Mage | 72 | 0,18 % | 0,55 % | 0,50 % | 0,69 DPS | 0,17 % | 0,37 % | 0,20 % |
| Prêtre Ombre | 35 | 0,13 % | 0,40 % | 0,50 % | 0,49 DPS | 0,11 % | 0,16 % | 0,11 % |
| Chaman Élémentaire | 28 | 0,11 % | 0,35 % | 0,50 % | 0,25 DPS | 0,13 % | 0,17 % | 0,13 % |
| Druide Équilibre | 23 | 0,12 % | 0,49 % | 0,50 % | 0,49 DPS | 0,08 % | 0,16 % | 0,12 % |
| Démoniste | 75 | 0,13 % | 0,51 % | 0,50 % | 0,51 DPS | 0,13 % | 0,49 % | 0,13 % |
| Chaman Amélioration | 28 | 0,12 % | 0,48 % | 0,30 % | 0,50 DPS | 0,10 % | 0,24 % | 0,15 % |
| Druide Chat | 50 | 0,08 % | 0,25 % | 0,30 % | 0,30 DPS | 0,06 % | 0,15 % | 0,05 % |

Familiers du Chasseur, écart moyen sur le total de dix-neuf familles : 0,19 %.

Pires cas à une cible, pour le Chasseur, le Paladin et le Guerrier : Survie hybride · pré-raid · 180 s, seul, +0,80 % ; Horion sacré · arme remplacée · 180 s, en raid, +0,54 % ; Survie mêlée · pré-raid · 45 s, en raid, +0,54 % ; Fureur, arme à deux mains · pré-raid · 45 s, en raid, +0,53 % ; Horion sacré · pré-raid · 180 s, en raid, +0,52 %.

Pires changements de pièce, DeltaSim contre WoWSims, en DPS : Armes · arme remplacée, +10,1 contre +12,3 ; Survie mêlée · bijou retiré, -14,6 contre -16,9 ; Fureur, deux armes · arme gauche remplacée, +13,6 contre +11,5 ; Survie mêlée · torse retiré, -27,7 contre -29,6.

Révision de référence : `55cd345487e2d4b3d993e616439817c986850e3b`. 1 000 combats par cas et par moteur, sauf les familles de familiers (500), les références du Guerrier (5 000), celles des classes qui lancent des sorts (4 000 à 10 000) le Chaman Amélioration (3 000, et 5 000 à 10 000 pour ses références) et le Druide Chat (3 000, et 4 000). Hors jeu, sous Lua 5.1.
<!-- mesures:fin -->

Chaque cas est dans [VALIDATION.md](VALIDATION.md). Une bonne moyenne ne suffit pas : les plus grands écarts, leurs causes connues et ce que personne n’a compris sont dans la page de chaque classe : [Voleur, Chasseur et Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md#où-lécart-reste-le-plus-grand), [Guerrier](docs/GUERRIER.md#limites), [Mage](docs/MAGE.md#écarts-mesurés), [Démoniste](docs/DEMONISTE.md#écarts-mesurés), [Prêtre](docs/PRETRE.md#écarts-mesurés), [Chaman](docs/CHAMAN.md#écarts-mesurés), [Druide Équilibre](docs/DRUIDE.md#écarts-mesurés) et [Druide Chat](docs/DRUIDE.md#ses-écarts).

## Vu en jeu

Presque tout est joué dans un client simulé. Dans le vrai client, 1.60.1, des captures et des vidéos du 21 au 23 décembre 2026 ont montré, toutes en anglais :

- **un Voleur de niveau 60** : la fenêtre accrochée, ses cinq pages, les infobulles, un essai depuis un emplacement, la fenêtre de quête, les listes et les tenues de l’Atelier. Sa tenue vaut 1 024 DPS à l’écran et 1 021,7 hors jeu, et chaque technique tombe à 1 ou 2 DPS près ;
- **un Paladin des niveaux 38 à 41**, avec la 0.30 : l’infobulle, la page d’un emplacement, l’Atelier, les récompenses d’une quête proposée puis d’une quête à rendre, la carte du niveau 40 et les trois pages où elle mène.

Ce que la 0.31 en a changé, la barre du verdict surtout, et toute la bêta n’ont encore été vus par personne.

De vrais combats de cinq classes, des niveaux 12 à 58, ont été comparés à [la bêta](docs/AVANT-60.md#ce-qui-le-prouve). Au niveau 60, aucun ne l’a été : WoWSims s’appuie déjà sur ces journaux.

## À essayer en jeu

La liste complète est dans [tests/README.md](tests/README.md#liste-de-contrôle-sur-le-client). Le plus utile d’abord :

1. **La bêta d’avant le niveau 60**, sur un Paladin Vindicte, un Voleur, un Guerrier, un Mage ou un Chasseur : le bouton « Mon DPS (bêta) », puis l’infobulle d’une arme et d’une pièce. Combien de secondes avant le premier nombre ? Le jeu ralentit-il ? Tuer trois créatures seul, puis lire « Mes vrais combats » : à combien de pour cent de l’estimation, et où, parmi les vrais joueurs de la classe ? L’éteindre dans les réglages : tout redevient-il comme avant ?
2. **Mes vrais combats et le carnet.** `C_DamageMeter` et `PLAYER_SWING` ont été relus contre la documentation du client, jamais exécutés. Comparer le total au compteur du jeu, voir si les coups du familier ont leurs lignes, enchaîner deux combats, tomber sur une valeur cachée. Compter à la main les coups d’un combat, et les comparer à la colonne « Fois ». Copier les mesures : la case garde-t-elle tout le texte ?
3. **La barre avant le niveau 60**, dans une infobulle, sur la page Équipement, un jet de butin et une récompense : la couleur arrive-t-elle au bon côté du repère, la phrase tient-elle sur une ligne ? Maj montre-t-elle le reste ? Cliquer sur une ligne de la carte de niveau, fermer la fenêtre : la carte revient-elle ?
4. **Gagner un niveau** avec une pièce, un point de talent et une technique en attente ([ce qu’il faut regarder](docs/PROGRESSION.md#à-vérifier-en-jeu)). Rendre une quête à récompense unique. Voir un jet de butin.
5. **Choisir une récompense d’un clic sur sa carte** : est-elle cochée dans la fenêtre du jeu, et « Terminer la quête » la donne-t-il ? « Voir le détail », puis fermer la page : la fenêtre des récompenses revient-elle, entière ?
6. **Une autre classe.** Le rôle suit-il les talents ? Les pièces proposées peuvent-elles être portées ? Que veut dire un refus de `C_PlayerInfo.CanUseItem` sur des mailles ou des plaques ? Sans réponse, l’addon écrit « Armure à vérifier » ([pourquoi](docs/RAPPELS.md#la-réponse-du-client)). Un Chasseur avant le niveau 60 : la page Combat lit-elle ses munitions et son carquois ?
7. **La fenêtre** : Échap, le clic droit sur une pièce essayée, une pièce glissée dessus, la fluidité pendant un calcul, les signes de la banque quand tu tournes une page (le client 1.60.2 change cette fenêtre), les images des lieux ([le reste](docs/FENETRE.md#à-confirmer-en-jeu)).
8. **Un autre joueur** : lire sa tenue de près, de loin, avec la fenêtre d’inspection ouverte. Partager une réponse en groupe, puis taper une commande protégée comme `/cible`.
9. **Les noms et les pièces** : les techniques en français ([Guerrier](docs/GUERRIER.md#à-mesurer-en-jeu), [Mage](docs/MAGE.md#à-mesurer-en-jeu), [Démoniste](docs/DEMONISTE.md#à-mesurer-en-jeu), [Prêtre](docs/PRETRE.md#à-mesurer-en-jeu), [Chaman](docs/CHAMAN.md#à-mesurer-en-jeu), [Druide Équilibre](docs/DRUIDE.md#à-mesurer-en-jeu), [Druide Chat](docs/DRUIDE.md#ce-quil-reste-à-mesurer-en-jeu-pour-le-chat)), les pièces « absentes du catalogue » avec leur identifiant, les verts à suffixe, l’arme en main gauche avant de savoir en manier deux. Le type et le niveau des quêtes, que le client donne : une quête de donjon doit quitter « Quêtes » pour « Quêtes à plusieurs ».
10. **Le bonus d’un lieu** : l’infobulle de l’objet 19120 à Hyjal et ailleurs, l’ensemble d’Eskhandar de jour et de nuit, ce que comptent les sous-zones d’un raid.
11. **Un plantage du jeu** a été signalé deux fois dans `Wow_loader.dll`, un fichier du client : le 22 décembre 2026, avant la 0.23.1, et le 23 avec la 0.30. Le second rapport montre un débordement de pile, dans un fil d’exécution du jeu qui n’exécute aucun addon. D’autres joueurs le décrivent sans addon ([sujet](https://eu.forums.blizzard.com/en/wow/t/wow-forever-%E2%80%93-frequent-error-132-accessviolation-crashes-%E2%80%93-wowloaderdll-%E2%80%93-extensive-troubleshooting-completed/642117)). Rien ne le relie donc à DeltaSim, mais l’essai avec et sans l’addon n’a pas été fait.

## Un DPS avant le niveau 60, en bêta

Cinq classes l’ont, éteint au départ : [ce qu’il joue, ce qui le prouve, ce qui reste incertain](docs/AVANT-60.md). La suite :

1. **Le voir en jeu**, sur un Paladin d’abord : la première ligne de la liste ci-dessus.
2. **Les quatre autres classes** ([ce qu’il faut](docs/AVANT-60.md#donner-la-bêta-à-une-autre-classe)) : le Démoniste, le Prêtre Ombre, le Chaman et le Druide. Le moteur des sorts joue déjà tous les niveaux.
3. **L’allumer d’office**, si rien de grave ne revient.

Dès le niveau 50, l’addon répond déjà pour plus tard : ce que la pièce vaudra [au niveau 60](docs/PROGRESSION.md#au-niveau-60-dès-le-niveau-50).

## À faire dans le code

- **La bêta des quatre autres classes** ([ce qu’il faut](docs/AVANT-60.md#donner-la-bêta-à-une-autre-classe)).
- **Un sort retardé par les coups reçus**, dans la bêta : un Mage que la créature frappe perd 8 à 19 % de DPS, le calcul ne le dit pas.
- **Le Prêtre Châtiment** attend que WoWSims publie sa liste de priorités. Le **Guerrier Protection** pourrait avoir ses combats : la rage des coups reçus est connue. Chacun aurait un second moteur dans sa classe : [ce qu’il faut](docs/CLASSES.md#ce-quil-faut-à-une-classe-étape-par-étape).
- **Le Voleur, le Chasseur et le Paladin** : les pièces [dont l’effet n’est pas compté](docs/VOLEUR-CHASSEUR-PALADIN.md#les-effets-qui-ne-sont-pas-comptés).
- **Les renforts et la pause** de l’adversaire suivent des règles que personne n’a pu comparer.
