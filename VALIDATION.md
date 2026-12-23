# DeltaSim 0.30.0 • Comparaisons avec WoWSims Forever

DeltaSim rejoue dans le jeu les règles de [WoWSims Forever](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b), le simulateur de la communauté, à la révision `55cd345487e2d4b3d993e616439817c986850e3b`. Ce rapport compare les deux moteurs sur les mêmes personnages et les mêmes combats. Il est écrit par `tools/package.py` à partir des fichiers de résultats de `tests/`. Tout est joué hors jeu, sous Lua 5.1 : aucune de ces valeurs n’est une mesure sur le client.

## En bref

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,18 % | 0,30 % | 14 | 0,08 % |
| Chasseur | 35 | 0,23 % | 0,50 % | 25 | 0,28 % |
| Paladin | 13 | 0,38 % | 0,50 % | 10 | 0,28 % |
| Mage | 72 | 0,18 % | 0,50 % | 30 | 0,17 % |
| Prêtre Ombre | 35 | 0,13 % | 0,50 % | 5 | 0,11 % |
| Chaman Élémentaire | 28 | 0,11 % | 0,50 % | 10 | 0,13 % |
| Druide Équilibre | 23 | 0,12 % | 0,50 % | 5 | 0,08 % |
| Démoniste | 75 | 0,13 % | 0,50 % | 25 | 0,13 % |
| Guerrier | 46 | 0,17 % | 0,50 % | 15 | 0,13 % |

Les objectifs de travail à une cible sont atteints, avec peu de marge. Une moyenne ne garantit pas un verdict : les cas défavorables, les écarts entre pièces et les combats à plusieurs cibles comptent autant.

**Comment lire ces nombres.**

