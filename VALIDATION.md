# DeltaSim 0.49.1 • Comparaisons avec WoWSims Forever

DeltaSim rejoue dans le jeu les règles de [WoWSims Forever](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb), le simulateur de la communauté, à la révision `e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb`. Ce rapport compare les deux moteurs sur les mêmes personnages et les mêmes combats. Il est écrit par `tools/package.py` à partir des fichiers de résultats de `tests/`. Tout est joué hors jeu, sous Lua 5.1 : aucune de ces valeurs n’est une mesure sur le client.

## En bref

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,12 % | 0,30 % | 14 | 0,15 % |
| Chasseur | 35 | 0,21 % | 0,50 % | 25 | 0,23 % |
| Paladin | 14 | 0,24 % | 0,50 % | 10 | 0,34 % |
| Mage | 72 | 0,18 % | 0,50 % | 30 | 0,17 % |
| Prêtre Ombre | 35 | 0,13 % | 0,50 % | 5 | 0,04 % |
| Prêtre Châtiment | 35 | 0,12 % | 0,50 % | 5 | 0,16 % |
| Chaman Élémentaire | 28 | 0,10 % | 0,50 % | 10 | 0,13 % |
| Druide Équilibre | 23 | 0,12 % | 0,50 % | 5 | 0,08 % |
| Démoniste | 75 | 0,14 % | 0,50 % | 25 | 0,14 % |
| Chaman Amélioration | 28 | 0,13 % | 0,30 % | 20 | 0,11 % |
| Druide Chat | 50 | 0,07 % | 0,30 % | 20 | 0,06 % |
| Guerrier | 46 | 0,14 % | 0,50 % | 15 | 0,11 % |

Les objectifs de travail à une cible sont atteints, avec peu de marge. Une moyenne ne garantit pas un verdict : les cas défavorables, les écarts entre pièces et les combats à plusieurs cibles comptent autant.

**Comment lire ces nombres.**

