# DeltaSim • état des lieux

Ce fichier dit où en est le projet, ce qui est fait et ce qui reste à faire. Il est mis à jour à chaque livraison, en même temps que le journal de [ROADMAP.md](ROADMAP.md). Le tableau de mesures est réécrit par `python tools/status.py` à partir des fichiers de résultats.

- **Version** : 0.18.0, en développement. Rien de ce qui suit la 0.13 n’a été installé ni essayé sur le client WoW Forever.
- **Référence** : WoWSims Forever `a7ab36f9`, révision inscrite en tête de `RogueSim/Catalog.lua`.
- **Branche de travail** : `claude/hopeful-mendel-2l6p95`, PR en brouillon vers `main`.

## En bref

Les cinq étapes acceptées de la feuille de route (0.14 à 0.18) sont codées et couvertes par des tests hors jeu. L’objectif d’écart avec WoWSims est atteint pour le Voleur ; il ne l’est pas pour le Chasseur ni le Paladin, c’est le travail en cours. L’étape suivante hors moteurs est un essai sur le client, que personne n’a encore fait.

## Mesures

<!-- mesures:debut -->
| Classe | Cas à une cible | Écart absolu moyen | Maximum | Objectif | Erreur sur les changements de pièce | Plusieurs cibles | Maximum | Durée 180 ± 5 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,25 % | 0,86 % | 0,30 % | — | 0,15 % | 0,39 % | — |
| Chasseur | 35 | 0,91 % | 2,67 % | 0,50 % | 2,16 DPS | 1,47 % | 4,73 % | 1,04 % |
| Paladin | 13 | 1,06 % | 2,73 % | 0,50 % | 3,04 DPS | 0,86 % | 1,16 % | 0,89 % |

Familiers de la Maîtrise des bêtes, écart moyen sur le total : 0,30 %.

Pires cas à une cible : unsealed_wrath pre 45 s avec buffs -2,73 % ; sv_weave bis 180 s avec buffs -2,67 % ; sv_weave weapon 180 s avec buffs -2,38 % ; unsealed_wrath no_chest 180 s avec buffs -2,27 % ; sv_melee pre 45 s avec buffs -1,90 %.

Pires changements de pièce (modèle contre référence, DPS) : unsealed_wrath no_chest -35,2 contre -28,1 ; mm no_chest -31,1 contre -26,2 ; holy_shock no_chest -6,4 contre -10,7 ; sv_weave no_chest -36,4 contre -40,6.

