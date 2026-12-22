# Contrôles de DeltaSim

Ces outils servent au développement. Le client WoW charge uniquement le dossier DeltaSim du ZIP. `tests/archive_checks.py` vérifie le nom, les fichiers, la texture du manifeste, les deux commandes et l’indépendance de `DeltaSimDB` vis-à-vis de l’ancienne sauvegarde.

## Reconstruire la version du dépôt

Depuis un clone de DeltaSim avec Python, Lupa et Pillow, lancer `python tools/refresh.py release`. La commande rejoue les simulations Lua sur les fichiers de référence du dépôt. Elle régénère le rapport, vérifie les fichiers du ZIP et teste les scénarios. Le fichier `DeltaSim.zip` est remplacé seulement à la fin. Voir [le guide de contribution](../CONTRIBUTING.md) pour les prérequis du mode `--local`.

## Cycle de mise à jour de la référence WoWSims

Depuis la racine du projet, en conservant la copie de publication précédente et les dépendances sous `.ref`, exécuter `python tools/refresh.py check`. Examiner les changements pertinents du dépôt public WoWSims et les différences entre le dossier installé et le projet. Un paquet vérifié en attente d’installation doit être traité avant de préparer une nouvelle révision. Si le catalogue, les profils, les priorités ou le moteur changent, incrémenter ensemble la version du manifeste, la clé de cache de Auto.lua et le guide. Maintenir les données Lua manuelles et les tests des mécaniques modifiées.

1. `python tools/refresh.py build <SHA complet examiné>` met à jour la copie Git locale propre, génère les définitions de protocole et extrait les effets puis toutes les références Go.
2. `python tools/refresh.py validate` compare le modèle Lua à ces références et enregistre les empreintes des fichiers vérifiés.
3. `python tools/refresh.py package` vérifie les empreintes, les objets, les fréquences, les enchantements et les prix, puis exécute les tests depuis le ZIP.
4. `python tests/install_check.py` teste le refus d’une installation modifiée et le retour arrière dans un répertoire temporaire.
5. `python tools/install.py` vérifie le ZIP installé et le nouveau paquet. `python tools/install.py --apply --defer-in-game` installe les fichiers si WoW est fermé et contrôle le résultat octet par octet. Le programme rétablit les fichiers précédents en cas d’erreur. Les sauvegardes du personnage ne sont jamais modifiées.

Les rapports de travail sont dans `.ref/reference-check.json`, `.ref/model-check.json` et `.ref/verified-release.json`. Le script de vérification ne télécharge aucun module à exécuter en jeu. La révision complète doit être examinée avant de la compiler. Les tests de données exigent des identifiants d’application uniques et distinguent les composants des recettes qui donnent un même bonus. `tests/rooms.lua` couvre les infobulles distinctes de la recette et de son produit, les objets non chargés, les icônes, et les enchantements et modèles de talents de l’Atelier contre le moteur.

Le script `tools/releases.py` lit la constante `CURRENT_PHASE` et l’énumération `ContentPhase` à la révision du catalogue pendant la construction et le conditionnement. Une phase inconnue reste exclue même si son identifiant est inférieur au seuil. Le test `tests/released.lua` vérifie le sélecteur, les butins, les enchantements, les favoris et le retour au réglage par défaut. Le test de sauvegarde vérifie la persistance du choix après reconnexion.

## Modules de classe

Le manifeste charge `Classes.lua` puis les données de base du Voleur. Les modules générés s’enregistrent avec le deuxième résultat de `UnitClass("player")`. Seul le module actif remplace les tables d’objets, de sources, de suffixes et d’enchantements. Une reconnexion charge une nouvelle machine Lua. Les points d’équipement utilisent `EquipmentPoints.lua`. La fenêtre, les infobulles, les sacs et l’Atelier utilisent les mêmes composants pour toutes les classes.

Le Chasseur et le Paladin chargent leurs arbres avant le lecteur de talents. `ManaProfiles.lua` calcule les caractéristiques, `ManaEngine.lua` gère les événements et les deux fichiers `HunterCombat.lua` et `PaladinCombat.lua` implémentent les priorités. Le moteur historique fournit les séries reproductibles et les intervalles de confiance. Pour une autre classe, enregistrer explicitement le moteur et ajouter ses propres données, références et tests.

