# DeltaSim 0.27.0 • Comparaisons avec WoWSims Forever

## Lecture rapide

Références produites par le moteur Go de [WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527) à la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`, 1 000 combats par cas dans chaque moteur (5 000 pour les références du Guerrier), hors jeu sous Lua 5.1. Aucune de ces valeurs n’est une mesure sur le client.

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,24 % | 0,30 % | 14 | 0,17 % |
| Chasseur | 35 | 0,30 % | 0,50 % | 25 | 0,80 % |
| Paladin | 13 | 0,47 % | 0,50 % | 10 | 0,30 % |
| Mage | 72 | 0,20 % | 0,50 % | 30 | 0,20 % |
| Guerrier | 46 | 0,20 % | 0,50 % | 15 | 0,11 % |

Les objectifs de travail à une cible sont atteints, avec peu de marge. Une moyenne ne garantit pas un verdict : les cas défavorables ci-dessous, les écarts entre pièces et les combats à plusieurs cibles comptent autant.

### Cas défavorables à une cible

| Rotation | Équipement | Durée | Buffs | Écart |
| --- | --- | ---: | --- | ---: |
| Vindicte | Pré-raid | 45 s | Oui | +1,16 % |
| Précision | Pré-raid | 45 s | Oui | -0,93 % |
| Horion sacré | Pré-raid | 180 s | Non | -0,82 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Oui | +0,82 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | -0,75 % |
| Précision | Torse retiré | 180 s | Oui | -0,73 % |
| Survie hybride | Pré-raid | 180 s | Non | +0,71 % |
| Vindicte | Pré-raid | 180 s | Non | -0,70 % |

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Torse retiré | -31,18 | -26,22 | -4,96 |
| Survie mêlée | Arme remplacée | +6,51 | +9,28 | -2,76 |
| Fureur, arme à deux mains | Bottes remplacées | -0,39 | -2,79 | +2,40 |
| Armes | Arme remplacée | +9,59 | +11,93 | -2,34 |
| Vindicte | Torse retiré | -30,22 | -28,12 | -2,10 |

L’Esprit des classes à mana tient compte du bonus racial humain de 10 % et de la Marque du fauve (114 au lieu de 86 avec les améliorations de raid). Quand le personnage manque de mana, il réévalue ses priorités après un temps de réaction et dès qu’une recharge se termine. Le Chasseur récupère de la mana à l’impact de la Morsure de serpent et relance sa Marque. Le Paladin Horion renouvelle son sceau dès qu’il reste 10 secondes si le reste est en recharge. Il déclenche Faveur divine dès que l’Horion sacré est prêt.

Pendant les 1,5 seconde qui séparent le Sceau du croisé du début du combat, le Paladin régénère 13 points de mana. Dans le profil Horion, cette différence suffisait à déplacer le résultat de 4 %. Le neuvième Horion de la référence part avec 1,3 point de marge. Avec 20 points de mana en plus ou en moins au départ, la répartition des Jugements et des Horions change et le modèle passe de 556 à 591 DPS. Vérifier les écarts sur plusieurs durées quand la mana vient à manquer.

### Durée variable

Les mêmes 94 cas avec une durée tirée à ± 5 secondes, réglage par défaut de l’addon, autant de combats (`tests/varied_check.py`).

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,28 % | 0,95 % | 0,83 DPS | 4,71 DPS |
| Paladin | 13 | 0,36 % | 1,09 % | 1,08 DPS | 1,80 DPS |
| Guerrier | 46 | 0,20 % | 0,66 % | 0,83 DPS | 2,56 DPS |

Voleur, coups sans dégâts propres : la pose d’un Garrot, d’une Rupture ou d’une Exposition d’armure laisse rouler le poison et les effets de l’arme, pas ceux des autres objets ; la Marque de mort porte l’attribut Suppress Weapon Procs et seul le Totem Furie-des-vents peut la suivre. Comptés sur douze combats de référence : aucun poison ni effet d’objet après 151 Marques de mort, aucun Fouet de flammes après 133 poses de Garrot ou de Rupture. Les effets périodiques d’objets (saignements, poisons, brûlures) peuvent être critiques à chaque tick, pour les trois classes. L’écart moyen des 28 profils du Voleur est de 0,24 %.

Portés depuis la référence dans cette version, sans constante d’ajustement :

- **Chasseur hybride.** Le va-et-vient entre le point de tir et le corps à corps est simulé tel que la rotation de référence le joue : marches à la vitesse de course (enchantement des bottes compris), regard toutes les 150 à 350 ms, sorts mis en file 400 ms avant d’être prêts, Tir automatique relancé une vitesse d’arme après le coup de mêlée.
- **Chasseur mêlée.** Marche d’approche entre deux tirs, sortie sous Coup de trotteur pour reposer la Morsure de serpent, Salve d’ouverture dès cinq cibles. Tir rapide accélère aussi les coups de mêlée.
- **Chasseur, tous styles.** Le tir suivant est chronométré avant les hâtes que déclenche le tir en cours ; le familier attaque dès son arrivée (0,1 à 0,9 s) ; les ticks des pièges peuvent être critiques.
- **Paladin.** Sceau de piété à sa valeur de niveau 60, effets « chance au toucher » de l’arme sur ses coups, file d’attente des sorts, sceaux et Échos lus avec un temps de réaction, dernier tick de Consécration conservé.
- **Don d’Arthas.** Le bonus de 8 dégâts physiques s’applique aux coups directs après les multiplicateurs de l’attaquant, avant les critiques, les éraflures et l’armure. Le test couvre aussi les attaques du familier et exclut le bonus sur les dégâts périodiques et magiques.
- **Familiers.** Les tests vérifient le Souffle de lave, le bonus physique des familles, la première attaque, la Frénésie et les poisons.
- **Vindicte.** Le Jugement d’autorité peut rater mais ne peut pas être esquivé. Les valeurs sont calculées au niveau 60. Marteau de courroux utilise un temps de recharge global de 1 seconde.

Limites à surveiller

- Le Chasseur attend l’armement du Piège d’immolation et exclut les tirs qui arrivent après la fin du combat. La distance de tir reste estimée et pèse davantage sur les combats courts.
- La part du familier peut s’écarter davantage que le total. Voir les 19 familles ci-dessous et vérifier les faucons séparément.
- Chez le Paladin, vérifier les profils sans améliorations de raid et le manque de mana en fin de combat.
- Le Guerrier ne reçoit aucun coup : ni rage des dégâts subis, ni talents qui en dépendent. Ses règles, ses écarts et ses limites sont dans [GUERRIER.md](docs/GUERRIER.md).

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat (1 à 4 pour le Voleur, durée 180 ± 5 s). Le gain est l’écart avec le cas à une cible du même moteur. Le moteur de référence n’a ni renforts temporaires ni pause : ces deux réglages de DeltaSim sont couverts par des tests de cohérence, sans comparaison chiffrée.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
| Voleur | 14 | 0,17 % | 0,36 % | 1,23 DPS |
| Chasseur | 25 | 0,80 % | 2,14 % | 5,36 DPS |
| Paladin | 10 | 0,30 % | 0,52 % | 0,97 DPS |
| Guerrier | 15 | 0,11 % | 0,32 % | 1,66 DPS |

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mutilate · Pré-raid | 1 | 1070,47 | 1068,47 | +0,19 % | +0,00 | +0,00 |
| Mutilate · Pré-raid | 2 | 1074,81 | 1074,30 | +0,05 % | +4,34 | +5,82 |
| Mutilate · Pré-raid | 4 | 1083,52 | 1079,65 | +0,36 % | +13,05 | +11,18 |
| Combat SS · Pré-raid | 1 | 1016,07 | 1018,00 | -0,19 % | +0,00 | +0,00 |
| Combat SS · Pré-raid | 2 | 1170,33 | 1169,86 | +0,04 % | +154,26 | +151,86 |
| Combat SS · Pré-raid | 4 | 1177,87 | 1180,59 | -0,23 % | +161,80 | +162,59 |
| Backstab · Pré-raid | 1 | 956,01 | 957,10 | -0,11 % | +0,00 | +0,00 |
| Backstab · Pré-raid | 2 | 1090,96 | 1091,89 | -0,09 % | +134,95 | +134,79 |
| Backstab · Pré-raid | 4 | 1099,44 | 1102,67 | -0,29 % | +143,43 | +145,57 |
| Death Mark · Pré-raid | 1 | 1159,29 | 1160,46 | -0,10 % | +0,00 | +0,00 |
| Death Mark · Pré-raid | 2 | 1162,61 | 1163,54 | -0,08 % | +3,33 | +3,08 |
| Death Mark · Pré-raid | 4 | 1169,25 | 1171,92 | -0,23 % | +9,96 | +11,46 |
| Combat Venom · Pré-raid | 1 | 1040,58 | 1045,88 | -0,51 % | +0,00 | +0,00 |
| Combat Venom · Pré-raid | 2 | 1192,09 | 1196,08 | -0,33 % | +151,51 | +150,20 |
| Combat Venom · Pré-raid | 4 | 1199,52 | 1201,75 | -0,19 % | +158,94 | +155,87 |
| Hemo Seal Fate · Pré-raid | 1 | 1102,70 | 1103,90 | -0,11 % | +0,00 | +0,00 |
| Hemo Seal Fate · Pré-raid | 2 | 1106,33 | 1106,76 | -0,04 % | +3,63 | +2,86 |
| Hemo Seal Fate · Pré-raid | 4 | 1113,61 | 1114,29 | -0,06 % | +10,92 | +10,40 |
| Death Mark + SnD · Pré-raid | 1 | 1157,29 | 1159,31 | -0,17 % | +0,00 | +0,00 |
| Death Mark + SnD · Pré-raid | 2 | 1160,76 | 1162,40 | -0,14 % | +3,47 | +3,08 |
| Death Mark + SnD · Pré-raid | 4 | 1167,71 | 1170,37 | -0,23 % | +10,41 | +11,06 |
| Précision | 1 | 642,68 | 641,86 | +0,13 % | +0,00 | +0,00 |
| Précision | 2 | 664,98 | 672,21 | -1,08 % | +22,30 | +30,36 |
| Précision | 3 | 702,44 | 710,54 | -1,14 % | +59,77 | +68,68 |
| Précision | 4 | 728,56 | 722,53 | +0,83 % | +85,88 | +80,68 |
| Précision | 5 | 745,29 | 738,87 | +0,87 % | +102,62 | +97,01 |
| Précision | 8 | 795,63 | 786,32 | +1,18 % | +152,95 | +144,47 |
| Maîtrise des bêtes | 1 | 707,44 | 708,30 | -0,12 % | +0,00 | +0,00 |
| Maîtrise des bêtes | 2 | 722,77 | 721,99 | +0,11 % | +15,33 | +13,69 |
| Maîtrise des bêtes | 3 | 759,24 | 753,75 | +0,73 % | +51,80 | +45,45 |
| Maîtrise des bêtes | 4 | 765,09 | 761,53 | +0,47 % | +57,65 | +53,23 |
| Maîtrise des bêtes | 5 | 780,93 | 775,68 | +0,68 % | +73,50 | +67,39 |
| Maîtrise des bêtes | 8 | 828,49 | 821,85 | +0,81 % | +121,05 | +113,56 |
| Survie distance | 1 | 528,38 | 528,42 | -0,01 % | +0,00 | +0,00 |
| Survie distance | 2 | 554,96 | 552,95 | +0,36 % | +26,58 | +24,53 |
| Survie distance | 3 | 591,92 | 588,00 | +0,67 % | +63,53 | +59,59 |
| Survie distance | 4 | 607,18 | 605,90 | +0,21 % | +78,80 | +77,49 |
| Survie distance | 5 | 625,34 | 622,30 | +0,49 % | +96,96 | +93,88 |
| Survie distance | 8 | 680,40 | 678,18 | +0,33 % | +152,01 | +149,77 |
| Survie mêlée | 1 | 602,50 | 603,37 | -0,15 % | +0,00 | +0,00 |
| Survie mêlée | 2 | 602,00 | 606,92 | -0,81 % | -0,50 | +3,55 |
| Survie mêlée | 3 | 617,01 | 620,53 | -0,57 % | +14,52 | +17,16 |
| Survie mêlée | 4 | 628,99 | 632,56 | -0,57 % | +26,49 | +29,19 |
| Survie mêlée | 5 | 662,01 | 662,84 | -0,12 % | +59,51 | +59,47 |
| Survie mêlée | 8 | 730,43 | 731,63 | -0,16 % | +127,93 | +128,26 |
| Survie hybride | 1 | 630,82 | 628,62 | +0,35 % | +0,00 | +0,00 |
| Survie hybride | 2 | 673,65 | 667,92 | +0,86 % | +42,83 | +39,31 |
| Survie hybride | 3 | 723,81 | 712,86 | +1,54 % | +92,99 | +84,24 |
| Survie hybride | 4 | 738,53 | 729,47 | +1,24 % | +107,71 | +100,85 |
| Survie hybride | 5 | 783,36 | 767,41 | +2,08 % | +152,54 | +138,79 |
| Survie hybride | 8 | 883,87 | 865,33 | +2,14 % | +253,05 | +236,71 |
| Vindicte | 1 | 635,02 | 633,12 | +0,30 % | +0,00 | +0,00 |
| Vindicte | 2 | 667,92 | 665,58 | +0,35 % | +32,90 | +32,46 |
| Vindicte | 3 | 700,89 | 697,85 | +0,44 % | +65,88 | +64,73 |
| Vindicte | 4 | 733,89 | 730,42 | +0,47 % | +98,87 | +97,30 |
| Vindicte | 5 | 741,26 | 739,45 | +0,24 % | +106,24 | +106,33 |
| Vindicte | 8 | 763,13 | 759,17 | +0,52 % | +128,11 | +126,05 |
| Horion sacré | 1 | 562,11 | 560,87 | +0,22 % | +0,00 | +0,00 |
| Horion sacré | 2 | 592,59 | 592,23 | +0,06 % | +30,48 | +31,36 |
| Horion sacré | 3 | 623,06 | 621,41 | +0,27 % | +60,95 | +60,54 |
| Horion sacré | 4 | 653,56 | 651,31 | +0,35 % | +91,45 | +90,44 |
| Horion sacré | 5 | 659,72 | 657,91 | +0,27 % | +97,61 | +97,04 |
| Horion sacré | 8 | 678,12 | 678,36 | -0,04 % | +116,01 | +117,49 |
| Fureur, deux armes | 1 | 828,63 | 830,05 | -0,17 % | +0,00 | +0,00 |
| Fureur, deux armes | 2 | 1025,84 | 1025,82 | +0,00 % | +197,22 | +195,77 |
| Fureur, deux armes | 3 | 1122,33 | 1122,24 | +0,01 % | +293,70 | +292,20 |
| Fureur, deux armes | 4 | 1217,07 | 1215,73 | +0,11 % | +388,44 | +385,69 |
| Fureur, deux armes | 5 | 1217,07 | 1215,31 | +0,14 % | +388,44 | +385,26 |
| Fureur, deux armes | 8 | 1217,07 | 1215,18 | +0,16 % | +388,44 | +385,13 |
| Fureur, arme à deux mains | 1 | 833,94 | 832,51 | +0,17 % | +0,00 | +0,00 |
| Fureur, arme à deux mains | 2 | 991,87 | 989,14 | +0,28 % | +157,93 | +156,63 |
| Fureur, arme à deux mains | 3 | 1081,01 | 1080,98 | +0,00 % | +247,06 | +248,47 |
| Fureur, arme à deux mains | 4 | 1186,90 | 1188,00 | -0,09 % | +352,95 | +355,49 |
| Fureur, arme à deux mains | 5 | 1186,90 | 1184,81 | +0,18 % | +352,95 | +352,31 |
| Fureur, arme à deux mains | 8 | 1186,90 | 1186,57 | +0,03 % | +352,95 | +354,06 |
| Armes | 1 | 893,86 | 894,87 | -0,11 % | +0,00 | +0,00 |
| Armes | 2 | 1086,53 | 1090,05 | -0,32 % | +192,67 | +195,17 |
| Armes | 3 | 1173,57 | 1175,07 | -0,13 % | +279,70 | +280,20 |
| Armes | 4 | 1261,03 | 1260,49 | +0,04 % | +367,17 | +365,62 |
| Armes | 5 | 1261,03 | 1262,35 | -0,10 % | +367,17 | +367,47 |
| Armes | 8 | 1261,03 | 1261,23 | -0,02 % | +367,17 | +366,35 |

Mécaniques alignées sur la référence dans cette version : le Déluge de lames recopie aussi la frappe du Totem Furie-des-vents, que la Marque de mort continue d’ignorer ; le Piment souffle-de-dragon touche chaque cible ; le Chasseur en mêlée pose le Piège explosif dès deux cibles et canalise Salve dès cinq ; la frappe de Furie-des-vents du Chasseur est une attaque spéciale sans érafle ; Tranchant du prédateur n’augmente plus les critiques des coups blancs ; Discipline du survivant réduit la recharge des pièges et non leur coût ; la Consécration du Paladin Vindicte garde sa place dans la rotation quel que soit le nombre de cibles. Dans cette version, le Chasseur en mêlée pose aussi la Morsure de serpent sur trois cibles en approchant et ouvre par Salve dès cinq cibles, et la Consécration du Paladin Horion rejoint la référence (elle était 16 % au-dessus par lancer). La seconde Salve dépend de la mana restante après le deuxième Piège explosif. Sa fréquence, la durée de canalisation et les techniques de zone des familiers restent approximatives.

## Tenue, Combat et Bilan

`tests/scenarios.py` exécute trois scénarios par classe dans le client simulé, sur les fichiers de l’archive. **Tenue** : chaque fiche construite par la recherche est contrôlée contre l’inventaire physique (exemplaires, objets uniques, mains, enchantement du slot porté), le parcours exhaustif est recompté indépendamment et les paires d’armes sont essayées ensemble. **Combat** : une cible, des renforts absents ou une pause vide redonnent le résultat monocible à l’identique ; limites par technique, fenêtres de renforts, pause et bornes de saisie. **Bilan** : l’imitation de `C_DamageMeter` suit la documentation Blizzard, ses valeurs protégées échouent à la moindre utilisation ; aucune lecture en combat, aucune donnée d’un autre joueur conservée, un combat illisible est signalé au lieu d’être remplacé par le précédent. Un balayage statique vérifie l’absence d’appel pour équiper, acheter, lancer un jet, écrire dans le chat ou lire le journal de combat. Ces contrôles ne remplacent pas un essai sur le client.

## Chasseur, Paladin et Guerrier

Comparaison hors jeu avec les moteurs [Chasseur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/hunter), [Paladin](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/paladin) et [Guerrier](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/warrior) et les rotations de leurs spécialisations DPS à la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. DeltaSim joue 1 000 combats par configuration, WoWSims autant, et 5 000 pour le Guerrier. Le personnage est humain, de niveau 60, face à une cible générique de niveau 63 avec 3 731 d’armure. Les affaiblissements sont activés, sans consommables. Les cas de 45 ou 180 secondes ont une durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS |
| --- | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,30 % | 0,93 % | 1,32 DPS |
| Paladin | 13 | 0,47 % | 1,16 % | 1,28 DPS |
| Guerrier | 46 | 0,20 % | 0,82 % | 0,89 DPS |

Les caractéristiques calculées avant combat ont été vérifiées pour les 94 cas. Sur cet échantillon, l’écart absolu moyen de DPS est de **0,27 %**. Ces comparaisons servent au développement et ne garantissent pas la précision pour une autre combinaison. Elles ne constituent pas une mesure en jeu. Les déplacements du Chasseur hybride, le choix des rangs à faible mana, les familiers et le calendrier des sceaux restent approximatifs. Les effets spéciaux et ensembles ne sont pas tous couverts.

### Écart lors d’un changement de pièce

Chaque variante reprend la configuration pré-raid avec buffs sur 180 secondes. Une seule pièce change et les remplacements conservent le même enchantement. La dernière colonne donne la différence entre les deux variations. Les deux moteurs donnent le même sens de variation dans **40 cas sur 40**. Une petite différence mérite une vérification, même si les deux DPS totaux sont proches.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Arme remplacée | +19,79 | +20,67 | -0,88 |
| Précision | Bijou retiré | -10,45 | -10,92 | +0,48 |
| Précision | Torse retiré | -31,18 | -26,22 | -4,96 |
| Maîtrise des bêtes | Arme remplacée | +19,81 | +21,42 | -1,61 |
| Maîtrise des bêtes | Bijou retiré | -9,78 | -10,13 | +0,34 |
| Maîtrise des bêtes | Torse retiré | -40,48 | -40,11 | -0,37 |
| Survie distance | Arme remplacée | +20,00 | +18,17 | +1,82 |
| Survie distance | Bijou retiré | -9,86 | -9,12 | -0,74 |
| Survie distance | Torse retiré | -32,03 | -32,91 | +0,88 |
| Survie mêlée | Arme remplacée | +6,51 | +9,28 | -2,76 |
| Survie mêlée | Bijou retiré | -14,57 | -13,33 | -1,24 |
| Survie mêlée | Torse retiré | -27,44 | -26,29 | -1,15 |
| Survie hybride | Arme remplacée | +9,90 | +9,60 | +0,30 |
| Survie hybride | Bijou retiré | -15,54 | -15,18 | -0,35 |
| Survie hybride | Torse retiré | -38,74 | -40,64 | +1,89 |
| Vindicte | Arme remplacée | +20,31 | +21,73 | -1,43 |
| Vindicte | Bijou retiré | -13,24 | -12,63 | -0,61 |
| Vindicte | Torse retiré | -30,22 | -28,12 | -2,10 |
| Horion sacré | Arme remplacée | +22,85 | +24,24 | -1,39 |
| Horion sacré | Bijou retiré | -8,28 | -6,23 | -2,05 |
| Horion sacré | Torse retiré | -10,83 | -10,72 | -0,11 |
| Fureur, deux armes | Arme remplacée | +25,51 | +25,27 | +0,24 |
| Fureur, deux armes | Arme gauche remplacée | +12,50 | +10,93 | +1,57 |
| Fureur, deux armes | Bijou retiré | -21,32 | -22,30 | +0,98 |
| Fureur, deux armes | Torse retiré | -48,08 | -48,70 | +0,61 |
| Fureur, deux armes | Anneau remplacé | +10,94 | +10,85 | +0,09 |
| Fureur, deux armes | Bottes remplacées | +8,47 | +7,00 | +1,47 |
| Fureur, deux armes | Enchantement d’arme retiré | -36,70 | -38,14 | +1,43 |
| Fureur, arme à deux mains | Arme remplacée | +20,98 | +21,06 | -0,08 |
| Fureur, arme à deux mains | Bijou retiré | -18,82 | -19,16 | +0,34 |
| Fureur, arme à deux mains | Torse retiré | -44,13 | -44,27 | +0,14 |
| Fureur, arme à deux mains | Anneau remplacé | +7,22 | +5,89 | +1,33 |
| Fureur, arme à deux mains | Bottes remplacées | -0,39 | -2,79 | +2,40 |
| Fureur, arme à deux mains | Enchantement d’arme retiré | -36,86 | -38,14 | +1,27 |
| Armes | Arme remplacée | +9,59 | +11,93 | -2,34 |
| Armes | Bijou retiré | -18,97 | -19,10 | +0,13 |
| Armes | Torse retiré | -42,30 | -41,61 | -0,69 |
| Armes | Anneau remplacé | +6,24 | +6,45 | -0,21 |
| Armes | Bottes remplacées | -1,51 | -1,41 | -0,10 |
| Armes | Enchantement d’arme retiré | -37,99 | -36,56 | -1,43 |

### Résultats des combats

| Rotation | Équipement | Durée | Buffs | DPS DeltaSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Précision | Pré-raid | 180 s | Non | 507,31 | 506,51 | +0,16 % |
| Précision | Pré-raid | 180 s | Oui | 642,34 | 641,86 | +0,08 % |
| Précision | Phase 1 | 180 s | Oui | 782,19 | 786,56 | -0,56 % |
| Précision | Pré-raid | 45 s | Oui | 898,95 | 907,42 | -0,93 % |
| Précision | Arme remplacée | 180 s | Oui | 662,13 | 662,52 | -0,06 % |
| Précision | Bijou retiré | 180 s | Oui | 631,90 | 630,93 | +0,15 % |
| Précision | Torse retiré | 180 s | Oui | 611,16 | 615,64 | -0,73 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Non | 579,78 | 578,04 | +0,30 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Oui | 707,80 | 708,30 | -0,07 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | 843,31 | 847,54 | -0,50 % |
| Maîtrise des bêtes | Pré-raid | 45 s | Oui | 932,89 | 933,43 | -0,06 % |
| Maîtrise des bêtes | Arme remplacée | 180 s | Oui | 727,61 | 729,72 | -0,29 % |
| Maîtrise des bêtes | Bijou retiré | 180 s | Oui | 698,02 | 698,17 | -0,02 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | 667,33 | 668,19 | -0,13 % |
| Survie distance | Pré-raid | 180 s | Non | 403,50 | 404,45 | -0,23 % |
| Survie distance | Pré-raid | 180 s | Oui | 527,33 | 528,42 | -0,20 % |
| Survie distance | Phase 1 | 180 s | Oui | 657,19 | 656,23 | +0,15 % |
| Survie distance | Pré-raid | 45 s | Oui | 741,34 | 743,68 | -0,31 % |
| Survie distance | Arme remplacée | 180 s | Oui | 547,33 | 546,59 | +0,14 % |
| Survie distance | Bijou retiré | 180 s | Oui | 517,47 | 519,29 | -0,35 % |
| Survie distance | Torse retiré | 180 s | Oui | 495,30 | 495,50 | -0,04 % |
| Survie mêlée | Pré-raid | 180 s | Non | 430,66 | 431,20 | -0,13 % |
| Survie mêlée | Pré-raid | 180 s | Oui | 601,53 | 603,37 | -0,31 % |
| Survie mêlée | Phase 1 | 180 s | Oui | 700,44 | 702,66 | -0,32 % |
| Survie mêlée | Pré-raid | 45 s | Oui | 867,21 | 866,07 | +0,13 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | 608,04 | 612,65 | -0,75 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | 586,96 | 590,04 | -0,52 % |
| Survie mêlée | Torse retiré | 180 s | Oui | 574,09 | 577,09 | -0,52 % |
| Survie hybride | Pré-raid | 180 s | Non | 424,48 | 421,50 | +0,71 % |
| Survie hybride | Pré-raid | 180 s | Oui | 629,36 | 628,62 | +0,12 % |
| Survie hybride | Phase 1 | 180 s | Oui | 801,18 | 798,90 | +0,29 % |
| Survie hybride | Pré-raid | 45 s | Oui | 917,64 | 913,69 | +0,43 % |
| Survie hybride | Arme remplacée | 180 s | Oui | 639,26 | 638,21 | +0,16 % |
| Survie hybride | Bijou retiré | 180 s | Oui | 613,82 | 613,43 | +0,06 % |
| Survie hybride | Torse retiré | 180 s | Oui | 590,61 | 587,98 | +0,45 % |
| Vindicte | Pré-raid | 180 s | Non | 390,19 | 392,94 | -0,70 % |
| Vindicte | Pré-raid | 180 s | Oui | 631,36 | 633,12 | -0,28 % |
| Vindicte | Phase 1 | 180 s | Oui | 700,96 | 702,54 | -0,23 % |
| Vindicte | Pré-raid | 45 s | Oui | 761,20 | 752,44 | +1,16 % |
| Vindicte | Arme remplacée | 180 s | Oui | 651,67 | 654,85 | -0,49 % |
| Vindicte | Bijou retiré | 180 s | Oui | 618,12 | 620,49 | -0,38 % |
| Vindicte | Torse retiré | 180 s | Oui | 601,14 | 605,00 | -0,64 % |
| Horion sacré | Pré-raid | 180 s | Non | 355,51 | 358,44 | -0,82 % |
| Horion sacré | Pré-raid | 180 s | Oui | 563,19 | 560,87 | +0,41 % |
| Horion sacré | Pré-raid | 45 s | Oui | 672,86 | 670,52 | +0,35 % |
| Horion sacré | Arme remplacée | 180 s | Oui | 586,04 | 585,11 | +0,16 % |
| Horion sacré | Bijou retiré | 180 s | Oui | 554,91 | 554,64 | +0,05 % |
| Horion sacré | Torse retiré | 180 s | Oui | 552,36 | 550,15 | +0,40 % |
| Fureur, deux armes | Pré-raid | 180 s | Non | 529,02 | 529,51 | -0,09 % |
| Fureur, deux armes | Pré-raid | 180 s | Oui | 828,26 | 830,05 | -0,21 % |
| Fureur, deux armes | Phase 1 | 180 s | Non | 611,00 | 611,92 | -0,15 % |
| Fureur, deux armes | Phase 1 | 180 s | Oui | 968,14 | 968,36 | -0,02 % |
| Fureur, deux armes | Pré-raid | 45 s | Non | 578,53 | 581,07 | -0,44 % |
| Fureur, deux armes | Pré-raid | 45 s | Oui | 904,04 | 901,62 | +0,27 % |
| Fureur, deux armes | Phase 1 | 45 s | Non | 654,83 | 655,90 | -0,16 % |
| Fureur, deux armes | Phase 1 | 45 s | Oui | 1032,48 | 1031,27 | +0,12 % |
| Fureur, deux armes | Pré-raid | 300 s | Oui | 827,81 | 828,53 | -0,09 % |
| Fureur, deux armes | Arme remplacée | 180 s | Oui | 853,78 | 855,32 | -0,18 % |
| Fureur, deux armes | Arme gauche remplacée | 180 s | Oui | 840,76 | 840,98 | -0,03 % |
| Fureur, deux armes | Bijou retiré | 180 s | Oui | 806,94 | 807,75 | -0,10 % |
| Fureur, deux armes | Torse retiré | 180 s | Oui | 780,18 | 781,35 | -0,15 % |
| Fureur, deux armes | Anneau remplacé | 180 s | Oui | 839,20 | 840,89 | -0,20 % |
| Fureur, deux armes | Bottes remplacées | 180 s | Oui | 836,74 | 837,05 | -0,04 % |
| Fureur, deux armes | Enchantement d’arme retiré | 180 s | Oui | 791,56 | 791,91 | -0,04 % |
| Fureur, arme à deux mains | Pré-raid | 180 s | Non | 447,75 | 446,38 | +0,31 % |
| Fureur, arme à deux mains | Pré-raid | 180 s | Oui | 830,12 | 832,51 | -0,29 % |
| Fureur, arme à deux mains | Phase 1 | 180 s | Non | 518,47 | 515,76 | +0,53 % |
| Fureur, arme à deux mains | Phase 1 | 180 s | Oui | 947,28 | 948,59 | -0,14 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Non | 481,66 | 483,59 | -0,40 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Oui | 887,71 | 880,52 | +0,82 % |
| Fureur, arme à deux mains | Phase 1 | 45 s | Non | 564,38 | 563,98 | +0,07 % |
| Fureur, arme à deux mains | Phase 1 | 45 s | Oui | 1009,62 | 1008,13 | +0,15 % |
| Fureur, arme à deux mains | Pré-raid | 300 s | Oui | 830,03 | 831,18 | -0,14 % |
| Fureur, arme à deux mains | Arme remplacée | 180 s | Oui | 851,10 | 853,56 | -0,29 % |
| Fureur, arme à deux mains | Bijou retiré | 180 s | Oui | 811,30 | 813,35 | -0,25 % |
| Fureur, arme à deux mains | Torse retiré | 180 s | Oui | 786,00 | 788,24 | -0,28 % |
| Fureur, arme à deux mains | Anneau remplacé | 180 s | Oui | 837,35 | 838,39 | -0,12 % |
| Fureur, arme à deux mains | Bottes remplacées | 180 s | Oui | 829,73 | 829,71 | +0,00 % |
| Fureur, arme à deux mains | Enchantement d’arme retiré | 180 s | Oui | 793,26 | 794,37 | -0,14 % |
| Armes | Pré-raid | 180 s | Non | 532,82 | 532,38 | +0,08 % |
| Armes | Pré-raid | 180 s | Oui | 897,16 | 894,87 | +0,26 % |
| Armes | Phase 1 | 180 s | Non | 595,04 | 596,01 | -0,16 % |
| Armes | Phase 1 | 180 s | Oui | 1005,77 | 1004,79 | +0,10 % |
| Armes | Pré-raid | 45 s | Non | 539,88 | 541,47 | -0,29 % |
| Armes | Pré-raid | 45 s | Oui | 886,34 | 884,55 | +0,20 % |
| Armes | Phase 1 | 45 s | Non | 604,39 | 605,99 | -0,26 % |
| Armes | Phase 1 | 45 s | Oui | 992,85 | 997,62 | -0,48 % |
| Armes | Pré-raid | 300 s | Oui | 894,21 | 895,23 | -0,11 % |
| Armes | Arme remplacée | 180 s | Oui | 906,75 | 906,80 | -0,01 % |
| Armes | Bijou retiré | 180 s | Oui | 878,19 | 875,78 | +0,28 % |
| Armes | Torse retiré | 180 s | Oui | 854,86 | 853,27 | +0,19 % |
| Armes | Anneau remplacé | 180 s | Oui | 903,40 | 901,33 | +0,23 % |
| Armes | Bottes remplacées | 180 s | Oui | 895,65 | 893,47 | +0,24 % |
| Armes | Enchantement d’arme retiré | 180 s | Oui | 859,17 | 858,31 | +0,10 % |

### Dégâts du familier

Le modèle Maîtrise des bêtes pré-raid combat 180 secondes avec les buffs de raid. Chaque famille est comparée sur 500 combats par moteur. Les deux colonnes de DPS mesurent uniquement le familier permanent, sans les faucons. L’écart absolu moyen sur cette contribution est de 0,26 %. L’écart sur le total inclut le Chasseur, le familier et les faucons.

| Famille | DPS du familier DeltaSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
| Araignée | 165,03 | 164,19 | +0,51 % | -0,23 % |
| Charognard | 190,09 | 190,70 | -0,32 % | -0,11 % |
| Chauve-souris | 162,31 | 162,95 | -0,39 % | -0,31 % |
| Chien du Magma | 204,55 | 203,83 | +0,35 % | -0,28 % |
| Crabe | 181,18 | 181,00 | +0,10 % | +0,19 % |
| Crocilisque | 152,06 | 152,66 | -0,40 % | -0,49 % |
| Félin | 211,17 | 210,87 | +0,14 % | +0,18 % |
| Gorille | 155,59 | 155,60 | -0,01 % | -0,17 % |
| Haut-trotteur | 150,89 | 151,49 | -0,40 % | -0,42 % |
| Hyène | 152,51 | 152,66 | -0,10 % | -0,38 % |
| Loup | 161,85 | 160,84 | +0,63 % | +0,09 % |
| Oiseau de proie | 202,94 | 202,66 | +0,14 % | +0,00 % |
| Ours | 174,35 | 174,89 | -0,31 % | +0,00 % |
| Raptor | 209,18 | 209,43 | -0,11 % | -0,32 % |
| Renard | 156,35 | 155,58 | +0,49 % | +0,19 % |
| Sanglier | 138,08 | 137,88 | +0,15 % | -0,17 % |
| Scorpide | 176,92 | 177,14 | -0,13 % | +0,15 % |
| Serpent des vents | 197,60 | 197,56 | +0,02 % | -0,22 % |
| Tortue | 137,67 | 137,96 | -0,21 % | -0,13 % |

Le client Lua simulé contrôle aussi la reprise des sauvegardes en points, l’import des talents, les cinq pages et les cinq salles de l’Atelier, les tenues gardées, les sacs, les infobulles et les pièces suivies. Les tests EP vérifient séparément les poids fixes et les règles d’équipement.

## Mage

Comparaison hors jeu avec le [moteur du Mage](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/mage) et ses listes de priorités d’origine à la même révision : six spécialisations, tenue pré-raid et tenue de raid, seul, en raid ou avec tous les consommables, six peuples, 45, 180 et 300 secondes. WoWSims joue 4 000 combats par cas, DeltaSim 1 000. Les changements de pièce remplacent une ou plusieurs pièces de la tenue pré-raid : bijoux, bâtons, enchantements et ensembles. Les deux bijoux d’un même temps de recharge partent ici dans l’ordre de leurs emplacements, comme dans WoWSims ; l’addon choisit le meilleur ordre. Détail des règles et des limites dans [docs/MAGE.md](docs/MAGE.md).

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Toutes** | 0,20 % | 0,93 % | 0,74 DPS | 3,07 DPS | 0,20 % | 0,19 % |
| Arcanes | 0,14 % | 0,40 % | 0,64 DPS | 1,21 DPS | 0,24 % | 0,22 % |
| Arcanes et Feu | 0,17 % | 0,41 % | — | — | 0,23 % | 0,18 % |
| Feu | 0,28 % | 0,93 % | 0,84 DPS | 2,67 DPS | 0,25 % | 0,21 % |
| Givrefeu | 0,15 % | 0,35 % | 0,63 DPS | 0,99 DPS | 0,12 % | 0,15 % |
| Givre | 0,11 % | 0,37 % | 0,75 DPS | 3,07 DPS | 0,18 % | 0,14 % |
| Givre, économe en mana | 0,35 % | 0,58 % | — | — | 0,19 % | 0,28 % |

## Comparaisons de DPS du Voleur

Sur les 28 configurations testées, l’écart absolu moyen entre les DPS est de **0,24 %** et le maximum de **0,78 %**. L’écart signé moyen de -0,15 % indique que DeltaSim tend à sous-estimer les DPS sur cet échantillon. Le pourcentage prend le résultat de WoWSims comme dénominateur.

Les 11 caractéristiques vérifiées sur chaque configuration concordent à 0,00001 près. Il s’agit de la force, de l’agilité, de la puissance d’attaque, du toucher et du critique pour les attaques et les sorts, de l’expertise, du multiplicateur de hâte, de la pénétration d’armure et du bonus fixe aux dégâts physiques. Le critique tient compte du type d’arme en main droite.

## Résultats

Chaque moteur a simulé 1 000 combats indépendants par case de DPS. Chaque cas a sa propre graine, tirée de son nom : deux profils joués avec une même graine partagent leur chance, et une seule graine ferait bouger tous les écarts ensemble (docs/MOTEUR.md). Les générateurs des deux moteurs diffèrent. Les deux colonnes « Écart » donnent DeltaSim par rapport à WoWSims.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Mutilate · Pré-raid | 675,76 | 679,35 | +0,53 % | 1068,47 | 1069,73 | +0,12 % |
| Mutilate · BiS | 743,78 | 741,16 | -0,35 % | 1153,36 | 1149,75 | -0,31 % |
| Combat SS · Pré-raid | 592,02 | 591,25 | -0,13 % | 1018,00 | 1013,56 | -0,44 % |
| Combat SS · BiS | 686,30 | 684,39 | -0,28 % | 1152,87 | 1152,82 | -0,00 % |
| Backstab · Pré-raid | 598,26 | 598,47 | +0,04 % | 957,10 | 958,25 | +0,12 % |
| Backstab · BiS | 665,08 | 665,77 | +0,10 % | 1066,87 | 1066,47 | -0,04 % |
| Death Mark · Pré-raid | 705,27 | 701,72 | -0,50 % | 1160,46 | 1160,14 | -0,03 % |
| Death Mark · BiS | 795,80 | 795,00 | -0,10 % | 1278,29 | 1279,59 | +0,10 % |
| Combat Venom · Pré-raid | 625,12 | 622,33 | -0,45 % | 1045,88 | 1041,16 | -0,45 % |
| Combat Venom · BiS | 714,06 | 712,77 | -0,18 % | 1167,29 | 1169,21 | +0,17 % |
| Hemo Seal Fate · Pré-raid | 657,92 | 658,30 | +0,06 % | 1103,90 | 1103,22 | -0,06 % |
| Hemo Seal Fate · BiS | 731,82 | 731,48 | -0,05 % | 1203,93 | 1204,08 | +0,01 % |
| Death Mark + SnD · Pré-raid | 694,29 | 688,88 | -0,78 % | 1159,31 | 1154,88 | -0,38 % |
| Death Mark + SnD · BiS | 784,31 | 779,50 | -0,61 % | 1272,33 | 1269,27 | -0,24 % |

## Conditions et portée

- Voleur humain niveau 60, une cible niveau 63 de dos, 3 731 d’armure, durée 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas. Les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil.
- La série « raid » ajoute les améliorations, consommables et deux pierres à aiguiser du scénario de référence. Elle correspond au bouton **Appliquer le raid** sans surcharge de poison. La série « sans raid » conserve les poisons et les affaiblissements de cible. Pour la reproduire, clique sur **Tout retirer** puis remets les deux poisons.
- Les douze premiers profils suivent les [ensembles de référence du simulateur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage disponibles. Ces deux configurations supplémentaires ont été exécutées dans les deux moteurs.
- Les résultats de référence viennent du [moteur Go](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/rogue) avec sa base intégrée et sa [rotation par défaut](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/apls/default.apl.json). La comparaison a utilisé Lua 5.1 hors jeu. Le seuil de 2 % sert au test de régression de ces profils. Il ne garantit aucune précision sur un autre équipement ou sur un combat réel.
- L’intervalle à 95 % affiché dans l’addon décrit le bruit d’échantillonnage de toutes les lectures d’un même résultat (docs/MOTEUR.md). Il ne couvre ni les mécaniques absentes ni les différences de modèle. Pour deux configurations identiques, les mêmes graines donnent un écart nul. De petits gains peuvent rester plus faibles que les erreurs de modèle, même avec de nombreuses itérations.

## Couverture technique

Le test de catalogue construit des profils et lance des combats courts pour les objets et les enchantements. Il vérifie aussi la résolution de 17 601 associations d’objet et de suffixe. Les tests parcourent 54 talents, neuf races, huit types de créature et les entrées de buffs et consommables. Ce contrôle vérifie le fonctionnement du code. Les 28 comparaisons ci-dessus portent uniquement sur les profils du tableau.

Les 391 avertissements de la version 0.3.0 sont détaillés dans [EFFETS.csv](EFFETS.csv).

| État de l’effet | Objets | Enchantements |
|---|---:|---:|
| Modélisé avec les paramètres intégrés | 55 | 2 |
| Modélisé après saisie d’une fréquence | 10 | 1 |
| Dégâts de l’invocation à mesurer | 9 | 0 |
| Sans apport retenu dans la rotation étudiée | 299 | 9 |
| Non simulé | 6 | 0 |

**25 objets et 1 enchantement** déclenchent encore un avertissement. [Effets-a-verifier.csv](Effets-a-verifier.csv) en donne la liste. Une fréquence ou une mesure manquante vaut zéro tant que l’utilisateur ne la renseigne pas. Les statistiques permanentes reconnues restent incluses. La catégorie hors rotation regroupe notamment soins, défense, contrôle et effets à distance.

Les tests en Lua couvrent les effets déclarés. Quatorze cas supplémentaires comparent les dégâts des objets à ceux du Voleur de référence dans WoWSims. Ils contrôlent notamment le toucher en main gauche, un gardien, les fréquences manuelles et la condition de cible mécanique. Les gardiens, les déclenchements par sort et les dégâts périodiques restent des estimations. Les 28 références du tableau ne mesurent pas la précision individuelle des nouveaux effets.

## Disponibilité du contenu en 0.11.1

Le filtre utilise la [phase active](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/sim/constants/other.ts) et la [classification des objets et enchantements](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/proto/ui.proto) de la même révision que le catalogue. À la publication de la 0.11.1, la phase 1 regroupait 3 809 objets et 173 enchantements. La valeur 2 indiquait une phase inconnue pour 323 objets et 31 enchantements. Le sélecteur permet de les inclure explicitement.

Les tests hors jeu contrôlent la liste des instances, la recherche d’un objet de Naxxramas, le filtrage des enchantements, la conservation des favoris et le retour au réglage par défaut. Une deuxième session Lua recharge le choix du personnage sauvegardé.

## Journal et mises à jour en 0.11.0

Le catalogue a été régénéré depuis [WoWSims Forever, révision a7ab36f9](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527). Cette version comprend 4 132 objets, 204 sorts d’application distincts et 3 076 objets de provenance connue. Le contrôle vérifie les 112 fréquences de déclenchement comparables par identifiant de pièce et de sort. Il vérifie la correspondance des données, sans garantir le comportement de chaque effet en combat. Les prix de 164 recettes ou produits peuvent être estimés si Auctionator possède une cotation complète.

Le test de Crusader vérifie que le survol et l’icône utilisent le sort d’application 20034. Le déclenchement Holy Strength 20007 reste un effet de combat. Les enchantements de gants et d’arme donnant 15 Agilité partagent l’effet 2564. Ils utilisent désormais leurs recettes respectives 25080 et 23800. La révision fournit aussi les fréquences de Riftbite et Excavator’s Brand. La cible générique n’incante pas, ce qui exclut le multiplicateur conditionnel de Riftbite.

Le journal est testé avec des changements de filtre, la recherche d’Onyxia, les phases, les écrans de prix et d’infobulles, puis un aller-retour entre le classement et une instance. Les sept modèles sont évalués sur la même fiche quand leurs armes le permettent. Le DPS d’une variante retenue est vérifié avec une simulation directe avant toute utilisation en jeu.

## Guide d’équipement et combats courts en 0.10.0

Le moteur attend la fin de la récupération globale pour le thé de chardon. La priorité de Poussée d’adrénaline sous Débiter reste applicable quand la technique raciale de camouflage est absente. Les douze tests supplémentaires comparent le DPS total, avec 1 000 combats par moteur et par cas. L’écart absolu moyen est de **0,51 %**, le maximum de **0,84 %**. Ces écarts portent sur les personnages complets. Ils ne mesurent pas isolément la précision de chaque déclenchement ou du gain entre deux pièces.

| Configuration | DeltaSim | WoWSims | Écart |
|---|---:|---:|---:|
| Raid | 1013,35 | 1018,00 | -0,46 % |
| Donjon | 1286,85 | 1297,24 | -0,80 % |
| Trash | 1526,17 | 1528,14 | -0,13 % |
| Burst | 1314,26 | 1325,36 | -0,84 % |
| Fiery Weapon | 1006,16 | 1013,48 | -0,72 % |
| Felstriker | 1005,98 | 1012,21 | -0,62 % |
| Slayer's Crest | 1040,20 | 1044,97 | -0,46 % |
| Earthstrike | 1017,73 | 1022,46 | -0,46 % |
| Renataki | 995,92 | 1001,60 | -0,57 % |
| Darkmantle + Devilsaur | 1011,54 | 1014,76 | -0,32 % |
| Deathbringer + Felstriker | 1038,13 | 1042,19 | -0,39 % |
| Thunderfury | 1025,08 | 1029,27 | -0,41 % |

Les tests Lua vérifient les deux remplacements simultanés et les résultats individuels après permutation des objets dans le sac, l’enchantement porté, les filtres par source, le classement par instance, la lecture de la banque ouverte et une comparaison directe à 1 000 combats. Ils contrôlent aussi les prix absents, le survol avec Maj, les favoris, le changement de cible, les jets de groupe et l’interruption en combat.

Le test de persistance sérialise les données de sauvegarde et recharge le manifeste dans deux autres machines Lua. À conditions égales, la comparaison automatique et le guide ne relancent aucun combat pour la pièce testée. Une armure différente invalide les deux résultats.

Les événements du client, les infobulles, la banque et les prix d’Auctionator sont simulés dans les tests. Les aperçus utilisent des icônes de démonstration. La compatibilité avec les interfaces personnalisées et les temps réels dans WoW restent à contrôler en jeu.

## Capes à suffixe et épaules en 0.9.1

Le test reprend le modèle Combat SS pré-raid avec buffs de raid, Wyrmhide Spaulders sans enchantement et Serpentskin Cloak enchantée +3 Agilité. Chacun des deux moteurs simule 5 000 combats par configuration. Une seule pièce change à la fois. Les valeurs sont des variations moyennes de DPS pour ce modèle. Elles ne prédisent pas le résultat exact du personnage des captures.

| Remplacement | Cible | DeltaSim | WoWSims Forever |
|---|---|---:|---:|
| Imperial Red Mantle | Générique | -10,42 | -11,28 |
| Imperial Red Mantle | Draconien | -17,14 | -18,01 |
| Wanderer’s Cloak of Power | Générique | +2,20 | +2,17 |

Le remplacement des épaules retire 1,5 point de toucher et 12 PA, ou 30 PA face à un draconien. Il apporte 4 Agilité et 15 Intelligence avant buffs. Pour les capes, le bonus 12733 apporte 26 PA et les deux pièces gardent +3 Agilité. Les cinq configurations concordent sur la PA effective, l’agilité et les deux valeurs de toucher. Le test Go inclut dans la PA effective les bonus spécifiques à la cible.

Les liens reconstitués couvrent les bonus Forever, les anciens suffixes, les liens tronqués, les bonus contradictoires, les sacs et les jets. L’audit teste la lecture des 17 601 couples du catalogue à partir de liens à plusieurs bonus. Le test de survol prolonge une série imprécise de 60 à 200 combats et vérifie la réutilisation des tirages en mémoire. La marge statistique reste approximative. Elle ne tient pas compte des limites du modèle.

## Ensembles et enchantements en 0.9.0

Sur le profil Combat SS pré-raid, chaque moteur a simulé 1 000 combats pour chacun des six équipements. Le toucher et la puissance d’attaque sont identiques dans les deux moteurs. Les colonnes de déclenchements indiquent le nombre moyen de regains d’énergie de Darkmantle par combat.

| Pièces équipées | Toucher | PA | Regains DeltaSim | Regains WoWSims | DPS DeltaSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
| 1 Devilsaur / 3 Darkmantle | 12,30 % | 1199 | 0,00 | 0,00 | 933,34 | 938,40 |
| 2 Devilsaur / 3 Darkmantle | 14,30 % | 1238 | 0,00 | 0,00 | 970,23 | 975,53 |
| 2 Devilsaur / 4 Darkmantle | 14,30 % | 1265 | 7,08 | 7,25 | 1013,35 | 1018,00 |
| 2 Devilsaur / 5 Darkmantle | 14,80 % | 1258 | 7,13 | 7,02 | 1003,97 | 1008,90 |
| 2 Devilsaur / 6 Darkmantle | 12,80 % | 1305 | 6,92 | 7,01 | 1007,47 | 1010,82 |
| 1 Devilsaur / 4 Darkmantle | 12,30 % | 1244 | 6,88 | 6,89 | 981,35 | 985,70 |

Les [gants et jambières Devilsaur](https://www.wowhead.com/forever/item=15063/devilsaur-gauntlets) donnent ensemble 2 % de toucher. Le [bonus de Darkmantle](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_sets.go#L530-L581) peut rendre 20 points d’énergie dès quatre pièces, y compris sur une attaque réussie du Totem Furie-des-vents. Le bonus de 40 PA s’ajoute à six pièces. Le test Lua ajoute et retire les pièces une par une. Les totaux de PA du tableau dépendent également des statistiques propres aux pièces remplacées.

Les autres tests vérifient le déclenchement simultané de la perte d’un bonus et du gain d’un autre, les conditions de cible humanoïde, les coûts en énergie, le maintien de l’enchantement de chaque emplacement et l’absence de résultat trompeur quand l’enchantement porté est illisible. Ces tests ne garantissent pas la prise en charge exhaustive de tous les ensembles du jeu.

## Chained Essence of Eranikus en 0.8.2

L’objet 10455 déclenche le nuage 12766. Le [modèle de WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_trinkets.go#L408-L444) et ses [tests du bijou](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_trinkets_test.go#L365-L464) retiennent neuf pulsations du sort 1300240, de la seconde 2 à la seconde 18. Chaque pulsation vérifie le toucher des sorts et inflige 140 dégâts de Nature avant les modificateurs, doublés si la cible est un Troll. Le critique de base du voleur est nul pour ce sort. Le nuage ne bénéficie ni de sa puissance des sorts ni du critique de son équipement.

Les deux moteurs ont exécuté 1 000 combats de 180 secondes par cible, avec le profil Combat SS pré-raid en conditions de raid et le bijou dans le premier emplacement. Ce tableau isole le DPS du nuage sur une seule cible de niveau 63 présente pendant toute la durée de l’effet.

| Cible | DeltaSim | WoWSims |
|---|---:|---:|
| Humanoïde | 7,50 | 7,51 |
| Troll | 15,00 | 15,02 |

Le test Lua vérifie également les deux emplacements, les combats courts, les ratés, le délai partagé des bijoux et la réutilisation après 600 secondes. Si une rotation personnalisée ne prévoit ni Débiter ni Marque de mort, DeltaSim suppose que le bijou est utilisé dès sa disponibilité. Le simulateur reste monocible et suppose le bijou disponible au début de chaque combat.

## Couleurs des écarts en 0.8.1

Le test hors jeu compare deux emplacements d’une même arme. Un gain de 3,5 DPS avec une marge de 5,0 reste vert et porte un point d’interrogation dans l’infobulle. Une baisse de 8,0 DPS avec une marge de 2,0 apparaît en rouge. Le test vérifie aussi les valeurs nulles et les estimations, le détail du butin, la fenêtre de jet et la variation sur les onglets Personnage et Dégâts.

## Comparaison automatique en 0.8.0

Le mode auto utilise les mêmes profils, tirages et écarts appariés que **Sacs & butin**. Le calcul porte sur 60 combats par configuration avec une première estimation à 12. Il vise 2 ms de simulation par image en arrière-plan. Pour un survol, il utilise le budget de la fiche dans la limite de 5 ms. Ces budgets ne constituent pas une garantie de durée. Une simulation manuelle ou un jet de groupe peut interrompre le travail de fond. La file reprend hors combat.

Les tests hors jeu démarrent le mode auto sur un client simulé sans ouvrir DeltaSim. Ils vérifient les sacs, les onglets de banque personnels et de compte, le retrait de ces onglets après fermeture et le calcul des liens reçus. Ils contrôlent les doublons, les enchantements et suffixes, l’invalidation après changement de cible ou de pièce portée et la conservation des résultats après une modification d’équipement limitée au simulateur.

Le test d’infobulle contrôle l’affichage du calcul en cours puis de la marge à 95 %, les deux emplacements d’une arme et le déplacement du curseur vers un autre objet. Il vérifie la conservation des lignes du client et des autres addons. Il ne valide pas le rendu exact, les performances en jeu ni chaque gestionnaire de sacs tiers. Les chiffres ci-dessus sur 1 000 combats et ci-dessous sur 2 000 combats concernent le modèle de calcul. La marge sur 60 combats est généralement plus grande.

## Infobulles de comparaison en 0.7.1

Le test reproduit le parcours **Sacs & butin → Essayer → Personnage → survol** avec la comparaison automatique du client simulée. La version 0.7.0 pouvait repositionner la première infobulle du jeu sur la seconde. La 0.7.1 utilise deux infobulles WoW réservées à DeltaSim pour la pièce simulée et la pièce portée à l’emplacement choisi. Les cadres de comparaison du jeu restent sous le contrôle du client.

Le test couvre les deux mains, le deuxième anneau et le premier bijou à quatre positions ou largeurs d’écran. Il vérifie aussi la fermeture des infobulles lors du changement de page et l’arrivée tardive des données d’objet. Les mesures de placement utilisent des cadres simulés hors jeu. Le rendu avec les autres addons reste à vérifier dans WoW. Le moteur de calcul et les données de la 0.7.0 sont inchangés.

## Comparaison des sacs et du butin en 0.7.0

Pour contrôler les écarts de DPS indiqués pendant un jet, les deux moteurs ont simulé un Voleur humain Combat SS pré-raid en conditions de raid. La puissance des deux armes et les bonus d’ensemble sont recalculés pour chaque remplacement. Chacune des sept lignes a été jouée **2 000 fois dans chaque moteur**, avec la graine 12345. Ce test supplémentaire porte sur du matériel de démonstration. Les 28 références en tête de rapport restent calculées séparément.

| Configuration | DPS WoWSims | DPS DeltaSim | Gain WoWSims | Gain DeltaSim et marge à 95 % |
|---|---:|---:|---:|---:|
| Combat SS pré-raid | 1017,03 | 1014,47 | +0,00 | +0,00 ± 0,00 |
| Deathbringer en main droite | 1030,55 | 1026,94 | +13,52 | +12,47 ± 0,98 |
| Deathbringer en main gauche | 1007,57 | 1003,80 | -9,46 | -10,67 ± 1,31 |
| Deathbringer avec Croisé en main droite | 1052,48 | 1049,01 | +35,45 | +34,54 ± 0,96 |
| Deathbringer avec Croisé en main gauche | 1016,76 | 1015,73 | -0,27 | +1,26 ± 1,31 |
| Band of Fallen Ambition en anneau 1 | 1025,05 | 1021,27 | +8,03 | +6,80 ± 0,38 |
| Band of Fallen Ambition en anneau 2 | 1028,89 | 1025,11 | +11,87 | +10,64 ± 0,32 |

Les deux essais de Deathbringer sans enchantement sont désormais des témoins manuels. Les comparaisons de butin conservent automatiquement Croisé pour cet équipement. Pour Deathbringer (17068) sans enchantement, les deux moteurs trouvent un gain en main droite et une perte en main gauche. Après reprise de Croisé (1900) en main gauche, WoWSims trouve -0,27 DPS et DeltaSim +1,26 ± 1,31 DPS. Le signe du gain est sensible à l’échantillon. Le contrôle complémentaire de 8 000 combats est reproductible avec `python tests/loot_reference.py --offhand`. Pour Band of Fallen Ambition (280212), les deux moteurs préfèrent remplacer le deuxième anneau. L’écart maximal entre les gains moyens des deux moteurs est de **1,53 DPS** sur ces cas.

Le point de départ utilise les pièces portées et la préparation de la fiche. Chaque variante change un seul emplacement. Le calcul associe chaque combat à son équivalent avec la même graine et estime l’incertitude de la différence. La marge tient pour l’ensemble des lectures d’un résultat, de 12 à 1 000 combats, et pour le choix entre deux emplacements valides (docs/MOTEUR.md). Elles ne couvrent pas les erreurs de modélisation.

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

