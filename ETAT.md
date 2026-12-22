# DeltaSim • état des lieux

Ce fichier dit où en est le projet, ce qui est fait et ce qui reste à faire. Il est mis à jour à chaque livraison, en même temps que le journal de [ROADMAP.md](ROADMAP.md). Le tableau de mesures est réécrit par `python tools/status.py` à partir des fichiers de résultats.

- La **0.27.0** donne [ses réponses sans attendre](docs/OBJECTIFS.md) : une estimation d’abord, les combats ensuite. Le [Mage](docs/MAGE.md) et le [Guerrier](docs/GUERRIER.md) Armes ou Fureur ont leur moteur. Le raid complet du Chasseur, du Paladin et du Guerrier comprend leurs consommables. Le [Paladin](docs/PROGRESSION.md) a ses trois rôles, une pièce essayée garde l’enchantement, la page Équipement dit ce qui se gagne sans nouvelle pièce, et [la publication](docs/PUBLIER.md) sur CurseForge est prête : elle part de GitHub à la fusion.
- La **0.26.1** répond au premier retour en jeu sur la nouvelle fenêtre : [essayer une pièce et revenir à la sienne](docs/FENETRE.md#ce-qui-est-à-lessai), tous les emplacements dans la page, le DPS sous le niveau, des images pour les lieux. Elle corrige un poison perdu après un essai.
- La **0.26.0** ouvre l’addon [aux neuf classes](docs/CLASSES.md) du niveau 1 au niveau 60, sans combat simulé pour les six nouvelles. Une seule table d’objets, plus légère à charger.
- La **0.25.0** cherche [les meilleurs talents et la meilleure façon de jouer](docs/ATELIER.md#mes-meilleurs-talents), lit la tenue d’un autre joueur, partage une réponse, montre la progression, et parle anglais ou français.
- La **0.24.0** remplace la fenêtre principale et les neuf onglets par [une seule fenêtre](docs/FENETRE.md) de cinq pages. Elle ajoute [les lieux par difficulté et la tenue idéale](docs/OBJECTIFS.md), [l’Atelier](docs/ATELIER.md), [le compagnon de progression](docs/PROGRESSION.md), les bonus de lieu et [un moteur plus rapide](docs/MOTEUR.md).
- La **0.23.1** affiche la version installée. Un crash du jeu signalé le 22 décembre a lieu dans `Wow_loader.dll`, un fichier du client ([analyse](ROADMAP.md)).
- La **0.23.0** compare aussi une [récompense de quête unique](docs/QUETES.md).
- La **0.21.0** rappelle à la montée de niveau les [pièces possédées à porter](docs/RAPPELS.md), sacs et banque mémorisée. Les 0.21.1 et 0.21.2 prolongent les combats quand le hasard décidait de l’emplacement.
- La **0.20.0** compare les [récompenses de quête](docs/QUETES.md) à côté du donneur de quête. Toutes les fonctions du client utilisées par l’addon ont été vérifiées dans le code d’interface de Forever 1.60.1.
- La **0.19.0** ajoute la progression du niveau 1 au niveau 59 pour les trois classes. Rapports [F4](docs/F4.md), [F5](docs/F5.md) et [F6](docs/F6.md).
- La **0.18.2** couvre les 60 entrées du [bilan C3](docs/C3.md). Elle corrige les comparaisons d’armes du guide et mesure le délai de simulation. Le problème de superposition a été reproduit en jeu en 0.18.1.
- Installer uniquement `DeltaSim/DeltaSim.toc` et ses fichiers. La sauvegarde `DeltaSimDB` de la 0.18.2 est conservée. Le [guide](docs/GUIDE.md) décrit la fenêtre. La [fiche CurseForge](docs/CURSEFORGE.md) est prête pour une revue avant diffusion.
- Les simulations utilisent WoWSims Forever `a7ab36f9`, révision inscrite en tête de `DeltaSim/Catalog.lua`.
- [Travail partagé](COLLABORATION.md) · [Comparaisons de butin](docs/C1.md) · [Interface et performances](docs/C2.md) · [Guide de contribution](CONTRIBUTING.md)

## En bref

Les fonctions des versions 0.14 à 0.18 sont codées. L’écart absolu moyen à une cible reste sous le seuil fixé pour chacune des trois classes. Les 21 changements de pièce testés chez le Chasseur et le Paladin donnent le même sens de variation que WoWSims. Les petits gains restent sensibles au tirage, en particulier sur les armes du Voleur. La priorité est de confronter ces résultats à des combats sur le client Forever, et de vérifier la 0.19.0 sur un personnage en cours de progression.

## Mesures

<!-- mesures:debut -->
| Classe | Cas à une cible | Écart absolu moyen | Maximum | Objectif | Erreur sur les changements de pièce | Plusieurs cibles | Maximum | Durée 180 ± 5 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,24 % | 0,78 % | 0,30 % | — | 0,17 % | 0,36 % | — |
| Chasseur | 35 | 0,30 % | 0,93 % | 0,50 % | 1,32 DPS | 0,80 % | 2,14 % | 0,28 % |
| Paladin | 13 | 0,47 % | 1,16 % | 0,50 % | 1,28 DPS | 0,30 % | 0,52 % | 0,36 % |
| Guerrier | 46 | 0,20 % | 0,82 % | 0,50 % | 0,89 DPS | 0,11 % | 0,32 % | 0,20 % |
| Mage | 72 | 0,20 % | 0,93 % | 0,50 % | 0,74 DPS | 0,20 % | 0,40 % | 0,19 % |

Familiers de la Maîtrise des bêtes, écart moyen sur le total : 0,21 %.

Pires cas à une cible : unsealed_wrath pre 45 s avec buffs +1,16 % ; mm pre 45 s avec buffs -0,93 % ; holy_shock pre 180 s sans buffs -0,82 % ; fury_2h pre 45 s avec buffs +0,82 % ; sv_melee weapon 180 s avec buffs -0,75 %.

Pires changements de pièce (modèle contre référence, DPS) : mm no_chest -31,2 contre -26,2 ; sv_melee weapon +6,5 contre +9,3 ; fury_2h feet -0,4 contre -2,8 ; arms weapon +9,6 contre +11,9.

Révision de référence : `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. 1 000 combats par cas et par moteur, sauf les familles de familiers (500), les références du Mage (4 000) et celles du Guerrier (5 000). Tests hors jeu sous Lua 5.1.
<!-- mesures:fin -->

Le détail, les 63 cas à plusieurs cibles et les cas défavorables sont dans [VALIDATION.md](VALIDATION.md).

## Ce qui est fait

| Étape | Fonction | Vérifié par | État |
| --- | --- | --- | --- |
| 0.14 | Identité DeltaSim, `/dsim`, anciennes commandes, sauvegardes conservées | `tests/ui.py`, `tests/migration.lua`, `tests/combat_ui.py` | Fait, hors jeu |
| 0.15 | Trois moteurs, références épinglées, comparaison par technique | `tests/check.py`, `tests/combat_check.py`, `tests/pets.py`, `tests/varied_check.py`, `tests/detail.py`, `tests/timeline.py` | Fait, objectifs à une cible atteints pour les trois classes |
| 0.16 | Tenue : recherche dans les sacs et la banque ouverte | `tests/outfit.lua` par `tests/scenarios.py` | Fait, hors jeu |
| 0.17 | Boss, 1 à 8 cibles, renforts, pause, seuils | `tests/encounter.lua`, `tests/multi_check.py` | Fait ; renforts et pause sans référence |
| 0.18 | Bilan : combat réel lu après coup ou saisi, comparé à la simulation | `tests/review.lua` | Fait, hors jeu ; `C_DamageMeter` relu contre la documentation, jamais exécuté |
| 0.18.1 | C1, C2 et les trois missions F | `python tools/refresh.py release` | Tests du ZIP et du retour arrière hors jeu |
| 0.18.2 | Effets, infobulles et fin de combat du Chasseur | `python tools/refresh.py release --local` | [Mesures et limites](docs/C3.md) |
| 0.19.0 | Affichage Essentiel, contextes, contrat de verdict, écarts et pistes du niveau 1 au 59, 3 500 objets de progression | `tests/display.py`, `tests/progression.py`, `tests/essential.py` | Hors jeu |
| 0.20.0 | Récompenses de quête au choix, avant et au niveau 60 | `tests/quests.py`, `tests/client_api.py` | Fenêtre vue en jeu le 21 décembre 2026, Voleur niveau 60 |
| 0.21.0 | Pièces à porter à la montée de niveau et à la connexion | `tests/reminders.py` | Hors jeu |
| 0.21.1 | Combats prolongés dans la fenêtre de quête, ordre des bijoux à recharge partagée | `tests/quests.py`, `tests/use_order.py` | Scène réelle rejouée hors jeu |
| 0.21.2 | Combats prolongés dans la fenêtre de butin | `tests/rolls.py` | Hors jeu |
| 0.23.0 | Récompense de quête unique | `tests/quests.py` | Hors jeu |
| 0.24.0 | Fenêtre unique, accrochée à celle du personnage | `tests/window.py`, `tests/display.py`, `tests/essential.py`, `tests/dock.py`, `tests/forge.py` | Hors jeu |
| 0.24.0 | Objectifs par difficulté, tenue idéale | `tests/goals.py`, `tests/ideal.py` | Hors jeu |
| 0.24.0 | Atelier, page Combat, explications | `tests/workshop.py`, `tests/fight.py`, `tests/explain.py` | Hors jeu |
| 0.24.0 | Carte de niveau, voie des talents, lecture au niveau 60 dès le niveau 50 | `tests/leveling.py`, `tests/reminders.py` | Hors jeu |
| 0.24.0 | Moteur : hasard aligné, combats plus rapides, marges de Student | `tests/engine.py`, `tests/check.py`, `tests/combat_check.py` | Hors jeu |
| 0.24.0 | Bonus de lieu | `tests/biomes.py` | 233 fiches identiques à WoWSims |
| 0.25.0 | Meilleurs talents, façon de jouer | `tests/search.py` | Hors jeu |
| 0.25.0 | Tenue d’un autre joueur, partage, progression | `tests/social.py` | Hors jeu |
| 0.25.0 | Interface en anglais | `tests/english.py` | Hors jeu |
| 0.26.0 | Six classes de plus, rôles, points, table unique | `tests/classes.py` | Voleur niveau 60 filmé en jeu, client anglais, le 22 décembre 2026. Les autres classes hors jeu |
| 0.26.1 | Essais et retour, rangée des emplacements, pièce déposée, DPS sous le niveau, images | `tests/workshop.py`, `tests/essential.py`, `tests/dock.py`, `tests/data_check.py` | Hors jeu |
| 0.27.0 | Mage, Guerrier Armes et Fureur | `tests/mage.py`, `tests/warrior.py`, `tests/combat_check.py` | Hors jeu |
| 0.27.0 | Raid complet, règle des élixirs | `tests/ready.py` | 16 cas de WoWSims, mêmes statistiques |
| 0.27.0 | Estimation, total de la tenue portée | `tests/goals.py`, `tests/window.py`, `tests/dock.py` | Hors jeu |
| 0.27.0 | Pièce essayée avec l’enchantement de celle qu’elle remplace | `tests/goals.py` (`trials`) | 119 essais au niveau 60, 73 au niveau 39, toujours le profil mesuré |
| 0.27.0 | Paires de poisons, gain sans nouvelle pièce | `tests/workshop.py`, `tests/essential.py` (`free`), `tests/ready.py` | 14 paires à moins de 0,6 % de WoWSims |
| 0.27.0 | Paladin Vindicte, Sacré, Protection ; pièces « Plus tard » | `tests/classes.py`, `tests/progression.py`, `tests/experts.py` | Hors jeu |
| 0.27.0 | Hôtel des ventes sur la carte | `tests/goals.py` (`auction`) | Hors jeu, Auctionator simulé |
| 0.27.0 | Fiche CurseForge, envoi automatique | `tests/publish.py` | Contre un faux CurseForge ; jamais lancé sur GitHub |

La 0.18.1 harmonise les verdicts de butin lorsque la marge d’erreur recouvre zéro. Les noms longs dans Améliorer et Tenue passent sur deux lignes et conservent leurs infobulles. Le budget de calcul choisi dans Combat s’applique à Tenue. Les changements de Salve, des familiers, des Jugements et du Don d’Arthas ont été testés ensemble. Le [journal](ROADMAP.md) détaille les comparaisons avant et après intégration.

## Ce qui reste à faire

Le [rapport C3](docs/C3.md) distingue les effets vérifiés des hypothèses à mesurer. Les prochains contrôles concernent les écarts sur plusieurs cibles et les mesures en jeu.

<!-- taches:debut -->
1. **0.24.0 à 0.26.1 en jeu.** Vu sur la vidéo du 22 décembre : la fenêtre accrochée, ses textures, ses cinq pages, les infobulles natives, un essai depuis la page d’un emplacement. À voir : fermer avec Échap, le clic droit sur une pièce essayée puis sur une pièce portée, glisser une pièce sur la fenêtre, le DPS sous le niveau, les images des lieux. Prendre un niveau avec une pièce, un point de talent et une technique en attente. Rendre une quête à plusieurs récompenses. Contrôler les noms français, la place des petites fenêtres, la fluidité pendant un calcul, et le menu d’addons de la mini-carte. Noter les objets encore « absents du catalogue » avec leur identifiant. Lire la tenue d’un joueur de la même classe, proche puis lointain, et avec la fenêtre d’inspection ouverte. Partager une réponse en groupe, puis taper une commande protégée comme `/cible`. Changer la langue et recharger. Se connecter avec une des six nouvelles classes, vérifier que le rôle suit les talents et que les pièces proposées peuvent être portées.
2. **DPS sous le niveau 60, décision ouverte.** La référence ne simule que le niveau 60. Un modèle par niveau demanderait des combats réels à plusieurs niveaux pour être validé. Voir [F5](docs/F5.md).
3. **Mailles et plaques.** Une réponse positive de `C_PlayerInfo.CanUseItem` retire « Armure à vérifier ». Contrôler en jeu ce que signifie un refus avant de l’utiliser comme restriction.
4. **Essai général sur le client Forever.** Suivre [la liste de contrôle](tests/README.md#liste-de-contrôle-sur-le-client). Vérifier les infobulles natives, la lisibilité et la fluidité de Tenue avec la banque ouverte. Dans Bilan, comparer les dégâts personnels et ceux du familier au compteur Blizzard. Vérifier les valeurs protégées et les identifiants de session après deux combats rapprochés.
5. **Chasseur hybride.** L’écart atteint +2,05 % sur cinq cibles et +1,81 % sur huit. À une cible sur 45 s, il passe à +0,95 % avec le délai d’armement du Piège d’immolation et la prise en compte des derniers tirs en vol. Contrôler aussi Précision sur 45 s (−1,09 %).
6. **Chasseur mêlée.** L’écart à deux cibles est de −0,95 %. À huit, DeltaSim lance 1,565 Salve en moyenne sur 1 000 combats, contre 35 Salves sur 24 traces supplémentaires de WoWSims. Étendre cet échantillon avant de conclure sur la fréquence de la seconde Salve. Vérifier la hâte des sorts pendant la canalisation. Rejouer `python tests/multi_check.py --profile sv_melee --samples 1000 --details`.
7. **Familiers.** L’écart absolu moyen sur le DPS total des 19 familles est de 0,23 %. La contribution du Chien du Magma est à +0,21 %. Vérifier séparément les faucons en phase 1 et les attaques de zone des autres familles avec `tests/pets.py` et les actions de `tests/pet_refs.json`.
8. **Changements de pièce.** Précision sans torse donne −30,31 DPS contre −26,22. L’arme de Survie mêlée donne +6,85 contre +9,28. Pour Horion sans bijou, le test courant donne −9,87 contre −6,23. Le contrôle prolongé donne −8,46 contre −7,31. Vérifier la sensibilité à la durée et à la mana avant de modifier les effets.
9. **Paladin.** À 180 s sans améliorations de raid, les écarts restent de −1,10 % pour Horion et −0,70 % pour Vindicte. À 45 s avec améliorations, Vindicte passe de +1,38 % à +0,09 % dans le contrôle prolongé. Le [journal](ROADMAP.md) conserve les deux mesures.
10. **Voleur.** Les profils Marque de mort avec Débiter sans raid sont entre −0,5 et −0,7 %. Ils consomment un peu moins d’énergie que la référence. Mutilation pré-raid sans raid atteint +0,7 %. Rejouer `python tests/check.py 1000 13 --detail`. Avec Deathbringer et Croisé en main gauche, DeltaSim indique +3,04 ± 2,65 DPS et WoWSims −0,27 DPS sur 2 000 combats. Sur 8 000 combats Lua, le gain tombe à +0,94 ± 1,34 DPS et reste compatible avec zéro. Reproduire avec `python tests/loot_reference.py --offhand`.
11. **Régimes à faible mana.** Afficher dans l’addon qu’un combat finit sans mana et que le résultat est alors sensible, ou lisser le résultat sur de petites variations de mana.
12. **Options de l’addon sans référence.** Le Chasseur hybride avec Appel du faucon ou Tir de précision, l’hybride à deux armes et l’hybride sans arme à distance suivent des règles raisonnables mais aucun cas de référence ne les couvre. Renforts temporaires et pause non plus.
13. **[C3 · Effets encore partiels](docs/C3.md).** Sur les 59 objets initiaux, 11 ont désormais un modèle intégré et 23 sont hors rotation. [25 objets et Grand Crusader](Effets-a-verifier.csv) nécessitent encore des mesures. Chercher en priorité la fréquence par main de Grand Crusader et des armes, puis les dégâts des neuf invocations et les six mécanismes inconnus.
14. **Bonus de lieu en jeu.** Lire l’infobulle de l’objet 19120 à Hyjal et ailleurs, de jour et de nuit pour l’ensemble d’Eskhandar, et noter ce que comptent les sous-zones d’un raid.
15. **Ensuite** vient la diffusion ([conditions](docs/CURSEFORGE.md)). Plus tard, l’enregistrement local des combats de progression, les autres classes, la stabilisation (1.0).
<!-- taches:fin -->

## Reprendre le travail

Pour reproduire la livraison avec les références du dépôt, suivre le [guide de contribution](CONTRIBUTING.md). La procédure ci-dessous permet de recalculer les références avec le moteur Go.

Prérequis : Python 3 avec `lupa` (Lua 5.1 embarqué) ; pour le banc de référence, git et Go. Sous Linux, macOS ou WSL :

```bash
tools/setup_reference.sh
```

Le script reconstruit le dossier ignoré `.ref` : copie de WoWSims à la révision du catalogue, code protobuf, `.ref/bin/class_bench` et `.ref/bin/trace`. Sous Windows, suivre [tests/README.md](tests/README.md).

Boucle de travail sur un écart :

1. **Mesurer.** `python tests/combat_check.py` (48 cas Chasseur et Paladin), `python tests/check.py 1000 --strict` (28 cas Voleur), `python tests/multi_check.py`, `python tests/varied_check.py`. La variable `RS_SAMPLES` règle le nombre de combats.
2. **Localiser.** `python tests/detail.py holy_shock pre 180 1` met les techniques des deux moteurs côte à côte ; `python tests/check.py 1000 3 --detail` fait de même pour le Voleur. Comparer d’abord le nombre de lancers, puis les dégâts par lancer.
3. **Lire la référence.** Depuis `.ref/forever` : `../bin/trace holy_shock holy_shock Spent Casting` imprime un combat ligne à ligne, `TRACE_SEEDS=24` les instants des lancers sur 24 combats. Pour le Voleur : `RS_TRACE=3 go test -tags=with_db ./sim/rogue -run '^TestDeltaSimTrace$' -count=1 -v`. Les règles sont dans `sim/<classe>/*.go`, les rotations dans `ui/specs/<classe>/**/apls`, les valeurs des sorts dans `sim/core/spelldata/spells_auto_gen.go`.
4. **Corriger** la mécanique dans `DeltaSim/*.lua`, avec en commentaire le fichier de la référence qui la justifie.
5. **Vérifier** : `python tests/display.py`, `python tests/progression.py`, `python tests/ui.py --audit`, `python tests/scenarios.py`, `python tests/combat_ui.py`, `python tests/combat_effects.py`, puis les quatre mesures avec `--save`.
6. **Livrer** avec `python tools/refresh.py release`. La commande recalcule les mesures, régénère `VALIDATION.md`, ce tableau et l’archive, puis teste le ZIP. Mettre à jour ce fichier et le journal de `ROADMAP.md`.

Règles du projet :

- Aucun coefficient arbitraire pour faire passer un test. Une correction qui dégrade une moyenne parce qu’elle retire une compensation se garde, et se documente.
- La fiche de simulation n’équipe rien, n’achète rien, ne lance aucun jet et n’envoie rien dans la discussion. `tests/scenarios.py` le vérifie par balayage des sources.
- Lua 5.1 fait foi, comme dans le jeu. `--jit` change un profil du Voleur sur 28.
- Les fichiers texte sont en CRLF et `.gitattributes` désactive toute conversion. Depuis Linux, passer par `tools/eol.py` ou un éditeur qui conserve les fins de ligne ; `git diff --stat` qui annonce un fichier entier modifié signale l’erreur.
- Ne pas lancer `git stash`, changer de branche ni modifier `DeltaSim/*.lua` pendant qu’une mesure tourne : elle chargerait les fichiers d’un autre état. Pour essayer une idée pendant ce temps, copier `DeltaSim`, `tests` et `tools` ailleurs et lancer les scripts depuis la copie.

## Pièges connus

- **Rotations à court de mana.** Elles basculent entre deux régimes pour quelques points de mana, dans le modèle comme dans la référence (Paladin Horion : 556 à 591 DPS pour ± 20 points de mana au départ). Avant de conclure sur un écart de ce type, mesurer la sensibilité en décalant `p.mana` de quelques points.
- **Fichiers de résultats.** Un fichier `*_results.json` plus ancien que le moteur fausse le rapport ; les régénérer avec `--save` avant `tools/package.py`.
- **Rendu des aperçus.** Il utilise Segoe UI sous Windows. Ailleurs, lancer `tools/preview_fonts.sh` une fois. Sans police, les mises en page sont contrôlées sans être dessinées. Un test sur les données seules a laissé passer une fenêtre vide sous le niveau 60 : regarder l’image.
- **Une moyenne qui recule n’est pas une régression.** Le retard du familier (1,8 s au lieu de 0,5 s) compensait une part du chasseur trop forte ; corriger les deux a fait passer le banc des familiers de 0,30 à 0,50 % en découvrant un vrai manque. Regarder les techniques une à une avant de juger un total.
- **Qui entend un coup sans dégâts.** La pose d’un Garrot ou d’une Rupture déclenche le poison et les effets de l’arme, pas les autres objets ; la Marque de mort ne déclenche que le Totem Furie-des-vents. Pour trancher ce genre de règle, compter sur une douzaine de combats de référence ce qui suit chaque lancer quand rien d’autre ne frappe au même instant (méthode dans le journal du 20 décembre).
- **Lancers sans dégâts.** `tools/class_bench.go` n’enregistre pas le nombre de lancers d’un sort qui ne fait pas de dégâts lui-même (pièges, Consécration). Les compter avec `TRACE_SEEDS`.