- Un écart est celui de DeltaSim, en part du résultat de WoWSims.
- DeltaSim joue 1 000 combats par cas. WoWSims aussi, sauf pour le Guerrier (5 000) et les classes qui lancent des sorts (4 000 à 10 000). Le Chaman Amélioration et le Druide Chat en ont 3 000, contre 4 000 à 10 000. Le hasard seul explique 0,1 à 0,4 % d’écart.
- Chaque cas a sa propre graine, tirée de son nom. Une seule pour tous ferait bouger tous les écarts ensemble ([pourquoi](docs/MOTEUR.md#écart-avec-wowsims)).
- « Pré-raid » et « Phase 1 » sont les tenues que publie WoWSims. « Buffs » : les améliorations d’un raid.
- Les règles de chaque classe, et ce qui n’est pas expliqué : [Voleur, Chasseur, Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md), [Guerrier](docs/GUERRIER.md), [Mage](docs/MAGE.md), [Prêtre Ombre](docs/PRETRE.md), [Prêtre Châtiment](docs/PRETRE.md#le-châtiment), [Chaman Élémentaire](docs/CHAMAN.md), [Druide Équilibre](docs/DRUIDE.md), [Démoniste](docs/DEMONISTE.md), [Chaman Amélioration](docs/CHAMAN.md#le-chaman-amélioration), [Druide Chat](docs/DRUIDE.md#le-chat).

### Les cas les moins bons

À une cible, pour le Chasseur, le Paladin et le Guerrier :

| Rotation | Équipement | Durée | Buffs | Écart |
| --- | --- | ---: | --- | ---: |
| Survie mêlée | Pré-raid | 45 s | Oui | +0,56 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Oui | +0,53 % |
| Horion sacré | Pré-raid | 45 s | Oui | +0,50 % |
| Horion sacré | Bijou retiré | 180 s | Oui | +0,48 % |
| Armes | Pré-raid | 45 s | Non | -0,47 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | -0,44 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Non | -0,43 % |
| Précision | Arme remplacée | 180 s | Oui | +0,42 % |

Quand une seule pièce change :

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Armes | Arme remplacée | +10,85 | +13,95 | -3,10 |
| Survie mêlée | Torse retiré | -27,56 | -29,56 | +2,00 |
| Fureur, arme à deux mains | Arme remplacée | +19,40 | +20,96 | -1,56 |
| Armes | Torse retiré | -43,44 | -41,93 | -1,51 |
| Précision | Arme remplacée | +19,55 | +18,12 | +1,43 |

### Durée variable

Les mêmes 95 cas avec une durée tirée à ± 5 secondes, comme l’addon le fait par défaut (`tests/varied_check.py`).

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les changements de pièce | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,23 % | 0,44 % | 0,84 DPS | 1,64 DPS |
| Paladin | 14 | 0,19 % | 0,60 % | 1,09 DPS | 1,74 DPS |
| Guerrier | 46 | 0,15 % | 0,53 % | 1,07 DPS | 3,38 DPS |

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat, 1 à 4 pour le Voleur. Le gain est l’écart avec le cas à une cible du même moteur. WoWSims n’a ni renforts temporaires ni pause : ces deux réglages n’ont aucune référence.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
| Voleur | 14 | 0,15 % | 0,36 % | 1,19 DPS |
| Chasseur | 25 | 0,23 % | 0,57 % | 1,24 DPS |
| Paladin | 10 | 0,34 % | 0,68 % | 1,25 DPS |
| Guerrier | 15 | 0,11 % | 0,31 % | 2,31 DPS |

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mutilate · Pré-raid | 1 | 1069,03 | 1068,94 | +0,01 % | +0,00 | +0,00 |
| Mutilate · Pré-raid | 2 | 1073,17 | 1070,88 | +0,21 % | +4,13 | +1,94 |
| Mutilate · Pré-raid | 4 | 1081,45 | 1080,03 | +0,13 % | +12,42 | +11,09 |
| Combat SS · Pré-raid | 1 | 1018,97 | 1017,62 | +0,13 % | +0,00 | +0,00 |
| Combat SS · Pré-raid | 2 | 1160,92 | 1159,76 | +0,10 % | +141,95 | +142,14 |
| Combat SS · Pré-raid | 4 | 1168,46 | 1167,06 | +0,12 % | +149,48 | +149,44 |
| Backstab · Pré-raid | 1 | 956,22 | 957,74 | -0,16 % | +0,00 | +0,00 |
| Backstab · Pré-raid | 2 | 1080,53 | 1080,72 | -0,02 % | +124,31 | +122,98 |
| Backstab · Pré-raid | 4 | 1088,70 | 1090,62 | -0,18 % | +132,47 | +132,88 |
| Death Mark · Pré-raid | 1 | 1162,38 | 1164,61 | -0,19 % | +0,00 | +0,00 |
| Death Mark · Pré-raid | 2 | 1165,60 | 1169,82 | -0,36 % | +3,22 | +5,21 |
| Death Mark · Pré-raid | 4 | 1172,02 | 1175,20 | -0,27 % | +9,64 | +10,59 |
| Combat Venom · Pré-raid | 1 | 1044,90 | 1048,36 | -0,33 % | +0,00 | +0,00 |
| Combat Venom · Pré-raid | 2 | 1180,09 | 1181,68 | -0,13 % | +135,20 | +133,31 |
| Combat Venom · Pré-raid | 4 | 1187,54 | 1188,26 | -0,06 % | +142,64 | +139,90 |
| Hemo Seal Fate · Pré-raid | 1 | 1103,63 | 1103,79 | -0,01 % | +0,00 | +0,00 |
| Hemo Seal Fate · Pré-raid | 2 | 1107,16 | 1108,92 | -0,16 % | +3,54 | +5,12 |
| Hemo Seal Fate · Pré-raid | 4 | 1114,25 | 1115,42 | -0,10 % | +10,62 | +11,62 |
| Death Mark + SnD · Pré-raid | 1 | 1163,48 | 1161,77 | +0,15 % | +0,00 | +0,00 |
| Death Mark + SnD · Pré-raid | 2 | 1166,86 | 1165,67 | +0,10 % | +3,37 | +3,90 |
| Death Mark + SnD · Pré-raid | 4 | 1173,60 | 1172,41 | +0,10 % | +10,12 | +10,64 |
| Précision | 1 | 644,05 | 642,74 | +0,20 % | +0,00 | +0,00 |
| Précision | 2 | 674,24 | 673,37 | +0,13 % | +30,19 | +30,64 |
| Précision | 3 | 710,07 | 711,09 | -0,14 % | +66,02 | +68,35 |
| Précision | 4 | 719,42 | 721,79 | -0,33 % | +75,37 | +79,05 |
| Précision | 5 | 735,75 | 737,43 | -0,23 % | +91,70 | +94,69 |
| Précision | 8 | 784,91 | 787,47 | -0,32 % | +140,86 | +144,73 |
| Maîtrise des bêtes | 1 | 705,79 | 708,95 | -0,45 % | +0,00 | +0,00 |
| Maîtrise des bêtes | 2 | 719,46 | 723,57 | -0,57 % | +13,67 | +14,62 |
| Maîtrise des bêtes | 3 | 753,88 | 754,69 | -0,11 % | +48,09 | +45,74 |
| Maîtrise des bêtes | 4 | 757,72 | 761,67 | -0,52 % | +51,93 | +52,72 |
| Maîtrise des bêtes | 5 | 773,19 | 776,09 | -0,37 % | +67,40 | +67,14 |
| Maîtrise des bêtes | 8 | 819,57 | 821,85 | -0,28 % | +113,79 | +112,90 |
| Survie distance | 1 | 528,27 | 527,37 | +0,17 % | +0,00 | +0,00 |
| Survie distance | 2 | 553,68 | 553,51 | +0,03 % | +25,41 | +26,14 |
| Survie distance | 3 | 589,48 | 587,37 | +0,36 % | +61,21 | +60,00 |
| Survie distance | 4 | 606,74 | 605,97 | +0,13 % | +78,47 | +78,59 |
| Survie distance | 5 | 624,54 | 622,93 | +0,26 % | +96,27 | +95,56 |
| Survie distance | 8 | 678,26 | 676,72 | +0,23 % | +149,99 | +149,35 |
| Survie mêlée | 1 | 604,49 | 604,63 | -0,02 % | +0,00 | +0,00 |
| Survie mêlée | 2 | 605,76 | 607,65 | -0,31 % | +1,26 | +3,02 |
| Survie mêlée | 3 | 619,61 | 619,56 | +0,01 % | +15,12 | +14,93 |
| Survie mêlée | 4 | 631,42 | 631,18 | +0,04 % | +26,93 | +26,56 |
| Survie mêlée | 5 | 663,23 | 664,13 | -0,14 % | +58,74 | +59,50 |
| Survie mêlée | 8 | 729,91 | 729,45 | +0,06 % | +125,42 | +124,83 |
| Survie hybride | 1 | 628,97 | 627,83 | +0,18 % | +0,00 | +0,00 |
| Survie hybride | 2 | 668,09 | 666,70 | +0,21 % | +39,13 | +38,87 |
| Survie hybride | 3 | 714,82 | 712,46 | +0,33 % | +85,86 | +84,62 |
| Survie hybride | 4 | 729,28 | 725,23 | +0,56 % | +100,31 | +97,39 |
| Survie hybride | 5 | 767,76 | 767,44 | +0,04 % | +138,79 | +139,61 |
| Survie hybride | 8 | 865,09 | 864,20 | +0,10 % | +236,13 | +236,36 |
| Vindicte | 1 | 636,33 | 633,61 | +0,43 % | +0,00 | +0,00 |
| Vindicte | 2 | 669,25 | 665,62 | +0,55 % | +32,92 | +32,01 |
| Vindicte | 3 | 702,24 | 698,67 | +0,51 % | +65,91 | +65,06 |
| Vindicte | 4 | 735,25 | 730,31 | +0,68 % | +98,92 | +96,71 |
| Vindicte | 5 | 742,63 | 740,40 | +0,30 % | +106,30 | +106,79 |
| Vindicte | 8 | 764,51 | 760,12 | +0,58 % | +128,18 | +126,51 |
| Horion sacré | 1 | 568,95 | 568,49 | +0,08 % | +0,00 | +0,00 |
| Horion sacré | 2 | 600,73 | 600,99 | -0,04 % | +31,78 | +32,50 |
| Horion sacré | 3 | 632,49 | 634,11 | -0,25 % | +63,54 | +65,61 |
| Horion sacré | 4 | 664,29 | 665,28 | -0,15 % | +95,34 | +96,79 |
| Horion sacré | 5 | 670,44 | 668,96 | +0,22 % | +101,49 | +100,46 |
| Horion sacré | 8 | 688,84 | 689,44 | -0,09 % | +119,89 | +120,95 |
| Fureur, deux armes | 1 | 841,89 | 842,83 | -0,11 % | +0,00 | +0,00 |
| Fureur, deux armes | 2 | 1032,90 | 1031,95 | +0,09 % | +191,01 | +189,12 |
| Fureur, deux armes | 3 | 1127,18 | 1127,71 | -0,05 % | +285,29 | +284,88 |
| Fureur, deux armes | 4 | 1215,63 | 1218,15 | -0,21 % | +373,74 | +375,32 |
| Fureur, deux armes | 5 | 1215,63 | 1217,22 | -0,13 % | +373,74 | +374,39 |
| Fureur, deux armes | 8 | 1215,63 | 1217,94 | -0,19 % | +373,74 | +375,11 |
| Fureur, arme à deux mains | 1 | 834,28 | 831,21 | +0,37 % | +0,00 | +0,00 |
| Fureur, arme à deux mains | 2 | 991,12 | 988,01 | +0,31 % | +156,84 | +156,80 |
| Fureur, arme à deux mains | 3 | 1082,14 | 1081,19 | +0,09 % | +247,86 | +249,98 |
| Fureur, arme à deux mains | 4 | 1187,25 | 1185,75 | +0,13 % | +352,98 | +354,54 |
| Fureur, arme à deux mains | 5 | 1187,25 | 1186,36 | +0,08 % | +352,98 | +355,15 |
| Fureur, arme à deux mains | 8 | 1187,25 | 1186,81 | +0,04 % | +352,98 | +355,60 |
| Armes | 1 | 902,72 | 906,23 | -0,39 % | +0,00 | +0,00 |
| Armes | 2 | 1084,14 | 1084,58 | -0,04 % | +181,42 | +178,35 |
| Armes | 3 | 1174,72 | 1173,98 | +0,06 % | +272,00 | +267,75 |
| Armes | 4 | 1260,03 | 1257,68 | +0,19 % | +357,31 | +351,45 |
| Armes | 5 | 1260,03 | 1259,94 | +0,01 % | +357,31 | +353,71 |
| Armes | 8 | 1260,03 | 1260,12 | -0,01 % | +357,31 | +353,89 |

## Chasseur, Paladin et Guerrier

Avec les moteurs [Chasseur](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/hunter), [Paladin](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/paladin) et [Guerrier](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/warrior) et leurs rotations d’origine. Un humain de niveau 60 face à une cible de niveau 63, 3 731 d’armure, affaiblie par le raid, sans consommables. Durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les changements de pièce |
| --- | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,21 % | 0,56 % | 0,76 DPS |
| Paladin | 14 | 0,24 % | 0,50 % | 0,50 DPS |
| Guerrier | 46 | 0,14 % | 0,53 % | 0,90 DPS |

Les caractéristiques avant le combat sont les mêmes dans les 95 cas.

### Une pièce changée

La tenue pré-raid avec buffs, sur 180 secondes. Une seule pièce change, et garde l’enchantement de celle qu’elle remplace. Les deux moteurs donnent le même sens dans **40 cas sur 40**.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Arme remplacée | +19,55 | +18,12 | +1,43 |
| Précision | Bijou retiré | -10,60 | -10,93 | +0,33 |
| Précision | Torse retiré | -28,86 | -27,90 | -0,97 |
| Maîtrise des bêtes | Arme remplacée | +19,63 | +19,03 | +0,59 |
| Maîtrise des bêtes | Bijou retiré | -9,93 | -10,18 | +0,25 |
| Maîtrise des bêtes | Torse retiré | -40,26 | -40,02 | -0,23 |
| Survie distance | Arme remplacée | +20,97 | +22,00 | -1,03 |
| Survie distance | Bijou retiré | -10,04 | -9,67 | -0,37 |
| Survie distance | Torse retiré | -32,16 | -32,00 | -0,16 |
| Survie mêlée | Arme remplacée | +6,72 | +7,49 | -0,76 |
| Survie mêlée | Bijou retiré | -14,65 | -15,79 | +1,14 |
| Survie mêlée | Torse retiré | -27,56 | -29,56 | +2,00 |
| Survie hybride | Arme remplacée | +9,96 | +10,41 | -0,44 |
| Survie hybride | Bijou retiré | -15,56 | -15,83 | +0,27 |
| Survie hybride | Torse retiré | -39,06 | -37,70 | -1,36 |
| Vindicte | Arme remplacée | +20,68 | +21,76 | -1,08 |
| Vindicte | Bijou retiré | -13,34 | -13,70 | +0,36 |
| Vindicte | Torse retiré | -31,74 | -31,95 | +0,21 |
| Horion sacré | Arme remplacée | +21,25 | +22,12 | -0,87 |
| Horion sacré | Bijou retiré | -7,80 | -8,17 | +0,37 |
| Horion sacré | Torse retiré | -19,07 | -18,98 | -0,09 |
| Fureur, deux armes | Arme remplacée | +24,87 | +26,29 | -1,43 |
| Fureur, deux armes | Arme gauche remplacée | +11,25 | +10,46 | +0,79 |
| Fureur, deux armes | Bijou retiré | -21,20 | -21,69 | +0,49 |
| Fureur, deux armes | Torse retiré | -50,05 | -49,14 | -0,91 |
| Fureur, deux armes | Anneau remplacé | +9,83 | +8,82 | +1,00 |
| Fureur, deux armes | Bottes remplacées | +7,55 | +6,21 | +1,35 |
| Fureur, deux armes | Enchantement d’arme retiré | -36,57 | -36,29 | -0,29 |
| Fureur, arme à deux mains | Arme remplacée | +19,40 | +20,96 | -1,56 |
| Fureur, arme à deux mains | Bijou retiré | -18,68 | -20,04 | +1,36 |
| Fureur, arme à deux mains | Torse retiré | -43,47 | -43,49 | +0,02 |
| Fureur, arme à deux mains | Anneau remplacé | +7,14 | +7,71 | -0,57 |
| Fureur, arme à deux mains | Bottes remplacées | -1,50 | -1,47 | -0,04 |
| Fureur, arme à deux mains | Enchantement d’arme retiré | -36,79 | -36,89 | +0,10 |
| Armes | Arme remplacée | +10,85 | +13,95 | -3,10 |
| Armes | Bijou retiré | -18,78 | -18,47 | -0,31 |
| Armes | Torse retiré | -43,44 | -41,93 | -1,51 |
| Armes | Anneau remplacé | +7,18 | +7,32 | -0,14 |
| Armes | Bottes remplacées | -2,63 | -1,75 | -0,87 |
| Armes | Enchantement d’arme retiré | -38,44 | -37,21 | -1,23 |

### Chaque combat

| Rotation | Équipement | Durée | Buffs | DPS DeltaSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Précision | Pré-raid | 180 s | Non | 507,38 | 506,06 | +0,26 % |
| Précision | Pré-raid | 180 s | Oui | 644,07 | 642,74 | +0,21 % |
| Précision | Phase 1 | 180 s | Oui | 783,62 | 786,11 | -0,32 % |
| Précision | Pré-raid | 45 s | Oui | 907,13 | 906,11 | +0,11 % |
| Précision | Arme remplacée | 180 s | Oui | 663,62 | 660,86 | +0,42 % |
| Précision | Bijou retiré | 180 s | Oui | 633,47 | 631,81 | +0,26 % |
| Précision | Torse retiré | 180 s | Oui | 615,20 | 614,84 | +0,06 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Non | 577,11 | 577,99 | -0,15 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Oui | 706,23 | 708,95 | -0,38 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | 845,92 | 847,92 | -0,24 % |
| Maîtrise des bêtes | Pré-raid | 45 s | Oui | 929,71 | 932,90 | -0,34 % |
| Maîtrise des bêtes | Arme remplacée | 180 s | Oui | 725,86 | 727,98 | -0,29 % |
| Maîtrise des bêtes | Bijou retiré | 180 s | Oui | 696,30 | 698,77 | -0,35 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | 665,97 | 668,93 | -0,44 % |
| Survie distance | Pré-raid | 180 s | Non | 403,47 | 403,43 | +0,01 % |
| Survie distance | Pré-raid | 180 s | Oui | 527,27 | 527,37 | -0,02 % |
| Survie distance | Phase 1 | 180 s | Oui | 657,58 | 657,68 | -0,02 % |
| Survie distance | Pré-raid | 45 s | Oui | 740,94 | 742,82 | -0,25 % |
| Survie distance | Arme remplacée | 180 s | Oui | 548,24 | 549,37 | -0,21 % |
| Survie distance | Bijou retiré | 180 s | Oui | 517,23 | 517,70 | -0,09 % |
| Survie distance | Torse retiré | 180 s | Oui | 495,11 | 495,37 | -0,05 % |
| Survie mêlée | Pré-raid | 180 s | Non | 430,43 | 431,46 | -0,24 % |
| Survie mêlée | Pré-raid | 180 s | Oui | 603,41 | 604,63 | -0,20 % |
| Survie mêlée | Phase 1 | 180 s | Oui | 701,27 | 702,13 | -0,12 % |
| Survie mêlée | Pré-raid | 45 s | Oui | 869,09 | 864,23 | +0,56 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | 610,13 | 612,12 | -0,32 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | 588,76 | 588,84 | -0,01 % |
| Survie mêlée | Torse retiré | 180 s | Oui | 575,84 | 575,07 | +0,13 % |
| Survie hybride | Pré-raid | 180 s | Non | 420,46 | 419,94 | +0,12 % |
| Survie hybride | Pré-raid | 180 s | Oui | 627,25 | 627,83 | -0,09 % |
| Survie hybride | Phase 1 | 180 s | Oui | 793,73 | 796,02 | -0,29 % |
| Survie hybride | Pré-raid | 45 s | Oui | 913,04 | 912,16 | +0,10 % |
| Survie hybride | Arme remplacée | 180 s | Oui | 637,22 | 638,24 | -0,16 % |
| Survie hybride | Bijou retiré | 180 s | Oui | 611,69 | 612,00 | -0,05 % |
| Survie hybride | Torse retiré | 180 s | Oui | 588,20 | 590,13 | -0,33 % |
| Vindicte | Pré-raid | 180 s | Non | 392,20 | 392,04 | +0,04 % |
| Vindicte | Pré-raid | 180 s | Oui | 633,04 | 633,61 | -0,09 % |
| Vindicte | Phase 1 | 180 s | Oui | 724,49 | 724,55 | -0,01 % |
| Vindicte | Pré-raid | 45 s | Oui | 761,10 | 758,82 | +0,30 % |
| Vindicte | Arme remplacée | 180 s | Oui | 653,71 | 655,37 | -0,25 % |
| Vindicte | Bijou retiré | 180 s | Oui | 619,70 | 619,91 | -0,03 % |
| Vindicte | Torse retiré | 180 s | Oui | 601,30 | 601,66 | -0,06 % |
| Horion sacré | Pré-raid | 180 s | Non | 365,18 | 365,65 | -0,13 % |
| Horion sacré | Pré-raid | 180 s | Oui | 570,81 | 568,49 | +0,41 % |
| Horion sacré | Phase 1 | 180 s | Oui | 686,24 | 683,84 | +0,35 % |
| Horion sacré | Pré-raid | 45 s | Oui | 695,61 | 692,17 | +0,50 % |
| Horion sacré | Arme remplacée | 180 s | Oui | 592,07 | 590,62 | +0,25 % |
| Horion sacré | Bijou retiré | 180 s | Oui | 563,01 | 560,32 | +0,48 % |
| Horion sacré | Torse retiré | 180 s | Oui | 551,75 | 549,51 | +0,41 % |
| Fureur, deux armes | Pré-raid | 180 s | Non | 531,52 | 532,02 | -0,09 % |
| Fureur, deux armes | Pré-raid | 180 s | Oui | 841,60 | 842,83 | -0,15 % |
| Fureur, deux armes | Phase 1 | 180 s | Non | 644,04 | 644,15 | -0,02 % |
| Fureur, deux armes | Phase 1 | 180 s | Oui | 1011,97 | 1012,82 | -0,08 % |
| Fureur, deux armes | Pré-raid | 45 s | Non | 586,93 | 588,11 | -0,20 % |
| Fureur, deux armes | Pré-raid | 45 s | Oui | 916,58 | 914,48 | +0,23 % |
| Fureur, deux armes | Phase 1 | 45 s | Non | 694,18 | 693,96 | +0,03 % |
| Fureur, deux armes | Phase 1 | 45 s | Oui | 1076,31 | 1075,87 | +0,04 % |
| Fureur, deux armes | Pré-raid | 300 s | Oui | 839,56 | 840,13 | -0,07 % |
| Fureur, deux armes | Arme remplacée | 180 s | Oui | 866,47 | 869,13 | -0,31 % |
| Fureur, deux armes | Arme gauche remplacée | 180 s | Oui | 852,85 | 853,29 | -0,05 % |
| Fureur, deux armes | Bijou retiré | 180 s | Oui | 820,40 | 821,14 | -0,09 % |
| Fureur, deux armes | Torse retiré | 180 s | Oui | 791,55 | 793,69 | -0,27 % |
| Fureur, deux armes | Anneau remplacé | 180 s | Oui | 851,43 | 851,66 | -0,03 % |
| Fureur, deux armes | Bottes remplacées | 180 s | Oui | 849,16 | 849,04 | +0,01 % |
| Fureur, deux armes | Enchantement d’arme retiré | 180 s | Oui | 805,03 | 806,55 | -0,19 % |
| Fureur, arme à deux mains | Pré-raid | 180 s | Non | 448,61 | 447,69 | +0,21 % |
| Fureur, arme à deux mains | Pré-raid | 180 s | Oui | 830,72 | 831,21 | -0,06 % |
| Fureur, arme à deux mains | Phase 1 | 180 s | Non | 517,25 | 515,20 | +0,40 % |
| Fureur, arme à deux mains | Phase 1 | 180 s | Oui | 945,45 | 947,26 | -0,19 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Non | 479,91 | 482,00 | -0,43 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Oui | 885,60 | 880,94 | +0,53 % |
| Fureur, arme à deux mains | Phase 1 | 45 s | Non | 558,97 | 559,08 | -0,02 % |
| Fureur, arme à deux mains | Phase 1 | 45 s | Oui | 1006,09 | 1005,76 | +0,03 % |
| Fureur, arme à deux mains | Pré-raid | 300 s | Oui | 830,06 | 830,14 | -0,01 % |
| Fureur, arme à deux mains | Arme remplacée | 180 s | Oui | 850,12 | 852,17 | -0,24 % |
| Fureur, arme à deux mains | Bijou retiré | 180 s | Oui | 812,04 | 811,17 | +0,11 % |
| Fureur, arme à deux mains | Torse retiré | 180 s | Oui | 787,24 | 787,72 | -0,06 % |
| Fureur, arme à deux mains | Anneau remplacé | 180 s | Oui | 837,86 | 838,92 | -0,13 % |
| Fureur, arme à deux mains | Bottes remplacées | 180 s | Oui | 829,21 | 829,74 | -0,06 % |
| Fureur, arme à deux mains | Enchantement d’arme retiré | 180 s | Oui | 793,93 | 794,32 | -0,05 % |
| Armes | Pré-raid | 180 s | Non | 537,38 | 537,87 | -0,09 % |
| Armes | Pré-raid | 180 s | Oui | 906,54 | 906,23 | +0,03 % |
| Armes | Phase 1 | 180 s | Non | 615,28 | 615,58 | -0,05 % |
| Armes | Phase 1 | 180 s | Oui | 1028,52 | 1029,04 | -0,05 % |
| Armes | Pré-raid | 45 s | Non | 541,02 | 543,60 | -0,47 % |
| Armes | Pré-raid | 45 s | Oui | 889,20 | 889,22 | -0,00 % |
| Armes | Phase 1 | 45 s | Non | 621,56 | 622,47 | -0,15 % |
| Armes | Phase 1 | 45 s | Oui | 1003,55 | 1004,46 | -0,09 % |
| Armes | Pré-raid | 300 s | Oui | 901,79 | 904,52 | -0,30 % |
| Armes | Arme remplacée | 180 s | Oui | 917,39 | 920,18 | -0,30 % |
| Armes | Bijou retiré | 180 s | Oui | 887,75 | 887,76 | -0,00 % |
| Armes | Torse retiré | 180 s | Oui | 863,10 | 864,30 | -0,14 % |
| Armes | Anneau remplacé | 180 s | Oui | 913,72 | 913,55 | +0,02 % |
| Armes | Bottes remplacées | 180 s | Oui | 903,91 | 904,47 | -0,06 % |
| Armes | Enchantement d’arme retiré | 180 s | Oui | 868,10 | 869,02 | -0,11 % |

### Les familiers du Chasseur

Maîtrise des bêtes pré-raid avec buffs, 180 secondes, 500 combats par moteur et par famille. Les deux colonnes de DPS mesurent le familier seul, sans les faucons : 0,31 % d’écart en moyenne. Le total compte le Chasseur, le familier et les faucons.

| Famille | DPS du familier DeltaSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
| Araignée | 164,89 | 164,09 | +0,49 % | -0,09 % |
| Charognard | 189,99 | 190,52 | -0,28 % | -0,21 % |
| Chauve-souris | 162,16 | 162,63 | -0,28 % | +0,13 % |
| Chien du Magma | 204,51 | 203,67 | +0,41 % | +0,16 % |
| Crabe | 181,12 | 181,72 | -0,33 % | +0,11 % |
| Crocilisque | 152,00 | 152,36 | -0,24 % | -0,03 % |
| Félin | 209,27 | 210,93 | -0,79 % | -0,30 % |
| Gorille | 155,54 | 155,29 | +0,16 % | +0,27 % |
| Haut-trotteur | 150,87 | 151,96 | -0,72 % | -0,22 % |
| Hyène | 152,41 | 152,36 | +0,03 % | +0,08 % |
| Loup | 161,80 | 160,25 | +0,97 % | +0,23 % |
| Oiseau de proie | 202,81 | 203,46 | -0,32 % | -0,13 % |
| Ours | 174,24 | 174,52 | -0,16 % | +0,02 % |
| Raptor | 208,99 | 208,98 | +0,01 % | -0,33 % |
| Renard | 155,93 | 155,91 | +0,01 % | +0,28 % |
| Sanglier | 138,01 | 137,55 | +0,34 % | -0,20 % |
| Scorpide | 176,81 | 176,82 | -0,01 % | +0,33 % |
| Serpent des vents | 197,40 | 197,82 | -0,21 % | -0,37 % |
| Tortue | 137,60 | 137,69 | -0,07 % | +0,35 % |

## Les classes qui lancent des sorts

Pour chacune : la tenue d’avant les raids et celle de raid, seul, en raid ou avec tous les consommables de sa page, 45, 180 et 300 secondes. Les changements remplacent une ou plusieurs pièces de la première tenue. Les deux bijoux d’un même temps de recharge partent ici dans l’ordre de leurs emplacements, comme dans WoWSims.

## Mage

Avec le [moteur du Mage](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/mage) et ses listes de priorités : six spécialisations, six peuples.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Toutes** | 0,18 % | 0,55 % | 0,70 DPS | 3,05 DPS | 0,17 % | 0,20 % |
| Arcanes | 0,15 % | 0,27 % | 0,90 DPS | 2,18 DPS | 0,07 % | 0,19 % |
| Arcanes et Feu | 0,17 % | 0,31 % | — | — | 0,32 % | 0,14 % |
| Feu | 0,14 % | 0,26 % | 0,91 DPS | 2,29 DPS | 0,18 % | 0,18 % |
| Givrefeu | 0,16 % | 0,36 % | 0,62 DPS | 0,98 DPS | 0,09 % | 0,18 % |
| Givre | 0,12 % | 0,21 % | 0,60 DPS | 3,05 DPS | 0,17 % | 0,16 % |
| Givre, économe en mana | 0,32 % | 0,55 % | — | — | 0,21 % | 0,33 % |

## Prêtre Ombre

Avec le [moteur du Prêtre](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/priest) et la seule liste que publie WoWSims, celle de l’Ombre : ses six peuples. Ses talents et ses choix de jeu, changés un par un, sont dans `tests/priest.py`.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ombre | 0,13 % | 0,40 % | 0,49 DPS | 6,32 DPS | 0,04 % | 0,12 % |

## Prêtre Châtiment

WoWSims a publié des talents et une tenue pour lui jusqu’au 26 novembre 2026, jamais de liste de priorités. Celle d’ici ([`tools/kept/smite.siml`](tools/kept/smite.siml)) a été cherchée dans son moteur, et les deux moteurs la jouent. Ses talents et ses choix de jeu, changés un par un, sont dans `tests/smite.py`.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Châtiment | 0,12 % | 0,55 % | 0,27 DPS | 2,67 DPS | 0,16 % | 0,13 % |

## Chaman Élémentaire

Avec le [moteur du Chaman](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/shaman) et la [liste de priorités](https://github.com/wowsims/forever/blob/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/ui/specs/shaman/elemental/defaults.siml) de sa page : ses deux jeux de talents, ses cinq peuples.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Toutes** | 0,10 % | 0,28 % | 0,30 DPS | 1,89 DPS | 0,13 % | 0,10 % |
| Totem de vague de mana | 0,08 % | 0,28 % | 0,33 DPS | 1,89 DPS | 0,15 % | 0,11 % |
| Focalisation chamanique | 0,12 % | 0,24 % | 0,15 DPS | 0,46 DPS | 0,11 % | 0,09 % |

## Druide Équilibre

Avec le [moteur du Druide](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/druid) et la liste de priorités de la page Équilibre : ses quatre peuples. Ses talents et ses habitudes, changés un par un : 36 cas, 0,08 % d’écart moyen.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Équilibre | 0,12 % | 0,49 % | 0,49 DPS | 1,09 DPS | 0,08 % | 0,12 % |

## Démoniste

Avec le [moteur du Démoniste](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/warlock) et les listes de priorités de sa page : cinq façons de jouer, cinq peuples. Un changement remplace aussi un démon, ou la malédiction.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Toutes** | 0,14 % | 0,51 % | 0,50 DPS | 3,62 DPS | 0,14 % | 0,13 % |
| Affliction, Wrack | 0,09 % | 0,31 % | 0,27 DPS | 0,73 DPS | 0,10 % | 0,09 % |
| Affliction et Destruction | 0,12 % | 0,35 % | 0,51 DPS | 1,78 DPS | 0,16 % | 0,12 % |
| Démonologie, Feu | 0,12 % | 0,19 % | 0,24 DPS | 0,71 DPS | 0,15 % | 0,10 % |
| Démonologie, Ombre | 0,21 % | 0,51 % | 0,87 DPS | 3,62 DPS | 0,10 % | 0,20 % |
| Destruction | 0,16 % | 0,34 % | 0,74 DPS | 1,70 DPS | 0,17 % | 0,16 % |

## Chaman Amélioration

Avec la liste de priorités de sa page, sans le second jeu d’armes qu’elle garde de côté. 3 000 combats de DeltaSim par cas, 5 000 à 10 000 de WoWSims. Ses règles et ses limites : [Chaman Amélioration](docs/CHAMAN.md#le-chaman-amélioration).

| | Cas | Écart absolu moyen | Maximum | Erreur sur ce que rapporte le changement |
| --- | ---: | ---: | ---: | ---: |
| Une cible : tenues, durées, avec et sans raid, peuples, une pièce changée | 28 | 0,13 % | 0,51 % | 0,42 DPS |
| Durée tirée à ± 5 s | 28 | 0,13 % | 0,45 % | — |
| Une à huit cibles | 24 | 0,13 % | 0,57 % | — |
| Armes, bijoux, enchantements, huiles et ensembles, un par un | 44 | 0,10 % | 0,28 % | 1,09 DPS |
| Façon de jouer, groupe et adversaire, un changement à la fois | 35 | 0,10 % | 0,23 % | 1,25 DPS |
| Talents, un par un | 31 | 0,11 % | 0,20 % | 0,87 DPS |

## Druide Chat

Avec la seule liste de priorités de sa page, qui suit les talents, l’idole et la durée du combat, pour ses deux jeux de talents. 3 000 combats de DeltaSim par cas, 4 000 de WoWSims. Ses règles et ses limites : [Druide Chat](docs/DRUIDE.md#le-chat).

| Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0,07 % | 0,31 % | 0,29 DPS | 0,88 DPS | 0,06 % | 0,06 % |

| Cas | Combat | Durée | DeltaSim | WoWSims | Écart |
| --- | --- | ---: | ---: | ---: | ---: |
| Chat, tenue de sa page | Seul | 180 s | 566,57 | 566,22 | +0,06 % |
| Chat, tenue de sa page | Seul | 45 s | 612,96 | 612,62 | +0,06 % |
| Chat, tenue de sa page | Seul | 300 s | 555,18 | 555,04 | +0,03 % |
| Chat, tenue de sa page | En raid | 180 s | 846,52 | 847,06 | -0,06 % |
| Chat, tenue de sa page | En raid | 45 s | 838,86 | 839,67 | -0,10 % |
| Chat, tenue de sa page | En raid | 300 s | 847,09 | 846,63 | +0,05 % |
| Chat, tenue de sa page | En raid, tout préparé | 180 s | 982,05 | 981,99 | +0,01 % |
| Chat, tenue de sa page | En raid, tout préparé | 45 s | 992,42 | 989,31 | +0,31 % |
| Chat, tenue de sa page | En raid, tout préparé | 300 s | 977,97 | 977,88 | +0,01 % |
| Chat, autre bâton | En raid | 180 s | 816,98 | 817,41 | -0,05 % |
| Chat, arme rapide | En raid | 180 s | 863,10 | 863,18 | -0,01 % |
| Chat, arme à une main | En raid | 180 s | 809,05 | 809,04 | +0,00 % |
| Chat, Manual Crowd Pummeler | En raid | 180 s | 794,89 | 795,44 | -0,07 % |
| Chat, sans arme | En raid | 180 s | 683,74 | 683,68 | +0,01 % |
| Chat, bijou retiré | En raid | 180 s | 834,74 | 834,93 | -0,02 % |
| Chat, torse retiré | En raid | 180 s | 801,16 | 801,39 | -0,03 % |
| Chat, anneau remplacé | En raid | 180 s | 841,30 | 841,34 | -0,01 % |
| Chat, Wolfshead Helm | En raid | 180 s | 823,05 | 823,46 | -0,05 % |
| Chat, enchantement d’arme retiré | En raid | 180 s | 827,03 | 827,57 | -0,07 % |
| Chat, Idol of Ferocity | En raid | 180 s | 836,19 | 836,50 | -0,04 % |
| Chat, Idol of the Dream | En raid | 180 s | 846,52 | 847,06 | -0,06 % |
| Chat, Howling Idol | En raid | 180 s | 837,24 | 838,40 | -0,14 % |
| Chat, Idol of Primal Attraction | En raid | 180 s | 853,23 | 852,92 | +0,04 % |
| Chat, Idol of Shifting Tides | En raid | 180 s | 833,49 | 834,31 | -0,10 % |
| Chat, sans idole | En raid | 180 s | 830,67 | 830,98 | -0,04 % |
| Chat et ours, tenue de sa page | Seul | 180 s | 433,48 | 433,85 | -0,09 % |
| Chat et ours, tenue de sa page | Seul | 45 s | 459,84 | 459,16 | +0,15 % |
| Chat et ours, tenue de sa page | Seul | 300 s | 429,58 | 429,82 | -0,06 % |
| Chat et ours, tenue de sa page | En raid | 180 s | 682,20 | 681,61 | +0,09 % |
| Chat et ours, tenue de sa page | En raid | 45 s | 671,00 | 671,12 | -0,02 % |
| Chat et ours, tenue de sa page | En raid | 300 s | 682,51 | 682,78 | -0,04 % |
| Chat et ours, tenue de sa page | En raid, tout préparé | 180 s | 801,50 | 801,17 | +0,04 % |
| Chat et ours, tenue de sa page | En raid, tout préparé | 45 s | 801,83 | 799,96 | +0,23 % |
| Chat et ours, tenue de sa page | En raid, tout préparé | 300 s | 798,85 | 798,74 | +0,01 % |
| Chat et ours, autre bâton | En raid | 180 s | 658,20 | 657,39 | +0,12 % |
| Chat et ours, arme rapide | En raid | 180 s | 697,05 | 696,61 | +0,06 % |
| Chat et ours, arme à une main | En raid | 180 s | 650,69 | 650,32 | +0,06 % |
| Chat et ours, Manual Crowd Pummeler | En raid | 180 s | 638,14 | 638,18 | -0,01 % |
| Chat et ours, sans arme | En raid | 180 s | 544,06 | 543,62 | +0,08 % |
| Chat et ours, bijou retiré | En raid | 180 s | 682,20 | 681,61 | +0,09 % |
| Chat et ours, torse retiré | En raid | 180 s | 657,73 | 657,22 | +0,08 % |
| Chat et ours, anneau remplacé | En raid | 180 s | 677,38 | 677,67 | -0,04 % |
| Chat et ours, Wolfshead Helm | En raid | 180 s | 671,09 | 670,46 | +0,09 % |
| Chat et ours, enchantement d’arme retiré | En raid | 180 s | 665,57 | 664,98 | +0,09 % |
| Chat et ours, Idol of Ferocity | En raid | 180 s | 682,20 | 681,61 | +0,09 % |
| Chat et ours, Idol of the Dream | En raid | 180 s | 681,68 | 680,40 | +0,19 % |
| Chat et ours, Howling Idol | En raid | 180 s | 671,01 | 670,87 | +0,02 % |
| Chat et ours, Idol of Primal Attraction | En raid | 180 s | 668,97 | 668,65 | +0,05 % |
| Chat et ours, Idol of Shifting Tides | En raid | 180 s | 665,43 | 664,90 | +0,08 % |
| Chat et ours, sans idole | En raid | 180 s | 664,22 | 663,96 | +0,04 % |

## Voleur

Avec le [moteur du Voleur](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/rogue) et sa [rotation par défaut](https://github.com/wowsims/forever/blob/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/ui/specs/rogue/dps/apls/default.apl.json). Sur 28 profils, l’écart absolu moyen est de **0,12 %**, le maximum de **0,35 %** et l’écart signé moyen de -0,04 %.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Mutilate · Pré-raid | 675,76 | 677,22 | +0,22 % | 1068,94 | 1068,35 | -0,06 % |
| Mutilate · BiS | 743,78 | 743,45 | -0,04 % | 1152,45 | 1153,35 | +0,08 % |
| Combat SS · Pré-raid | 592,02 | 592,72 | +0,12 % | 1017,62 | 1016,80 | -0,08 % |
| Combat SS · BiS | 716,73 | 716,72 | -0,00 % | 1189,75 | 1189,70 | -0,00 % |
| Backstab · Pré-raid | 598,26 | 597,30 | -0,16 % | 957,74 | 958,34 | +0,06 % |
| Backstab · BiS | 685,44 | 684,30 | -0,17 % | 1086,15 | 1086,77 | +0,06 % |
| Death Mark · Pré-raid | 705,27 | 705,81 | +0,08 % | 1164,61 | 1163,56 | -0,09 % |
| Death Mark · BiS | 796,58 | 796,19 | -0,05 % | 1284,57 | 1281,24 | -0,26 % |
| Combat Venom · Pré-raid | 625,12 | 624,26 | -0,14 % | 1048,36 | 1045,61 | -0,26 % |
| Combat Venom · BiS | 760,79 | 760,80 | +0,00 % | 1226,49 | 1229,58 | +0,25 % |
| Hemo Seal Fate · Pré-raid | 657,92 | 658,99 | +0,16 % | 1103,79 | 1104,76 | +0,09 % |
| Hemo Seal Fate · BiS | 732,47 | 732,06 | -0,06 % | 1205,72 | 1205,21 | -0,04 % |
| Death Mark + SnD · Pré-raid | 694,29 | 693,05 | -0,18 % | 1161,77 | 1159,76 | -0,17 % |
| Death Mark + SnD · BiS | 784,16 | 782,80 | -0,17 % | 1277,44 | 1272,94 | -0,35 % |

- Voleur humain de niveau 60, de dos face à une cible de niveau 63, 3 731 d’armure, 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas, et les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil. La série « raid » ajoute les améliorations, les consommables et deux pierres à aiguiser.
- Les douze premiers profils suivent les [ensembles publiés](https://github.com/wowsims/forever/blob/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage, et ont été jouées dans les deux moteurs.
- Onze caractéristiques sont vérifiées sur chaque profil, à 0,00001 près.

### Une pièce ou un ensemble à la fois

Toutes ces séries partent du profil Combat pré-raid en conditions de raid.

**Butin**, 2 000 combats par moteur. Les armes sans Croisé sont des témoins : l’addon garde toujours l’enchantement porté. L’écart le plus grand entre les deux gains est de 2,67 DPS. Sur Deathbringer avec Croisé en main gauche, la référence elle-même n’est précise qu’à 2,46 DPS près.

| Configuration | DPS WoWSims | DPS DeltaSim | Gain WoWSims | Gain DeltaSim et marge |
|---|---:|---:|---:|---:|
| Combat SS pré-raid | 1016,83 | 1017,77 | +0,00 | +0,00 ± 0,00 |
| Deathbringer en main droite | 1029,94 | 1030,64 | +13,11 | +12,87 ± 0,99 |
| Deathbringer en main gauche | 1008,13 | 1006,40 | -8,70 | -11,37 ± 1,29 |
| Deathbringer avec Croisé en main droite | 1052,92 | 1052,74 | +36,09 | +34,97 ± 0,96 |
| Deathbringer avec Croisé en main gauche | 1018,64 | 1018,36 | +1,81 | +0,59 ± 1,29 |
| Band of Fallen Ambition en anneau 1 | 1025,38 | 1024,38 | +8,55 | +6,61 ± 0,37 |
| Band of Fallen Ambition en anneau 2 | 1029,09 | 1028,23 | +12,26 | +10,46 ± 0,31 |

**Combats courts et effets**, 1 000 combats. Les quatre premières lignes durent 180, 45, 15 et 30 secondes. L’écart absolu moyen est de 0,20 %, le maximum de 0,56 %.

| Configuration | DeltaSim | WoWSims | Écart |
|---|---:|---:|---:|
| Raid | 1016,69 | 1017,62 | -0,09 % |
| Donjon | 1293,11 | 1300,44 | -0,56 % |
| Trash | 1525,51 | 1528,82 | -0,22 % |
| Burst | 1315,19 | 1321,62 | -0,49 % |
| Fiery Weapon | 1009,51 | 1010,84 | -0,13 % |
| Felstriker | 1009,10 | 1010,02 | -0,09 % |
| Slayer's Crest | 1043,80 | 1043,89 | -0,01 % |
| Earthstrike | 1021,33 | 1021,44 | -0,01 % |
| Renataki | 1000,55 | 1001,77 | -0,12 % |
| Darkmantle + Devilsaur | 1014,70 | 1017,76 | -0,30 % |
| Deathbringer + Felstriker | 1041,81 | 1045,64 | -0,37 % |
| Thunderfury | 1027,80 | 1028,07 | -0,03 % |

**Ensembles**, 1 000 combats. Deux pièces de Devilsaur donnent 2 % de toucher, quatre de Darkmantle rendent [20 points d’énergie](https://github.com/wowsims/forever/blob/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/common/forever/items_sets.go#L530-L581), six ajoutent 40 de puissance d’attaque.

| Pièces portées | Toucher | PA | Regains d’énergie DeltaSim | WoWSims | DPS DeltaSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
| 1 Devilsaur / 3 Darkmantle | 12,30 % | 1199 | 0,00 | 0,00 | 935,42 | 940,02 |
| 2 Devilsaur / 3 Darkmantle | 14,30 % | 1238 | 0,00 | 0,00 | 972,47 | 974,01 |
| 2 Devilsaur / 4 Darkmantle | 14,30 % | 1265 | 7,07 | 6,99 | 1016,69 | 1017,62 |
| 2 Devilsaur / 5 Darkmantle | 14,80 % | 1258 | 7,13 | 7,05 | 1007,02 | 1008,00 |
| 2 Devilsaur / 6 Darkmantle | 12,80 % | 1305 | 6,92 | 6,92 | 1010,61 | 1014,27 |
| 1 Devilsaur / 4 Darkmantle | 12,30 % | 1244 | 6,88 | 6,99 | 983,57 | 987,62 |

**Une cape à suffixe et des épaules**, 5 000 combats : ce que change la pièce, contre deux sortes de cible.

| Remplacement | Cible | DeltaSim | WoWSims |
|---|---|---:|---:|
| Imperial Red Mantle | Générique | -10,45 | -10,16 |
| Imperial Red Mantle | Draconien | -17,18 | -16,89 |
| Wanderer’s Cloak of Power | Générique | +2,20 | +2,20 |

**Le nuage de Chained Essence of Eranikus**, 1 000 combats de 180 secondes. Neuf pulsations de 140 dégâts de Nature, doublées contre un Troll ([modèle](https://github.com/wowsims/forever/blob/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/common/forever/items_trinkets.go#L408-L441)). Le DPS du nuage seul :

| Cible | DeltaSim | WoWSims |
|---|---:|---:|
| Humanoïde | 7,70 | 7,70 |
| Troll | 15,40 | 15,40 |

### Les effets passés en revue

[EFFETS.csv](EFFETS.csv) donne l’état de 392 effets de pièces et d’enchantements pour la rotation du Voleur.

| État de l’effet | Objets | Enchantements |
|---|---:|---:|
| Modélisé | 58 | 2 |
| Hors rotation : soin, défense, contrôle, tir | 299 | 9 |
| Fréquence à renseigner | 7 | 1 |
| Dégâts de l’invocation à mesurer | 9 | 0 |
| Non simulé | 7 | 0 |

**23 objets et 1 enchantement** sont encore annoncés « À vérifier » dans l’addon ([ce qu’il manque](docs/VOLEUR-CHASSEUR-PALADIN.md#les-effets-qui-ne-sont-pas-comptés)). Un effet modélisé n’est pas toujours comparé seul à la référence : quatorze le sont (`tests/c3_reference.py`).

## Limites

- Ces comparaisons portent sur des personnages choisis. Elles ne garantissent rien sur une autre combinaison, ni sur un vrai combat.
- La marge qu’affiche l’addon décrit le hasard des combats, pas les erreurs du modèle. Un petit gain peut être plus faible qu’elles, même après beaucoup de combats.
- Le personnage frappe sans arrêt, au contact, sans se déplacer hors de sa rotation, et ne meurt pas.