La publication exécute `tools/class_bench.go` sur la copie locale de WoWSims avec les rotations SIML d’origine. Les 48 cas figurent dans `tests/combat_refs.json`. Le générateur des modèles ne reprend que les talents, équipements et familiers. `tests/combat_check.py --save` calcule indépendamment 1 000 combats Lua par cas et produit `tests/combat_results.json`. Il vérifie les statistiques et les différences lors des remplacements. `tests/combat_ui.py` mène les deux classes d’une sauvegarde en points jusqu’à un combat simulé, par toutes les pages et salles.

Les poids des nouveaux modules viennent de la même révision que le catalogue. Le script `tools/gear_modules.py` est appelé pendant la construction et le conditionnement. Les coefficients non reconnus font échouer la génération. Le contrôle `tests/modules.py` utilise le ZIP prévu pour l’installation.

## Rejouer les tests locaux

Depuis la racine du projet, avec Python et les dépendances `lupa` et `Pillow`.

```sh
python tools/suites.py                             # toutes les suites, sur les fichiers de travail
python tools/suites.py dock rolls                  # seulement celles-ci
python tools/suites.py --zip DeltaSim-0.27.0.zip   # sur une archive, comme tools/package.py
```

- `tests/engine.py --class ROGUE` (ou `HUNTER`, `PALADIN`, `MAGE`, `WARRIOR`) contrôle le moteur : qualité et indépendance des suites de tirages, empreintes de `tests/engine_prints.json`, reprise d’une série, fausses annonces, vitesse et mémoire. `--plain` compare 500 profils tirés au sort à la version simple du moteur, au dernier chiffre. Il lui faut l’historique Git. `--margins` imprime les marges selon le nombre de combats. Les profils sont dans `tests/engine_cases.lua`. Voir [docs/MOTEUR.md](../docs/MOTEUR.md).
- `tests/mage.py` contrôle le Mage : statistiques des 254 fiches de référence, 572 nombres de `Casters.lua` contre les lignes de sorts de WoWSims (si `.ref/forever` est là), trente règles jouées événement par événement, toutes les pages au niveau 60 pour ses trois rôles, et la partie commune avec un Démoniste d’un seul sort. `python tests/mage.py rules` n’en joue qu’une partie. Voir [docs/MAGE.md](../docs/MAGE.md).
- `tests/estimate.py` compare les estimations de `Estimate.lua` à 200 combats pour quarante pièces de chacune des cinq classes, vérifie ce qui n’a pas d’estimation, puis ouvre la fenêtre juste après une connexion : le total porté, une estimation pour chaque pièce des sacs, ses combats.
- `DeltaSim/Rotation.lua` est généré par `tools/rotation.py`, que `tools/generate.py` appelle. Ne pas le modifier à la main.
- Une table `E.trace` posée avant de préparer un combat reçoit ses événements dans `ManaEngine.lua` (`attack`, `landed`, `spend`, `at`). `tests/hunter_melee.py` et `tests/timeline.py` s’en servent.
- Les contrôles contre WoWSims donnent une graine à chaque cas (`luck` dans `tests/check.py`). Deux profils joués avec une même graine partagent leur chance : une seule graine ferait bouger tous les écarts ensemble.

Chaque suite se lance aussi seule, `python tests/<suite>.py`, et accepte `--zip <archive>`. Le plus souvent, les noms de fonctions en argument n’en rejouent qu’une partie : `python tests/window.py stream`, `python tests/ui.py loot series`.

`tools/suites.py` contient la liste. `tools/package.py` la joue en entier sur l’archive qu’il vient de construire. Un fichier Python de `tests/` absent de cette liste doit y figurer avec sa raison, sinon la commande échoue :

- `ready.py` contrôle la préparation : le raid complet du Chasseur et du Paladin contre 13 cas de WoWSims (4 000 combats chacun, mêmes statistiques au centième), les 72 nombres de mana, d’Esprit et de Sacré de leurs consommables, et la règle des élixirs pour les cinq classes qui combattent. `python tests/ready.py sv_melee` imprime les techniques des deux côtés.
- `check.py`, `combat_check.py`, `multi_check.py`, `varied_check.py`, `warrior_check.py`, `pets.py` et les cinq `*_reference.py` comparent aux combats enregistrés de WoWSims. `tools/refresh.py release` les rejoue avant de construire l’archive. `--casters` limite `combat_check`, `multi_check` et `varied_check` au Mage, dont les cas sont lus par `tests/casters.py` : `mage_refs.json`, `mage_gear_refs.json`, `mage_multi_refs.json` et `mage_varied_refs.json`, 4 000 combats de WoWSims par cas, produits par `tools/caster_bench.go`. Leurs résultats vont dans `tests/caster_*results.json`.
- `data_check.py` et `modules.py` lisent la base de WoWSims dans `.ref/forever`. `tools/refresh.py release --local` les lance.
- `client_api.py` lit le code d’interface du client dans `.ref/wow-ui-source`. À lancer après tout nouvel appel au client.
- `archive_checks.py` contrôle l’archive et `install_check.py` l’installation. `tools/refresh.py` les lance ensuite.
- `responsiveness.py` mesure des durées, qui dépendent de la machine. `detail.py` et `timeline.py` impriment des combats. `pictures.py` dessine.