Révision de référence : `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. 1 000 combats par cas et par moteur, hors jeu, Lua 5.1.
<!-- mesures:fin -->

Le détail, les 63 cas à plusieurs cibles et les cas défavorables sont dans [VALIDATION.md](VALIDATION.md).

## Ce qui est fait

| Étape | Fonction | Vérifié par | État |
| --- | --- | --- | --- |
| 0.14 | Identité DeltaSim, `/dsim`, anciennes commandes, sauvegardes conservées | `tests/ui.py`, `tests/migration.lua`, `tests/combat_ui.py` | Fait, hors jeu |
| 0.15 | Trois moteurs, références épinglées, comparaison par technique | `tests/check.py`, `tests/combat_check.py`, `tests/pets.py`, `tests/varied_check.py`, `tests/detail.py` | Fait, objectifs non atteints |
| 0.16 | Tenue : recherche dans les sacs et la banque ouverte | `tests/outfit.lua` par `tests/scenarios.py` | Fait, hors jeu |
| 0.17 | Boss, 1 à 8 cibles, renforts, pause, seuils | `tests/encounter.lua`, `tests/multi_check.py` | Fait ; renforts et pause sans référence |
| 0.18 | Bilan : combat réel lu après coup ou saisi, comparé à la simulation | `tests/review.lua` | Fait, hors jeu ; `C_DamageMeter` relu contre la documentation, jamais exécuté |
| 0.18 | Archive `RogueSim-0.18.0.zip` | `tools/package.py`, `tests/archive_checks.py` | Se construit et passe ses tests ; non installée |

Corrections de moteur depuis la reprise, toutes relevées dans le code ou les données de la référence, aucune par coefficient d’ajustement : voir les trois entrées du 20 décembre 2026 dans [ROADMAP.md](ROADMAP.md).

## Ce qui reste à faire

Par ordre de priorité. Chaque point donne la mesure qui le justifie et par où commencer.

<!-- taches:debut -->
1. **Essai sur le client.** Rien n’a tourné en jeu depuis la 0.13 : rendu des vues Tenue, Combat et Bilan, `C_DamageMeter` réel (dégâts du familier, identifiants de session, valeurs protégées), temps de calcul de Tenue, coût des réévaluations de rotation toutes les 0,25 s. Installer l’archive sur un client de test, suivre la liste de contrôle de `tests/README.md`.
2. **Chasseur hybride**, −1,8 à −2,7 % : environ 4 % de coups de mêlée en moins que la référence (40,5 contre 42,1 par combat) et Tir visé trop fréquent. Les Entailles lacérantes sont hors de cause : la référence remplace aussi le saignement à chaque Morsure de la mangouste. `python tests/detail.py sv_weave pre 180 1` et, depuis `.ref/forever`, `../bin/trace sv_weave default Casting`.
3. **Paladin Vindicte pré-raid**, environ −1 %, et −2,7 % sur 45 s : coups blancs 2 % trop faibles avec l’arme pré-raid (Destiny) alors qu’ils sont exacts en Phase 1 ; Sceau de piété à 44 DPS contre 50. Torse retiré −35 DPS contre −28. `python tests/detail.py unsealed_wrath pre 180 1`, puis compter les issues des coups blancs avec `../bin/trace unsealed_wrath default "Tag: 14}"`.
4. **Chasseur en mêlée**, −1,1 à −1,9 %, et −4,7 % à huit cibles ; **Précision torse retiré**, −31 DPS contre −26.
5. **Voleur, objectif atteint** (0,25 % pour 0,30 % visé). Restent : Death Mark BiS sans raid à +0,9 %, la Furie-des-vents des profils Death Mark (84 DPS contre 89), et un biais d’environ +2 DPS sur un Deathbringer en main gauche avec Croisé (+2,5 ± 1,4 contre −0,3 sur 8 000 combats).
6. **Régimes à faible mana.** Afficher dans l’addon qu’un combat finit sans mana et que le résultat est alors sensible, ou lisser le résultat sur de petites variations de mana.
7. **Multicible.** Techniques de zone des familiers ; renforts temporaires et pause n’ont pas de référence.
8. **Plus tard**, hors périmètre accepté : Guerrier et Mage (0.19), stabilisation et diffusion (1.0).
<!-- taches:fin -->

## Reprendre le travail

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
6. **Livrer** : `python tools/package.py` régénère `VALIDATION.md`, ce tableau et l’archive, et rejoue les tests sur l’archive. Mettre à jour ce fichier et le journal de `ROADMAP.md`.

Règles du projet :

- Aucun coefficient arbitraire pour faire passer un test. Une correction qui dégrade une moyenne parce qu’elle retire une compensation se garde, et se documente.
- La fiche de simulation n’équipe rien, n’achète rien, ne lance aucun jet et n’écrit pas dans le chat. `tests/scenarios.py` le vérifie par balayage des sources.
- Lua 5.1 fait foi, comme dans le jeu. `--jit` change un profil du Voleur sur 28.
- Les fichiers texte sont en CRLF et `.gitattributes` désactive toute conversion. Depuis Linux, passer par `tools/eol.py` ou un éditeur qui conserve les fins de ligne ; `git diff --stat` qui annonce un fichier entier modifié signale l’erreur.
- Ne pas lancer `git stash` ou changer de branche pendant qu’une mesure tourne : elle chargerait les fichiers d’un autre état.

## Pièges connus

- **Rotations à court de mana.** Elles basculent entre deux régimes pour quelques points de mana, dans le modèle comme dans la référence (Paladin Horion : 556 à 591 DPS pour ± 20 points de mana au départ). Avant de conclure sur un écart de ce type, mesurer la sensibilité en décalant `p.mana` de quelques points.
- **Fichiers de résultats.** Un fichier `*_results.json` plus ancien que le moteur fausse le rapport ; les régénérer avec `--save` avant `tools/package.py`.
- **Rendu des aperçus.** Il demande les polices Segoe UI de Windows ; ailleurs, `tools/package.py` contrôle les mises en page sans les dessiner.
- **Lancers sans dégâts.** `tools/class_bench.go` n’enregistre pas le nombre de lancers d’un sort qui ne fait pas de dégâts lui-même (pièges, Consécration). Les compter avec `TRACE_SEEDS`.
