# DeltaSim 0.18.0 • Comparaisons avec WoWSims Forever

## Lecture rapide

Références produites par le moteur Go de [WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527) à la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`, 1 000 combats par cas dans chaque moteur, hors jeu sous Lua 5.1. Aucune de ces valeurs n’est une mesure sur le client.

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,24 % | 0,30 % | 14 | 0,18 % |
| Chasseur | 35 | 0,41 % | 0,50 % | 25 | 0,96 % |
| Paladin | 13 | 0,48 % | 0,50 % | 10 | 0,30 % |

Les trois objectifs de travail à une cible sont atteints, avec peu de marge. Une moyenne ne garantit pas un verdict : les cas défavorables ci-dessous, les écarts entre pièces et les combats à plusieurs cibles comptent autant.

### Cas défavorables à une cible

| Rotation | Équipement | Durée | Buffs | Écart |
| --- | --- | ---: | --- | ---: |
| Survie hybride | Pré-raid | 45 s | Oui | +1,57 % |
| Vindicte | Phase 1 | 180 s | Oui | +1,53 % |
| Horion sacré | Pré-raid | 45 s | Oui | +1,22 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | -0,88 % |
| Horion sacré | Pré-raid | 180 s | Non | -0,84 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | -0,82 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | -0,79 % |
| Survie mêlée | Phase 1 | 180 s | Oui | -0,79 % |

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Torse retiré | -29,89 | -26,22 | -3,67 |
| Survie mêlée | Arme remplacée | +6,05 | +9,28 | -3,22 |
| Survie hybride | Bijou retiré | -17,97 | -15,18 | -2,79 |
| Maîtrise des bêtes | Bijou retiré | -12,89 | -10,13 | -2,77 |
| Précision | Arme remplacée | +17,98 | +20,67 | -2,68 |

Corrigé dans cette version : l’Esprit des classes à mana (bonus racial humain de 10 % et Marque du fauve, 114 au lieu de 86 avec buffs), vérifié comme les autres caractéristiques. La mana dépensée et régénérée par combat rejoint la référence. Les règles de rotation qui comptent à faible mana ont été portées avec lui : réévaluation après un temps de réaction quand rien n’est payable et à l’instant exact où une recharge se termine ; Récupération rapide à l’impact de la Morsure de serpent ; Marque du chasseur relancée ; Jugement d’autorité esquivable ; pour le Paladin Horion, sceau renouvelé dès 10 s restantes quand le reste est en recharge, Faveur divine dès que l’Horion sacré est prêt, et régénération pendant la seconde et demie qui sépare le Sceau du croisé du début du combat.

Ce dernier point vaut 13 points de mana et suffisait à changer le résultat du Paladin Horion de 4 %. À court de mana, sa rotation bascule entre deux régimes (plus de Jugements ou plus d’Horions) pour quelques points de mana : de 556 à 591 DPS pour ± 20 points au départ dans le modèle, et le neuvième Horion de la référence part avec 1,3 point de marge. Un écart de quelques pour cent sur ce profil, dans un sens ou dans l’autre, n’est donc pas significatif.

### Durée variable

Les mêmes 48 cas avec une durée tirée à ± 5 secondes, réglage par défaut de l’addon, 1 000 combats par moteur (`tests/varied_check.py`).

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,45 % | 1,01 % | 1,28 DPS | 2,72 DPS |
| Paladin | 13 | 0,53 % | 1,38 % | 1,34 DPS | 3,82 DPS |

Voleur, coups sans dégâts propres : la pose d’un Garrot, d’une Rupture ou d’une Exposition d’armure laisse rouler le poison et les effets de l’arme, pas ceux des autres objets ; la Marque de mort porte l’attribut Suppress Weapon Procs et seul le Totem Furie-des-vents peut la suivre. Comptés sur douze combats de référence : aucun poison ni effet d’objet après 151 Marques de mort, aucun Fouet de flammes après 133 poses de Garrot ou de Rupture. Les effets périodiques d’objets (saignements, poisons, brûlures) peuvent être critiques à chaque tick, pour les trois classes. L’écart moyen des 28 profils du Voleur est de 0,24 %.

Portés depuis la référence dans cette version, sans constante d’ajustement :

- **Chasseur hybride.** Le va-et-vient entre le point de tir et le corps à corps est simulé tel que la rotation de référence le joue : marches à la vitesse de course (enchantement des bottes compris), regard toutes les 150 à 350 ms, sorts mis en file 400 ms avant d’être prêts, Tir automatique relancé une vitesse d’arme après le coup de mêlée.
- **Chasseur mêlée.** Marche d’approche entre deux tirs, sortie sous Coup de trotteur pour reposer la Morsure de serpent, Salve d’ouverture dès cinq cibles. Tir rapide accélère aussi les coups de mêlée.
- **Chasseur, tous styles.** Le tir suivant est chronométré avant les hâtes que déclenche le tir en cours ; le familier attaque dès son arrivée (0,1 à 0,9 s) ; les ticks des pièges peuvent être critiques.
- **Paladin.** Sceau de piété à sa valeur de niveau 60, effets « chance au toucher » de l’arme sur ses coups, file d’attente des sorts, sceaux et Échos lus avec un temps de réaction, dernier tick de Consécration conservé.

Causes identifiées, non corrigées :

- **Combats de 45 secondes**, hybride et Horion au-dessus de +1 % : le Piège d’immolation s’arme en 0,8 à 1,6 s dans la référence, et un tir encore en vol à la fin du combat n’y compte pas.
- **Familiers** : familles sans Griffe à −1,5 % sur la part du familier, Chien du Magma à −5 %.
- **Vindicte en Phase 1**, +1,5 % : Jugement d’autorité 7 % trop fort par lancer avec cet équipement.
- **Chasseur mêlée** : un peu moins de Morsures de la mangouste que la référence, et l’écart à plusieurs cibles ci-dessous.

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat (1 à 4 pour le Voleur, durée 180 ± 5 s). Le gain est l’écart avec le cas à une cible du même moteur. Le moteur de référence n’a ni renforts temporaires ni pause : ces deux réglages de DeltaSim sont couverts par des tests de cohérence, sans comparaison chiffrée.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
| Voleur | 14 | 0,18 % | 0,47 % | 1,95 DPS |
| Chasseur | 25 | 0,96 % | 3,37 % | 6,14 DPS |
| Paladin | 10 | 0,30 % | 0,58 % | 0,98 DPS |

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mutilate · Pré-raid | 1 | 1068,10 | 1068,47 | -0,03 % | +0,00 | +0,00 |
| Mutilate · Pré-raid | 2 | 1073,75 | 1074,30 | -0,05 % | +5,65 | +5,82 |
| Mutilate · Pré-raid | 4 | 1082,74 | 1079,65 | +0,29 % | +14,63 | +11,18 |
| Combat SS · Pré-raid | 1 | 1014,27 | 1018,00 | -0,37 % | +0,00 | +0,00 |
| Combat SS · Pré-raid | 2 | 1166,45 | 1169,86 | -0,29 % | +152,18 | +151,86 |
| Combat SS · Pré-raid | 4 | 1175,01 | 1180,59 | -0,47 % | +160,74 | +162,59 |
| Backstab · Pré-raid | 1 | 958,27 | 957,10 | +0,12 % | +0,00 | +0,00 |
| Backstab · Pré-raid | 2 | 1094,37 | 1091,89 | +0,23 % | +136,10 | +134,79 |
| Backstab · Pré-raid | 4 | 1102,80 | 1102,67 | +0,01 % | +144,53 | +145,57 |
| Death Mark · Pré-raid | 1 | 1161,14 | 1160,46 | +0,06 % | +0,00 | +0,00 |
| Death Mark · Pré-raid | 2 | 1165,85 | 1163,54 | +0,20 % | +4,71 | +3,08 |
| Death Mark · Pré-raid | 4 | 1171,91 | 1171,92 | -0,00 % | +10,77 | +11,46 |
| Combat Venom · Pré-raid | 1 | 1042,07 | 1045,88 | -0,36 % | +0,00 | +0,00 |
| Combat Venom · Pré-raid | 2 | 1198,01 | 1196,08 | +0,16 % | +155,95 | +150,20 |
| Combat Venom · Pré-raid | 4 | 1200,17 | 1201,75 | -0,13 % | +158,10 | +155,87 |
| Hemo Seal Fate · Pré-raid | 1 | 1101,51 | 1103,90 | -0,22 % | +0,00 | +0,00 |
| Hemo Seal Fate · Pré-raid | 2 | 1108,25 | 1106,76 | +0,14 % | +6,74 | +2,86 |
| Hemo Seal Fate · Pré-raid | 4 | 1114,09 | 1114,29 | -0,02 % | +12,58 | +10,40 |
| Death Mark + SnD · Pré-raid | 1 | 1154,83 | 1159,31 | -0,39 % | +0,00 | +0,00 |
| Death Mark + SnD · Pré-raid | 2 | 1158,98 | 1162,40 | -0,29 % | +4,15 | +3,08 |
| Death Mark + SnD · Pré-raid | 4 | 1167,66 | 1170,37 | -0,23 % | +12,83 | +11,06 |
| Précision | 1 | 642,42 | 641,86 | +0,09 % | +0,00 | +0,00 |
| Précision | 2 | 668,07 | 672,21 | -0,62 % | +25,65 | +30,36 |
| Précision | 3 | 704,01 | 710,54 | -0,92 % | +61,59 | +68,68 |
| Précision | 4 | 729,09 | 722,53 | +0,91 % | +86,67 | +80,68 |
| Précision | 5 | 745,94 | 738,87 | +0,96 % | +103,52 | +97,01 |
| Précision | 8 | 794,58 | 786,32 | +1,05 % | +152,16 | +144,47 |
| Maîtrise des bêtes | 1 | 707,67 | 708,30 | -0,09 % | +0,00 | +0,00 |
| Maîtrise des bêtes | 2 | 722,36 | 721,99 | +0,05 % | +14,68 | +13,69 |
| Maîtrise des bêtes | 3 | 758,74 | 753,75 | +0,66 % | +51,06 | +45,45 |
| Maîtrise des bêtes | 4 | 764,49 | 761,53 | +0,39 % | +56,82 | +53,23 |
| Maîtrise des bêtes | 5 | 779,82 | 775,68 | +0,53 % | +72,15 | +67,39 |
| Maîtrise des bêtes | 8 | 827,65 | 821,85 | +0,71 % | +119,97 | +113,56 |
| Survie distance | 1 | 529,62 | 528,42 | +0,23 % | +0,00 | +0,00 |
| Survie distance | 2 | 556,21 | 552,95 | +0,59 % | +26,59 | +24,53 |
| Survie distance | 3 | 593,10 | 588,00 | +0,87 % | +63,48 | +59,59 |
| Survie distance | 4 | 607,96 | 605,90 | +0,34 % | +78,34 | +77,49 |
| Survie distance | 5 | 626,32 | 622,30 | +0,65 % | +96,70 | +93,88 |
| Survie distance | 8 | 681,21 | 678,18 | +0,45 % | +151,59 | +149,77 |
| Survie mêlée | 1 | 601,21 | 603,37 | -0,36 % | +0,00 | +0,00 |
| Survie mêlée | 2 | 600,02 | 606,92 | -1,14 % | -1,19 | +3,55 |
| Survie mêlée | 3 | 614,83 | 620,53 | -0,92 % | +13,62 | +17,16 |
| Survie mêlée | 4 | 626,17 | 632,56 | -1,01 % | +24,96 | +29,19 |
| Survie mêlée | 5 | 651,43 | 662,84 | -1,72 % | +50,22 | +59,47 |
| Survie mêlée | 8 | 706,99 | 731,63 | -3,37 % | +105,78 | +128,26 |
| Survie hybride | 1 | 629,40 | 628,62 | +0,13 % | +0,00 | +0,00 |
| Survie hybride | 2 | 672,14 | 667,92 | +0,63 % | +42,74 | +39,31 |
| Survie hybride | 3 | 720,94 | 712,86 | +1,13 % | +91,54 | +84,24 |
| Survie hybride | 4 | 735,17 | 729,47 | +0,78 % | +105,77 | +100,85 |
| Survie hybride | 5 | 782,38 | 767,41 | +1,95 % | +152,98 | +138,79 |
| Survie hybride | 8 | 880,70 | 865,33 | +1,78 % | +251,30 | +236,71 |
| Vindicte | 1 | 635,30 | 633,12 | +0,34 % | +0,00 | +0,00 |
| Vindicte | 2 | 667,37 | 665,58 | +0,27 % | +32,08 | +32,46 |
| Vindicte | 3 | 700,68 | 697,85 | +0,41 % | +65,38 | +64,73 |
| Vindicte | 4 | 732,25 | 730,42 | +0,25 % | +96,95 | +97,30 |
| Vindicte | 5 | 739,86 | 739,45 | +0,06 % | +104,57 | +106,33 |
| Vindicte | 8 | 762,14 | 759,17 | +0,39 % | +126,84 | +126,05 |
| Horion sacré | 1 | 562,54 | 560,87 | +0,30 % | +0,00 | +0,00 |
| Horion sacré | 2 | 593,24 | 592,23 | +0,17 % | +30,70 | +31,36 |
| Horion sacré | 3 | 624,99 | 621,41 | +0,58 % | +62,45 | +60,54 |
| Horion sacré | 4 | 653,44 | 651,31 | +0,33 % | +90,90 | +90,44 |
| Horion sacré | 5 | 661,09 | 657,91 | +0,48 % | +98,55 | +97,04 |
| Horion sacré | 8 | 678,65 | 678,36 | +0,04 % | +116,11 | +117,49 |

Mécaniques alignées sur la référence dans cette version : le Déluge de lames recopie aussi la frappe du Totem Furie-des-vents, que la Marque de mort continue d’ignorer ; le Piment souffle-de-dragon touche chaque cible ; le Chasseur en mêlée pose le Piège explosif dès deux cibles et canalise Salve dès cinq ; la frappe de Furie-des-vents du Chasseur est une attaque spéciale sans érafle ; Tranchant du prédateur n’augmente plus les critiques des coups blancs ; Discipline du survivant réduit la recharge des pièges et non leur coût ; la Consécration du Paladin Vindicte garde sa place dans la rotation quel que soit le nombre de cibles. Dans cette version, le Chasseur en mêlée pose aussi la Morsure de serpent sur trois cibles en approchant et ouvre par Salve dès cinq cibles, et la Consécration du Paladin Horion rejoint la référence (elle était 16 % au-dessus par lancer). Restent approximatifs : les techniques de zone des familiers et le Chasseur en mêlée au-delà de quatre cibles, où la référence lance plus de Salves.

## Tenue, Combat et Bilan

`tests/scenarios.py` exécute trois scénarios par classe dans le client simulé, sur les fichiers de l’archive. **Tenue** : chaque fiche construite par la recherche est contrôlée contre l’inventaire physique (exemplaires, objets uniques, mains, enchantement du slot porté), le parcours exhaustif est recompté indépendamment et les paires d’armes sont essayées ensemble. **Combat** : une cible, des renforts absents ou une pause vide redonnent le résultat monocible à l’identique ; limites par technique, fenêtres de renforts, pause et bornes de saisie. **Bilan** : l’imitation de `C_DamageMeter` suit la documentation Blizzard, ses valeurs protégées échouent à la moindre utilisation ; aucune lecture en combat, aucune donnée d’un autre joueur conservée, un combat illisible est signalé au lieu d’être remplacé par le précédent. Un balayage statique vérifie l’absence d’appel pour équiper, acheter, lancer un jet, écrire dans le chat ou lire le journal de combat. Ces contrôles ne remplacent pas un essai sur le client.

## Chasseur et Paladin

Comparaison hors jeu avec les moteurs [Chasseur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/hunter) et [Paladin](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/paladin) et les rotations des deux spécialisations DPS de la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. Les deux moteurs utilisent chacun 1 000 combats par configuration. Le personnage est humain, de niveau 60, face à une cible générique de niveau 63 avec 3 731 d’armure. Les affaiblissements sont activés, sans consommables. Les cas de 45 ou 180 secondes ont une durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS |
| --- | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,41 % | 1,57 % | 1,76 DPS |
| Paladin | 13 | 0,48 % | 1,53 % | 0,99 DPS |

Les caractéristiques calculées avant combat ont été vérifiées pour les 48 cas. Sur cet échantillon, l’écart absolu moyen de DPS est de **0,43 %**. Ces comparaisons servent au développement et ne garantissent pas la précision pour une autre combinaison. Elles ne constituent pas une mesure en jeu. Les déplacements du Chasseur hybride, le choix des rangs à faible mana, les familiers et le calendrier des sceaux restent approximatifs. Les effets spéciaux et ensembles ne sont pas tous couverts.

### Écart lors d’un changement de pièce

Chaque variante reprend la configuration pré-raid avec buffs sur 180 secondes. Une seule pièce change et les remplacements conservent le même enchantement. La dernière colonne donne la différence entre les deux variations. Les deux moteurs donnent le même sens de variation dans **21 cas sur 21**. Une petite différence mérite une vérification, même si les deux DPS totaux sont proches.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Arme remplacée | +17,98 | +20,67 | -2,68 |
| Précision | Bijou retiré | -11,12 | -10,92 | -0,20 |
| Précision | Torse retiré | -29,89 | -26,22 | -3,67 |
| Maîtrise des bêtes | Arme remplacée | +19,63 | +21,42 | -1,79 |
| Maîtrise des bêtes | Bijou retiré | -12,89 | -10,13 | -2,77 |
| Maîtrise des bêtes | Torse retiré | -41,33 | -40,11 | -1,22 |
| Survie distance | Arme remplacée | +19,55 | +18,17 | +1,37 |
| Survie distance | Bijou retiré | -9,72 | -9,12 | -0,60 |
| Survie distance | Torse retiré | -32,07 | -32,91 | +0,84 |
| Survie mêlée | Arme remplacée | +6,05 | +9,28 | -3,22 |
| Survie mêlée | Bijou retiré | -15,85 | -13,33 | -2,52 |
| Survie mêlée | Torse retiré | -27,24 | -26,29 | -0,96 |
| Survie hybride | Arme remplacée | +10,09 | +9,60 | +0,49 |
| Survie hybride | Bijou retiré | -17,97 | -15,18 | -2,79 |
| Survie hybride | Torse retiré | -39,38 | -40,64 | +1,26 |
| Vindicte | Arme remplacée | +22,12 | +21,73 | +0,39 |
| Vindicte | Bijou retiré | -13,29 | -12,63 | -0,65 |
| Vindicte | Torse retiré | -28,31 | -28,12 | -0,19 |
| Horion sacré | Arme remplacée | +22,78 | +24,24 | -1,46 |
| Horion sacré | Bijou retiré | -8,22 | -6,23 | -1,98 |
| Horion sacré | Torse retiré | -9,46 | -10,72 | +1,26 |

### Résultats des combats

| Rotation | Équipement | Durée | Buffs | DPS DeltaSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Précision | Pré-raid | 180 s | Non | 508,46 | 506,51 | +0,38 % |
| Précision | Pré-raid | 180 s | Oui | 642,42 | 641,86 | +0,09 % |
| Précision | Phase 1 | 180 s | Oui | 782,06 | 786,56 | -0,57 % |
| Précision | Pré-raid | 45 s | Oui | 904,68 | 907,42 | -0,30 % |
| Précision | Arme remplacée | 180 s | Oui | 660,40 | 662,52 | -0,32 % |
| Précision | Bijou retiré | 180 s | Oui | 631,30 | 630,93 | +0,06 % |
| Précision | Torse retiré | 180 s | Oui | 612,53 | 615,64 | -0,50 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Non | 579,56 | 578,04 | +0,26 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Oui | 707,67 | 708,30 | -0,09 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | 840,55 | 847,54 | -0,82 % |
| Maîtrise des bêtes | Pré-raid | 45 s | Oui | 938,71 | 933,43 | +0,57 % |
| Maîtrise des bêtes | Arme remplacée | 180 s | Oui | 727,31 | 729,72 | -0,33 % |
| Maîtrise des bêtes | Bijou retiré | 180 s | Oui | 694,78 | 698,17 | -0,49 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | 666,35 | 668,19 | -0,28 % |
| Survie distance | Pré-raid | 180 s | Non | 405,09 | 404,45 | +0,16 % |
| Survie distance | Pré-raid | 180 s | Oui | 529,62 | 528,42 | +0,23 % |
| Survie distance | Phase 1 | 180 s | Oui | 658,59 | 656,23 | +0,36 % |
| Survie distance | Pré-raid | 45 s | Oui | 746,18 | 743,68 | +0,34 % |
| Survie distance | Arme remplacée | 180 s | Oui | 549,17 | 546,59 | +0,47 % |
| Survie distance | Bijou retiré | 180 s | Oui | 519,90 | 519,29 | +0,12 % |
| Survie distance | Torse retiré | 180 s | Oui | 497,55 | 495,50 | +0,41 % |
| Survie mêlée | Pré-raid | 180 s | Non | 429,61 | 431,20 | -0,37 % |
| Survie mêlée | Pré-raid | 180 s | Oui | 601,21 | 603,37 | -0,36 % |
| Survie mêlée | Phase 1 | 180 s | Oui | 697,09 | 702,66 | -0,79 % |
| Survie mêlée | Pré-raid | 45 s | Oui | 865,37 | 866,07 | -0,08 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | 607,26 | 612,65 | -0,88 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | 585,36 | 590,04 | -0,79 % |
| Survie mêlée | Torse retiré | 180 s | Oui | 573,97 | 577,09 | -0,54 % |
| Survie hybride | Pré-raid | 180 s | Non | 422,83 | 421,50 | +0,31 % |
| Survie hybride | Pré-raid | 180 s | Oui | 629,40 | 628,62 | +0,13 % |
| Survie hybride | Phase 1 | 180 s | Oui | 801,98 | 798,90 | +0,39 % |
| Survie hybride | Pré-raid | 45 s | Oui | 928,01 | 913,69 | +1,57 % |
| Survie hybride | Arme remplacée | 180 s | Oui | 639,49 | 638,21 | +0,20 % |
| Survie hybride | Bijou retiré | 180 s | Oui | 611,43 | 613,43 | -0,33 % |
| Survie hybride | Torse retiré | 180 s | Oui | 590,03 | 587,98 | +0,35 % |
| Vindicte | Pré-raid | 180 s | Non | 394,09 | 392,94 | +0,29 % |
| Vindicte | Pré-raid | 180 s | Oui | 635,30 | 633,12 | +0,34 % |
| Vindicte | Phase 1 | 180 s | Oui | 713,27 | 702,54 | +1,53 % |
| Vindicte | Pré-raid | 45 s | Oui | 753,05 | 752,44 | +0,08 % |
| Vindicte | Arme remplacée | 180 s | Oui | 657,42 | 654,85 | +0,39 % |
| Vindicte | Bijou retiré | 180 s | Oui | 622,01 | 620,49 | +0,25 % |
| Vindicte | Torse retiré | 180 s | Oui | 606,99 | 605,00 | +0,33 % |
| Horion sacré | Pré-raid | 180 s | Non | 355,41 | 358,44 | -0,84 % |
| Horion sacré | Pré-raid | 180 s | Oui | 562,54 | 560,87 | +0,30 % |
| Horion sacré | Pré-raid | 45 s | Oui | 678,70 | 670,52 | +1,22 % |
| Horion sacré | Arme remplacée | 180 s | Oui | 585,32 | 585,11 | +0,04 % |
| Horion sacré | Bijou retiré | 180 s | Oui | 554,32 | 554,64 | -0,06 % |
| Horion sacré | Torse retiré | 180 s | Oui | 553,08 | 550,15 | +0,53 % |

### Dégâts du familier

Le modèle Maîtrise des bêtes pré-raid combat 180 secondes avec les buffs de raid. Chaque famille est comparée sur 500 combats par moteur. Les deux colonnes de DPS mesurent uniquement le familier permanent, sans les faucons. L’écart absolu moyen sur cette contribution est de 1,15 %. L’écart sur le total inclut le Chasseur, le familier et les faucons.

| Famille | DPS du familier DeltaSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
| Araignée | 163,33 | 164,19 | -0,52 % | -0,28 % |
| Charognard | 189,41 | 190,70 | -0,68 % | -0,20 % |
| Chauve-souris | 160,56 | 162,95 | -1,47 % | -0,82 % |
| Chien du Magma | 193,36 | 203,83 | -5,13 % | -1,94 % |
| Crabe | 180,42 | 181,00 | -0,32 % | -0,08 % |
| Crocilisque | 150,36 | 152,66 | -1,51 % | -0,82 % |
| Félin | 210,51 | 210,87 | -0,17 % | +0,01 % |
| Gorille | 153,28 | 155,60 | -1,49 % | -0,82 % |
| Haut-trotteur | 150,24 | 151,49 | -0,83 % | -0,73 % |
| Hyène | 150,36 | 152,66 | -1,51 % | -0,82 % |
| Loup | 159,41 | 160,84 | -0,89 % | -0,55 % |
| Oiseau de proie | 202,23 | 202,66 | -0,21 % | -0,06 % |
| Ours | 173,83 | 174,89 | -0,61 % | -0,12 % |
| Raptor | 208,52 | 209,43 | -0,43 % | -0,09 % |
| Renard | 156,01 | 155,58 | +0,27 % | -0,13 % |
| Sanglier | 135,80 | 137,88 | -1,51 % | -0,49 % |
| Scorpide | 174,70 | 177,14 | -1,38 % | -0,56 % |
| Serpent des vents | 200,22 | 197,56 | +1,34 % | +0,25 % |
| Tortue | 135,80 | 137,96 | -1,57 % | -0,81 % |

Le client Lua simulé contrôle aussi la reprise des sauvegardes EP, les changements de mode, l’import des talents, les neuf onglets, les comparaisons de profils, les sacs, les infobulles et les favoris. Les tests EP vérifient séparément les poids fixes et les règles d’équipement.

## Comparaisons de DPS du Voleur

Sur les 28 configurations testées, l’écart absolu moyen entre les DPS est de **0,24 %** et le maximum de **0,71 %**. L’écart signé moyen de -0,09 % indique que DeltaSim tend à sous-estimer les DPS sur cet échantillon. Le pourcentage prend le résultat de WoWSims comme dénominateur.

Les 11 caractéristiques vérifiées sur chaque configuration concordent à 0,00001 près. Il s’agit de la force, de l’agilité, de la puissance d’attaque, du toucher et du critique pour les attaques et les sorts, de l’expertise, du multiplicateur de hâte, de la pénétration d’armure et du bonus fixe aux dégâts physiques. Le critique tient compte du type d’arme en main droite.

## Résultats

Chaque moteur a simulé 1 000 combats indépendants par case de DPS. La graine de départ vaut 12345. Les générateurs des deux moteurs diffèrent. Les deux colonnes « Écart » donnent DeltaSim par rapport à WoWSims.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Mutilate · Pré-raid | 675,76 | 680,59 | +0,71 % | 1068,47 | 1068,10 | -0,03 % |
| Mutilate · BiS | 743,78 | 742,47 | -0,18 % | 1153,36 | 1151,29 | -0,18 % |
| Combat SS · Pré-raid | 592,02 | 590,88 | -0,19 % | 1018,00 | 1014,27 | -0,37 % |
| Combat SS · BiS | 686,30 | 683,54 | -0,40 % | 1152,87 | 1152,96 | +0,01 % |
| Backstab · Pré-raid | 598,26 | 598,51 | +0,04 % | 957,10 | 958,27 | +0,12 % |
| Backstab · BiS | 665,08 | 666,24 | +0,18 % | 1066,87 | 1066,14 | -0,07 % |
| Death Mark · Pré-raid | 705,27 | 701,61 | -0,52 % | 1160,46 | 1161,14 | +0,06 % |
| Death Mark · BiS | 795,80 | 798,19 | +0,30 % | 1278,29 | 1278,53 | +0,02 % |
| Combat Venom · Pré-raid | 625,12 | 622,47 | -0,43 % | 1045,88 | 1042,07 | -0,36 % |
| Combat Venom · BiS | 714,06 | 715,16 | +0,15 % | 1167,29 | 1172,10 | +0,41 % |
| Hemo Seal Fate · Pré-raid | 657,92 | 658,22 | +0,04 % | 1103,90 | 1101,51 | -0,22 % |
| Hemo Seal Fate · BiS | 731,82 | 731,15 | -0,09 % | 1203,93 | 1204,21 | +0,02 % |
| Death Mark + SnD · Pré-raid | 694,29 | 689,66 | -0,67 % | 1159,31 | 1154,83 | -0,39 % |
| Death Mark + SnD · BiS | 784,31 | 780,79 | -0,45 % | 1272,33 | 1270,63 | -0,13 % |

## Conditions et portée

- Voleur humain niveau 60, une cible niveau 63 de dos, 3 731 d’armure, durée 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas. Les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil.
- La série « raid » ajoute les améliorations, consommables et deux pierres à aiguiser du scénario de référence. Elle correspond au bouton **Appliquer le raid** sans surcharge de poison. La série « sans raid » conserve les poisons et les affaiblissements de cible. Pour la reproduire, clique sur **Tout retirer** puis remets les deux poisons.
- Les douze premiers profils suivent les [ensembles de référence du simulateur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage disponibles. Ces deux configurations supplémentaires ont été exécutées dans les deux moteurs.
- Les résultats de référence viennent du [moteur Go](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/rogue) avec sa base intégrée et sa [rotation par défaut](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/apls/default.apl.json). La comparaison a utilisé Lua 5.1 hors jeu. Le seuil de 2 % sert au test de régression de ces profils. Il ne garantit aucune précision sur un autre équipement ou sur un combat réel.
- L’intervalle à 95 % affiché dans l’addon décrit le bruit d’échantillonnage, avec approximation normale. Il ne couvre ni les mécaniques absentes ni les différences de modèle. Pour deux configurations identiques, les mêmes graines donnent un écart nul. De petits gains peuvent rester plus faibles que les erreurs de modèle, même avec de nombreuses itérations.

## Couverture technique

Le test de catalogue construit des profils et lance des combats courts pour les objets et les enchantements. Il vérifie aussi la résolution de 17 601 associations d’objet et de suffixe. Les tests parcourent 54 talents, neuf races, huit types de créature et les entrées de buffs et consommables. Ce contrôle vérifie le fonctionnement du code. Les 28 comparaisons ci-dessus portent uniquement sur les profils du tableau.

Les 391 avertissements de la version 0.3.0 sont détaillés dans [EFFETS.csv](EFFETS.csv).

| État de l’effet | Objets | Enchantements |
|---|---:|---:|
| Modélisé avec les paramètres intégrés | 41 | 2 |
| Modélisé après saisie d’une fréquence | 15 | 1 |
| Sans apport retenu dans la rotation étudiée | 274 | 9 |
| Non simulé | 49 | 0 |

**59 objets et 1 enchantement** déclenchent encore un avertissement. [Effets-a-verifier.csv](Effets-a-verifier.csv) en donne la liste. Une fréquence manquante vaut zéro tant que l’utilisateur ne la renseigne pas. Les statistiques permanentes reconnues restent incluses. La catégorie hors rotation regroupe notamment soins, défense, contrôle et effets à distance.

Les tests en Lua lancent des combats avec chacun des 56 nouveaux objets et les trois enchantements. Ils contrôlent notamment le toucher en main gauche, un gardien, les fréquences manuelles et la condition de cible mécanique. Les gardiens, les déclenchements par sort et les dégâts périodiques restent des estimations. Les 28 références du tableau ne mesurent pas la précision individuelle des nouveaux effets.

## Disponibilité du contenu en 0.11.1

Le filtre utilise la [phase active](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/sim/constants/other.ts) et la [classification des objets et enchantements](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/proto/ui.proto) de la même révision que le catalogue. À la publication de la 0.11.1, la phase 1 regroupait 3 809 objets et 173 enchantements. La valeur 2 indiquait une phase inconnue pour 323 objets et 31 enchantements. Le sélecteur permet de les inclure explicitement.

Les tests hors jeu contrôlent la liste des instances, la recherche d’un objet de Naxxramas, le filtrage des enchantements, la conservation des favoris et le retour au réglage par défaut. Une deuxième session Lua recharge le choix du personnage sauvegardé.

## Journal et mises à jour en 0.11.0

Le catalogue a été régénéré depuis [WoWSims Forever, révision a7ab36f9](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527). Cette version comprend 4 132 objets, 204 sorts d’application distincts et 3 076 objets de provenance connue. Le contrôle vérifie les 112 fréquences de déclenchement comparables par identifiant de pièce et de sort. Il vérifie la correspondance des données, sans garantir le comportement de chaque effet en combat. Les prix de 164 recettes ou produits peuvent être estimés si Auctionator possède une cotation complète.

Le test de Crusader vérifie que le survol et l’icône utilisent le sort d’application 20034. Le déclenchement Holy Strength 20007 reste un effet de combat. Les enchantements de gants et d’arme donnant 15 Agilité partagent l’effet 2564. Ils utilisent désormais leurs recettes respectives 25080 et 23800. La révision fournit aussi les fréquences de Riftbite et Excavator’s Brand. La cible générique n’incante pas, ce qui exclut le multiplicateur conditionnel de Riftbite.

Le journal est testé avec des changements de filtre, la recherche d’Onyxia, les phases, les écrans de prix et d’infobulles, puis un aller-retour entre le classement et une instance. Les sept modèles sont évalués sur la même fiche quand leurs armes le permettent. Le DPS d’une variante retenue est vérifié avec une simulation directe avant toute utilisation en jeu.

## Guide d’équipement et combats courts en 0.10.0

Le moteur attend la fin de la récupération globale pour le thé de chardon. La priorité de Poussée d’adrénaline sous Débiter reste applicable quand la technique raciale de camouflage est absente. Les douze tests supplémentaires comparent le DPS total, avec 1 000 combats par moteur et par cas. L’écart absolu moyen est de **0,32 %**, le maximum de **0,62 %**. Ces écarts portent sur les personnages complets. Ils ne mesurent pas isolément la précision de chaque déclenchement ou du gain entre deux pièces.

| Configuration | RogueSim | WoWSims | Écart |
|---|---:|---:|---:|
| Raid | 1014,27 | 1018,00 | -0,37 % |
| Donjon | 1289,20 | 1297,24 | -0,62 % |
| Trash | 1526,89 | 1528,14 | -0,08 % |
| Burst | 1319,36 | 1325,36 | -0,45 % |
| Fiery Weapon | 1009,62 | 1013,48 | -0,38 % |
| Felstriker | 1008,58 | 1012,21 | -0,36 % |
| Slayer's Crest | 1041,48 | 1044,97 | -0,33 % |
| Earthstrike | 1019,00 | 1022,46 | -0,34 % |
| Renataki | 997,63 | 1001,60 | -0,40 % |
| Darkmantle + Devilsaur | 1012,83 | 1014,76 | -0,19 % |
| Deathbringer + Felstriker | 1042,18 | 1042,19 | -0,00 % |
| Thunderfury | 1026,06 | 1029,27 | -0,31 % |

Les tests Lua vérifient les deux remplacements simultanés et les résultats individuels après permutation des objets dans le sac, l’enchantement porté, les filtres par source, le classement par instance, la lecture de la banque ouverte et une comparaison directe à 1 000 combats. Ils contrôlent aussi les prix absents, le survol avec Maj, les favoris, le changement de cible, les jets de groupe et l’interruption en combat.

Le test de persistance sérialise les données de sauvegarde et recharge le manifeste dans deux autres machines Lua. À conditions égales, la comparaison automatique et le guide ne relancent aucun combat pour la pièce testée. Une armure différente invalide les deux résultats.

Les événements du client, les infobulles, la banque et les prix d’Auctionator sont simulés dans les tests. Les aperçus utilisent des icônes de démonstration. La compatibilité avec les interfaces personnalisées et les temps réels dans WoW restent à contrôler en jeu.

## Capes à suffixe et épaules en 0.9.1

Le test reprend le modèle Combat SS pré-raid avec buffs de raid, Wyrmhide Spaulders sans enchantement et Serpentskin Cloak enchantée +3 Agilité. Chacun des deux moteurs simule 5 000 combats par configuration. Une seule pièce change à la fois. Les valeurs sont des variations moyennes de DPS pour ce modèle. Elles ne prédisent pas le résultat exact du personnage des captures.

| Remplacement | Cible | RogueSim | WoWSims Forever |
|---|---|---:|---:|
| Imperial Red Mantle | Générique | -10,10 | -11,28 |
| Imperial Red Mantle | Draconien | -16,82 | -18,01 |
| Wanderer’s Cloak of Power | Générique | +2,23 | +2,17 |

Le remplacement des épaules retire 1,5 point de toucher et 12 PA, ou 30 PA face à un draconien. Il apporte 4 Agilité et 15 Intelligence avant buffs. Pour les capes, le bonus 12733 apporte 26 PA et les deux pièces gardent +3 Agilité. Les cinq configurations concordent sur la PA effective, l’agilité et les deux valeurs de toucher. Le test Go inclut dans la PA effective les bonus spécifiques à la cible.

Les liens reconstitués couvrent les bonus Forever, les anciens suffixes, les liens tronqués, les bonus contradictoires, les sacs et les jets. L’audit teste la lecture des 17 601 couples du catalogue à partir de liens à plusieurs bonus. Le test de survol prolonge une série imprécise de 60 à 200 combats et vérifie la réutilisation des tirages en mémoire. La marge statistique reste approximative. Elle ne tient pas compte des limites du modèle.

## Ensembles et enchantements en 0.9.0

Sur le profil Combat SS pré-raid, chaque moteur a simulé 1 000 combats pour chacun des six équipements. Le toucher et la puissance d’attaque sont identiques dans les deux moteurs. Les colonnes de déclenchements indiquent le nombre moyen de regains d’énergie de Darkmantle par combat.

| Pièces équipées | Toucher | PA | Regains RogueSim | Regains WoWSims | DPS RogueSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
| 1 Devilsaur / 3 Darkmantle | 12,30 % | 1199 | 0,00 | 0,00 | 935,87 | 938,40 |
| 2 Devilsaur / 3 Darkmantle | 14,30 % | 1238 | 0,00 | 0,00 | 972,30 | 975,53 |
| 2 Devilsaur / 4 Darkmantle | 14,30 % | 1265 | 7,09 | 7,25 | 1014,27 | 1018,00 |
| 2 Devilsaur / 5 Darkmantle | 14,80 % | 1258 | 7,11 | 7,02 | 1005,52 | 1008,90 |
| 2 Devilsaur / 6 Darkmantle | 12,80 % | 1305 | 6,85 | 7,01 | 1009,11 | 1010,82 |
| 1 Devilsaur / 4 Darkmantle | 12,30 % | 1244 | 6,84 | 6,89 | 982,22 | 985,70 |

Les [gants et jambières Devilsaur](https://www.wowhead.com/forever/item=15063/devilsaur-gauntlets) donnent ensemble 2 % de toucher. Le [bonus de Darkmantle](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_sets.go#L530-L581) peut rendre 20 points d’énergie dès quatre pièces, y compris sur une attaque réussie du Totem Furie-des-vents. Le bonus de 40 PA s’ajoute à six pièces. Le test Lua ajoute et retire les pièces une par une. Les totaux de PA du tableau dépendent également des statistiques propres aux pièces remplacées.

Les autres tests vérifient le déclenchement simultané de la perte d’un bonus et du gain d’un autre, les conditions de cible humanoïde, les coûts en énergie, le maintien de l’enchantement de chaque emplacement et l’absence de résultat trompeur quand l’enchantement porté est illisible. Ces tests ne garantissent pas la prise en charge exhaustive de tous les ensembles du jeu.

## Chained Essence of Eranikus en 0.8.2

L’objet 10455 déclenche le nuage 12766. Le [modèle de WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_trinkets.go#L408-L444) et ses [tests du bijou](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_trinkets_test.go#L365-L464) retiennent neuf pulsations du sort 1300240, de la seconde 2 à la seconde 18. Chaque pulsation vérifie le toucher des sorts et inflige 140 dégâts de Nature avant les modificateurs, doublés si la cible est un Troll. Le critique de base du voleur est nul pour ce sort. Le nuage ne bénéficie ni de sa puissance des sorts ni du critique de son équipement.

Les deux moteurs ont exécuté 1 000 combats de 180 secondes par cible, avec le profil Combat SS pré-raid en conditions de raid et le bijou dans le premier emplacement. Ce tableau isole le DPS du nuage sur une seule cible de niveau 63 présente pendant toute la durée de l’effet.

| Cible | RogueSim | WoWSims |
|---|---:|---:|
| Humanoïde | 7,47 | 7,51 |
| Troll | 14,94 | 15,02 |

Le test Lua vérifie également les deux emplacements, les combats courts, les ratés, le délai partagé des bijoux et la réutilisation après 600 secondes. Si une rotation personnalisée ne prévoit ni Débiter ni Marque de mort, RogueSim suppose que le bijou est utilisé dès sa disponibilité. Le simulateur reste monocible et suppose le bijou disponible au début de chaque combat.

## Couleurs des écarts en 0.8.1

Le test hors jeu compare deux emplacements d’une même arme. Un gain de 3,5 DPS avec une marge de 5,0 reste vert et porte un point d’interrogation dans l’infobulle. Une baisse de 8,0 DPS avec une marge de 2,0 apparaît en rouge. Le test vérifie aussi les valeurs nulles et les estimations, le détail du butin, la fenêtre de jet et la variation sur les onglets Personnage et Dégâts.

## Comparaison automatique en 0.8.0

Le mode auto utilise les mêmes profils, tirages et écarts appariés que **Sacs & butin**. Le calcul porte sur 60 combats par configuration avec une première estimation à 12. Il vise 2 ms de simulation par image en arrière-plan. Pour un survol, il utilise le budget de la fiche dans la limite de 5 ms. Ces budgets ne constituent pas une garantie de durée. Une simulation manuelle ou un jet de groupe peut interrompre le travail de fond. La file reprend hors combat.

Les tests hors jeu démarrent le mode auto sur un client simulé sans ouvrir RogueSim. Ils vérifient les sacs, les onglets de banque personnels et de compte, le retrait de ces onglets après fermeture et le calcul des liens reçus. Ils contrôlent les doublons, les enchantements et suffixes, l’invalidation après changement de cible ou de pièce portée et la conservation des résultats après une modification d’équipement limitée au simulateur.

Le test d’infobulle contrôle l’affichage du calcul en cours puis de la marge à 95 %, les deux emplacements d’une arme et le déplacement du curseur vers un autre objet. Il vérifie la conservation des lignes du client et des autres addons. Il ne valide pas le rendu exact, les performances en jeu ni chaque gestionnaire de sacs tiers. Les chiffres ci-dessus sur 1 000 combats et ci-dessous sur 2 000 combats concernent le modèle de calcul. La marge sur 60 combats est généralement plus grande.

## Infobulles de comparaison en 0.7.1

Le test reproduit le parcours **Sacs & butin → Essayer → Personnage → survol** avec la comparaison automatique du client simulée. La version 0.7.0 pouvait repositionner la première infobulle du jeu sur la seconde. La 0.7.1 utilise deux infobulles WoW réservées à RogueSim pour la pièce simulée et la pièce portée à l’emplacement choisi. Les cadres de comparaison du jeu restent sous le contrôle du client.

Le test couvre les deux mains, le deuxième anneau et le premier bijou à quatre positions ou largeurs d’écran. Il vérifie aussi la fermeture des infobulles lors du changement de page et l’arrivée tardive des données d’objet. Les mesures de placement utilisent des cadres simulés hors jeu. Le rendu avec les autres addons reste à vérifier dans WoW. Le moteur de calcul et les données de la 0.7.0 sont inchangés.

## Comparaison des sacs et du butin en 0.7.0

Pour contrôler les écarts de DPS indiqués pendant un jet, les deux moteurs ont simulé un Voleur humain Combat SS pré-raid en conditions de raid. La puissance des deux armes et les bonus d’ensemble sont recalculés pour chaque remplacement. Chacune des sept lignes a été jouée **2 000 fois dans chaque moteur**, avec la graine 12345. Ce test supplémentaire porte sur du matériel de démonstration. Les 28 références en tête de rapport restent calculées séparément.

| Configuration | DPS WoWSims | DPS RogueSim | Gain WoWSims | Gain RogueSim et marge à 95 % |
|---|---:|---:|---:|---:|
| Combat SS pré-raid | 1017,03 | 1014,06 | +0,00 | +0,00 ± 0,00 |
| Deathbringer en main droite | 1030,55 | 1028,68 | +13,52 | +14,62 ± 2,62 |
| Deathbringer en main gauche | 1007,57 | 1005,19 | -9,46 | -8,86 ± 2,66 |
| Deathbringer avec Croisé en main droite | 1052,48 | 1049,61 | +35,45 | +35,56 ± 2,74 |
| Deathbringer avec Croisé en main gauche | 1016,76 | 1017,10 | -0,27 | +3,04 ± 2,65 |
| Band of Fallen Ambition en anneau 1 | 1025,05 | 1021,77 | +8,03 | +7,71 ± 2,16 |
| Band of Fallen Ambition en anneau 2 | 1028,89 | 1025,51 | +11,87 | +11,45 ± 2,16 |

Les deux essais de Deathbringer sans enchantement sont désormais des témoins manuels. Les comparaisons de butin conservent automatiquement Croisé pour cet équipement. Pour Deathbringer (17068) sans enchantement, les deux moteurs trouvent un gain en main droite et une perte en main gauche. Après reprise de Croisé (1900) en main gauche, WoWSims trouve -0,27 DPS et DeltaSim +3,04 ± 2,65 DPS. Le signe du gain est sensible à l’échantillon. Le contrôle complémentaire de 8 000 combats est reproductible avec `python tests/loot_reference.py --offhand`. Pour Band of Fallen Ambition (280212), les deux moteurs préfèrent remplacer le deuxième anneau. L’écart maximal entre les gains moyens des deux moteurs est de **3,31 DPS** sur ces cas.

Le point de départ utilise les pièces portées et la préparation de la fiche. Chaque variante change un seul emplacement. Le calcul associe chaque combat à son équivalent avec la même graine et estime l’incertitude de la différence. Pour deux emplacements valides, la marge utilise une correction de Bonferroni pour deux comparaisons. Les marges sont indicatives, en particulier lors de l’aperçu à 12 combats. Elles ne couvrent pas les erreurs de modélisation.

Les tests hors jeu contrôlent la lecture des sacs, les enchantements et suffixes des liens, les deux emplacements, les pièces uniques, les déplacements dans les sacs et les données de lien tardives. Les scénarios de jets couvrent la file d’attente, le décompte, la fermeture, l’expiration, la désactivation de la fenêtre, l’entrée et la sortie de combat. Le test de prolongation de 60 à 200 combats par configuration contrôle les résultats et le nombre d’itérations. Les boutons de jet et d’équipement du jeu restent indépendants. Les tests utilisent une imitation des événements du client Forever. La vérification visuelle et le chronométrage en jeu restent à faire.

## Icônes de la 0.6.0

Les tests vérifient les associations d’icônes des 204 enchantements, des pierres et huiles et des sources de dégâts rencontrées sur les 14 modèles. Les textures réelles et les infobulles WoW restent à contrôler dans le client.

## Correctif d’affichage 0.5.1

Le test de régression clique sur **Préparation**, **Tout retirer**, puis **Personnage**. Il vérifie les deux chemins de retour, les 16 combinaisons de poisons et de pierres des deux mains, un calcul sans préparation et la reprise de la navigation après une erreur d’affichage provoquée. Ce correctif ne modifiait pas le moteur de calcul.

## Fiche unique en 0.5.0

Sur le banc de test Lua 5.1, le personnage importé est un Voleur Combat et le modèle chargé est Mutilate BiS en raid. La 0.4.0 simule les deux. La 0.5.0 calcule uniquement la fiche affichée. La valeur de cette fiche est identique à 0,0000001 de DPS près dans les deux versions. Le nombre de combats passe de 400 à 200 et le temps de calcul de 1,46 s à 0,73 s. Les appels à la mise à jour avant la première estimation passent de 30 à 15. La durée réelle dans WoW dépend du client et du matériel.

Les tests du client simulé vérifient la reprise des sauvegardes 0.4, la modification de la fiche, le suivi des emplacements, les 14 préparations de raid, le retour au personnage, les infobulles différées, la rotation et le zoom du modèle, l’annulation du calcul, le cache et le DPS après une modification. Les aperçus utilisent une illustration originale et des icônes de démonstration. La validation visuelle 3D dans le client WoW reste à faire.

## Historique des performances de la 0.4.0

Le test compare les versions 0.3.0 et 0.4.0 en Lua 5.1 sur le même poste, à graines identiques. Les 1 400 combats du test principal et les 928 essais complémentaires conservent les mêmes DPS à 0,0000001 près pour les configurations communes. Le moteur évite de réévaluer les priorités quand aucune action ne peut encore se déclencher.

| Mesure hors jeu | 0.3.0 | 0.4.0 |
|---|---:|---:|
| Moteur seul, 50 combats sur chacune des 28 configurations | 11,14 s | 4,76 s |
| Première comparaison de 2 × 200 combats | 3,37 s | 1,47 s |
| Comparaison après un changement d’enchantement | 3,33 s | 0,71 s |
| Premier affichage, en appels à la mise à jour de l’interface | 675 | 29 |
| Résultat final, en appels à la mise à jour | 675 | 295 |
| Même calcul relancé à l’identique, en appels à la mise à jour | 665 | 1 |

Le moteur seul est **2,34 fois plus rapide** sur ce test. Après un changement d’enchantement sur l’essai, la réutilisation du calcul de référence porte ce facteur à **4,72**. Les durées incluent le temps d’exécution dans le banc de test, sans attente entre les images. Les mises à jour sont simulées avec un budget de 5 ms. Le premier affichage de la 0.4.0 est une estimation sur 20 combats. La 0.3.0 attendait le résultat final. La vitesse réelle dépend du client, du matériel et de la fréquence d’affichage.