Deux mesures des versions 0.4.0 et 0.5.0 (`speed.json`, `variants.json`, `sheet-speed.json`) restent citées dans `VALIDATION.md`. Leurs scripts comparaient des archives de RogueSim absentes du dépôt et ont été retirés.

### Les aperçus

`tools/preview_fonts.sh` installe les polices. `python tests/ui.py --render` dessine ensuite dans `apercus/`, au double de la taille, chaque page, chaque salle de l’Atelier et chaque petite fenêtre, avec un Voleur de niveau 60 puis de niveau 27. Le client simulé n’a pas de catalogue français : `tests/pictures.py` donne aux objets, aux lieux et aux boss des noms français simples. Les nombres sont ceux de l’addon. `python tests/pictures.py sixty` n’en refait qu’une partie (`sixty`, `others`, `low`, `tour`, `small`, `world`).

Le même dessin sert de contrôle sans rien peindre (`dry`) : chaque texte tient dans sa boîte et n’en recouvre pas un autre, avec les largeurs de la police du jeu. Sans les polices, seules les bornes et les zones de clic sont vérifiées.

### La fenêtre

- `tests/window.py` couvre la fenêtre entière. `commands` joue chaque mot de la ligne d’aide et ceux des anciennes versions. `stream` ouvre 420 fois une page, une salle, un sac ou une infobulle au hasard, avec des jets et des combats en jeu, et refait chaque nombre avec le moteur seul : deux calculs ne partagent jamais une série de tirages. `pages` dessine toutes les vues, en calcul puis terminées, pour les quatre classes qui ont un moteur, en DPS et en points, du niveau 1 au niveau 60, libre ou accrochée, avec des noms plus longs que ceux du jeu.
- `tests/ui.py` exécute le Lua 5.1 du manifeste dans l’ordre réel, avec les appels client simulés dans `mock.lua`, et joue les fichiers `.lua` décrits plus bas. L’option `--audit` parcourt aussi le catalogue et les règles d’objets, puis reprend une sauvegarde en cours de calcul.
- `tests/display.py` couvre les connexions : première installation, sauvegardes des versions 0.18.2, 0.23.1 et 0.26.1 (deux Paladins, d’avant ses rôles), deux personnages, un changement pendant un calcul, la navigation.
- `python tests/english.py` couvre la version anglaise. `keys` compare les clés, les formats et les notes des données ; `choice` la langue du client, le choix enregistré et une sauvegarde qui passe d’une langue à l’autre ; `commands` les mots français et anglais des commandes. Puis `tests/walk.lua` ouvre toutes les vues des trois classes aux niveaux 1, 12, 27, 45, 57 et 60 : aucun mot français, aucun texte hors de sa boîte, aucune phrase coupée. `python tests/english.py walk HUNTER 60 DPS workshop --draw=talents,trade` refait une seule marche et dessine ces vues dans `apercus/`. Le client simulé est français (`mockLocale` dans `mock.lua` en choisit un autre) : les autres suites attendent du français.
- `tests/essential.py` couvre la page Équipement, la visite guidée et le petit écran, `tests/goals.py` les objectifs, `tests/fight.py` la page Combat, `tests/workshop.py`, `tests/ideal.py` et `tests/search.py` l’Atelier, `tests/dock.py` la fenêtre accrochée à celle du personnage, `tests/explain.py` les explications, `tests/names.py` les noms demandés au client et `tests/api.py` ce que les autres addons peuvent lire.
- `tests/social.py` couvre la tenue d’un autre joueur (même classe, autre classe, trop loin, trop vite, parti, en combat, liens tardifs ou cachés, fenêtre d’inspection du jeu), les phrases pour la discussion (liens, couleurs et longueur que le client accepte, rien d’envoyé, en français et en anglais) et la progression (une par heure, refaite avec les règles du jour, liste pleine, abîmée ou absente, deux personnages, niveaux 10 à 59). `CHAT`, `OTHER` et `CLOCK` donnent au client simulé une ligne de discussion, d’autres joueurs et un calendrier.

