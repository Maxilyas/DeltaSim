# DeltaSim · Travail en parallèle

**Intégration 0.18.2.** F1, F2, F3, C1 et C2 sont fusionnées dans `main`. Les résultats de [C3](#c3) sont dans le [rapport 0.18.2](docs/C3.md). Les fiches terminées ci-dessous conservent les hypothèses et mesures de départ. Pour les résultats après fusion, consulter [le bilan](ETAT.md), [le journal](ROADMAP.md) et [les mesures détaillées](VALIDATION.md).

La base de comparaison est [v0.18.0](https://github.com/Maxilyas/DeltaSim/tree/v0.18.0) avec [WoWSims Forever a7ab36f9](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527). Partir du dernier `main` qui contient aussi le test ciblé. [Mesures](VALIDATION.md) · [Limites connues](ETAT.md) · [Installation](CONTRIBUTING.md).

## Cycle 0.19 à 0.21

| Mission | Responsable | État |
| --- | --- | --- |
| Vues Essentiel | Codex, puis Claude | [PR 10](https://github.com/Maxilyas/DeltaSim/pull/10) · remplacées en 0.24.0 |
| F4 · Affichage, contextes, verdict | Claude | [PR 11](https://github.com/Maxilyas/DeltaSim/pull/11) · [Rapport](docs/F4.md) |
| F5 · Voleur du niveau 1 au 59 | Claude | [PR 12](https://github.com/Maxilyas/DeltaSim/pull/12) · [Rapport](docs/F5.md) |
| F6 · Chasseur et Paladin | Claude | [PR 13](https://github.com/Maxilyas/DeltaSim/pull/13) · [Rapport](docs/F6.md) |
| Fenêtre de progression, objets de leveling, 0.19.0 | Claude | [PR 14](https://github.com/Maxilyas/DeltaSim/pull/14) |
| Récompenses de quête, 0.20.0 | Claude | [PR 15](https://github.com/Maxilyas/DeltaSim/pull/15) · [Rapport](docs/QUETES.md) |
| Pièces à porter, 0.21.0 | Claude | [PR 16](https://github.com/Maxilyas/DeltaSim/pull/16) · [Rapport](docs/RAPPELS.md) |
| Premier retour en jeu, 0.21.1 et 0.21.2 | Claude | [PR 17](https://github.com/Maxilyas/DeltaSim/pull/17) · [Rapport](docs/QUETES.md) |
| Refonte graphique, 0.22.0 à 0.24.0 | Claude | [Fenêtre](docs/FENETRE.md), [Atelier](docs/ATELIER.md), [Objectifs](docs/OBJECTIFS.md), [Moteur](docs/MOTEUR.md) |

Depuis le 21 décembre 2026, Claude a repris l’ensemble des responsabilités. [Le relais](docs/RELAIS.md) garde le point de départ et les critères.

## Tableau des tâches 0.18.2

| Ordre | Responsable | Mission | État |
| --- | --- | --- | --- |
| 0 | Codex | C0 · Rejouer un seul profil multicible et protéger le rapport complet | Livré et testé |
| 1 | Claude | [F1 · Chasseur Survie mêlée, Salve et pièges](#f1) | [Fusionnée · PR 2](https://github.com/Maxilyas/DeltaSim/pull/2) |
| 1 | Codex | [C1 · Petits gains, équipement et infobulles](#c1) | [Fusionnée · PR 3](https://github.com/Maxilyas/DeltaSim/pull/3) · [Rapport](docs/C1.md) |
| 2 | Claude | [F2 · Familiers, priorité au Chien du Magma](#f2) | [Fusionnée · PR 4](https://github.com/Maxilyas/DeltaSim/pull/4) |
| 2 | Codex | [C2 · Lisibilité et réactivité en jeu](#c2) | [Fusionnée · PR 6](https://github.com/Maxilyas/DeltaSim/pull/6) · [Rapport](docs/C2.md) |
| 3 | Claude | [F3 · Paladin Vindicte en phase 1](#f3) | [Fusionnée · PR 5](https://github.com/Maxilyas/DeltaSim/pull/5) |
| 3 | Codex | [C3 · Effets incomplets et décisions de butin](#c3) | [PR 8](https://github.com/Maxilyas/DeltaSim/pull/8) · [60 cas examinés, 26 encore partiels](docs/C3.md) |
| À chaque fusion | Codex | [Intégration et validation](#integration) | 0.18.2 · contrôles hors jeu |

Ce tableau donne l’ordre proposé. Les [demandes de fusion ouvertes](https://github.com/Maxilyas/DeltaSim/pulls) et les [branches](https://github.com/Maxilyas/DeltaSim/branches) indiquent le travail en cours. Avant de commencer, vérifier les PR déjà fusionnées et les éventuels travaux en cours pour le même identifiant. Les deux assistants échangent par les commits et les PR. Chacun intervient quand une session lui est confiée.

## Relais pour Claude

Les trois missions F sont intégrées. Repartir du dernier `main` pour tout nouveau travail. Les écarts encore ouverts figurent dans [ETAT.md](ETAT.md). La correction partagée du Don d’Arthas proposée dans F2 a été vérifiée sur les deux classes à mana. Le test figure dans `tests/combat_effects.py`.

## Démarrer

1. Dans son espace de travail, vérifier `git status -sb`, récupérer `origin/main` et créer une branche dédiée à la tâche. Garder les modifications locales existantes sur leur branche. Si l’environnement a déjà fourni une branche, la conserver et mettre l’identifiant dans le titre de la PR.
2. Lire la fiche et reproduire le problème avant toute correction. Depuis la racine, `python -m pip install lupa Pillow` dans un environnement virtuel suffit pour les tests à partir des données versionnées.
3. Une tâche par PR. Publier la branche et ouvrir une PR en brouillon vers `main` si l’environnement le permet. Sinon, transmettre la branche et le SHA du commit. Ne pas attendre la fin d’un chantier indépendant pour partager une mesure utile.
4. Si une correction implique un fichier commun, indiquer dans la PR le fichier, la fonction, la preuve et le changement requis. Coordonner la modification avec l’autre branche avant de la faire. En particulier, `Engine.lua`, `ManaEngine.lua`, `Profiles.lua` et `ManaProfiles.lua` concernent plusieurs profils.
5. Pour limiter les conflits, laisser à l’intégration les fichiers de mesures générés, les catalogues générés, `ETAT.md`, `ROADMAP.md`, `VALIDATION.md`, ce tableau, la version, le cache et le ZIP. Les tests de diagnostic ci-dessous s’utilisent sans `--save`. Ajouter les tests de régression dans un fichier dédié à la tâche si nécessaire.

<a id="f1"></a>
## F1 · Claude · Chasseur Survie mêlée

**Branche suggérée** `claude/f1-chasseur-multicible` · **Périmètre** `DeltaSim/HunterCombat.lua` et tests ciblés du Chasseur.

Reproduire la configuration pré-raid avec buffs, 180 secondes, graine 12345. Cette commande conserve le témoin à une cible et rejoue les six configurations en lecture seule.

```sh
python tests/multi_check.py --profile sv_melee --samples 1000 --details
```

| Cibles | DeltaSim | WoWSims | Écart |
| ---: | ---: | ---: | ---: |
| 1 | 601,2 | 603,4 | −0,36 % |
| 2 | 600,0 | 606,9 | −1,14 % |
| 3 | 614,8 | 620,5 | −0,92 % |
| 4 | 626,2 | 632,6 | −1,01 % |
| 5 | 651,4 | 662,8 | −1,72 % |
| 8 | 707,0 | 731,6 | −3,37 % |

**Enquête.** À huit cibles, Salve (`1279715`) contribue à 55,76 contre 85,04 DPS. Le Piège explosif (`14317`) donne 95,02 contre 94,31 DPS. L’écart de Salve excède l’écart total. Examiner les priorités, la mana, le début et la fin de canalisation et les attaques décalées. Les compteurs de lancers Go peuvent valoir zéro pour un sort qui délègue ses dégâts.

**Première vérification de Codex.** Sur 24 traces Go à huit cibles, 35 lancements de Salve (`14295`) et 48 poses de Piège explosif (`14317`). Le tirage 1 donne deux pièges à 12,10 et 30,59 s et une seule Salve au départ. Le tirage 2 donne deux pièges à 10,79 et 28,79 s et une deuxième Salve à 30,27 s. Examiner le choix d’action autour de 30 s, notamment la disponibilité de la mana. Distinguer les lancements de Salve de ses impulsions (`1279715`) et les poses du piège de leurs déclenchements (`Tag: 1`). Les tirages des deux moteurs ne sont pas synchronisés.

Si les sources Go sont nécessaires, utiliser le banc décrit dans [tests/README.md](tests/README.md). Depuis la racine sous Linux ou WSL, les commandes suivantes préparent le banc puis montrent les sorts lancés sur plusieurs tirages.

```sh
bash tools/setup_reference.sh
(
  cd .ref/forever || exit 1
  export TRACE_TARGETS=8 TRACE_SEEDS=24
  ../bin/trace sv_melee melee 'Casting {SpellID: 14295}'
  ../bin/trace sv_melee melee 'Casting {SpellID: 14317}'
)
```

**Livrable.** Une cause documentée par une trace ou une règle de WoWSims, un test reproductible et le tableau avant/après des six cas. Viser moins de 2 % d’écart absolu à huit cibles et vérifier le comportement à deux cibles, où le gain par rapport à une cible a le signe opposé. Rejouer `python tests/multi_check.py --profile sv_weave --samples 1000` et `python tests/scenarios.py`. Signaler toute dégradation. Si la cause reste incertaine, livrer les observations et le test qui isole le problème. Éviter les coefficients correctifs et les exceptions spécifiques à un profil de référence.

<a id="c1"></a>
## C1 · Codex · Petits gains et infobulles

**Branche suggérée** `codex/c1-verdict-butin` · **Périmètre** `DeltaSim/Auto.lua`, `Insights.lua`, `Loot.lua`, `Guide.lua` et tests d’infobulles.

- Vérifier le même remplacement dans le sac, la banque ouverte, le butin et Améliorer. Partir de la même fiche et du même enchantement par emplacement. Garder les deux mains distinctes.
- Harmoniser les mentions « Estimation », « Calcul partiel », « Écart incertain » et « DPS identique ». Garder le vert et le rouge du montant. Si la marge inclut zéro, rendre l’incertitude explicite. Préserver le mode EP et la comparaison native de WoW.
- Couvrir un gain, une perte, l’égalité exacte, la limite de l’intervalle et un effet incomplet. Vérifier que le survol reste réactif et que le passage en combat suspend les calculs.
- Contrôler `python tests/ui.py --audit`, `python tests/combat_ui.py` et `python tests/loot_reference.py --offhand`. Le témoin Deathbringer avec Croisé en main gauche donne +0,94 ± 1,34 DPS sur 8 000 combats. Cette mesure sert à reproduire le cas, sans imposer une valeur à l’interface.

<a id="f2"></a>
## F2 · Claude · Familiers

**Branche suggérée** `claude/f2-familiers` · **Périmètre** fonctions du familier dans `DeltaSim/HunterCombat.lua` et tests ciblés. Repartir du `main` contenant F1 pour éviter de modifier simultanément le même fichier.

Comparer la part du familier et le total sur les 19 familles. Commencer par le Chien du Magma, dont la contribution est inférieure d’environ 5,1 % à la référence. Décomposer Souffle de lave, attaques automatiques et dépenses de focalisation. Utiliser les actions de `tests/pet_refs.json` et les témoins avec et sans Griffe.

**Livrable.** Tableau avant/après des 19 familles, test du mécanisme corrigé et contrôle du DPS du maître. Sous Bash, lancer `RS_SAMPLES=500 python tests/pets.py` puis `RS_ONLY=bm RS_SAMPLES=1000 python tests/combat_check.py`. Ne pas ajuster ensemble les dégâts de tous les familiers pour corriger une seule famille.

<a id="c2"></a>
## C2 · Codex · Interface et client Forever

**Branche suggérée** `codex/c2-interface` · **Périmètre** `DeltaSim/Guide.lua`, `Outfit.lua`, `Review.lua` et rendus dans `tests/`.

Vérifier les trois libellés raccourcis dans Améliorer, notamment Forceful Rugged Armor Kit. Rendre l’intitulé complet accessible au survol. Mesurer la durée de Tenue avec un inventaire chargé et la réactivité pendant une série de 200 combats. Rejouer `python tests/scenarios.py` et sous Windows `python tests/ui.py --audit --render`. Pour Bilan, distinguer les observations du client simulé des vérifications sur un client réel. Documenter les contrôles encore impossibles sans session de jeu, notamment les dégâts du familier et les valeurs protégées.

<a id="f3"></a>
## F3 · Claude · Paladin Vindicte

**Branche suggérée** `claude/f3-vindicte` · **Périmètre** `DeltaSim/PaladinCombat.lua` et tests ciblés.

Reproduire le profil de phase 1 à +1,53 % avec `python tests/detail.py unsealed_wrath bis 180 1 1000`. Comparer au témoin `pre` à +0,34 %. Isoler les changements d’équipement et les dégâts par frappe de Jugement d’autorité et de Sceau d’autorité. Si la cause vient d’un effet partagé, joindre sa preuve à la PR pour coordination avec C3.

**Livrable.** Cas minimal, explication du mécanisme et comparaison des 13 cas Paladin. Sous Bash, exécuter `RS_ONLY=unsealed_wrath RS_SAMPLES=1000 python tests/combat_check.py` et la même commande avec `RS_ONLY=holy_shock`. Vérifier les changements d’arme, de torse et de bijou.

<a id="c3"></a>
## C3 · Codex · Effets incomplets

**Branche** `codex/c3-effets` · **Périmètre** `Effets-a-verifier.csv` en lecture, définitions manuelles, générateurs et tests d’effets.

**Résultat.** 11 modèles intégrés, 23 effets hors rotation du Voleur, 10 objets et Grand Crusader sans fréquence, 9 invocations à mesurer et 6 inconnues. Le [rapport C3](docs/C3.md) donne les identifiants, les mesures et la méthode de reprise.

**Mission initiale.** Trier les 59 objets et l’enchantement Grand Crusader selon leur effet potentiel sur le classement. Sélectionner une première famille documentée, comparer un objet avec et sans l’effet et tester sa condition de déclenchement. Garder un avertissement si les données sont insuffisantes. Vérifier les trois classes, les ensembles et les doubles emplacements avec `python tests/ui.py --audit` et `python tests/combat_effects.py`. Publier la liste des cas résolus et des inconnues.

<a id="integration"></a>
## Intégration · Codex

Relire la PR, récupérer la révision testée et vérifier les changements des deux côtés avant de les réunir. Examiner les écarts par profil, les signes des changements de pièce et les résultats des tests. La base donne 0,24 % pour le Voleur, 0,41 % pour le Chasseur et 0,48 % pour le Paladin à une cible. Les objectifs de travail sont respectivement 0,30 %, 0,50 % et 0,50 %. Une moyenne peut masquer une régression locale.

Pour une livraison, suivre [CONTRIBUTING.md](CONTRIBUTING.md), incrémenter la version si le code livré change, régénérer les mesures et contrôler le ZIP. Actualiser le tableau, le journal et les limites connues. Conserver le tag `v0.18.0` comme point de comparaison.

## Passation à copier dans chaque PR

```text
[Identifiant] Résumé de la modification
Commit de départ et branche
Cas reproduit et preuve de la cause
Fichiers modifiés et dépendances avec l’autre branche
Commandes exécutées, taille des échantillons, résultats avant/après
Régressions éventuelles, limites et prochaine vérification
```
