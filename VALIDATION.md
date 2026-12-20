# DeltaSim 0.18.0 • Comparaisons avec WoWSims Forever

## Lecture rapide

Références produites par le moteur Go de [WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527) à la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`, 1 000 combats par cas dans chaque moteur, hors jeu sous Lua 5.1. Aucune de ces valeurs n’est une mesure sur le client.

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,25 % | 0,30 % | 14 | 0,15 % |
| Chasseur | 35 | 0,91 % | 0,50 % | 25 | 1,47 % |
| Paladin | 13 | 1,06 % | 0,50 % | 10 | 0,86 % |

Les objectifs ne sont pas atteints. Une moyenne ne garantit pas un verdict : les cas défavorables ci-dessous et les écarts entre pièces comptent autant.

### Cas défavorables à une cible

| Rotation | Équipement | Durée | Buffs | Écart |
| --- | --- | ---: | --- | ---: |
| Vindicte | Pré-raid | 45 s | Oui | -2,73 % |
| Survie hybride | Phase 1 | 180 s | Oui | -2,67 % |
| Survie hybride | Arme remplacée | 180 s | Oui | -2,38 % |
| Vindicte | Torse retiré | 180 s | Oui | -2,27 % |
| Survie mêlée | Pré-raid | 45 s | Oui | -1,90 % |
| Survie hybride | Pré-raid | 180 s | Oui | -1,81 % |
| Survie mêlée | Torse retiré | 180 s | Oui | -1,80 % |
| Survie hybride | Bijou retiré | 180 s | Oui | -1,78 % |

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Vindicte | Torse retiré | -35,20 | -28,12 | -7,09 |
| Précision | Torse retiré | -31,11 | -26,22 | -4,89 |
| Horion sacré | Torse retiré | -6,41 | -10,72 | +4,30 |
| Survie hybride | Torse retiré | -36,38 | -40,64 | +4,25 |
| Survie distance | Arme remplacée | +22,11 | +18,17 | +3,94 |

Corrigé dans cette version : l’Esprit des classes à mana (bonus racial humain de 10 % et Marque du fauve, 114 au lieu de 86 avec buffs), vérifié comme les autres caractéristiques. La mana dépensée et régénérée par combat rejoint la référence. Les règles de rotation qui comptent à faible mana ont été portées avec lui : réévaluation après un temps de réaction quand rien n’est payable et à l’instant exact où une recharge se termine ; Récupération rapide à l’impact de la Morsure de serpent ; Marque du chasseur relancée ; Jugement d’autorité esquivable ; pour le Paladin Horion, sceau renouvelé dès 10 s restantes quand le reste est en recharge, Faveur divine dès que l’Horion sacré est prêt, et régénération pendant la seconde et demie qui sépare le Sceau du croisé du début du combat.

Ce dernier point vaut 13 points de mana et suffisait à changer le résultat du Paladin Horion de 4 %. À court de mana, sa rotation bascule entre deux régimes (plus de Jugements ou plus d’Horions) pour quelques points de mana : de 556 à 591 DPS pour ± 20 points au départ dans le modèle, et le neuvième Horion de la référence part avec 1,3 point de marge. Un écart de quelques pour cent sur ce profil, dans un sens ou dans l’autre, n’est donc pas significatif.

### Durée variable

Les mêmes 48 cas avec une durée tirée à ± 5 secondes, réglage par défaut de l’addon, 1 000 combats par moteur (`tests/varied_check.py`).

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 1,04 % | 2,60 % | 1,45 DPS | 3,45 DPS |
| Paladin | 13 | 0,89 % | 1,92 % | 3,74 DPS | 6,78 DPS |

Voleur : un Garrot ou une Marque de mort qui touche déclenche les poisons et les effets d’arme, comme toute technique de la main droite ; l’écart moyen des 28 profils passe ainsi de 0,55 % à 0,25 %. Paladin Vindicte : une frappe de Furie-des-vents ou une attaque supplémentaire ne stocke ni ne consomme d’Écho de sceau, et le choix du sceau suit la rotation de référence, y compris après une expiration à court de mana.

Causes identifiées, non corrigées :

- **Chasseur hybride et en mêlée.** Il manque environ 4 % de coups de mêlée dans les fenêtres de l’hybride, et son Tir visé part trop souvent.
- **Paladin Vindicte pré-raid**, environ −1 % : les coups blancs sont 2 % trop faibles avec l’arme pré-raid et le Sceau de piété touche moins souvent que dans la référence. Le cas de 45 secondes est à −2,7 %.
- **Torse retiré**, Vindicte et Précision : perte de 35 DPS contre 28, et de 31 contre 26.

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat (1 à 4 pour le Voleur, durée 180 ± 5 s). Le gain est l’écart avec le cas à une cible du même moteur. Le moteur de référence n’a ni renforts temporaires ni pause : ces deux réglages de DeltaSim sont couverts par des tests de cohérence, sans comparaison chiffrée.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
| Voleur | 14 | 0,15 % | 0,39 % | 1,70 DPS |
| Chasseur | 25 | 1,47 % | 4,73 % | 6,19 DPS |
| Paladin | 10 | 0,86 % | 1,16 % | 1,16 DPS |

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mutilate · Pré-raid | 1 | 1072,19 | 1068,47 | +0,35 % | +0,00 | +0,00 |
| Mutilate · Pré-raid | 2 | 1074,00 | 1074,30 | -0,03 % | +1,81 | +5,82 |
| Mutilate · Pré-raid | 4 | 1081,42 | 1079,65 | +0,16 % | +9,24 | +11,18 |
| Combat SS · Pré-raid | 1 | 1014,32 | 1018,00 | -0,36 % | +0,00 | +0,00 |
| Combat SS · Pré-raid | 2 | 1167,64 | 1169,86 | -0,19 % | +153,32 | +151,86 |
| Combat SS · Pré-raid | 4 | 1175,97 | 1180,59 | -0,39 % | +161,64 | +162,59 |
| Backstab · Pré-raid | 1 | 958,63 | 957,10 | +0,16 % | +0,00 | +0,00 |
| Backstab · Pré-raid | 2 | 1093,76 | 1091,89 | +0,17 % | +135,13 | +134,79 |
| Backstab · Pré-raid | 4 | 1103,75 | 1102,67 | +0,10 % | +145,11 | +145,57 |
| Death Mark · Pré-raid | 1 | 1165,26 | 1160,46 | +0,41 % | +0,00 | +0,00 |
| Death Mark · Pré-raid | 2 | 1167,09 | 1163,54 | +0,31 % | +1,84 | +3,08 |
| Death Mark · Pré-raid | 4 | 1173,80 | 1171,92 | +0,16 % | +8,54 | +11,46 |
| Combat Venom · Pré-raid | 1 | 1044,07 | 1045,88 | -0,17 % | +0,00 | +0,00 |
| Combat Venom · Pré-raid | 2 | 1195,78 | 1196,08 | -0,02 % | +151,71 | +150,20 |
| Combat Venom · Pré-raid | 4 | 1203,57 | 1201,75 | +0,15 % | +159,50 | +155,87 |
| Hemo Seal Fate · Pré-raid | 1 | 1103,62 | 1103,90 | -0,02 % | +0,00 | +0,00 |
| Hemo Seal Fate · Pré-raid | 2 | 1107,02 | 1106,76 | +0,02 % | +3,40 | +2,86 |
| Hemo Seal Fate · Pré-raid | 4 | 1117,01 | 1114,29 | +0,24 % | +13,39 | +10,40 |
| Death Mark + SnD · Pré-raid | 1 | 1159,05 | 1159,31 | -0,02 % | +0,00 | +0,00 |
| Death Mark + SnD · Pré-raid | 2 | 1161,98 | 1162,40 | -0,04 % | +2,93 | +3,08 |
| Death Mark + SnD · Pré-raid | 4 | 1168,52 | 1170,37 | -0,16 % | +9,47 | +11,06 |
| Précision | 1 | 646,56 | 641,86 | +0,73 % | +0,00 | +0,00 |
| Précision | 2 | 673,35 | 672,21 | +0,17 % | +26,79 | +30,36 |
| Précision | 3 | 707,58 | 710,54 | -0,42 % | +61,02 | +68,68 |
| Précision | 4 | 733,51 | 722,53 | +1,52 % | +86,95 | +80,68 |
| Précision | 5 | 749,13 | 738,87 | +1,39 % | +102,57 | +97,01 |
| Précision | 8 | 799,73 | 786,32 | +1,71 % | +153,18 | +144,47 |
| Maîtrise des bêtes | 1 | 710,26 | 708,30 | +0,28 % | +0,00 | +0,00 |
| Maîtrise des bêtes | 2 | 726,28 | 721,99 | +0,60 % | +16,02 | +13,69 |
| Maîtrise des bêtes | 3 | 763,59 | 753,75 | +1,31 % | +53,32 | +45,45 |
| Maîtrise des bêtes | 4 | 768,42 | 761,53 | +0,91 % | +58,16 | +53,23 |
| Maîtrise des bêtes | 5 | 784,32 | 775,68 | +1,11 % | +74,05 | +67,39 |
| Maîtrise des bêtes | 8 | 832,12 | 821,85 | +1,25 % | +121,86 | +113,56 |
| Survie distance | 1 | 532,55 | 528,42 | +0,78 % | +0,00 | +0,00 |
| Survie distance | 2 | 560,60 | 552,95 | +1,38 % | +28,04 | +24,53 |
| Survie distance | 3 | 595,68 | 588,00 | +1,31 % | +63,13 | +59,59 |
| Survie distance | 4 | 612,10 | 605,90 | +1,02 % | +79,55 | +77,49 |
| Survie distance | 5 | 629,61 | 622,30 | +1,17 % | +97,05 | +93,88 |
| Survie distance | 8 | 683,88 | 678,18 | +0,84 % | +151,33 | +149,77 |
| Survie mêlée | 1 | 596,90 | 603,37 | -1,07 % | +0,00 | +0,00 |
| Survie mêlée | 2 | 594,70 | 606,92 | -2,01 % | -2,19 | +3,55 |
| Survie mêlée | 3 | 604,73 | 620,53 | -2,55 % | +7,84 | +17,16 |
| Survie mêlée | 4 | 617,56 | 632,56 | -2,37 % | +20,67 | +29,19 |
| Survie mêlée | 5 | 642,63 | 662,84 | -3,05 % | +45,73 | +59,47 |
| Survie mêlée | 8 | 697,03 | 731,63 | -4,73 % | +100,14 | +128,26 |
| Survie hybride | 1 | 617,26 | 628,62 | -1,81 % | +0,00 | +0,00 |
| Survie hybride | 2 | 657,35 | 667,92 | -1,58 % | +40,09 | +39,31 |
| Survie hybride | 3 | 702,75 | 712,86 | -1,42 % | +85,49 | +84,24 |
| Survie hybride | 4 | 718,03 | 729,47 | -1,57 % | +100,77 | +100,85 |
| Survie hybride | 5 | 761,73 | 767,41 | -0,74 % | +144,47 | +138,79 |
| Survie hybride | 8 | 859,79 | 865,33 | -0,64 % | +242,53 | +236,71 |
| Vindicte | 1 | 626,46 | 633,12 | -1,05 % | +0,00 | +0,00 |
| Vindicte | 2 | 659,19 | 665,58 | -0,96 % | +32,73 | +32,46 |
| Vindicte | 3 | 692,44 | 697,85 | -0,77 % | +65,98 | +64,73 |
| Vindicte | 4 | 722,66 | 730,42 | -1,06 % | +96,20 | +97,30 |
| Vindicte | 5 | 732,34 | 739,45 | -0,96 % | +105,88 | +106,33 |
| Vindicte | 8 | 752,81 | 759,17 | -0,84 % | +126,35 | +126,05 |
| Horion sacré | 1 | 554,15 | 560,87 | -1,20 % | +0,00 | +0,00 |
| Horion sacré | 2 | 585,37 | 592,23 | -1,16 % | +31,22 | +31,36 |
| Horion sacré | 3 | 617,15 | 621,41 | -0,69 % | +63,00 | +60,54 |
| Horion sacré | 4 | 647,03 | 651,31 | -0,66 % | +92,88 | +90,44 |
| Horion sacré | 5 | 654,19 | 657,91 | -0,57 % | +100,04 | +97,04 |
| Horion sacré | 8 | 671,87 | 678,36 | -0,96 % | +117,72 | +117,49 |

Mécaniques alignées sur la référence dans cette version : le Déluge de lames recopie aussi la frappe du Totem Furie-des-vents, que la Marque de mort continue d’ignorer ; le Piment souffle-de-dragon touche chaque cible ; le Chasseur en mêlée pose le Piège explosif dès deux cibles et canalise Salve dès cinq ; la frappe de Furie-des-vents du Chasseur est une attaque spéciale sans érafle ; Tranchant du prédateur n’augmente plus les critiques des coups blancs ; Discipline du survivant réduit la recharge des pièges et non leur coût ; la Consécration du Paladin Vindicte garde sa place dans la rotation quel que soit le nombre de cibles. Restent approximatifs : les techniques de zone des familiers, la Consécration du Paladin Horion (16 % au-dessus de la référence par lancer) et le Chasseur en mêlée à huit cibles.

## Tenue, Combat et Bilan

`tests/scenarios.py` exécute trois scénarios par classe dans le client simulé, sur les fichiers de l’archive. **Tenue** : chaque fiche construite par la recherche est contrôlée contre l’inventaire physique (exemplaires, objets uniques, mains, enchantement du slot porté), le parcours exhaustif est recompté indépendamment et les paires d’armes sont essayées ensemble. **Combat** : une cible, des renforts absents ou une pause vide redonnent le résultat monocible à l’identique ; limites par technique, fenêtres de renforts, pause et bornes de saisie. **Bilan** : l’imitation de `C_DamageMeter` suit la documentation Blizzard, ses valeurs protégées échouent à la moindre utilisation ; aucune lecture en combat, aucune donnée d’un autre joueur conservée, un combat illisible est signalé au lieu d’être remplacé par le précédent. Un balayage statique vérifie l’absence d’appel pour équiper, acheter, lancer un jet, écrire dans le chat ou lire le journal de combat. Ces contrôles ne remplacent pas un essai sur le client.

## Chasseur et Paladin

Comparaison hors jeu avec les moteurs [Chasseur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/hunter) et [Paladin](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/paladin) et les rotations des deux spécialisations DPS de la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. Les deux moteurs utilisent chacun 1 000 combats par configuration. Le personnage est humain, de niveau 60, face à une cible générique de niveau 63 avec 3 731 d’armure. Les affaiblissements sont activés, sans consommables. Les cas de 45 ou 180 secondes ont une durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS |
| --- | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,91 % | 2,67 % | 2,16 DPS |
| Paladin | 13 | 1,06 % | 2,73 % | 3,04 DPS |

Les caractéristiques calculées avant combat ont été vérifiées pour les 48 cas. Sur cet échantillon, l’écart absolu moyen de DPS est de **0,95 %**. Ces comparaisons servent au développement et ne garantissent pas la précision pour une autre combinaison. Elles ne constituent pas une mesure en jeu. Les déplacements du Chasseur hybride, le choix des rangs à faible mana, les familiers et le calendrier des sceaux restent approximatifs. Les effets spéciaux et ensembles ne sont pas tous couverts.

### Écart lors d’un changement de pièce

Chaque variante reprend la configuration pré-raid avec buffs sur 180 secondes. Une seule pièce change et les remplacements conservent le même enchantement. La dernière colonne donne la différence entre les deux variations. Les deux moteurs donnent le même sens de variation dans **21 cas sur 21**. Une petite différence mérite une vérification, même si les deux DPS totaux sont proches.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Arme remplacée | +20,63 | +20,67 | -0,04 |
| Précision | Bijou retiré | -11,76 | -10,92 | -0,83 |
| Précision | Torse retiré | -31,11 | -26,22 | -4,89 |
| Maîtrise des bêtes | Arme remplacée | +21,99 | +21,42 | +0,56 |
| Maîtrise des bêtes | Bijou retiré | -12,85 | -10,13 | -2,72 |
| Maîtrise des bêtes | Torse retiré | -41,19 | -40,11 | -1,09 |
| Survie distance | Arme remplacée | +22,11 | +18,17 | +3,94 |
| Survie distance | Bijou retiré | -9,90 | -9,12 | -0,77 |
| Survie distance | Torse retiré | -31,88 | -32,91 | +1,04 |
| Survie mêlée | Arme remplacée | +7,13 | +9,28 | -2,14 |
| Survie mêlée | Bijou retiré | -15,27 | -13,33 | -1,94 |
| Survie mêlée | Torse retiré | -30,19 | -26,29 | -3,91 |
| Survie hybride | Arme remplacée | +5,78 | +9,60 | -3,82 |
| Survie hybride | Bijou retiré | -14,75 | -15,18 | +0,43 |
| Survie hybride | Torse retiré | -36,38 | -40,64 | +4,25 |
| Vindicte | Arme remplacée | +23,85 | +21,73 | +2,12 |
| Vindicte | Bijou retiré | -10,92 | -12,63 | +1,71 |
| Vindicte | Torse retiré | -35,20 | -28,12 | -7,09 |
| Horion sacré | Arme remplacée | +26,95 | +24,24 | +2,71 |
| Horion sacré | Bijou retiré | -5,93 | -6,23 | +0,31 |
| Horion sacré | Torse retiré | -6,41 | -10,72 | +4,30 |

### Résultats des combats

| Rotation | Équipement | Durée | Buffs | DPS DeltaSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Précision | Pré-raid | 180 s | Non | 511,23 | 506,51 | +0,93 % |
| Précision | Pré-raid | 180 s | Oui | 646,56 | 641,86 | +0,73 % |
| Précision | Phase 1 | 180 s | Oui | 787,13 | 786,56 | +0,07 % |
| Précision | Pré-raid | 45 s | Oui | 904,69 | 907,42 | -0,30 % |
| Précision | Arme remplacée | 180 s | Oui | 667,19 | 662,52 | +0,70 % |
| Précision | Bijou retiré | 180 s | Oui | 634,80 | 630,93 | +0,61 % |
| Précision | Torse retiré | 180 s | Oui | 615,44 | 615,64 | -0,03 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Non | 580,59 | 578,04 | +0,44 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Oui | 710,26 | 708,30 | +0,28 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | 846,38 | 847,54 | -0,14 % |
| Maîtrise des bêtes | Pré-raid | 45 s | Oui | 935,91 | 933,43 | +0,27 % |
| Maîtrise des bêtes | Arme remplacée | 180 s | Oui | 732,25 | 729,72 | +0,35 % |
| Maîtrise des bêtes | Bijou retiré | 180 s | Oui | 697,41 | 698,17 | -0,11 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | 669,07 | 668,19 | +0,13 % |
| Survie distance | Pré-raid | 180 s | Non | 408,29 | 404,45 | +0,95 % |
| Survie distance | Pré-raid | 180 s | Oui | 532,55 | 528,42 | +0,78 % |
| Survie distance | Phase 1 | 180 s | Oui | 662,63 | 656,23 | +0,98 % |
| Survie distance | Pré-raid | 45 s | Oui | 750,31 | 743,68 | +0,89 % |
| Survie distance | Arme remplacée | 180 s | Oui | 554,66 | 546,59 | +1,48 % |
| Survie distance | Bijou retiré | 180 s | Oui | 522,66 | 519,29 | +0,65 % |
| Survie distance | Torse retiré | 180 s | Oui | 500,68 | 495,50 | +1,04 % |
| Survie mêlée | Pré-raid | 180 s | Non | 427,82 | 431,20 | -0,78 % |
| Survie mêlée | Pré-raid | 180 s | Oui | 596,90 | 603,37 | -1,07 % |
| Survie mêlée | Phase 1 | 180 s | Oui | 692,13 | 702,66 | -1,50 % |
| Survie mêlée | Pré-raid | 45 s | Oui | 849,60 | 866,07 | -1,90 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | 604,03 | 612,65 | -1,41 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | 581,62 | 590,04 | -1,43 % |
| Survie mêlée | Torse retiré | 180 s | Oui | 566,70 | 577,09 | -1,80 % |
| Survie hybride | Pré-raid | 180 s | Non | 421,49 | 421,50 | -0,00 % |
| Survie hybride | Pré-raid | 180 s | Oui | 617,26 | 628,62 | -1,81 % |
| Survie hybride | Phase 1 | 180 s | Oui | 777,57 | 798,90 | -2,67 % |
| Survie hybride | Pré-raid | 45 s | Oui | 915,19 | 913,69 | +0,17 % |
| Survie hybride | Arme remplacée | 180 s | Oui | 623,04 | 638,21 | -2,38 % |
| Survie hybride | Bijou retiré | 180 s | Oui | 602,50 | 613,43 | -1,78 % |
| Survie hybride | Torse retiré | 180 s | Oui | 580,87 | 587,98 | -1,21 % |
| Vindicte | Pré-raid | 180 s | Non | 389,82 | 392,94 | -0,80 % |
| Vindicte | Pré-raid | 180 s | Oui | 626,46 | 633,12 | -1,05 % |
| Vindicte | Phase 1 | 180 s | Oui | 709,50 | 702,54 | +0,99 % |
| Vindicte | Pré-raid | 45 s | Oui | 731,87 | 752,44 | -2,73 % |
| Vindicte | Arme remplacée | 180 s | Oui | 650,31 | 654,85 | -0,69 % |
| Vindicte | Bijou retiré | 180 s | Oui | 615,54 | 620,49 | -0,80 % |
| Vindicte | Torse retiré | 180 s | Oui | 591,26 | 605,00 | -2,27 % |
| Horion sacré | Pré-raid | 180 s | Non | 357,25 | 358,44 | -0,33 % |
| Horion sacré | Pré-raid | 180 s | Oui | 554,15 | 560,87 | -1,20 % |
| Horion sacré | Pré-raid | 45 s | Oui | 674,42 | 670,52 | +0,58 % |
| Horion sacré | Arme remplacée | 180 s | Oui | 581,10 | 585,11 | -0,68 % |
| Horion sacré | Bijou retiré | 180 s | Oui | 548,22 | 554,64 | -1,16 % |
| Horion sacré | Torse retiré | 180 s | Oui | 547,74 | 550,15 | -0,44 % |

### Dégâts du familier

Le modèle Maîtrise des bêtes pré-raid combat 180 secondes avec les buffs de raid. Chaque famille est comparée sur 500 combats par moteur. Les deux colonnes de DPS mesurent uniquement le familier permanent, sans les faucons. L’écart absolu moyen sur cette contribution est de 1,17 %. L’écart sur le total inclut le Chasseur, le familier et les faucons.

| Famille | DPS du familier DeltaSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
| Araignée | 162,76 | 164,19 | -0,87 % | +0,30 % |
| Charognard | 189,14 | 190,70 | -0,82 % | +0,41 % |
| Chauve-souris | 161,06 | 162,95 | -1,16 % | +0,08 % |
| Chien du Magma | 193,92 | 203,83 | -4,86 % | -1,06 % |
| Crabe | 178,87 | 181,00 | -1,18 % | +0,29 % |
| Crocilisque | 150,83 | 152,66 | -1,20 % | +0,09 % |
| Félin | 208,74 | 210,87 | -1,01 % | +0,08 % |
| Gorille | 153,76 | 155,60 | -1,19 % | +0,09 % |
| Haut-trotteur | 150,74 | 151,49 | -0,50 % | +0,38 % |
| Hyène | 150,83 | 152,66 | -1,20 % | +0,09 % |
| Loup | 159,97 | 160,84 | -0,54 % | +0,56 % |
| Oiseau de proie | 200,50 | 202,66 | -1,07 % | +0,28 % |
| Ours | 173,05 | 174,89 | -1,05 % | +0,16 % |
| Raptor | 207,58 | 209,43 | -0,88 % | +0,16 % |
| Renard | 155,31 | 155,58 | -0,17 % | +0,34 % |
| Sanglier | 136,22 | 137,88 | -1,20 % | +0,43 % |
| Scorpide | 174,87 | 177,14 | -1,28 % | +0,08 % |
| Serpent des vents | 199,23 | 197,56 | +0,84 % | +0,82 % |
| Tortue | 136,22 | 137,96 | -1,26 % | +0,11 % |

Le client Lua simulé contrôle aussi la reprise des sauvegardes EP, les changements de mode, l’import des talents, les neuf onglets, les comparaisons de profils, les sacs, les infobulles et les favoris. Les tests EP vérifient séparément les poids fixes et les règles d’équipement.

## Comparaisons de DPS du Voleur

Sur les 28 configurations testées, l’écart absolu moyen entre les DPS est de **0,25 %** et le maximum de **0,86 %**. L’écart signé moyen de +0,08 % indique que DeltaSim tend à sous-estimer les DPS sur cet échantillon. Le pourcentage prend le résultat de WoWSims comme dénominateur.

Les 11 caractéristiques vérifiées sur chaque configuration concordent à 0,00001 près. Il s’agit de la force, de l’agilité, de la puissance d’attaque, du toucher et du critique pour les attaques et les sorts, de l’expertise, du multiplicateur de hâte, de la pénétration d’armure et du bonus fixe aux dégâts physiques. Le critique tient compte du type d’arme en main droite.

## Résultats

Chaque moteur a simulé 1 000 combats indépendants par case de DPS. La graine de départ vaut 12345. Les générateurs des deux moteurs diffèrent. Les deux colonnes « Écart » donnent DeltaSim par rapport à WoWSims.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Mutilate · Pré-raid | 675,76 | 679,71 | +0,58 % | 1068,47 | 1072,19 | +0,35 % |
| Mutilate · BiS | 743,78 | 742,12 | -0,22 % | 1153,36 | 1148,46 | -0,42 % |
| Combat SS · Pré-raid | 592,02 | 592,56 | +0,09 % | 1018,00 | 1014,32 | -0,36 % |
| Combat SS · BiS | 686,30 | 684,84 | -0,21 % | 1152,87 | 1152,10 | -0,07 % |
| Backstab · Pré-raid | 598,26 | 600,18 | +0,32 % | 957,10 | 958,63 | +0,16 % |
| Backstab · BiS | 665,08 | 667,91 | +0,43 % | 1066,87 | 1068,05 | +0,11 % |
| Death Mark · Pré-raid | 705,27 | 705,60 | +0,05 % | 1160,46 | 1165,26 | +0,41 % |
| Death Mark · BiS | 795,80 | 802,67 | +0,86 % | 1278,29 | 1283,07 | +0,37 % |
| Combat Venom · Pré-raid | 625,12 | 621,65 | -0,56 % | 1045,88 | 1044,07 | -0,17 % |
| Combat Venom · BiS | 714,06 | 713,80 | -0,04 % | 1167,29 | 1172,74 | +0,47 % |
| Hemo Seal Fate · Pré-raid | 657,92 | 658,87 | +0,14 % | 1103,90 | 1103,62 | -0,02 % |
| Hemo Seal Fate · BiS | 731,82 | 731,63 | -0,03 % | 1203,93 | 1202,97 | -0,08 % |
| Death Mark + SnD · Pré-raid | 694,29 | 693,21 | -0,16 % | 1159,31 | 1159,05 | -0,02 % |
| Death Mark + SnD · BiS | 784,31 | 785,51 | +0,15 % | 1272,33 | 1273,90 | +0,12 % |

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

Le moteur attend la fin de la récupération globale pour le thé de chardon. La priorité de Poussée d’adrénaline sous Débiter reste applicable quand la technique raciale de camouflage est absente. Les douze tests supplémentaires comparent le DPS total, avec 1 000 combats par moteur et par cas. L’écart absolu moyen est de **0,25 %**, le maximum de **0,50 %**. Ces écarts portent sur les personnages complets. Ils ne mesurent pas isolément la précision de chaque déclenchement ou du gain entre deux pièces.

| Configuration | RogueSim | WoWSims | Écart |
|---|---:|---:|---:|
| Raid | 1014,32 | 1018,00 | -0,36 % |
| Donjon | 1294,37 | 1297,24 | -0,22 % |
| Trash | 1527,87 | 1528,14 | -0,02 % |
| Burst | 1323,19 | 1325,36 | -0,16 % |
| Fiery Weapon | 1008,40 | 1013,48 | -0,50 % |
| Felstriker | 1007,76 | 1012,21 | -0,44 % |
| Slayer's Crest | 1042,70 | 1044,97 | -0,22 % |
| Earthstrike | 1020,17 | 1022,46 | -0,22 % |
| Renataki | 999,26 | 1001,60 | -0,23 % |
| Darkmantle + Devilsaur | 1011,54 | 1014,76 | -0,32 % |
| Deathbringer + Felstriker | 1042,61 | 1042,19 | +0,04 % |
| Thunderfury | 1026,10 | 1029,27 | -0,31 % |

Les tests Lua vérifient les deux remplacements simultanés et les résultats individuels après permutation des objets dans le sac, l’enchantement porté, les filtres par source, le classement par instance, la lecture de la banque ouverte et une comparaison directe à 1 000 combats. Ils contrôlent aussi les prix absents, le survol avec Maj, les favoris, le changement de cible, les jets de groupe et l’interruption en combat.

Le test de persistance sérialise les données de sauvegarde et recharge le manifeste dans deux autres machines Lua. À conditions égales, la comparaison automatique et le guide ne relancent aucun combat pour la pièce testée. Une armure différente invalide les deux résultats.

Les événements du client, les infobulles, la banque et les prix d’Auctionator sont simulés dans les tests. Les aperçus utilisent des icônes de démonstration. La compatibilité avec les interfaces personnalisées et les temps réels dans WoW restent à contrôler en jeu.

## Capes à suffixe et épaules en 0.9.1

Le test reprend le modèle Combat SS pré-raid avec buffs de raid, Wyrmhide Spaulders sans enchantement et Serpentskin Cloak enchantée +3 Agilité. Chacun des deux moteurs simule 5 000 combats par configuration. Une seule pièce change à la fois. Les valeurs sont des variations moyennes de DPS pour ce modèle. Elles ne prédisent pas le résultat exact du personnage des captures.

| Remplacement | Cible | RogueSim | WoWSims Forever |
|---|---|---:|---:|
| Imperial Red Mantle | Générique | -11,04 | -11,28 |
| Imperial Red Mantle | Draconien | -17,76 | -18,01 |
| Wanderer’s Cloak of Power | Générique | +2,25 | +2,17 |

Le remplacement des épaules retire 1,5 point de toucher et 12 PA, ou 30 PA face à un draconien. Il apporte 4 Agilité et 15 Intelligence avant buffs. Pour les capes, le bonus 12733 apporte 26 PA et les deux pièces gardent +3 Agilité. Les cinq configurations concordent sur la PA effective, l’agilité et les deux valeurs de toucher. Le test Go inclut dans la PA effective les bonus spécifiques à la cible.

Les liens reconstitués couvrent les bonus Forever, les anciens suffixes, les liens tronqués, les bonus contradictoires, les sacs et les jets. L’audit teste la lecture des 17 601 couples du catalogue à partir de liens à plusieurs bonus. Le test de survol prolonge une série imprécise de 60 à 200 combats et vérifie la réutilisation des tirages en mémoire. La marge statistique reste approximative. Elle ne tient pas compte des limites du modèle.

## Ensembles et enchantements en 0.9.0

Sur le profil Combat SS pré-raid, chaque moteur a simulé 1 000 combats pour chacun des six équipements. Le toucher et la puissance d’attaque sont identiques dans les deux moteurs. Les colonnes de déclenchements indiquent le nombre moyen de regains d’énergie de Darkmantle par combat.

| Pièces équipées | Toucher | PA | Regains RogueSim | Regains WoWSims | DPS RogueSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
| 1 Devilsaur / 3 Darkmantle | 12,30 % | 1199 | 0,00 | 0,00 | 936,54 | 938,40 |
| 2 Devilsaur / 3 Darkmantle | 14,30 % | 1238 | 0,00 | 0,00 | 972,92 | 975,53 |
| 2 Devilsaur / 4 Darkmantle | 14,30 % | 1265 | 7,11 | 7,25 | 1014,32 | 1018,00 |
| 2 Devilsaur / 5 Darkmantle | 14,80 % | 1258 | 7,16 | 7,02 | 1004,93 | 1008,90 |
| 2 Devilsaur / 6 Darkmantle | 12,80 % | 1305 | 7,04 | 7,01 | 1007,81 | 1010,82 |
| 1 Devilsaur / 4 Darkmantle | 12,30 % | 1244 | 6,82 | 6,89 | 981,74 | 985,70 |

Les [gants et jambières Devilsaur](https://www.wowhead.com/forever/item=15063/devilsaur-gauntlets) donnent ensemble 2 % de toucher. Le [bonus de Darkmantle](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_sets.go#L530-L581) peut rendre 20 points d’énergie dès quatre pièces, y compris sur une attaque réussie du Totem Furie-des-vents. Le bonus de 40 PA s’ajoute à six pièces. Le test Lua ajoute et retire les pièces une par une. Les totaux de PA du tableau dépendent également des statistiques propres aux pièces remplacées.

Les autres tests vérifient le déclenchement simultané de la perte d’un bonus et du gain d’un autre, les conditions de cible humanoïde, les coûts en énergie, le maintien de l’enchantement de chaque emplacement et l’absence de résultat trompeur quand l’enchantement porté est illisible. Ces tests ne garantissent pas la prise en charge exhaustive de tous les ensembles du jeu.

## Chained Essence of Eranikus en 0.8.2

L’objet 10455 déclenche le nuage 12766. Le [modèle de WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_trinkets.go#L408-L444) et ses [tests du bijou](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_trinkets_test.go#L365-L464) retiennent neuf pulsations du sort 1300240, de la seconde 2 à la seconde 18. Chaque pulsation vérifie le toucher des sorts et inflige 140 dégâts de Nature avant les modificateurs, doublés si la cible est un Troll. Le critique de base du voleur est nul pour ce sort. Le nuage ne bénéficie ni de sa puissance des sorts ni du critique de son équipement.

Les deux moteurs ont exécuté 1 000 combats de 180 secondes par cible, avec le profil Combat SS pré-raid en conditions de raid et le bijou dans le premier emplacement. Ce tableau isole le DPS du nuage sur une seule cible de niveau 63 présente pendant toute la durée de l’effet.

| Cible | RogueSim | WoWSims |
|---|---:|---:|
| Humanoïde | 7,50 | 7,51 |
| Troll | 15,00 | 15,02 |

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
| Combat SS pré-raid | 1017,03 | 1014,10 | +0,00 | +0,00 ± 0,00 |
| Deathbringer en main droite | 1030,55 | 1026,76 | +13,52 | +12,66 ± 2,75 |
| Deathbringer en main gauche | 1007,57 | 1003,37 | -9,46 | -10,73 ± 2,68 |
| Deathbringer avec Croisé en main droite | 1052,48 | 1050,23 | +35,45 | +36,13 ± 2,76 |
| Deathbringer avec Croisé en main gauche | 1016,76 | 1017,39 | -0,27 | +3,30 ± 2,78 |
| Band of Fallen Ambition en anneau 1 | 1025,05 | 1020,91 | +8,03 | +6,81 ± 2,18 |
| Band of Fallen Ambition en anneau 2 | 1028,89 | 1024,73 | +11,87 | +10,63 ± 2,19 |

Les deux essais de Deathbringer sans enchantement sont désormais des témoins manuels. Les comparaisons de butin conservent automatiquement Croisé pour cet équipement. Pour Deathbringer (17068) sans enchantement, les deux moteurs trouvent un gain en main droite et une perte en main gauche. Après reprise de Croisé (1900) en main gauche, WoWSims trouve -0,27 DPS et DeltaSim +3,30 ± 2,78 : un écart nul ou faible, dont le signe n’est pas établi. Sur 8 000 combats le modèle donne +2,5 ± 1,4 DPS, soit un biais possible d’environ 2 DPS sur ce cas. Pour Band of Fallen Ambition (280212), les deux moteurs préfèrent remplacer le deuxième anneau. L’écart maximal entre les gains moyens des deux moteurs est de **3,56 DPS** sur ces cas.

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