### Les scénarios de `tests/ui.py`

- `insights.lua` exerce les pièces suivies, les prix, la ligne d’AtlasLoot, les recettes, les alertes de zone et de butin et la cible suivie. Le test de reprise recharge les sauvegardes dans de nouvelles machines virtuelles avec une horloge différente. Les douze comparaisons avec le moteur Go figurent dans `tests/planner_reference.py`.
- `integration.lua` mène un personnage par toutes les pages. Le retour de Préparation avec des cases vides est testé dans `empty_preparation.lua`.
- `icons.lua` contrôle les données des enchantements et des pierres ou huiles ainsi que les sources de dégâts des 14 modèles. Les textures réelles sont fournies par le client en jeu.
- `tests/auto.lua` et `tests/auto_mock.lua` s’exécutent dans une machine Lua distincte dès la connexion, sans ouverture de la fenêtre. Ils vérifient le calcul des sacs et de la banque, les objets en double, le cache des résultats, les changements de fiche et le survol. Le test appelle la fonction enregistrée auprès de `TooltipDataProcessor` et lit les lignes ajoutées à l’infobulle simulée. Il vérifie aussi le vert des gains, le rouge des pertes et le gris des écarts nuls, ainsi que l’indicateur d’incertitude.
- `tests/loot_mock.lua` et `tests/loot.lua` simulent les sacs, les liens d’objets, les jets multiples, la mise à jour des sacs et les interruptions. Le test vérifie les remplacements possibles, les enchantements, les suffixes et l’absence de modifications du personnage. La comparaison à 200 combats doit réutiliser les 60 premiers et rejoindre une simulation directe.
- `tests/loot_reference.py` utilise la préparation de la comparaison pour produire sept configurations à partir de la fiche Combat pré-raid. Chaque moteur exécute 2 000 combats par configuration. Le script lit `reference_loot.json` et crée `loot_comparison.json` pour le rapport.
- `tests/check.py` lit `reference.json` et `reference_raid.json`, puis compare les profils et les résultats du modèle Lua. `--strict` attend 28 cas, aucun écart de statistique au-delà de la tolérance et un écart de DPS strictement inférieur à 2 % dans chaque cas. `--parallel` utilise des machines virtuelles Lua séparées. `python tests/check.py 1000 3 --detail` isole le troisième profil.
- `migration.lua` contrôle la migration et la réinitialisation d’une sauvegarde.
- `tooltip.lua` reproduit le survol après un essai depuis les sacs avec la comparaison automatique du client. Il contrôle l’emplacement, le placement des deux infobulles, le chargement asynchrone, la réutilisation des boutons, le test rapide et le retour arrière. `effects.lua` exerce les 56 nouvelles règles d’objets et les trois enchantements. `tools/skin.py` crée les textures TGA du dossier Art.
- `python tests/c3_reference.py` vérifie les 14 cas de C3 avec 1 000 combats par moteur. L’option `--without` ajoute un témoin Lua qui conserve la pièce et son enchantement en retirant seulement son effet. Régénérer les données avec `TestDeltaSimReference`, `RS_RAID=_c3` et `RS_N=1000`. Voir le [rapport C3](../docs/C3.md) pour les conditions, les limites et le contrôle en jeu.
- `eranikus.lua` vérifie les pulsations du bijou, ses délais, les deux emplacements, les 14 modèles et la sélection de la cible Troll. `tools/package.py` compare le DPS du nuage et celui du personnage aux deux références de `reference_eranikus.json` sur 1 000 combats de 180 secondes.
- `tools/package.py` construit le rapport et la liste des avertissements avec le catalogue chargé. Il écrit le ZIP puis exécute toutes les suites en lisant les fichiers Lua directement dans l’archive, après contrôle CRC.

