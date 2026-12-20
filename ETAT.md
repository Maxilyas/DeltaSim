# DeltaSim • état des lieux

Ce fichier dit où en est le projet, ce qui est fait et ce qui reste à faire. Il est mis à jour à chaque livraison, en même temps que le journal de [ROADMAP.md](ROADMAP.md). Le tableau de mesures est réécrit par `python tools/status.py` à partir des fichiers de résultats.

- La version **0.18.0** a été installée et ses 95 fichiers ont été vérifiés. Les trois moteurs et l’interface ont été testés hors jeu. Le premier essai après redémarrage du client reste à confirmer.
- **Référence** : WoWSims Forever `a7ab36f9`, révision inscrite en tête de `RogueSim/Catalog.lua`.
- La [PR nº 1](https://github.com/Maxilyas/DeltaSim/pull/1) est intégrée à `main` depuis [fdd5cdf](https://github.com/Maxilyas/DeltaSim/commit/fdd5cdf26f996c87b7464e4b9ef1273f955238ea). Le [guide de contribution](CONTRIBUTING.md) décrit le cycle de livraison.

## En bref

Les fonctions des versions 0.14 à 0.18 sont codées. L’écart absolu moyen à une cible reste sous le seuil fixé pour chacune des trois classes. Les 21 changements de pièce testés chez le Chasseur et le Paladin donnent le même sens de variation que WoWSims. Les petits gains restent sensibles au tirage, en particulier sur les armes du Voleur. La priorité est de confronter ces résultats à des combats sur le client Forever.

## Mesures

<!-- mesures:debut -->
| Classe | Cas à une cible | Écart absolu moyen | Maximum | Objectif | Erreur sur les changements de pièce | Plusieurs cibles | Maximum | Durée 180 ± 5 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,24 % | 0,71 % | 0,30 % | — | 0,18 % | 0,47 % | — |
| Chasseur | 35 | 0,41 % | 1,57 % | 0,50 % | 1,76 DPS | 0,96 % | 3,37 % | 0,45 % |
| Paladin | 13 | 0,48 % | 1,53 % | 0,50 % | 0,99 DPS | 0,30 % | 0,58 % | 0,53 % |

Familiers de la Maîtrise des bêtes, écart moyen sur le total : 0,50 %.

Pires cas à une cible : sv_weave pre 45 s avec buffs +1,57 % ; unsealed_wrath bis 180 s avec buffs +1,53 % ; holy_shock pre 45 s avec buffs +1,22 % ; sv_melee weapon 180 s avec buffs -0,88 % ; holy_shock pre 180 s sans buffs -0,84 %.

Pires changements de pièce (modèle contre référence, DPS) : mm no_chest -29,9 contre -26,2 ; sv_melee weapon +6,1 contre +9,3 ; sv_weave no_trinket -18,0 contre -15,2 ; bm no_trinket -12,9 contre -10,1.

Révision de référence : `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. 1 000 combats par cas et par moteur, hors jeu, Lua 5.1.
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
| 0.18 | `DeltaSim.zip` et copie versionnée `RogueSim-0.18.0.zip` | `python tools/refresh.py release` | Tests du ZIP et du retour arrière hors jeu |

Corrections de moteur depuis la reprise, toutes relevées dans le code, les données ou les journaux de la référence, aucune par coefficient d’ajustement : voir les entrées du 20 décembre 2026 dans [ROADMAP.md](ROADMAP.md). Les deux dernières portent le Chasseur hybride et mêlée (déplacements, file d’attente des sorts), la rotation du Paladin Vindicte, puis les coups sans dégâts du Voleur et les ticks critiques des objets.

## Ce qui reste à faire

[Répartition entre Claude et Codex](COLLABORATION.md) · [F1, Chasseur](COLLABORATION.md#f1) · [C1, butin](COLLABORATION.md#c1)

Par ordre de priorité. Chaque point donne la mesure qui le justifie et par où commencer.

<!-- taches:debut -->
1. **Essai sur le client.** Suivre [la liste de contrôle](tests/README.md#liste-de-contrôle-sur-le-client). Vérifier Tenue avec une banque réelle, le seuil de confort pendant 200 combats et les vues Combat et Bilan. Comparer les dégâts personnels et du familier au compteur Blizzard après un combat. Tester la lecture des valeurs protégées et les identifiants de session. Le Chasseur hybride réévalue ses priorités toutes les 150 à 350 ms de combat simulé. Le rendu Windows raccourcit trois libellés dans Améliorer, dont Forceful Rugged Armor Kit. Vérifier la lisibilité et le détail au survol dans le client.
2. **Chasseur mêlée à plusieurs cibles**, −1,1 % à deux cibles, −3,4 % à huit. Sur 24 traces à huit cibles, la référence lance 35 Salves et pose 48 pièges explosifs. Le modèle lance une seule Salve par combat en moyenne. Examiner [les décisions autour de 30 secondes](COLLABORATION.md#f1) et rejouer `python tests/multi_check.py --profile sv_melee --samples 1000 --details`.
3. **Familiers.** Familles sans Griffe à −1,5 % sur la part du familier (0,8 % d’attaques en moins, 0,6 % de dégâts par attaque en moins), Chien du Magma à −5 % (Souffle de lave 18 % trop faible par lancer). Maîtrise des bêtes en Phase 1 à −0,8 % : les faucons y font 9 % de moins que la référence. `python tests/pets.py`, puis comparer `Actions` de `tests/pet_refs.json`.
4. **Combats courts.** Hybride 45 s à +1,6 %, Horion 45 s à +1,2 %. Deux causes relevées et non portées : le Piège d’immolation s’arme en 0,8 à 1,6 s dans la référence (un tick de trop sur 45 s chez nous), et un tir encore en vol à la fin du combat n’y compte pas (0,3 s de trajet).
5. **Chasseur mêlée à une cible**, −0,4 à −0,9 % : 14,6 Morsures de la mangouste contre 15,2 et 13,1 Coupures d’ailes contre 12,3, donc une répartition du mana légèrement différente ; changement d’arme +6,1 DPS contre +9,3.
6. **Vindicte en Phase 1**, +1,5 % : avec cet équipement le Jugement d’autorité est 7 % trop fort par lancer (58 DPS contre 54 pour autant de lancers) et le Sceau d’autorité 2 % ; les six autres cas sont dans ±0,4 %. Chercher un effet d’objet de l’ensemble Phase 1 plutôt que la rotation. **Précision torse retiré**, −30 DPS contre −26. **Hybride à cinq et huit cibles**, +2 %.
7. **Voleur.** Les profils Marque de mort avec Débiter sans raid sont entre −0,5 et −0,7 %. Ils consomment un peu moins d’énergie que la référence. Mutilation pré-raid sans raid atteint +0,7 %. Rejouer `python tests/check.py 1000 13 --detail`. Avec Deathbringer et Croisé en main gauche, DeltaSim indique +3,04 ± 2,65 DPS et WoWSims −0,27 DPS sur 2 000 combats. Sur 8 000 combats Lua, le gain tombe à +0,94 ± 1,34 DPS et reste compatible avec zéro. Reproduire avec `python tests/loot_reference.py --offhand`.
8. **Régimes à faible mana.** Afficher dans l’addon qu’un combat finit sans mana et que le résultat est alors sensible, ou lisser le résultat sur de petites variations de mana.
9. **Options de l’addon sans référence.** Le Chasseur hybride avec Appel du faucon ou Tir de précision, l’hybride à deux armes et l’hybride sans arme à distance suivent des règles raisonnables mais aucun cas de référence ne les couvre. Renforts temporaires et pause non plus.
10. **Effets incomplets.** Le [catalogue des avertissements du Voleur](Effets-a-verifier.csv) recense 59 objets et un enchantement, Grand Crusader. Identifier d’abord ceux qui faussent une décision de butin. Vérifier les fréquences et les conditions de déclenchement dans la référence avant de lever les avertissements.
11. **Plus tard** viennent le Guerrier et le Mage (0.19), puis la stabilisation et la diffusion (1.0).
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
3. **Lire la référence.** Depuis `.ref/forever` : `../bin/trace holy_shock holy_shock Spent Casting` imprime un combat ligne à ligne, `TRACE_SEEDS=24` les instants des lancers sur 24 combats. Pour le Voleur : `RS_TRACE=3 go test -tags=with_db ./sim/rogue -run '^TestRogueSimTrace$' -count=1 -v`. Les règles sont dans `sim/<classe>/*.go`, les rotations dans `ui/specs/<classe>/**/apls`, les valeurs des sorts dans `sim/core/spelldata/spells_auto_gen.go`.
4. **Corriger** la mécanique dans `RogueSim/*.lua`, avec en commentaire le fichier de la référence qui la justifie.
5. **Vérifier** : `python tests/ui.py --audit`, `python tests/scenarios.py`, `python tests/combat_ui.py`, `python tests/combat_effects.py`, puis les quatre mesures avec `--save`.
6. **Livrer** avec `python tools/refresh.py release`. La commande recalcule les mesures, régénère `VALIDATION.md`, ce tableau et l’archive, puis teste le ZIP. Mettre à jour ce fichier et le journal de `ROADMAP.md`.

Règles du projet :

- Aucun coefficient arbitraire pour faire passer un test. Une correction qui dégrade une moyenne parce qu’elle retire une compensation se garde, et se documente.
- La fiche de simulation n’équipe rien, n’achète rien, ne lance aucun jet et n’écrit pas dans le chat. `tests/scenarios.py` le vérifie par balayage des sources.
- Lua 5.1 fait foi, comme dans le jeu. `--jit` change un profil du Voleur sur 28.
- Les fichiers texte sont en CRLF et `.gitattributes` désactive toute conversion. Depuis Linux, passer par `tools/eol.py` ou un éditeur qui conserve les fins de ligne ; `git diff --stat` qui annonce un fichier entier modifié signale l’erreur.
- Ne pas lancer `git stash`, changer de branche ni modifier `RogueSim/*.lua` pendant qu’une mesure tourne : elle chargerait les fichiers d’un autre état. Pour essayer une idée pendant ce temps, copier `RogueSim`, `tests` et `tools` ailleurs et lancer les scripts depuis la copie.

## Pièges connus

- **Rotations à court de mana.** Elles basculent entre deux régimes pour quelques points de mana, dans le modèle comme dans la référence (Paladin Horion : 556 à 591 DPS pour ± 20 points de mana au départ). Avant de conclure sur un écart de ce type, mesurer la sensibilité en décalant `p.mana` de quelques points.
- **Fichiers de résultats.** Un fichier `*_results.json` plus ancien que le moteur fausse le rapport ; les régénérer avec `--save` avant `tools/package.py`.
- **Rendu des aperçus.** Il demande les polices Segoe UI de Windows ; ailleurs, `tools/package.py` contrôle les mises en page sans les dessiner.
- **Une moyenne qui recule n’est pas une régression.** Le retard du familier (1,8 s au lieu de 0,5 s) compensait une part du chasseur trop forte ; corriger les deux a fait passer le banc des familiers de 0,30 à 0,50 % en découvrant un vrai manque. Regarder les techniques une à une avant de juger un total.
- **Qui entend un coup sans dégâts.** La pose d’un Garrot ou d’une Rupture déclenche le poison et les effets de l’arme, pas les autres objets ; la Marque de mort ne déclenche que le Totem Furie-des-vents. Pour trancher ce genre de règle, compter sur une douzaine de combats de référence ce qui suit chaque lancer quand rien d’autre ne frappe au même instant (méthode dans le journal du 20 décembre).
- **Lancers sans dégâts.** `tools/class_bench.go` n’enregistre pas le nombre de lancers d’un sort qui ne fait pas de dégâts lui-même (pièges, Consécration). Les compter avec `TRACE_SEEDS`.
