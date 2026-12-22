# DeltaSim • état du projet

La **0.27.1** accompagne les neuf classes du niveau 1 au niveau 60. Au niveau 60, elle simule les combats du Voleur, du Chasseur, du Mage, du Paladin Vindicte et du Guerrier Armes ou Fureur. Les autres rôles se comparent par leurs statistiques, comme tout le monde avant le niveau 60. Ce que chaque version a apporté est dans [l’historique](ROADMAP.md#historique).

## Mesures

L’écart avec [WoWSims Forever](https://github.com/wowsims/forever), sur les mêmes personnages et les mêmes combats. Ce tableau est écrit par `python tools/status.py` à partir des fichiers de résultats.

<!-- mesures:debut -->
| Classe | Cas à une cible | Écart absolu moyen | Maximum | Objectif | Erreur sur les changements de pièce | Plusieurs cibles | Maximum | Durée 180 ± 5 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,24 % | 0,78 % | 0,30 % | — | 0,17 % | 0,36 % | — |
| Chasseur | 35 | 0,30 % | 0,93 % | 0,50 % | 1,32 DPS | 0,80 % | 2,14 % | 0,28 % |
| Paladin | 13 | 0,47 % | 1,16 % | 0,50 % | 1,28 DPS | 0,30 % | 0,52 % | 0,36 % |
| Guerrier | 46 | 0,20 % | 0,82 % | 0,50 % | 0,89 DPS | 0,11 % | 0,32 % | 0,20 % |
| Mage | 72 | 0,20 % | 0,93 % | 0,50 % | 0,74 DPS | 0,20 % | 0,40 % | 0,19 % |

Familiers du Chasseur, écart moyen sur le total de dix-neuf familles : 0,21 %.

Pires cas à une cible, Mage et Voleur à part : Vindicte · pré-raid · 45 s, en raid, +1,16 % ; Précision · pré-raid · 45 s, en raid, -0,93 % ; Horion sacré · pré-raid · 180 s, seul, -0,82 % ; Fureur, arme à deux mains · pré-raid · 45 s, en raid, +0,82 % ; Survie mêlée · arme remplacée · 180 s, en raid, -0,75 %.

Pires changements de pièce, DeltaSim contre WoWSims, en DPS : Précision · torse retiré, -31,2 contre -26,2 ; Survie mêlée · arme remplacée, +6,5 contre +9,3 ; Fureur, arme à deux mains · bottes remplacées, -0,4 contre -2,8 ; Armes · arme remplacée, +9,6 contre +11,9.

Révision de référence : `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. 1 000 combats par cas et par moteur, sauf les familles de familiers (500), les références du Mage (4 000) et celles du Guerrier (5 000). Hors jeu, sous Lua 5.1.
<!-- mesures:fin -->

Chaque cas est dans [VALIDATION.md](VALIDATION.md). Une bonne moyenne ne suffit pas : les plus grands écarts, leurs causes connues et ce que personne n’a compris sont dans [Voleur, Chasseur et Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md#où-lécart-reste-le-plus-grand), [Mage](docs/MAGE.md#écarts-mesurés) et [Guerrier](docs/GUERRIER.md#limites).

## Vu en jeu

Presque tout est joué dans un client simulé. Dans le vrai client, 1.60.1, des captures et des vidéos des 21 et 22 décembre 2026 ont montré :

- **un Voleur de niveau 60**, client en anglais : la fenêtre accrochée, ses cinq pages, les infobulles, un essai depuis un emplacement, la fenêtre de quête. Sa tenue vaut 1 024 DPS à l’écran et 1 021,7 hors jeu, et chaque technique tombe à 1 ou 2 DPS près ;
- **un Paladin de niveau 39** : la page d’un emplacement et l’Atelier.

Aucun vrai combat n’a encore été comparé à la simulation.

## À essayer en jeu

La liste complète est dans [tests/README.md](tests/README.md#liste-de-contrôle-sur-le-client). Le plus utile d’abord :

1. **Mes vrais combats.** `C_DamageMeter` a été relu contre sa documentation, jamais exécuté. Comparer ses dégâts au compteur du jeu, voir si ceux du familier y sont déjà, enchaîner deux combats, tomber sur une valeur cachée.
2. **Gagner un niveau** avec une pièce, un point de talent et une technique en attente ([ce qu’il faut regarder](docs/PROGRESSION.md#à-vérifier-en-jeu)). Rendre une quête à récompense unique. Voir un jet de butin.
3. **Une autre classe.** Le rôle suit-il les talents ? Les pièces proposées peuvent-elles être portées ? Que veut dire un refus de `C_PlayerInfo.CanUseItem` sur des mailles ou des plaques ? Sans réponse, l’addon écrit « Armure à vérifier » ([pourquoi](docs/RAPPELS.md#la-réponse-du-client)).
4. **La fenêtre** : Échap, le clic droit sur une pièce essayée, une pièce glissée dessus, la fluidité pendant un calcul, les images des lieux ([le reste](docs/FENETRE.md#à-confirmer-en-jeu)).
5. **Un autre joueur** : lire sa tenue de près, de loin, avec la fenêtre d’inspection ouverte. Partager une réponse en groupe, puis taper une commande protégée comme `/cible`.
6. **Les noms et les pièces** : les techniques en français ([Mage](docs/MAGE.md#à-mesurer-en-jeu), [Guerrier](docs/GUERRIER.md#à-mesurer-en-jeu)), les pièces « absentes du catalogue » avec leur identifiant, les verts à suffixe, l’arme en main gauche avant de savoir en manier deux.
7. **Le bonus d’un lieu** : l’infobulle de l’objet 19120 à Hyjal et ailleurs, l’ensemble d’Eskhandar de jour et de nuit, ce que comptent les sous-zones d’un raid.
8. **Un plantage du jeu** a été signalé le 22 décembre 2026, avant la 0.23.1, dans `Wow_loader.dll`, un fichier du client. D’autres joueurs le décrivent sans addon ([sujet](https://eu.forums.blizzard.com/en/wow/t/wow-forever-%E2%80%93-frequent-error-132-accessviolation-crashes-%E2%80%93-wowloaderdll-%E2%80%93-extensive-troubleshooting-completed/642117)). Le lien avec DeltaSim n’est ni établi ni exclu : l’essai avec et sans l’addon n’a pas été fait.

## Décision ouverte : un DPS avant le niveau 60

DeltaSim n’en donne pas, parce que rien ne permet de le vérifier. WoWSims fixe le niveau du personnage à 60 (`sim/core/constants.go`) et n’a aucune option pour le changer.

- **Ce qui existe** : les points de vie et l’armure des créatures des niveaux 1 à 63, déjà dans l’addon (`DeltaSimCreatures`), et le niveau où chaque rang s’apprend, dans la base de la référence.
- **Ce qu’il faudrait écrire** : les rangs connus et leur coût, la compétence d’arme et la table d’attaque à chaque niveau, puis le familier et les munitions du Chasseur, les sceaux et le mana du Paladin. Tuer vite, frapper longtemps et survivre sont trois questions différentes.
- **Ce qui manque pour le croire** : des combats réels, enregistrés à plusieurs niveaux.

Dès le niveau 50, l’addon répond déjà pour plus tard : ce que la pièce vaudra [au niveau 60](docs/PROGRESSION.md#au-niveau-60-dès-le-niveau-50).

## À faire dans le code

- **Des moteurs** pour le Démoniste, le Prêtre, le Chaman et le Druide ([la marche à suivre](docs/MAGE.md#donner-un-moteur-à-un-autre-lanceur-de-sorts)). Le Guerrier Protection demande la rage des coups reçus.
- **Le Voleur, le Chasseur et le Paladin** : [douze effets du Voleur mal comptés](docs/VOLEUR-CHASSEUR-PALADIN.md#douze-effets-du-voleur-mal-comptés), d’abord. Puis le va-et-vient du Chasseur hybride contre plusieurs cibles, les effets rares sur d’anciennes règles et les pièces dont l’effet n’est pas compté, sur la même page.
- **Prévenir quand un combat finit sans mana** : quelques points y changent le résultat, et le joueur ne le voit pas.
- **Les renforts et la pause** de l’adversaire suivent des règles que personne n’a pu comparer.