Les tests de sets parcourent les seuils de Devilsaur et de Darkmantle, les effets conditionnels et les coûts des techniques. Le scénario de comparaison à enchantement égal est dans `tests/iso.lua`. Le test `tests/set_reference.py` compare six équipements à `tests/reference_sets.json`, produit par le moteur Go avec `RS_RAID=_sets`. Les deux armes non enchantées dans `tests/loot_reference.py` sont des témoins historiques créés manuellement. La comparaison de butin impose désormais l’enchantement porté.

Le test tests/captures.lua rejoue les liens Forever et les deux comparaisons des captures. Les données de tests/reference_captures.json proviennent du test Go avec RS_RAID=_captures. Pour ces cinq lignes, la PA inclut le bonus de la table MobTypeBonuses qui correspond à la cible.

## Recalculer les données et les références Go

Le jeu de données est figé au commit `a7ab36f97602f194a3e91378d6ad7e82f8ed7527` du dépôt [WoWSims Forever](https://github.com/wowsims/forever). Les deux tests Go locaux ne changent aucune formule du moteur. Ils extraient les statistiques permanentes puis exécutent sa simulation complète. Les valeurs des sorts et la première liste d’effets du prototype se trouvent déjà dans `DeltaSim/Data.lua` et `DeltaSim/Items.lua`. Le générateur conserve ces deux tables.

Pour une nouvelle copie de travail, utiliser Go 1.27 (un Go plus ancien télécharge la chaîne 1.27.3 exigée par `go.mod`), Python avec `grpcio-tools`, Git, et rendre `protoc-gen-go` accessible sur le PATH. Dans le projet d’origine, les exécutables et les fichiers générés existent déjà dans le répertoire ignoré `.ref`. Pour repartir d’un dossier vide de références, exécuter les commandes suivantes depuis la racine.

```powershell
git clone https://github.com/wowsims/forever.git .ref/forever
git -C .ref/forever checkout a7ab36f97602f194a3e91378d6ad7e82f8ed7527
go install google.golang.org/protobuf/cmd/protoc-gen-go@v1.36.12
$env:PATH = "$(go env GOPATH)\bin;$env:PATH"
Push-Location .ref/forever
$files = Get-ChildItem -Path proto/*.proto -Name
python -m grpc_tools.protoc -I./proto --go_opt=Mgoogle/protobuf/descriptor.proto=google.golang.org/protobuf/types/descriptorpb --go_out=./sim/core $files
Pop-Location
```

Puis générer les données et exécuter les combats. Pour le premier passage, `generate.py` s’arrête après la création de `setids.json` si `effects.json` est absent. Le test suivant l’écrit avant le second passage.

```powershell
python tools/generate.py
Copy-Item tools/effects_test.go,tools/reference_test.go -Destination .ref/forever/sim/rogue
Push-Location .ref/forever
go test -tags=with_db ./sim/rogue -run '^TestDeltaSimEffects$' -count=1
Pop-Location
python tools/generate.py
python tools/sources.py
python tools/areas.py
Push-Location .ref/forever
$env:RS_N = "1000"
$env:RS_RAID = ""
go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference$' -count=1
$env:RS_RAID = "_raid"
go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference$' -count=1
$env:RS_RAID = "_sets"
go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference$' -count=1
$env:RS_RAID = "_eranikus"
go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference$' -count=1
go test -tags=with_db ./sim/common/forever -run 'TestChainedEssenceOfEranikus' -count=1
$env:RS_RAID = "_planner"
go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference$' -count=1
$env:RS_RAID = "_multi"
go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference$' -count=1
$env:RS_N = "2000"
$env:RS_RAID = "_loot"
go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference$' -count=1
$env:RS_N = "5000"
$env:RS_RAID = "_captures"
go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference$' -count=1
Remove-Item Env:RS_RAID,Env:RS_N
Pop-Location
```

Les références à plusieurs cibles des deux classes à mana viennent du même outil, depuis `.ref/forever` : `RS_TRIALS=1000 RS_TARGETS=1,2,3,4,5,8 go run -tags=with_db ../../tools/class_bench.go` écrit `tests/multi_refs.json`. Sans `RS_TARGETS`, il écrit les 48 cas de `tests/combat_refs.json`, et avec `RS_PETS=1` et `RS_TRIALS=500` les 19 familiers. Les clés d’action sont normalisées : la sortie texte de protobuf varie d’une compilation à l’autre. Les références régénérées le 20 décembre 2026 redonnent les DPS enregistrés à l’identique.

Rejouer les tests locaux après toute régénération. La comparaison chiffrée valide les configurations de `builds.json`. Le test de catalogue vérifie la compatibilité des données et l’exécution du Lua, sans mesurer la justesse de chaque effet rare.

Le générateur `tools/sources.py` lit la base de WoWSims Forever et les quantités de réactifs de `NaowhForever_ProfessionsData/RecipeReagents.lua`. Si le chemin local diffère, passe le chemin complet de ce fichier en premier argument. Le module de données de métier est utile uniquement pour régénérer le catalogue.

## Tenue, Combat et Bilan

`tests/scenarios.py` charge le manifeste dans une machine Lua par classe et par scénario, comme `tests/modules.py`, puis exécute `outfit.lua`, `encounter.lua` et `review.lua`. Il commence par un balayage statique des fichiers du manifeste et des textures : aucune n’est nommée sans exister, aucune n’est livrée sans servir.

- `outfit.lua` remplace `M.build` pour capturer chaque fiche construite pendant la recherche et la confronter à l’inventaire simulé : exemplaires, objets uniques, limites de catégorie, mains, enchantement du slot porté. Le parcours exhaustif est recompté par une énumération indépendante. Le test couvre aussi la banque ouverte puis fermée, un résultat périmé, l’entrée en combat, un enchantement porté illisible et un inventaire de plus de soixante pièces.
- `encounter.lua` compare des séries de 60 combats à graine fixe. Une cible, des renforts hors du combat ou une pause vide doivent redonner le résultat monocible à l’identique. Les limites par technique, les fenêtres de renforts, la pause, les bornes de saisie, les combats connus et les seuils sont ensuite vérifiés par classe.
- `review.lua` imite `C_DamageMeter` d’après `DamageMeterDocumentation.lua` du client. Une valeur protégée y répond « number » à `type` et échoue à toute comparaison, opération ou indexation. Le test compte les appels faits en combat (aucun), cherche dans la sauvegarde sérialisée toute trace d’un autre joueur et rejoue doublons, réinitialisation du compteur, durée incohérente, saisie manuelle et effacement.

`tests/multi_check.py` compare 63 cas de 1 à 8 cibles à `tests/multi_refs.json` et `tests/reference_multi.json`, sur 1 000 combats avec `--save`, et écrit `tests/multi_results.json` pour le rapport. `RS_DETAILS=<profil>` affiche les techniques des deux moteurs côte à côte.

Pour isoler un profil sans réécrire les mesures partagées, exécuter `python tests/multi_check.py --profile sv_melee --samples 1000 --details`. Le témoin à une cible est inclus. L’option `--details` détaille les techniques en multicible. Les options `--profile`, `--mana` et `--rogue` sont incompatibles avec `--save`. Les variables `RS_SAMPLES` et `RS_DETAILS` restent disponibles. Voir [la fiche F1](../COLLABORATION.md#f1) pour reproduire les traces Go.

## Biomes

`python tools/areas.py` écrit `DeltaSim/Areas.lua` depuis `.ref/forever` : biomes des zones, zone des boss nommés, zones des flacons, effets d’objets et bonus de set qui changent selon le lieu. Les statistiques liées à un biome (`areaStats`) sont dans les catalogues, champ `areas`, à côté de `mobs`. La plupart des effets viennent de la base. Quatre fichiers Go de WoWSims en nomment d’autres : le script les lit et s’arrête si l’un d’eux nomme un biome qu’il ne reconnaît pas.

`python tests/biomes.py` compare 233 fiches à `tests/area_refs.json` : chaque objet dans et hors de son biome, plusieurs biomes à la fois, le set d’Eskhandar de nuit et les flacons dans cinq zones. Il contrôle ensuite les effets, les textes, les contextes, les boss et les sauvegardes des versions précédentes. `python tests/biomes.py 1000 --save` compare aussi les dégâts de 30 cas dans et hors du biome et écrit `tests/area_results.json`. `--only 0-7` joue une partie des cas. Les références viennent de `tools/area_bench.go`, lancé depuis `.ref/forever` avec `RS_TRIALS=1000`. `RS_TESTS` donne le dossier de tests quand `.ref/forever` est un lien.

## Affichage, contextes et verdicts

`python tests/display.py` ouvre une machine Lua par connexion. À fiche, graine et conditions identiques, l’infobulle, les sacs, le butin et la page Équipement doivent donner les mêmes nombres, les mêmes verdicts et le même nombre de combats.

- `tests/verdict_examples.lua` liste 29 plans d’entrée et les champs attendus de `DeltaSim.verdict.item`. `tests/verdict_contract.lua` vérifie la pureté, la parité avec `Insights.summary`, le texte exact des infobulles courtes, leur jauge et le dessin de chaque état.
- `python tests/display.py --make-save` régénère `tests/saved_0182.lua`, `saved_0231.lua` et `saved_0261.lua` avec les sources de ces versions lues dans Git. Chaque fichier contient la sauvegarde et ce que cette version produit à la connexion suivante.
- `tests/mock.lua` donne par défaut aux suites une sauvegarde de la 0.23 qui avait choisi les neuf onglets : elle doit se comporter comme une autre. Un test fixe `mockSavedAsIs` pour fournir son propre fichier, ou aucun pour une première installation, et `mockTour` pour garder la visite guidée.
- `python tests/progression.py` couvre aussi le Chasseur et le Paladin au niveau 27, en DPS et en EP : arme à distance, deux mains, bouclier, mailles et plaques. Voir [le rapport F6](../docs/F6.md).
- `python tests/progression.py` couvre le Voleur aux niveaux 1, 10, 20, 27, 40 et 59, une montée de niveau à chaud et en combat, le passage à 60, un objet requis plus tard et un objet absent du catalogue. Aucun combat ne doit être simulé avant le niveau 60. Le client simulé donne le niveau requis des objets. Voir [le rapport F5](../docs/F5.md).
- `python tools/gear.py` écrit `DeltaSim/Gear.lua` depuis `.ref/forever` : l’équipement des neuf classes, ses sources, son niveau requis, son type d’armure et son armure. `python tools/gear_modules.py` écrit le fichier de chaque classe. Aucune étape Go. Voir [les neuf classes](../docs/CLASSES.md).
- `python tests/warrior.py` couvre les règles du [Guerrier](../docs/GUERRIER.md), une par une, sur des combats dont la chance est fixée : dégâts, coûts, recharges, rage, postures, saignements. `sheets` compare treize caractéristiques de ses 290 personnages de référence, au dernier chiffre. `python tests/warrior_check.py` compare des combats entiers au-delà des cas habituels : habitudes, races, chaque sorte de pièce, chaque talent. `tools/warrior_bench.go` écrit ses références, 5 000 combats par cas.
- `python tests/classes.py` couvre les six classes qui ont des rôles sans combat aux niveaux 1, 12, 27, 45 et 60, rôle par rôle : sacs, infobulles, emplacements, lieux, Atelier, réglages, récompense, jet, carte de niveau, points. Aucun combat, aucun DPS, aucun mot d’une autre classe. `both` suit le Paladin, dont un rôle se bat et deux non. `python tests/pictures.py classes DRUID 27` dessine ses pages dans `apercus/`.
- `python tests/quests.py` couvre les récompenses de quête : décision pure, fenêtre dessinée, chargement, fermeture, combat et niveau 60. Le client simulé échoue si l’addon accepte, termine ou choisit quoi que ce soit. Voir [le rapport](../docs/QUETES.md).
- `python tests/reminders.py` couvre les pièces à porter à la montée de niveau, à la connexion et au niveau 60, avec la banque fermée et les refus du client. Voir [le rapport](../docs/RAPPELS.md).
- `python tests/leveling.py` couvre l’accompagnement de 1 à 60 : carte de niveau, entrée dans un donjon, compétences d’armes, voie des talents, lecture au niveau 60 dès le niveau 50 et compromis à deux côtés. Chaque réponse du niveau 60 est comparée à celle d’un personnage de niveau 60, combat par combat. Avec `--draw`, il dessine `apercus/niveau-*.png`. Voir [le rapport](../docs/PROGRESSION.md).
- `python tests/forge.py` contrôle la matière des fenêtres : atlas, découpes, réponses et tailles. Voir [la fenêtre](../docs/FENETRE.md).
- `python tests/ingame.py` couvre ce qui s’affiche hors des fenêtres : infobulles, signes sur les sacs et la banque, objectif suivi à l’écran. Les cadres du client y refusent toute écriture d’un addon. Avec les polices des aperçus, il dessine `apercus/ingame-*.png`.
- `python tests/rolls.py` couvre la fenêtre de butin : combats prolongés, plusieurs jets, quête ouverte en même temps, arrêt.
- `python tests/use_order.py` contrôle l’ordre de deux bijoux à recharge partagée. `python tools/use_order.py` refait les mesures, en quelques minutes.
- `python tests/client_api.py` vérifie que chaque fonction, chaque nom global et chaque événement du client utilisés par DeltaSim existent dans le [code d’interface de Forever](https://github.com/Gethe/wow-ui-source/tree/forever), et que chaque méthode appelée sur un cadre, un bouton, une texture ou un texte appartient bien à cette sorte d’objet. La commande de téléchargement est en tête du fichier. À lancer après tout nouvel appel au client.

## Outils de diagnostic

- `tools/setup_reference.sh` reconstruit `.ref` sous Linux, macOS ou WSL et affiche les commandes des références.
- `tests/detail.py <profil> <équipement> <durée> <buffs 0|1>` met côte à côte les techniques du modèle et de la référence pour un cas du Chasseur ou du Paladin ; `tests/check.py 1000 <n> --detail` pour le Voleur.
- `tools/trace.go` (binaire `.ref/bin/trace`) imprime un combat de référence ligne à ligne pour un profil du Chasseur ou du Paladin, filtré par mots. `TRACE_SEEDS=24` donne les instants des lancers sur 24 combats, `TRACE_TARGETS`, `TRACE_DURATION` et `TRACE_SOLO=1` changent la rencontre.
- `tools/trace_test.go`, copié dans `sim/rogue`, fait de même pour un profil du Voleur : `RS_TRACE=<n>`, `RS_TRACE_FILTER`, `RS_TRACE_TARGETS`, `RS_TRACE_SEED`.
- `tests/timeline.py <profil> <équipement> <durée> <buffs 0|1> [graine] [jusqu’à]` imprime la chronologie d’un combat du modèle (dégâts et marches du Chasseur hybride), à lire à côté de la sortie de `.ref/bin/trace`. Les deux moteurs ne tirent pas les mêmes nombres : comparer le rythme, pas les coups un à un.
- `RS_ONLY=<profil> python tests/combat_check.py` ne rejoue que les sept cas d’un profil pendant le travail sur une rotation. Jamais avec `--save`.
- `tests/varied_check.py` compare les 94 cas à durée 180 ± 5 s ; ses références viennent de `RS_VARIATION=5` avec `class_bench` et `warrior_bench`.
- `tools/status.py` réécrit le tableau de mesures de `ETAT.md` ; `tools/package.py` l’appelle.
- `tools/eol.py` conserve les fins de ligne CRLF lors d’une modification par script depuis Linux.

## Liste de contrôle sur le client

À faire sur un client de test, hors combat sauf mention : `/dsim` s’ouvre sans erreur Lua pour chacune des neuf classes ; les cinq pages et les cinq salles de l’Atelier se dessinent ; **La meilleure tenue** termine avec les sacs réels et la banque ouverte, et aucun objet ne bouge ; **Mes meilleurs talents** et **Régler ma façon de jouer** terminent sans saccade, se reprennent après un combat, et aucun talent n’est appris ; `/dsim boss` puis 4 cibles et une pause donnent un résultat ; après un combat, **Mes vrais combats** affiche une ligne dont le DPS correspond au compteur Blizzard, avec le détail par sort ; en combat, la lecture est refusée avec son message ; noter le temps d’une simulation de 200 combats et le confort d’affichage pendant le calcul.

Guerrier, Mage, Démoniste, Prêtre, Chaman et Druide, à trois niveaux au moins : le rôle affiché suit les talents placés, puis la destination, puis le choix ; les pièces proposées sont de celles que le personnage sait porter ; une baguette, un totem ou une idole se compare dans son emplacement ; au niveau 40, une pièce de mailles ou de plaques demande un regard tant qu’aucune n’est portée ; au niveau 60, les points s’affichent pour les rôles qui en ont et aucune page ne montre de DPS ; noter les statistiques d’une infobulle du jeu que DeltaSim ne reprend pas.

Hors des fenêtres : sous un objet, la jauge est d’un seul tenant, son repère est centré et le nombre finit au bord droit ; ouvrir les sacs séparés puis réunis, déplacer une pièce, tourner une page de la banque, et vérifier que les signes suivent la bonne pièce ; vendre et utiliser un objet marqué sans message d’action bloquée ; entrer puis sortir de combat sacs ouverts ; suivre un objectif, le déplacer, recharger l’interface, le masquer d’un clic droit.