- Un écart est celui de DeltaSim, en part du résultat de WoWSims.
- DeltaSim joue 1 000 combats par cas. WoWSims aussi, sauf pour le Guerrier (5 000) et les classes qui lancent des sorts (4 000 à 10 000). Le hasard seul explique 0,1 à 0,4 % d’écart.
- Chaque cas a sa propre graine, tirée de son nom. Une seule pour tous ferait bouger tous les écarts ensemble ([pourquoi](docs/MOTEUR.md#écart-avec-wowsims)).
- « Pré-raid » et « Phase 1 » sont les tenues que publie WoWSims. « Buffs » : les améliorations d’un raid.
- Les règles de chaque classe, et ce qui n’est pas expliqué : [Voleur, Chasseur, Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md), [Guerrier](docs/GUERRIER.md), [Mage](docs/MAGE.md), [Prêtre Ombre](docs/PRETRE.md), [Chaman Élémentaire](docs/CHAMAN.md), [Druide Équilibre](docs/DRUIDE.md), [Démoniste](docs/DEMONISTE.md).

### Les cas les moins bons

À une cible, pour le Chasseur, le Paladin et le Guerrier :

| Rotation | Équipement | Durée | Buffs | Écart |
| --- | --- | ---: | --- | ---: |
| Horion sacré | Pré-raid | 180 s | Non | -1,20 % |
| Survie hybride | Pré-raid | 180 s | Non | +0,78 % |
| Vindicte | Arme remplacée | 180 s | Oui | -0,59 % |
| Horion sacré | Arme remplacée | 180 s | Oui | +0,57 % |
| Survie mêlée | Pré-raid | 45 s | Oui | +0,55 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Oui | +0,53 % |
| Armes | Phase 1 | 45 s | Non | -0,49 % |
| Précision | Phase 1 | 180 s | Oui | -0,49 % |

Quand une seule pièce change :

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Horion sacré | Torse retiré | -12,21 | -9,53 | -2,68 |
| Armes | Arme remplacée | +10,07 | +12,32 | -2,26 |
| Survie mêlée | Bijou retiré | -14,65 | -16,85 | +2,21 |
| Fureur, deux armes | Arme gauche remplacée | +13,60 | +11,53 | +2,07 |
| Survie mêlée | Torse retiré | -27,64 | -29,61 | +1,97 |

### Durée variable

Les mêmes 94 cas avec une durée tirée à ± 5 secondes, comme l’addon le fait par défaut (`tests/varied_check.py`).

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les changements de pièce | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,23 % | 0,70 % | 0,92 DPS | 2,22 DPS |
| Paladin | 13 | 0,27 % | 0,76 % | 1,30 DPS | 2,74 DPS |
| Guerrier | 46 | 0,19 % | 0,53 % | 1,07 DPS | 2,82 DPS |

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat, 1 à 4 pour le Voleur. Le gain est l’écart avec le cas à une cible du même moteur. WoWSims n’a ni renforts temporaires ni pause : ces deux réglages n’ont aucune référence.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
| Voleur | 14 | 0,08 % | 0,18 % | 1,19 DPS |
| Chasseur | 25 | 0,28 % | 0,60 % | 1,53 DPS |
| Paladin | 10 | 0,28 % | 0,46 % | 1,01 DPS |
| Guerrier | 15 | 0,13 % | 0,31 % | 1,93 DPS |

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mutilate · Pré-raid | 1 | 1067,53 | 1068,94 | -0,13 % | +0,00 | +0,00 |
| Mutilate · Pré-raid | 2 | 1071,65 | 1070,88 | +0,07 % | +4,12 | +1,94 |
| Mutilate · Pré-raid | 4 | 1079,92 | 1080,03 | -0,01 % | +12,39 | +11,09 |
| Combat SS · Pré-raid | 1 | 1018,97 | 1017,62 | +0,13 % | +0,00 | +0,00 |
| Combat SS · Pré-raid | 2 | 1173,53 | 1172,34 | +0,10 % | +154,56 | +154,72 |
| Combat SS · Pré-raid | 4 | 1181,06 | 1179,64 | +0,12 % | +162,09 | +162,01 |
| Backstab · Pré-raid | 1 | 956,22 | 957,74 | -0,16 % | +0,00 | +0,00 |
| Backstab · Pré-raid | 2 | 1091,51 | 1091,67 | -0,01 % | +135,29 | +133,93 |
| Backstab · Pré-raid | 4 | 1099,67 | 1101,61 | -0,18 % | +143,45 | +143,87 |
| Death Mark · Pré-raid | 1 | 1161,36 | 1160,99 | +0,03 % | +0,00 | +0,00 |
| Death Mark · Pré-raid | 2 | 1164,57 | 1166,17 | -0,14 % | +3,22 | +5,19 |
| Death Mark · Pré-raid | 4 | 1171,00 | 1171,57 | -0,05 % | +9,64 | +10,58 |
| Combat Venom · Pré-raid | 1 | 1044,89 | 1048,36 | -0,33 % | +0,00 | +0,00 |
| Combat Venom · Pré-raid | 2 | 1192,09 | 1193,68 | -0,13 % | +147,19 | +145,31 |
| Combat Venom · Pré-raid | 4 | 1199,53 | 1200,23 | -0,06 % | +154,64 | +151,87 |
| Hemo Seal Fate · Pré-raid | 1 | 1103,62 | 1103,79 | -0,02 % | +0,00 | +0,00 |
| Hemo Seal Fate · Pré-raid | 2 | 1107,16 | 1108,92 | -0,16 % | +3,54 | +5,12 |
| Hemo Seal Fate · Pré-raid | 4 | 1114,25 | 1115,42 | -0,11 % | +10,62 | +11,62 |
| Death Mark + SnD · Pré-raid | 1 | 1159,27 | 1158,61 | +0,06 % | +0,00 | +0,00 |
| Death Mark + SnD · Pré-raid | 2 | 1162,64 | 1162,50 | +0,01 % | +3,37 | +3,88 |
| Death Mark + SnD · Pré-raid | 4 | 1169,38 | 1169,23 | +0,01 % | +10,11 | +10,61 |
| Précision | 1 | 643,00 | 642,74 | +0,04 % | +0,00 | +0,00 |
| Précision | 2 | 673,00 | 673,37 | -0,06 % | +30,00 | +30,64 |
| Précision | 3 | 708,36 | 711,09 | -0,38 % | +65,36 | +68,35 |
| Précision | 4 | 717,46 | 721,79 | -0,60 % | +74,46 | +79,05 |
| Précision | 5 | 733,79 | 737,43 | -0,49 % | +90,79 | +94,69 |
| Précision | 8 | 782,95 | 787,47 | -0,57 % | +139,95 | +144,73 |
| Maîtrise des bêtes | 1 | 706,81 | 708,95 | -0,30 % | +0,00 | +0,00 |
| Maîtrise des bêtes | 2 | 720,77 | 723,57 | -0,39 % | +13,96 | +14,62 |
| Maîtrise des bêtes | 3 | 754,90 | 754,69 | +0,03 % | +48,09 | +45,74 |
| Maîtrise des bêtes | 4 | 758,34 | 761,67 | -0,44 % | +51,53 | +52,72 |
| Maîtrise des bêtes | 5 | 773,81 | 776,09 | -0,29 % | +67,00 | +67,14 |
| Maîtrise des bêtes | 8 | 820,19 | 821,85 | -0,20 % | +113,38 | +112,90 |
| Survie distance | 1 | 527,08 | 527,37 | -0,06 % | +0,00 | +0,00 |
| Survie distance | 2 | 552,53 | 553,51 | -0,18 % | +25,45 | +26,14 |
| Survie distance | 3 | 588,28 | 587,37 | +0,15 % | +61,20 | +60,00 |
| Survie distance | 4 | 605,33 | 605,97 | -0,10 % | +78,25 | +78,59 |
| Survie distance | 5 | 623,13 | 622,93 | +0,03 % | +96,05 | +95,56 |
| Survie distance | 8 | 676,85 | 676,72 | +0,02 % | +149,77 | +149,35 |
| Survie mêlée | 1 | 604,49 | 604,89 | -0,07 % | +0,00 | +0,00 |
| Survie mêlée | 2 | 604,11 | 607,23 | -0,51 % | -0,39 | +2,34 |
| Survie mêlée | 3 | 618,59 | 619,50 | -0,15 % | +14,09 | +14,61 |
| Survie mêlée | 4 | 630,41 | 630,76 | -0,06 % | +25,91 | +25,87 |
| Survie mêlée | 5 | 662,77 | 664,53 | -0,26 % | +58,27 | +59,64 |
| Survie mêlée | 8 | 730,22 | 728,31 | +0,26 % | +125,73 | +123,42 |
| Survie hybride | 1 | 630,16 | 628,93 | +0,20 % | +0,00 | +0,00 |
| Survie hybride | 2 | 669,46 | 667,80 | +0,25 % | +39,30 | +38,87 |
| Survie hybride | 3 | 716,17 | 713,55 | +0,37 % | +86,00 | +84,61 |
| Survie hybride | 4 | 730,62 | 726,31 | +0,59 % | +100,46 | +97,38 |
| Survie hybride | 5 | 770,18 | 768,47 | +0,22 % | +140,02 | +139,54 |
| Survie hybride | 8 | 867,52 | 865,21 | +0,27 % | +237,35 | +236,28 |
| Vindicte | 1 | 634,63 | 633,61 | +0,16 % | +0,00 | +0,00 |
| Vindicte | 2 | 667,54 | 665,62 | +0,29 % | +32,90 | +32,01 |
| Vindicte | 3 | 700,51 | 698,67 | +0,26 % | +65,88 | +65,06 |
| Vindicte | 4 | 733,50 | 730,31 | +0,44 % | +98,87 | +96,71 |
| Vindicte | 5 | 740,87 | 740,40 | +0,06 % | +106,24 | +106,79 |
| Vindicte | 8 | 762,74 | 760,12 | +0,35 % | +128,11 | +126,51 |
| Horion sacré | 1 | 565,71 | 564,48 | +0,22 % | +0,00 | +0,00 |
| Horion sacré | 2 | 595,84 | 595,04 | +0,13 % | +30,13 | +30,56 |
| Horion sacré | 3 | 625,96 | 624,17 | +0,29 % | +60,25 | +59,68 |
| Horion sacré | 4 | 656,11 | 653,07 | +0,46 % | +90,40 | +88,59 |
| Horion sacré | 5 | 662,26 | 660,39 | +0,28 % | +96,56 | +95,91 |
| Horion sacré | 8 | 680,65 | 678,78 | +0,28 % | +114,95 | +114,30 |
| Fureur, deux armes | 1 | 823,92 | 824,81 | -0,11 % | +0,00 | +0,00 |
| Fureur, deux armes | 2 | 1019,98 | 1020,86 | -0,09 % | +196,06 | +196,05 |
| Fureur, deux armes | 3 | 1117,23 | 1117,34 | -0,01 % | +293,31 | +292,53 |
| Fureur, deux armes | 4 | 1207,90 | 1208,83 | -0,08 % | +383,98 | +384,02 |
| Fureur, deux armes | 5 | 1207,90 | 1210,53 | -0,22 % | +383,98 | +385,71 |
| Fureur, deux armes | 8 | 1207,90 | 1209,40 | -0,12 % | +383,98 | +384,59 |
| Fureur, arme à deux mains | 1 | 831,50 | 828,45 | +0,37 % | +0,00 | +0,00 |
| Fureur, arme à deux mains | 2 | 987,80 | 984,70 | +0,31 % | +156,29 | +156,25 |
| Fureur, arme à deux mains | 3 | 1078,32 | 1077,38 | +0,09 % | +246,82 | +248,93 |
| Fureur, arme à deux mains | 4 | 1183,08 | 1181,58 | +0,13 % | +351,57 | +353,13 |
| Fureur, arme à deux mains | 5 | 1183,08 | 1182,18 | +0,08 % | +351,57 | +353,74 |
| Fureur, arme à deux mains | 8 | 1183,08 | 1182,63 | +0,04 % | +351,57 | +354,18 |
| Armes | 1 | 891,59 | 893,31 | -0,19 % | +0,00 | +0,00 |
| Armes | 2 | 1082,11 | 1081,17 | +0,09 % | +190,52 | +187,85 |
| Armes | 3 | 1168,66 | 1165,35 | +0,28 % | +277,08 | +272,03 |
| Armes | 4 | 1252,56 | 1251,53 | +0,08 % | +360,97 | +358,22 |
| Armes | 5 | 1252,56 | 1249,75 | +0,23 % | +360,97 | +356,43 |
| Armes | 8 | 1252,56 | 1251,98 | +0,05 % | +360,97 | +358,67 |

## Chasseur, Paladin et Guerrier

Avec les moteurs [Chasseur](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/hunter), [Paladin](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/paladin) et [Guerrier](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/warrior) et leurs rotations d’origine. Un humain de niveau 60 face à une cible de niveau 63, 3 731 d’armure, affaiblie par le raid, sans consommables. Durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les changements de pièce |
| --- | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,23 % | 0,78 % | 0,71 DPS |
| Paladin | 13 | 0,38 % | 1,20 % | 1,30 DPS |
| Guerrier | 46 | 0,17 % | 0,53 % | 0,77 DPS |

Les caractéristiques avant le combat sont les mêmes dans les 94 cas.

### Une pièce changée

La tenue pré-raid avec buffs, sur 180 secondes. Une seule pièce change, et garde l’enchantement de celle qu’elle remplace. Les deux moteurs donnent le même sens dans **40 cas sur 40**.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Arme remplacée | +18,63 | +18,12 | +0,51 |
| Précision | Bijou retiré | -10,57 | -10,93 | +0,36 |
| Précision | Torse retiré | -28,58 | -27,90 | -0,68 |
| Maîtrise des bêtes | Arme remplacée | +19,59 | +19,03 | +0,56 |
| Maîtrise des bêtes | Bijou retiré | -9,90 | -10,18 | +0,28 |
| Maîtrise des bêtes | Torse retiré | -40,40 | -40,02 | -0,38 |
| Survie distance | Arme remplacée | +20,72 | +22,00 | -1,28 |
| Survie distance | Bijou retiré | -10,02 | -9,67 | -0,35 |
| Survie distance | Torse retiré | -32,17 | -32,00 | -0,18 |
| Survie mêlée | Arme remplacée | +6,98 | +7,23 | -0,25 |
| Survie mêlée | Bijou retiré | -14,65 | -16,85 | +2,21 |
| Survie mêlée | Torse retiré | -27,64 | -29,61 | +1,97 |
| Survie hybride | Arme remplacée | +10,09 | +10,44 | -0,35 |
| Survie hybride | Bijou retiré | -15,54 | -15,85 | +0,30 |
| Survie hybride | Torse retiré | -38,79 | -37,78 | -1,01 |
| Vindicte | Arme remplacée | +20,45 | +21,76 | -1,31 |
| Vindicte | Bijou retiré | -13,24 | -13,70 | +0,46 |
| Vindicte | Torse retiré | -30,28 | -31,95 | +1,68 |
| Horion sacré | Arme remplacée | +19,19 | +18,66 | +0,53 |
| Horion sacré | Bijou retiré | -8,88 | -7,71 | -1,17 |
| Horion sacré | Torse retiré | -12,21 | -9,53 | -2,68 |
| Fureur, deux armes | Arme remplacée | +27,24 | +25,90 | +1,34 |
| Fureur, deux armes | Arme gauche remplacée | +13,60 | +11,53 | +2,07 |
| Fureur, deux armes | Bijou retiré | -21,15 | -21,12 | -0,03 |
| Fureur, deux armes | Torse retiré | -47,31 | -47,92 | +0,60 |
| Fureur, deux armes | Anneau remplacé | +10,33 | +9,67 | +0,65 |
| Fureur, deux armes | Bottes remplacées | +8,72 | +8,17 | +0,55 |
| Fureur, deux armes | Enchantement d’arme retiré | -36,33 | -37,24 | +0,91 |
| Fureur, arme à deux mains | Arme remplacée | +19,40 | +20,95 | -1,56 |
| Fureur, arme à deux mains | Bijou retiré | -18,68 | -20,04 | +1,36 |
| Fureur, arme à deux mains | Torse retiré | -43,95 | -43,96 | +0,02 |
| Fureur, arme à deux mains | Anneau remplacé | +7,14 | +7,71 | -0,57 |
| Fureur, arme à deux mains | Bottes remplacées | -2,04 | -2,00 | -0,04 |
| Fureur, arme à deux mains | Enchantement d’arme retiré | -36,79 | -36,89 | +0,10 |
| Armes | Arme remplacée | +10,07 | +12,32 | -2,26 |
| Armes | Bijou retiré | -18,98 | -19,12 | +0,13 |
| Armes | Torse retiré | -42,56 | -42,28 | -0,28 |
| Armes | Anneau remplacé | +6,37 | +7,38 | -1,02 |
| Armes | Bottes remplacées | -1,00 | -1,18 | +0,17 |
| Armes | Enchantement d’arme retiré | -38,35 | -37,38 | -0,98 |

### Chaque combat

| Rotation | Équipement | Durée | Buffs | DPS DeltaSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Précision | Pré-raid | 180 s | Non | 506,15 | 506,06 | +0,02 % |
| Précision | Pré-raid | 180 s | Oui | 643,18 | 642,74 | +0,07 % |
| Précision | Phase 1 | 180 s | Oui | 782,23 | 786,11 | -0,49 % |
| Précision | Pré-raid | 45 s | Oui | 906,32 | 906,11 | +0,02 % |
| Précision | Arme remplacée | 180 s | Oui | 661,81 | 660,86 | +0,14 % |
| Précision | Bijou retiré | 180 s | Oui | 632,61 | 631,81 | +0,13 % |
| Précision | Torse retiré | 180 s | Oui | 614,60 | 614,84 | -0,04 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Non | 578,67 | 577,99 | +0,12 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Oui | 707,18 | 708,95 | -0,25 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | 845,48 | 847,92 | -0,29 % |
| Maîtrise des bêtes | Pré-raid | 45 s | Oui | 929,32 | 932,90 | -0,38 % |
| Maîtrise des bêtes | Arme remplacée | 180 s | Oui | 726,78 | 727,98 | -0,17 % |
| Maîtrise des bêtes | Bijou retiré | 180 s | Oui | 697,29 | 698,77 | -0,21 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | 666,78 | 668,93 | -0,32 % |
| Survie distance | Pré-raid | 180 s | Non | 402,61 | 403,43 | -0,20 % |
| Survie distance | Pré-raid | 180 s | Oui | 526,24 | 527,37 | -0,21 % |
| Survie distance | Phase 1 | 180 s | Oui | 656,52 | 657,68 | -0,18 % |
| Survie distance | Pré-raid | 45 s | Oui | 739,98 | 742,82 | -0,38 % |
| Survie distance | Arme remplacée | 180 s | Oui | 546,96 | 549,37 | -0,44 % |
| Survie distance | Bijou retiré | 180 s | Oui | 516,22 | 517,70 | -0,29 % |
| Survie distance | Torse retiré | 180 s | Oui | 494,06 | 495,37 | -0,26 % |
| Survie mêlée | Pré-raid | 180 s | Non | 430,02 | 431,51 | -0,35 % |
| Survie mêlée | Pré-raid | 180 s | Oui | 603,66 | 604,89 | -0,20 % |
| Survie mêlée | Phase 1 | 180 s | Oui | 702,70 | 702,13 | +0,08 % |
| Survie mêlée | Pré-raid | 45 s | Oui | 868,05 | 863,31 | +0,55 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | 610,64 | 612,12 | -0,24 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | 589,01 | 588,04 | +0,17 % |
| Survie mêlée | Torse retiré | 180 s | Oui | 576,02 | 575,28 | +0,13 % |
| Survie hybride | Pré-raid | 180 s | Non | 423,88 | 420,59 | +0,78 % |
| Survie hybride | Pré-raid | 180 s | Oui | 628,79 | 628,93 | -0,02 % |
| Survie hybride | Phase 1 | 180 s | Oui | 800,06 | 797,42 | +0,33 % |
| Survie hybride | Pré-raid | 45 s | Oui | 915,39 | 913,17 | +0,24 % |
| Survie hybride | Arme remplacée | 180 s | Oui | 638,88 | 639,37 | -0,08 % |
| Survie hybride | Bijou retiré | 180 s | Oui | 613,25 | 613,09 | +0,03 % |
| Survie hybride | Torse retiré | 180 s | Oui | 590,00 | 591,15 | -0,19 % |
| Vindicte | Pré-raid | 180 s | Non | 390,53 | 392,04 | -0,38 % |
| Vindicte | Pré-raid | 180 s | Oui | 631,06 | 633,61 | -0,40 % |
| Vindicte | Phase 1 | 180 s | Oui | 703,49 | 702,77 | +0,10 % |
| Vindicte | Pré-raid | 45 s | Oui | 761,07 | 758,82 | +0,30 % |
| Vindicte | Arme remplacée | 180 s | Oui | 651,51 | 655,37 | -0,59 % |
| Vindicte | Bijou retiré | 180 s | Oui | 617,82 | 619,91 | -0,34 % |
| Vindicte | Torse retiré | 180 s | Oui | 600,79 | 601,66 | -0,14 % |
| Horion sacré | Pré-raid | 180 s | Non | 356,72 | 361,04 | -1,20 % |
| Horion sacré | Pré-raid | 180 s | Oui | 567,26 | 564,48 | +0,49 % |
| Horion sacré | Pré-raid | 45 s | Oui | 684,38 | 685,35 | -0,14 % |
| Horion sacré | Arme remplacée | 180 s | Oui | 586,45 | 583,15 | +0,57 % |
| Horion sacré | Bijou retiré | 180 s | Oui | 558,38 | 556,77 | +0,29 % |
| Horion sacré | Torse retiré | 180 s | Oui | 555,05 | 554,95 | +0,02 % |
| Fureur, deux armes | Pré-raid | 180 s | Non | 525,89 | 526,32 | -0,08 % |
| Fureur, deux armes | Pré-raid | 180 s | Oui | 823,07 | 824,81 | -0,21 % |
| Fureur, deux armes | Phase 1 | 180 s | Non | 608,48 | 609,05 | -0,09 % |
| Fureur, deux armes | Phase 1 | 180 s | Oui | 963,33 | 964,69 | -0,14 % |
| Fureur, deux armes | Pré-raid | 45 s | Non | 576,91 | 577,51 | -0,10 % |
| Fureur, deux armes | Pré-raid | 45 s | Oui | 898,56 | 896,19 | +0,26 % |
| Fureur, deux armes | Phase 1 | 45 s | Non | 651,78 | 653,26 | -0,23 % |
| Fureur, deux armes | Phase 1 | 45 s | Oui | 1027,84 | 1026,12 | +0,17 % |
| Fureur, deux armes | Pré-raid | 300 s | Oui | 823,25 | 824,87 | -0,20 % |
| Fureur, deux armes | Arme remplacée | 180 s | Oui | 850,31 | 850,71 | -0,05 % |
| Fureur, deux armes | Arme gauche remplacée | 180 s | Oui | 836,67 | 836,35 | +0,04 % |
| Fureur, deux armes | Bijou retiré | 180 s | Oui | 801,91 | 803,69 | -0,22 % |
| Fureur, deux armes | Torse retiré | 180 s | Oui | 775,75 | 776,89 | -0,15 % |
| Fureur, deux armes | Anneau remplacé | 180 s | Oui | 833,39 | 834,48 | -0,13 % |
| Fureur, deux armes | Bottes remplacées | 180 s | Oui | 831,79 | 832,98 | -0,14 % |
| Fureur, deux armes | Enchantement d’arme retiré | 180 s | Oui | 786,74 | 787,57 | -0,11 % |
| Fureur, arme à deux mains | Pré-raid | 180 s | Non | 446,68 | 445,77 | +0,20 % |
| Fureur, arme à deux mains | Pré-raid | 180 s | Oui | 827,96 | 828,45 | -0,06 % |
| Fureur, arme à deux mains | Phase 1 | 180 s | Non | 517,25 | 515,20 | +0,40 % |
| Fureur, arme à deux mains | Phase 1 | 180 s | Oui | 945,45 | 947,26 | -0,19 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Non | 477,85 | 479,93 | -0,43 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Oui | 882,57 | 877,93 | +0,53 % |
| Fureur, arme à deux mains | Phase 1 | 45 s | Non | 558,97 | 559,08 | -0,02 % |
| Fureur, arme à deux mains | Phase 1 | 45 s | Oui | 1006,09 | 1005,76 | +0,03 % |
| Fureur, arme à deux mains | Pré-raid | 300 s | Oui | 827,28 | 827,36 | -0,01 % |
| Fureur, arme à deux mains | Arme remplacée | 180 s | Oui | 847,35 | 849,40 | -0,24 % |
| Fureur, arme à deux mains | Bijou retiré | 180 s | Oui | 809,28 | 808,41 | +0,11 % |
| Fureur, arme à deux mains | Torse retiré | 180 s | Oui | 784,01 | 784,49 | -0,06 % |
| Fureur, arme à deux mains | Anneau remplacé | 180 s | Oui | 835,10 | 836,16 | -0,13 % |
| Fureur, arme à deux mains | Bottes remplacées | 180 s | Oui | 825,92 | 826,44 | -0,06 % |
| Fureur, arme à deux mains | Enchantement d’arme retiré | 180 s | Oui | 791,17 | 791,56 | -0,05 % |
| Armes | Pré-raid | 180 s | Non | 533,62 | 533,22 | +0,07 % |
| Armes | Pré-raid | 180 s | Oui | 895,64 | 893,31 | +0,26 % |
| Armes | Phase 1 | 180 s | Non | 597,73 | 597,24 | +0,08 % |
| Armes | Phase 1 | 180 s | Oui | 1005,49 | 1002,08 | +0,34 % |
| Armes | Pré-raid | 45 s | Non | 540,66 | 542,38 | -0,32 % |
| Armes | Pré-raid | 45 s | Oui | 885,83 | 885,91 | -0,01 % |
| Armes | Phase 1 | 45 s | Non | 607,15 | 610,17 | -0,49 % |
| Armes | Phase 1 | 45 s | Oui | 997,19 | 997,90 | -0,07 % |
| Armes | Pré-raid | 300 s | Oui | 891,84 | 894,10 | -0,25 % |
| Armes | Arme remplacée | 180 s | Oui | 905,70 | 905,64 | +0,01 % |
| Armes | Bijou retiré | 180 s | Oui | 876,66 | 874,20 | +0,28 % |
| Armes | Torse retiré | 180 s | Oui | 853,07 | 851,03 | +0,24 % |
| Armes | Anneau remplacé | 180 s | Oui | 902,00 | 900,70 | +0,14 % |
| Armes | Bottes remplacées | 180 s | Oui | 894,63 | 892,14 | +0,28 % |
| Armes | Enchantement d’arme retiré | 180 s | Oui | 857,28 | 855,94 | +0,16 % |

### Les familiers du Chasseur

Maîtrise des bêtes pré-raid avec buffs, 180 secondes, 500 combats par moteur et par famille. Les deux colonnes de DPS mesurent le familier seul, sans les faucons : 0,28 % d’écart en moyenne. Le total compte le Chasseur, le familier et les faucons.

| Famille | DPS du familier DeltaSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
| Araignée | 165,03 | 164,09 | +0,58 % | -0,17 % |
| Charognard | 190,10 | 190,52 | -0,22 % | -0,30 % |
| Chauve-souris | 162,31 | 162,63 | -0,19 % | +0,06 % |
| Chien du Magma | 204,59 | 203,67 | +0,45 % | +0,09 % |
| Crabe | 181,18 | 181,72 | -0,30 % | +0,02 % |
| Crocilisque | 152,06 | 152,36 | -0,20 % | -0,11 % |
| Félin | 211,18 | 210,93 | +0,12 % | -0,12 % |
| Gorille | 155,59 | 155,29 | +0,19 % | +0,18 % |
| Haut-trotteur | 150,89 | 151,96 | -0,71 % | -0,29 % |
| Hyène | 152,51 | 152,36 | +0,10 % | +0,01 % |
| Loup | 161,85 | 160,25 | +1,00 % | +0,15 % |
| Oiseau de proie | 202,94 | 203,46 | -0,26 % | -0,19 % |
| Ours | 174,35 | 174,52 | -0,09 % | -0,05 % |
| Raptor | 209,20 | 208,98 | +0,10 % | -0,38 % |
| Renard | 156,33 | 155,91 | +0,27 % | +0,27 % |
| Sanglier | 138,11 | 137,55 | +0,41 % | -0,27 % |
| Scorpide | 176,92 | 176,82 | +0,06 % | +0,28 % |
| Serpent des vents | 197,61 | 197,82 | -0,11 % | -0,44 % |
| Tortue | 137,67 | 137,69 | -0,01 % | +0,27 % |

## Les classes qui lancent des sorts

Pour chacune : la tenue d’avant les raids et celle de raid, seul, en raid ou avec tous les consommables de sa page, 45, 180 et 300 secondes. Les changements remplacent une ou plusieurs pièces de la première tenue. Les deux bijoux d’un même temps de recharge partent ici dans l’ordre de leurs emplacements, comme dans WoWSims.

## Mage

Avec le [moteur du Mage](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/mage) et ses listes de priorités : six spécialisations, six peuples.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Toutes** | 0,18 % | 0,55 % | 0,69 DPS | 3,05 DPS | 0,17 % | 0,20 % |
| Arcanes | 0,15 % | 0,27 % | 0,87 DPS | 2,18 DPS | 0,15 % | 0,19 % |
| Arcanes et Feu | 0,17 % | 0,31 % | — | — | 0,21 % | 0,15 % |
| Feu | 0,15 % | 0,26 % | 0,89 DPS | 2,37 DPS | 0,17 % | 0,19 % |
| Givrefeu | 0,20 % | 0,51 % | 0,63 DPS | 1,02 DPS | 0,12 % | 0,20 % |
| Givre | 0,12 % | 0,23 % | 0,60 DPS | 3,05 DPS | 0,17 % | 0,16 % |
| Givre, économe en mana | 0,32 % | 0,55 % | — | — | 0,21 % | 0,32 % |

## Prêtre Ombre

Avec le [moteur du Prêtre](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/priest) et la seule liste que publie WoWSims, celle de l’Ombre : ses six peuples. Ses talents et ses choix de jeu, changés un par un, sont dans `tests/priest.py`.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ombre | 0,13 % | 0,40 % | 0,49 DPS | 6,32 DPS | 0,11 % | 0,11 % |

## Chaman Élémentaire

Avec le [moteur du Chaman](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/shaman) et la [liste de priorités](https://github.com/wowsims/forever/blob/55cd345487e2d4b3d993e616439817c986850e3b/ui/specs/shaman/elemental/defaults.siml) de sa page : ses deux jeux de talents, ses cinq peuples.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Toutes** | 0,11 % | 0,35 % | 0,26 DPS | 1,42 DPS | 0,13 % | 0,13 % |
| Totem de vague de mana | 0,11 % | 0,35 % | 0,27 DPS | 1,42 DPS | 0,15 % | 0,12 % |
| Focalisation chamanique | 0,11 % | 0,32 % | 0,17 DPS | 0,61 DPS | 0,11 % | 0,13 % |

## Druide Équilibre

Avec le [moteur du Druide](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/druid) et la liste de priorités de la page Équilibre : ses quatre peuples. Ses talents et ses habitudes, changés un par un : 36 cas, 0,08 % d’écart moyen.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Équilibre | 0,12 % | 0,49 % | 0,49 DPS | 1,09 DPS | 0,08 % | 0,12 % |

## Démoniste

Avec le [moteur du Démoniste](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/warlock) et les listes de priorités de sa page : cinq façons de jouer, cinq peuples. Un changement remplace aussi un démon, ou la malédiction.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Toutes** | 0,13 % | 0,51 % | 0,51 DPS | 3,62 DPS | 0,13 % | 0,13 % |
| Affliction, Wrack | 0,08 % | 0,26 % | 0,28 DPS | 0,88 DPS | 0,10 % | 0,09 % |
| Affliction et Destruction | 0,11 % | 0,37 % | 0,47 DPS | 1,78 DPS | 0,16 % | 0,11 % |
| Démonologie, Feu | 0,10 % | 0,19 % | 0,26 DPS | 0,71 DPS | 0,17 % | 0,09 % |
| Démonologie, Ombre | 0,21 % | 0,51 % | 0,97 DPS | 3,62 DPS | 0,09 % | 0,20 % |
| Destruction | 0,15 % | 0,34 % | 0,74 DPS | 1,70 DPS | 0,15 % | 0,15 % |

## Voleur

Avec le [moteur du Voleur](https://github.com/wowsims/forever/tree/55cd345487e2d4b3d993e616439817c986850e3b/sim/rogue) et sa [rotation par défaut](https://github.com/wowsims/forever/blob/55cd345487e2d4b3d993e616439817c986850e3b/ui/specs/rogue/dps/apls/default.apl.json). Sur 28 profils, l’écart absolu moyen est de **0,18 %**, le maximum de **0,70 %** et l’écart signé moyen de -0,08 %.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Mutilate · Pré-raid | 675,76 | 675,64 | -0,02 % | 1068,94 | 1066,45 | -0,23 % |
| Mutilate · BiS | 743,78 | 741,66 | -0,28 % | 1152,45 | 1152,09 | -0,03 % |
| Combat SS · Pré-raid | 592,02 | 592,72 | +0,12 % | 1017,62 | 1016,80 | -0,08 % |
| Combat SS · BiS | 686,13 | 685,29 | -0,12 % | 1150,96 | 1154,87 | +0,34 % |
| Backstab · Pré-raid | 598,26 | 597,30 | -0,16 % | 957,74 | 958,34 | +0,06 % |
| Backstab · BiS | 665,08 | 665,94 | +0,13 % | 1067,72 | 1067,19 | -0,05 % |
| Death Mark · Pré-raid | 705,27 | 703,53 | -0,25 % | 1160,99 | 1162,39 | +0,12 % |
| Death Mark · BiS | 796,58 | 793,41 | -0,40 % | 1279,99 | 1279,84 | -0,01 % |
| Combat Venom · Pré-raid | 625,12 | 624,26 | -0,14 % | 1048,36 | 1045,60 | -0,26 % |
| Combat Venom · BiS | 714,79 | 714,68 | -0,01 % | 1166,95 | 1171,00 | +0,35 % |
| Hemo Seal Fate · Pré-raid | 657,92 | 658,99 | +0,16 % | 1103,79 | 1104,75 | +0,09 % |
| Hemo Seal Fate · BiS | 732,47 | 732,06 | -0,06 % | 1205,72 | 1205,21 | -0,04 % |
| Death Mark + SnD · Pré-raid | 694,29 | 689,43 | -0,70 % | 1158,61 | 1156,57 | -0,18 % |
| Death Mark + SnD · BiS | 784,16 | 780,68 | -0,44 % | 1273,27 | 1271,56 | -0,13 % |

- Voleur humain de niveau 60, de dos face à une cible de niveau 63, 3 731 d’armure, 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas, et les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil. La série « raid » ajoute les améliorations, les consommables et deux pierres à aiguiser.
- Les douze premiers profils suivent les [ensembles publiés](https://github.com/wowsims/forever/blob/55cd345487e2d4b3d993e616439817c986850e3b/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage, et ont été jouées dans les deux moteurs.
- Onze caractéristiques sont vérifiées sur chaque profil, à 0,00001 près.

### Une pièce ou un ensemble à la fois

Toutes ces séries partent du profil Combat pré-raid en conditions de raid.

**Butin**, 2 000 combats par moteur. Les armes sans Croisé sont des témoins : l’addon garde toujours l’enchantement porté. L’écart le plus grand entre les deux gains est de 2,67 DPS. Sur Deathbringer avec Croisé en main gauche, la référence elle-même n’est précise qu’à 2,46 DPS près.

| Configuration | DPS WoWSims | DPS DeltaSim | Gain WoWSims | Gain DeltaSim et marge |
|---|---:|---:|---:|---:|
| Combat SS pré-raid | 1016,83 | 1017,77 | +0,00 | +0,00 ± 0,00 |
| Deathbringer en main droite | 1029,94 | 1030,64 | +13,11 | +12,87 ± 0,99 |
| Deathbringer en main gauche | 1008,13 | 1006,40 | -8,70 | -11,37 ± 1,29 |
| Deathbringer avec Croisé en main droite | 1052,92 | 1052,73 | +36,09 | +34,96 ± 0,96 |
| Deathbringer avec Croisé en main gauche | 1018,64 | 1018,35 | +1,81 | +0,59 ± 1,29 |
| Band of Fallen Ambition en anneau 1 | 1025,38 | 1024,38 | +8,55 | +6,61 ± 0,37 |
| Band of Fallen Ambition en anneau 2 | 1029,09 | 1028,23 | +12,26 | +10,46 ± 0,31 |

**Combats courts et effets**, 1 000 combats. Les quatre premières lignes durent 180, 45, 15 et 30 secondes. L’écart absolu moyen est de 0,20 %, le maximum de 0,56 %.

| Configuration | DeltaSim | WoWSims | Écart |
|---|---:|---:|---:|
| Raid | 1016,69 | 1017,62 | -0,09 % |
| Donjon | 1293,11 | 1300,44 | -0,56 % |
| Trash | 1525,51 | 1528,82 | -0,22 % |
| Burst | 1315,19 | 1321,62 | -0,49 % |
| Fiery Weapon | 1009,50 | 1010,84 | -0,13 % |
| Felstriker | 1009,10 | 1010,02 | -0,09 % |
| Slayer's Crest | 1043,80 | 1043,89 | -0,01 % |
| Earthstrike | 1021,33 | 1021,44 | -0,01 % |
| Renataki | 1000,55 | 1001,77 | -0,12 % |
| Darkmantle + Devilsaur | 1014,70 | 1017,76 | -0,30 % |
| Deathbringer + Felstriker | 1041,81 | 1045,64 | -0,37 % |
| Thunderfury | 1027,80 | 1028,07 | -0,03 % |

**Ensembles**, 1 000 combats. Deux pièces de Devilsaur donnent 2 % de toucher, quatre de Darkmantle rendent [20 points d’énergie](https://github.com/wowsims/forever/blob/55cd345487e2d4b3d993e616439817c986850e3b/sim/common/forever/items_sets.go#L530-L581), six ajoutent 40 de puissance d’attaque.

| Pièces portées | Toucher | PA | Regains d’énergie DeltaSim | WoWSims | DPS DeltaSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
| 1 Devilsaur / 3 Darkmantle | 12,30 % | 1199 | 0,00 | 0,00 | 935,42 | 940,02 |
| 2 Devilsaur / 3 Darkmantle | 14,30 % | 1238 | 0,00 | 0,00 | 972,47 | 974,01 |
| 2 Devilsaur / 4 Darkmantle | 14,30 % | 1265 | 7,07 | 6,99 | 1016,69 | 1017,62 |
| 2 Devilsaur / 5 Darkmantle | 14,80 % | 1258 | 7,13 | 7,05 | 1007,01 | 1008,00 |
| 2 Devilsaur / 6 Darkmantle | 12,80 % | 1305 | 6,92 | 6,92 | 1010,61 | 1014,27 |
| 1 Devilsaur / 4 Darkmantle | 12,30 % | 1244 | 6,88 | 6,99 | 983,57 | 987,62 |

**Une cape à suffixe et des épaules**, 5 000 combats : ce que change la pièce, contre deux sortes de cible.

| Remplacement | Cible | DeltaSim | WoWSims |
|---|---|---:|---:|
| Imperial Red Mantle | Générique | -10,45 | -10,16 |
| Imperial Red Mantle | Draconien | -17,18 | -16,89 |
| Wanderer’s Cloak of Power | Générique | +2,20 | +2,20 |

**Le nuage de Chained Essence of Eranikus**, 1 000 combats de 180 secondes. Neuf pulsations de 140 dégâts de Nature, doublées contre un Troll ([modèle](https://github.com/wowsims/forever/blob/55cd345487e2d4b3d993e616439817c986850e3b/sim/common/forever/items_trinkets.go#L408-L441)). Le DPS du nuage seul :

| Cible | DeltaSim | WoWSims |
|---|---:|---:|
| Humanoïde | 7,70 | 7,70 |
| Troll | 15,40 | 15,40 |

### Les effets passés en revue

[EFFETS.csv](EFFETS.csv) donne l’état de 392 effets de pièces et d’enchantements pour la rotation du Voleur.

| État de l’effet | Objets | Enchantements |
|---|---:|---:|
| Modélisé | 55 | 2 |
| Hors rotation : soin, défense, contrôle, tir | 299 | 9 |
| Fréquence à renseigner | 10 | 1 |
| Dégâts de l’invocation à mesurer | 9 | 0 |
| Non simulé | 7 | 0 |

**26 objets et 1 enchantement** sont encore annoncés « À vérifier » dans l’addon ([ce qu’il manque](docs/VOLEUR-CHASSEUR-PALADIN.md#les-effets-qui-ne-sont-pas-comptés)). Un effet modélisé n’est pas toujours comparé seul à la référence : quatorze le sont (`tests/c3_reference.py`).

## Limites

- Ces comparaisons portent sur des personnages choisis. Elles ne garantissent rien sur une autre combinaison, ni sur un vrai combat.
- La marge qu’affiche l’addon décrit le hasard des combats, pas les erreurs du modèle. Un petit gain peut être plus faible qu’elles, même après beaucoup de combats.
- Le personnage frappe sans arrêt, au contact, sans se déplacer hors de sa rotation, et ne meurt pas.
