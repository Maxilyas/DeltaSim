# DeltaSim • feuille de route et carnet de bord

DeltaSim compare l’équipement pour WoW Forever directement en jeu. La priorité est de décider si une pièce améliore la tenue dans le contexte du combat. La fiche de simulation ne doit jamais équiper des objets, dépenser de l’or ou lancer un jet de butin.

## Objectifs acceptés

| Étape | Fonctions | Vérifications attendues |
| --- | --- | --- |
| 0.14 | DeltaSim, identité visuelle, commande /dsim et anciennes commandes | Migration sans perte des sauvegardes 0.13 |
| 0.15 | Améliorer les trois moteurs, suivre les écarts de DPS et les changements de pièce | Référence WoWSims épinglée, comparaison par technique, cas défavorables publiés |
| 0.16 | Effets, ensembles, seuils et recherche d’une tenue dans les sacs et la banque | Respecter les enchantements par emplacement, exemplaires, objets uniques, mains et seuils d’ensemble |
| 0.17 | Combat multicible et profils de boss | Monocible inchangé, cible secondaire, limites par sort, phases et indisponibilité |
| 0.18 | Bilan de combat local, comparaison avec la simulation et pistes de progression | Hors combat uniquement, pas de données de groupe conservées, traitement explicite des données indisponibles |
| 0.19 | Affichage Essentiel et progression du niveau 1 au niveau 60 | Même résultat dans les deux affichages, aucun DPS sans référence, sauvegarde 0.18.2 conservée |
| 0.20 | Récompenses de quête au choix | Aucune action sur la quête, pièces non lues signalées, ordre seulement s’il est défendable |
| 0.21 | Améliorations oubliées à la montée de niveau | Silence sans nouveauté, aucune action sur l’équipement, refus du client jamais affirmé |
| 0.22 et 0.23 | Refonte graphique, première version | Réponse lisible avant les chiffres, jamais plus affirmative que le verdict |
| 0.24 | Une seule fenêtre de cinq pages, [objectifs](docs/OBJECTIFS.md), [Atelier](docs/ATELIER.md), [compagnon de progression](docs/PROGRESSION.md), [moteur plus rapide](docs/MOTEUR.md) | Aucune fonction perdue, sauvegardes reprises, écart avec WoWSims inchangé ou réduit |
| 0.25 | Version anglaise | Français identique, aucun mot français à l’écran en anglais |
| 0.26.1 | [Premier retour en jeu](docs/FENETRE.md#ce-qui-est-à-lessai) : essayer et revenir | Tenue rendue identique, poison et pierre compris |
| Plus tard | Combats de progression enregistrés localement | Données personnelles uniquement, décision sur un modèle avant le niveau 60 |
| 0.27 | Réponses sans attente, [Mage](docs/MAGE.md) et [Guerrier](docs/GUERRIER.md) simulés, préparation de raid complète | Perte de l’estimation mesurée, écart avec WoWSims par classe, aucun nombre affirmé avant ses combats |
| Plus tard | Démoniste, Prêtre, Chaman et Druide, puis stabilisation et diffusion (1.0) | Mêmes références, même exigence |

Les objectifs d’écart absolu moyen avec WoWSims sur profils de référence sont de 0,30 % pour le Voleur et 0,50 % pour le Chasseur et le Paladin. Ce sont des cibles de travail. Comparer également les écarts **entre pièces** en DPS et la fiabilité des petits gains. Une moyenne ne suffit pas pour garantir un verdict en jeu. Ne pas ajouter de coefficient arbitraire pour faire passer un test.

## Point de départ

- `v0.13.0` reproduit le contenu de l’archive installée, avec ses données et son rapport. Les outils de développement et les jeux de tests entrent dans le dépôt au chantier suivant.
- Sur 28 références Voleur, 35 Chasseur et 13 Paladin, écarts absolus moyens respectifs de 0,55 %, 1,12 % et 2,37 %. Deux défauts à isoler concernent le choix des rangs économiques du Chasseur et les dégâts du Paladin après retrait du torse. Les 21 tests de changements de pièces des classes à mana avaient le bon signe.
- Jusqu’à la 0.18.1, le dossier technique `RogueSim` et la sauvegarde `RogueSimDB` étaient conservés. Depuis la 0.18.2, le dossier est `DeltaSim`, le manifeste `DeltaSim.toc` et la sauvegarde `DeltaSimDB`. Garder une seule installation active.
- Reprendre le développement à partir du dernier commit de main. Lire d’abord [ETAT.md](ETAT.md), puis README.md, VALIDATION.md, les tests et le journal ci-dessous. Maintenir à chaque livraison les limites, la révision de référence, les tests exécutés et les tâches ouvertes.

## Journal

### 20 décembre 2026 • lancement de la 0.18

- Sauvegarde de la 0.13 et création du dépôt. Les versions intermédiaires correspondent à des chantiers de développement. Une archive de livraison est prévue à la fin de la 0.18.
- Révision de départ WoWSims `784897e1`. Mise à jour en cours vers [a7ab36f9](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527), comprenant notamment des changements de fréquences d’effets et du moteur de mana.
- Pour la 0.18, utiliser [C_DamageMeter](https://github.com/Gethe/wow-ui-source/blob/forever/Interface/AddOns/Blizzard_APIDocumentationGenerated/DamageMeterDocumentation.lua) après le combat. Les valeurs protégées ne peuvent pas servir aux calculs. Prévoir un état indisponible et ne pas inventer les temps d’inactivité.

### Développement des versions 0.14 à 0.18

- 0.14 • Le titre, les icônes et les commandes passent à DeltaSim. Le dossier et les sauvegardes restent compatibles.
- 0.15 • Données et références régénérées sur a7ab36f9. Correction du calendrier des tirs et des dépenses de mana, du départ du Paladin, de la régénération, du bonus de Furie-des-vents et de la vulnérabilité du Sacré. Les frappes d’un même événement utilisent les anciennes charges de Vengeance. Enregistrer les contributions par technique en plus du DPS global.
- 0.16 • Tenue recherche des combinaisons dans les sacs et la banque ouverte. Les grands inventaires passent par une recherche limitée. La fiche de simulation reste indépendante du personnage.
- 0.17 • Ajouter les scénarios dans Combat, les seuils de toucher et de critique, les vagues et une interruption. Les dégâts de zone prennent en compte le nombre de cibles actives.
- 0.18 • Bilan lit les dégâts personnels après le combat ou accepte une saisie. Les dix dernières entrées restent locales au personnage. Tests d’interface sous Lua 5.1 avec une API simulée. La validation sur le client et la mesure des écarts en multicible restent ouvertes.

### 20 décembre 2026 • reprise, mesures et tests de la 0.18

Banc de référence reconstruit sur une copie neuve de WoWSims [a7ab36f9](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527) : les 48 cas, les 19 familiers et les sept jeux du Voleur redonnent les DPS enregistrés à l’identique. Les fichiers de résultats du dépôt étaient plus anciens que le moteur ; ils sont régénérés.

| Classe | Une cible, écart absolu moyen | Maximum | Objectif | Plusieurs cibles avant | Plusieurs cibles après |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur, 28 cas puis 14 | 0,55 % | 1,49 % | 0,30 % | 1,63 % | 0,48 % |
| Chasseur, 35 cas puis 25 | 1,28 % | 3,63 % | 0,50 % | 2,88 % | 1,15 % |
| Paladin, 13 cas puis 10 | 0,85 % | 2,07 % | 0,50 % | 1,45 % | 1,29 % |

Les 21 changements de pièce gardent le bon signe ; erreur moyenne de 2,5 DPS pour le Chasseur et 3,0 DPS pour le Paladin. Aucun objectif n’est atteint. Le monocible du Voleur est inchangé au bit près. Celui du Chasseur passe de 1,23 % à 1,28 % : les corrections ci-dessous retirent des erreurs qui se compensaient pour l’hybride, désormais le cas le plus défavorable (−3,1 à −3,6 %).

- **Moteurs.** Déluge de lames recopie la frappe du Totem Furie-des-vents, Marque de mort l’ignore toujours. Piment souffle-de-dragon sur chaque cible. Chasseur : frappe de Furie-des-vents en attaque spéciale, Tranchant du prédateur limité aux techniques, Discipline du survivant sur la recharge des pièges, Tactiques de survie à 8,5 % par rang, Piège explosif dès deux cibles en mêlée, Salve dès cinq cibles en mêlée ou hybride. Paladin Vindicte : Consécration à sa place habituelle quel que soit le nombre de cibles.
- **Tenue.** Les permutations d’anneaux ou de bijoux à enchantement identique ne comptent plus comme des combinaisons : la tenue portée du Voleur en produisait 64 à elle seule et le parcours exhaustif ne se déclenchait presque jamais. Les deux mains sont essayées ensemble dans la recherche progressive ; une paire face à une arme à deux mains n’était jamais simulée dans un grand inventaire.
- **Bilan.** Un combat aux valeurs protégées est signalé au lieu d’être remplacé par la session précédente, et n’hérite plus du contexte du combat en cours. Une session déjà enregistrée n’est plus dupliquée après une réinitialisation du compteur ou un rechargement. Lecture demandée en combat : message explicite.
- **Tests ajoutés.** `tests/scenarios.py` avec `outfit.lua`, `encounter.lua`, `review.lua` pour les trois classes, `tests/multi_check.py` et ses références Go. `tests/planner_reference.py` charge de nouveau le module Combat.
- **Archive.** `RogueSim-0.18.0.zip` construite et testée hors jeu par `tools/package.py`, sans rendu des aperçus sous Linux. Elle n’est pas installée ni essayée sur le client.

### 20 décembre 2026 • Esprit et rotations à faible mana

| Classe | Une cible avant | Après | Maximum | Erreur sur les changements de pièce | Plusieurs cibles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chasseur | 1,28 % | 1,13 % | 3,58 % | 2,5 → 3,0 DPS | 1,15 → 1,75 % |
| Paladin | 0,85 % | 0,98 % | 2,79 % | 3,0 → 5,2 DPS | 1,29 → 1,65 % |

Les 19 familiers de la Maîtrise des bêtes passent de 1,75 % à 0,31 % d’écart sur le total. Maîtrise des bêtes et Survie à distance sont sous 1 % dans presque tous les cas. Le bilan est mitigé : les totaux du Chasseur s’améliorent, ceux du Paladin et les écarts entre pièces reculent, parce que la mana correcte ne masque plus des excès de dégâts par technique.

- **Esprit.** Bonus racial humain de 10 % et Esprit de la Marque du fauve. 114 avec buffs comme dans la référence, désormais vérifié par `tests/combat_check.py`. Mana par combat, Précision : 6 614 dépensés et 2 087 régénérés contre 6 578 et 2 079.
- **Temps de réaction.** La référence réévalue la rotation toutes les 0,15 à 0,35 s quand rien n’est payable. Le modèle attendait 0,65 à 1,5 s et sautait par-dessus les seuils : le Tir visé de rang 1 (64 mana) doit partir avant que la Morsure de serpent (68) soit payable, et l’Horion sacré (292) avant la Consécration (531). Réévaluation toutes les 0,25 s pour les deux classes.
- **Chasseur.** Récupération rapide démarre à l’impact de la Morsure et dure 15 s, sans chevauchement avec la suivante. Marque du chasseur relancée à 98 s (60 mana, une récupération globale). Attaque du raptor de l’hybride : 21,1 lancers contre 21,4, au lieu de 17,3.
- **Paladin.** Jugement d’autorité en attaque spéciale de mêlée, esquivable : il rendait 6 % de trop par lancer.

### 20 décembre 2026 • Paladin Horion et calendrier des rotations

| Classe | Une cible | Maximum | Changements de pièce | Plusieurs cibles | Durée 180 ± 5 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chasseur | 1,13 → 0,91 % | 2,67 % | 3,0 → 2,2 DPS | 1,75 → 1,47 % | 1,04 %, 1,5 DPS |
| Paladin | 0,98 → 0,86 % | 2,68 % | 5,2 → 3,7 DPS | 1,65 → 0,92 % | 0,70 %, 4,0 DPS |

Horion : arme remplacée +27,0 DPS contre +24,2, bijou retiré −5,9 contre −6,2, torse retiré −6,4 contre −10,7. Ses six cas sont à moins de 1,3 %.

- **Chronologie relevée dans la référence** (Horion pré-raid) : 8 Consécrations toutes les 8 s jusqu’à 61 s puis aucune, 18 Frappes sacrées toutes les 10 s, sceau renouvelé toutes les 20 s tant que la mana le permet, 9 Horions, 16 Jugements. Le modèle donnait 9 Consécrations, 17 Frappes, un sceau toutes les 30 s.
- **Règles portées.** Sceau renouvelé dès 10 s restantes quand Consécration, Horion, Frappe sacrée et Exorcisme sont en recharge. Faveur divine dès que l’Horion est prêt, payable ou non. Réveil à l’instant exact où une recharge se termine ; une attente n’est plus comptée comme une récupération globale. Régénération pendant les 1,5 s entre le Sceau du croisé et le début du combat.
- **Sensibilité.** Ces 13 points de mana de départ déplaçaient le Horion de +4,5 % à −1,2 %. À court de mana, la rotation bascule entre deux régimes pour quelques points : 556 à 591 DPS pour ± 20 points dans le modèle ; dans la référence, le neuvième Horion part avec 1,3 point de marge. Un écart de quelques pour cent sur ce profil n’est pas significatif, et l’accord actuel peut se perdre sur un autre équipement.
- **Chasseur.** Les tirs repartent à l’instant où leur recharge se termine ; seule la Morsure de serpent attend le regard suivant. Précision avec buffs : +1,9 → +0,7 %.
- **Banc.** `RS_VARIATION=5` dans `tools/class_bench.go` et `tests/varied_check.py` comparent les 48 cas à durée variable.

### 20 décembre 2026 • Voleur à l’objectif, Vindicte, état des lieux

| Classe | Une cible | Maximum | Changements de pièce | Plusieurs cibles | Durée 180 ± 5 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 0,55 → 0,25 % | 0,86 % | — | 0,48 → 0,15 % | — |
| Chasseur | 0,91 % | 2,67 % | 2,2 DPS | 1,47 % | 1,04 % |
| Paladin | 0,86 → 1,06 % | 2,73 % | 3,7 → 3,0 DPS | 0,92 → 0,86 % | 0,70 → 0,89 % |

- **Voleur.** Dans la référence, Garrot, Rupture et Marque de mort touchent comme des techniques de la main droite : poisons et effets d’arme peuvent suivre. Le modèle ne le faisait pas pour le Garrot ni pour la Marque de mort ; il manquait deux applications de Poison mortel par combat aux profils Death Mark. L’objectif de 0,30 % est atteint.
- **Paladin Vindicte.** Une frappe de Furie-des-vents ou une attaque supplémentaire ne stocke ni ne consomme d’Écho (Colère descellée). Le choix du sceau suit `default.apl` : Autorité après un coup sous Piété ou quand il ne reste ni sceau ni Écho complet, Piété après trois Échos d’Autorité, Frappe sacrée avant les sceaux. Phase 1 : +2,7 → +1,0 %. Les cas pré-raid glissent d’environ +0 à −1 % : la Furie-des-vents ne gonfle plus les Échos, ce qui découvre des coups blancs 2 % trop faibles avec l’arme pré-raid. La moyenne du Paladin recule donc de 0,86 à 1,06 %, l’erreur sur les changements de pièce passe de 3,7 à 3,0 DPS.
- **Contrôles rendus indépendants du tirage.** Trois vérifications tenaient à la graine : arrêt du survol à 200 combats (`tests/captures.lua`), ligne de duo de l’infobulle (`tests/planner.lua`), et dans `tools/package.py` le classement « incertain » d’un Deathbringer en main gauche avec Croisé. Ce dernier cache un biais possible d’environ +2 DPS, consigné dans l’état des lieux.
- **Reprise par un tiers.** [ETAT.md](ETAT.md) donne l’état, les mesures, les tâches et la marche à suivre. `tools/setup_reference.sh` reconstruit le banc ; `tools/trace.go`, `tools/trace_test.go` et `tests/detail.py` servent au diagnostic.

### 20 décembre 2026 • Chasseur et Paladin à l’objectif

| Profil | Une cible, écart moyen | Maximum | Changements de pièce |
| --- | ---: | ---: | ---: |
| Chasseur Précision | 0,48 → 0,32 % | 0,93 → 0,57 % | 1,9 → 2,2 DPS |
| Chasseur Maîtrise des bêtes | 0,24 → 0,40 % | 0,44 → 0,82 % | 1,5 → 1,9 DPS |
| Chasseur Survie à distance | 0,97 → 0,30 % | 1,48 → 0,47 % | 1,9 → 0,9 DPS |
| Chasseur Survie mêlée | 1,41 → 0,51 % | 1,90 → 0,88 % | 2,7 → 2,2 DPS |
| Chasseur Survie hybride | 1,43 → 0,47 % | 2,67 → 1,57 % | 2,8 → 1,5 DPS |
| Paladin Vindicte | 1,33 → 0,46 % | 2,73 → 1,53 % | 3,6 → 0,4 DPS |
| Paladin Horion | 0,73 → 0,50 % | 1,20 → 1,22 % | 2,4 → 1,6 DPS |

Chasseur : 0,91 → 0,40 %. Paladin : 1,06 → 0,48 %. Les trois classes sont sous leur objectif à une cible. Tout vient de règles relevées dans le code, les données ou les journaux de la référence ; aucune constante n’a été ajustée pour approcher un résultat.

- **Chasseur hybride, porté et non plus approché.** Le style ne frappait pas vraiment : il plaçait un coup de mêlée instantané dans chaque fenêtre. Il suit maintenant `weave_common.apl` et `default.apl` : position explicite (25, 13,19 puis 4,99 yards), marches à la vitesse de course, regard de la rotation toutes les 150 à 350 ms, sorts mis en file 400 ms avant la fin du recharge global ou de leur temps de recharge. Le Tir automatique repart une vitesse d’arme après le coup de mêlée, jamais en marche. L’Attaque du raptor s’arme à un regard et part avec le coup suivant. Flèches multiples remplace Visée quand l’Attaque du raptor est prête. La main gauche ne frappe pas avant une demi-vitesse après l’arrivée : dans ce va-et-vient, elle ne frappe pratiquement jamais. L’écart sur un changement d’arme à distance passe de +5,4 à +9,9 DPS pour +9,6 attendus.
- **Enchantements de vitesse des bottes.** Vitesse mineure (4 %) et Vitesse (8 %) raccourcissent les marches de l’hybride ; `p.run` porte la vitesse de course.
- **Tir rapide accélère aussi la mêlée** de 40 %, en produit avec Frappes rapides (journaux : 2,81 s, 2,01 s sous Tir rapide, 0,69 s en main gauche avec les deux). Hybride et mêlée.
- **Chasseur mêlée** (`melee.apl`). Marche d’approche depuis 25 yards avec arrêt pour chaque Tir automatique dû, Morsure de serpent et Tir des arcanes en chemin, premier coup vers 4,3 s au lieu de 2,9 s. Tir rapide au premier recharge global prêt après 5 s. Sous Coup de trotteur, avec la Morsure tombée et plus de 30 % de mana, sortie à 13,19 yards pour un tir et une Morsure, puis retour : la mêlée attend environ 3 s. À cinq cibles ou plus, Salve depuis la distance d’engagement avant d’avancer.
- **Tir automatique.** Le tir suivant est chronométré avant que le tir en cours ne déclenche une hâte : Tirs accélérés n’accélère que les tirs d’après. Survie à distance : +0,9 → +0,3 %.
- **Familier.** Il part de la position du chasseur (5 yards en mêlée, 12 sinon) et court avec Ruée ou Piqué : première attaque vers 0,1 à 0,9 s et non 1,8 s. La part du chasseur, que ce retard compensait, est maintenant juste (497 contre 497 à 499 DPS) ; le banc des familiers passe de 0,30 à 0,50 % parce qu’il découvre un manque de 1,5 % sur les familles sans Griffe et de 5 % sur le Chien du Magma.
- **Pièges.** Les ticks du Piège d’immolation et de la zone du Piège explosif peuvent être critiques (Periodic Can Crit dans les données). Entailles lacérantes : ticks critiques eux aussi.
- **Débusquer la proie.** Une frappe du Totem Furie-des-vents ouvre la fenêtre ; la Morsure de la mangouste la referme après son propre coup, qui ne peut donc pas la rouvrir.
- **Sceau de piété.** Valeur par coup du rang 8 au niveau 60 : 1 880 et non 1 786, le gain de niveau manquait (+2,9 % par coup). Ses coups laissent rouler les effets « chance au toucher » de l’arme, son enchantement et son huile (Destinée, Croisé), pas les talents, les bijoux ni le Totem Furie-des-vents. Les coups blancs du Vindicte pré-raid, 2 % trop faibles, sont exacts.
- **File d’attente des sorts, Paladin.** Un sort prioritaire prêt dans 400 ms et payable retient les suivants, et les sorts partent à l’instant où le recharge se termine. Les latences de 30 à 100 ms que le modèle ajoutait à chaque action sont retirées : elles déphasaient Consécration, Frappe sacrée et Jugement et ouvraient des fenêtres de régénération de plus de 5 s que la référence n’a pas.
- **Vindicte, lecture avec réaction.** `default.apl` lit les sceaux et les Échos avec un temps de réaction et ne presse ni Frappe sacrée ni sceau dans la réaction qui suit un Jugement. C’est ce qui ordonne Consécration, Frappe sacrée puis sceau après un coup sous Piété.
- **Consécration.** Relancée à la fin de son recharge, elle perdait le dernier tick de la précédente. Il touche maintenant.
- **Outils.** `tests/timeline.py` imprime la chronologie d’un combat du modèle. `RS_ONLY=<profil>` limite `tests/combat_check.py` à un profil.
- **Plusieurs cibles.** Chasseur 1,47 → 0,96 %, Paladin 0,86 → 0,30 %. Le Chasseur mêlée pose la Morsure de serpent sur trois cibles en approchant ; il reste à −3,4 % à huit cibles. La Consécration du Paladin Horion, 16 % au-dessus de la référence par lancer, y est maintenant égale (125 DPS des deux côtés à quatre cibles).

### 20 décembre 2026 • Voleur : coups sans dégâts, Disparition, ticks des objets

Le détail par technique des profils Marque de mort montrait 40,7 applications de Poison mortel par combat pour 35,6 dans la référence. La correction précédente (« un Garrot ou une Marque de mort qui touche déclenche poisons et effets d’arme ») était juste pour le Garrot et fausse pour la Marque de mort ; elle masquait un vrai manque ailleurs. Trois compensations sont retirées et la moyenne reste sous l’objectif : 0,25 → 0,24 % (maximum 0,86 → 0,71 %), profils sans Marque de mort 0,24 → 0,21 %, profils Marque de mort 0,27 → 0,32 %.

- **Marque de mort.** Elle porte l’attribut Suppress Weapon Procs dans les données. Sur douze combats de référence, aucun poison ni effet d’objet ne suit ses 151 lancers sans autre attaque au même instant ; seul le Totem Furie-des-vents la suit (43 fois sur 195).
- **Poses sans dégâts.** Garrot, Rupture et Exposition d’armure laissent rouler le poison et les effets de l’arme (Poison mortel 38 fois sur 133), pas ceux des autres objets (Fouet de flammes 0 sur 133). Le Fouet de flammes du Voleur, 7 à 15 % trop fort, est juste.
- **Ticks des objets.** Sur 42 effets périodiques d’objets du catalogue, 39 sont marqués Periodic Can Crit : leurs ticks roulent un critique, physique ou magique. Le Râteau d’Eskhandar, 17 à 27 % trop faible, est juste. Vaut pour les trois classes (`E.noTickCrit` liste les trois exceptions).
- **Disparition.** C’est un temps de recharge majeur : la référence la presse à un regard où le recharge global est prêt, donc après le Garrot que la fenêtre de la Frappe fantomatique autorise. Le modèle la pressait pendant le recharge global, pour rien, et il manquait la Disparition de secours quand une Frappe fantomatique était esquivée : un Garrot sauté dans 27 % des combats contre 4 % dans la référence. Maintenant 8 % (6,92 Garrots par combat contre 6,96), et 1,48 Disparition contre 1,4.
- **Reste** sur les profils Marque de mort avec Débiter sans raid, −0,5 à −0,7 % : 14,8 Marques de mort par combat contre 15,0 et 44,5 Hémorragies contre 44,8.

### 20 décembre 2026 • livraison de la 0.18.0

- Intégration de la [PR nº 1](https://github.com/Maxilyas/DeltaSim/pull/1) depuis `main` à la révision `fdd5cdf`. Les fichiers de jeu correspondent à ce commit. Les contrôles Lua utilisent les échantillons enregistrés de WoWSims Forever `a7ab36f9`.
- Les 76 profils à une cible retrouvent les moyennes du dépôt. Les 63 cas de une à huit cibles, les 48 profils de durée variable et les 19 familiers ont été rejoués. Les rapports du planificateur, du butin, des ensembles et des infobulles ont été recalculés après les derniers changements du Voleur.
- Sur Deathbringer avec Croisé en main gauche, la mesure supplémentaire de 8 000 combats donne +0,94 ± 1,34 DPS. Le signe du gain est incertain. Reproduire avec `python tests/loot_reference.py --offhand`.
- Le [guide de contribution](CONTRIBUTING.md) distingue la fabrication depuis le dépôt (`python tools/refresh.py release`) et la mise à jour des références Go. Cette dernière inclut désormais les cibles multiples et les durées variables. Le ZIP conserve le dossier `RogueSim` pour retrouver les sauvegardes.
- Le rendu Windows sélectionne les boutons de préparation selon leur libellé. Cela rétablit le contrôle visuel du retour sur la fiche après avoir retiré tous les buffs, même après le déplacement des onglets.
- L’archive compte 95 fichiers. Sa somme SHA-256 est `a28b87202ba138578233b4d41269f6de2c3d6016a0473302f3cc290d5fbcfdcb`. Une seconde fabrication à partir des fichiers du dépôt, sans les sources de WoWSims, a produit les mêmes octets. Le test de retour arrière a réussi après une interruption simulée. La mise à jour depuis la 0.13 a ensuite remplacé ou ajouté 32 fichiers. Les 95 fichiers installés ont été vérifiés. L’essai réel dans Forever reste à faire.

### 20 décembre 2026 • travail partagé après la 0.18.0

- [Tableau Claude et Codex](COLLABORATION.md). Premier chantier simultané sur le Chasseur mêlée et sur la lisibilité des petits gains de DPS.
- Le test multicible accepte un seul profil tout en conservant son témoin à une cible. Une exécution partielle ne peut pas écraser le rapport complet. Les six cas de Survie mêlée ont été rejoués sur 1 000 combats chacun. Les 24 traces supplémentaires de WoWSims sont résumées dans F1.
- Les changements concernent la coordination et les outils de test. L’addon installé et le ZIP 0.18.0 restent inchangés.

### 21 décembre 2026 • intégration de la 0.18.1

Les cinq missions sont réunies dans [1943a86](https://github.com/Maxilyas/DeltaSim/commit/1943a8699bdced68bebae2c784e1474aa61ec81b). Cette révision sert de base au dernier correctif partagé et à la fabrication du ZIP. Les comparaisons ci-dessous partent de la 0.18.0 et de [WoWSims Forever a7ab36f9](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527).

- [C1 · Butin](https://github.com/Maxilyas/DeltaSim/pull/3) aligne les marges entre les sacs, le butin et Améliorer. Chaque comparaison conserve l’enchantement porté sur l’emplacement. Le [cas Deathbringer](docs/C1.md) reste incertain.
- [C2 · Interface](https://github.com/Maxilyas/DeltaSim/pull/6) rétablit les trois libellés tronqués, précise la progression de Tenue et protège l’import de Bilan. À 5 ms, la recherche avec 60 objets demande 50 à 56 % d’appels en moins sur le client simulé, pour un temps de calcul total comparable. Voir [le protocole et les limites](docs/C2.md).
- [F1 · Survie mêlée](https://github.com/Maxilyas/DeltaSim/pull/2) corrige l’approche et la seconde Salve. À huit cibles, 729,25 DPS contre 731,63 dans la référence, soit −0,33 % au lieu de −3,37 %. Sur 24 traces Go supplémentaires, 11 combats ont une seconde Salve. Les 1 000 combats Lua en donnent 56,5 %.
- [F2 · Familiers](https://github.com/Maxilyas/DeltaSim/pull/4) corrige entre autres les attaques et le Souffle de lave. Sur 19 familles et 500 combats par moteur et par famille, l’écart absolu moyen sur le total descend de 0,50 % à 0,18 %. La part du Chien du Magma passe de −5,13 % à +0,21 %.
- [F3 · Vindicte](https://github.com/Maxilyas/DeltaSim/pull/5) corrige les valeurs de niveau 60, les jets du Jugement d’autorité, les décisions à faible mana et le Marteau de courroux. En phase 1, l’écart passe de +1,53 % à −0,19 %.
- Le test de F2 a conduit à vérifier le Don d’Arthas dans [le calcul de dégâts de référence](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/core/spell_result.go#L429-L457). Le bonus de 8 dégâts physiques des coups directs suit les multiplicateurs de l’attaquant. L’armure et le résultat du coup s’appliquent aussi au bonus. `tests/combat_effects.py` reproduit le défaut des critiques et des éraflures et vérifie aussi le familier, les sorts et les dégâts périodiques sur les deux modules à mana.

#### Comparaisons après intégration

`python tools/refresh.py release --local` a rejoué 76 profils à une cible, 63 scénarios de une à huit cibles et 48 profils à durée variable, sur 1 000 combats par moteur et par cas. Les références versionnées restent inchangées. Les [résultats détaillés](VALIDATION.md) sont calculés sur ces séries standard.

| Mesure | 0.18.0 | 0.18.1 |
| --- | ---: | ---: |
| Écart absolu moyen à une cible, Voleur | 0,24 % | 0,24 % |
| Chasseur | 0,41 % | 0,37 % |
| Paladin | 0,48 % | 0,38 % |
| Sens des changements de pièce conforme, durée fixe | 21/21 | 21/21 |
| Sens des changements de pièce conforme, durée variable | 21/21 | 21/21 |
| Erreur moyenne sur les écarts entre pièces du Chasseur, durée fixe | 1,76 DPS | 1,26 DPS |
| Même mesure, durée variable | 1,28 DPS | 1,42 DPS |
| Erreur moyenne sur les écarts entre pièces du Paladin, durée fixe | 0,99 DPS | 1,86 DPS |
| Même mesure, durée variable | 1,34 DPS | 1,33 DPS |

Les signes concordent pour les 15 changements du Chasseur et les 6 du Paladin. L’amplitude reste moins précise sur certains objets, notamment le retrait du torse en Précision et du bijou en Horion. Les résultats pour ces objets ne suffisent pas à garantir le classement de deux pièces proches.

#### Contrôle indépendant du Paladin

Pour distinguer l’effet du nombre de combats, reprise des cas 1, 2 et 3 de `unsealed_wrath` et 1 et 5 de `holy_shock` dans `tools/class_bench.go`, graine 12345 et 20 000 combats Go par cas. Côté Lua, 8 000 combats par cas à 180 s et 24 000 à 45 s. Durée fixe, une cible et améliorations de raid. Les séries prolongées sont conservées ici séparément.

| Profil | DeltaSim | WoWSims | Écart |
| --- | ---: | ---: | ---: |
| Vindicte pré-raid, 180 s | 632,17 | 632,72 | −0,09 % |
| Vindicte phase 1, 180 s | 702,41 | 703,36 | −0,13 % |
| Vindicte pré-raid, 45 s | 759,66 | 759,00 | +0,09 % |
| Horion pré-raid, 180 s | 563,21 | 561,19 | +0,36 % |
| Horion sans bijou, 180 s | 554,75 | 553,88 | +0,16 % |

Sur 45 s, l’écart de +1,38 % de la série standard est sensible à l’échantillon. Le retrait du bijou coûte 8,46 DPS contre 7,31 dans la série prolongée. L’écart entre ces deux pertes reste de 1,15 DPS.

#### Archive et suite

Le contrôle du ZIP inclut désormais `hunter_melee.py`, `hunter_pets.py` et `paladin_vindicte.py`. Le contrôle `python tests/responsiveness.py --repeat 1 --baseline RogueSim-0.18.1.zip` a comparé le ZIP aux sources avec 60 objets. Pour les trois classes, la fiche et les cinq tenues finalistes par classe concordent exactement, y compris les marges et le classement. Les vérifications d’installation et de retour arrière utilisent un répertoire temporaire. L’archive compte 95 fichiers dont 17 changent depuis la 0.18.0. Son SHA-256 est `7833254fed77adda1be629ecaa0142f68c261fbeac10491d0e1cfba8a789abfb`. L’installation de référence reste en 0.18.0. Vérifier en jeu la fluidité de Tenue, les infobulles et les totaux du familier dans Bilan. [C3](COLLABORATION.md#c3) reste à faire.

### 21 décembre 2026 • 0.18.2, effets et précision

Le [rapport C3](docs/C3.md) reprend les 59 objets et Grand Crusader de la 0.18.1. Onze effets ont un modèle intégré et 23 sont hors rotation du Voleur. Les alertes restent présentes pour dix armes et Grand Crusader sans taux vérifié, neuf invocations sans dégâts connus et six objets encore sans règle fiable. Le Voleur utilise aussi ses objets actifs quand la rotation personnalisée ne prévoit ni Débiter ni Marque de mort. Les contrôles incluent les neuf invocations tronquées et les deux armes enchantées simultanément.

Les 14 variantes de `tests/c3_reference.py` mesurent séparément l’effet et les dégâts totaux sur 1 000 combats. Le témoin `--without` conserve la pièce et l’enchantement. Sur une cible Murloc, Cursed Murloc Eye contribue à hauteur de 17,75 DPS, contre 17,77 dans WoWSims. Les dégâts de Thorncursed Grips subis par le porteur sont exclus des dégâts infligés. Ces contrôles utilisent la même révision `a7ab36f9` que la 0.18.1.

Le Chasseur attend l’armement du Piège d’immolation et écarte les projectiles qui arrivent après la fin du combat. La distance est approchée. Les tests encadrent la limite d’impact à une milliseconde près et vérifient le premier dégât du piège trois secondes après son déclenchement.

| Écarts du Chasseur avec WoWSims | 0.18.1 | 0.18.2 |
| --- | ---: | ---: |
| 35 cas à une cible, moyenne absolue | 0,37 % | 0,32 % |
| Maximum absolu à une cible | 1,67 % | 1,09 % |
| Survie hybride, 45 s | +1,67 % | +0,95 % |
| Précision, 45 s | −0,57 % | −1,09 % |
| Durées variables, moyenne absolue | 0,33 % | 0,28 % |
| 25 cas à plusieurs cibles, moyenne absolue | 0,84 % | 0,76 % |
| Survie hybride, cinq cibles | +2,04 % | +2,05 % |
| Changements de pièce, erreur moyenne | 1,26 DPS | 1,29 DPS |
| Total des profils avec familier, moyenne absolue | 0,18 % | 0,23 % |

Les moyennes à une cible du Voleur et du Paladin restent à 0,24 % et 0,38 %. Les 21 changements de pièce contrôlés chez le Chasseur et le Paladin ont le même sens que la référence. Les petits gains restent à confirmer par un échantillon plus long.

Le chevauchement de Deathbringer a été reproduit en jeu avec la 0.18.1. La 0.18.2 limite la comparaison à l’emplacement retenu et ajoute la durée du calcul au résumé. Les tests de la fiche, du guide, des sacs et du butin couvrent les comparaisons natives et les objets non chargés. Voir le [banc d’essai](docs/C3.md#réactivité-hors-jeu) pour les six mesures de réactivité.

### 21 décembre 2026 • distribution native DeltaSim 0.18.2

La [PR 8](https://github.com/Maxilyas/DeltaSim/pull/8) réunit C3 et la nouvelle identité. Cette livraison remplace la préversion C3 de même numéro. Le ZIP final contient un dossier unique `DeltaSim`, un manifeste de même nom, 36 modules Lua, 53 textures et la licence. Le [guide détaillé](docs/GUIDE.md) et les contrôles restent dans le dépôt. Le [README](README.md) présente trois exemples issus des tests, avec un [logo et une fiche bilingue](docs/CURSEFORGE.md) pour une future publication.

Les commandes sont `/dsim` et `/deltasim`. La sauvegarde `DeltaSimDB` est indépendante. L’ancien événement de chargement est ignoré et les fichiers du compte restent intacts. Le contrôle automatisé vérifie aussi l’installation vierge, le passage depuis les deux noms de dossier, le refus d’une copie modifiée, le jeu ouvert et la restauration après une interruption. La nouvelle identité ne modifie aucun résultat des séries de référence. Le contrôle manuel sur le client Forever reste à réaliser après la fermeture du jeu.

Le SHA-256 de `DeltaSim-0.18.2.zip` est `9316652edbf59bb8166b4506f77da6feefa55d927497cdb5ea7b6249d543f159`. Les 91 fichiers sont identiques aux sources de la livraison.

### Tâches ouvertes

L’état des lieux, les mesures à jour, la liste priorisée de ce qui reste à faire et la marche à suivre pour reprendre le travail sont dans [ETAT.md](ETAT.md). Ce journal garde l’historique des chantiers.

### 21 décembre 2026 • 0.19.0, affichage Essentiel et progression

L’objectif du joueur devient « Cette pièce améliore-t-elle mon personnage maintenant ? », du niveau 1 au niveau 60. Les PR 9 à 13 réunissent le relais, les vues de Codex et les missions F4, F5 et F6. Claude reprend ensuite l’ensemble du projet.

- **Référence relue.** WoWSims Forever fixe le niveau du personnage à 60. Un DPS inférieur ne peut pas être validé contre elle. Avant le niveau 60, DeltaSim compare les objets et n’avance aucun DPS.
- **Défaut trouvé par Codex au niveau 27.** L’infobulle donnait les écarts, la fenêtre affichait « Calcul partiel » et un tiret. Les tests vérifiaient les données sans regarder l’écran. Les trois pages affichent maintenant les écarts, les compromis et le niveau requis. Le test lit les textes dessinés et mesure leur largeur.
- **Objets de progression.** La base de référence contient un second fichier de 3 724 objets, que les générateurs n’utilisaient pas. 3 500 conviennent à au moins une des trois classes. Ils rejoignent le catalogue sous le niveau 60 seulement.
- **Premier balayage des sacs.** Il précédait la lecture du personnage et ignorait ces objets jusqu’au rafraîchissement suivant. Ils sont chargés à l’entrée en jeu.
- **Pistes.** Une première version classait par niveau d’objet et proposait des pièces de lanceur de sorts au Voleur. Une piste doit désormais augmenter une statistique offensive de la classe.
- **Fenêtre des jets de butin.** Elle affichait « Niveau 60 requis » pendant la progression. Elle donne la lecture, les écarts et le niveau requis.
- **Tests.** `tests/display.py` passe de 2 min 30 à 40 s et l’audit de `tests/ui.py` de 85 à 38 s, avec le même rapport. Rendu possible hors de Windows avec Selawik.

Les simulations du niveau 60 sont inchangées : les huit fichiers de résultats régénérés sont identiques, valeur par valeur. `DeltaSim-0.19.0.zip` contient 102 fichiers identiques aux sources, SHA-256 `e0eaa6684d6afffa6d76dfee0fc8889c17d1009a62d38acb2f227da65e67aa7c`. La vérification sur le client Forever reste à faire.

### 21 décembre 2026 • 0.20.0, récompenses de quête

- **Fenêtre de choix.** Les objets au choix sont comparés à côté du donneur de quête, avec la même lecture que l’infobulle. [Règles et limites](docs/QUETES.md).
- **Code d’interface du client.** Le dépôt public de l’interface de Forever 1.60.1 a servi à vérifier les appels de quête, puis les 79 fonctions et 31 événements déjà utilisés. Tous existent. `tests/client_api.py` garde ce contrôle.
- **Portrait de quête.** Le client affiche certains personnages à droite de la fenêtre de quête. La comparaison se place alors après ce portrait.
- **Couleurs en majuscules.** Le rendu hors jeu ne reconnaît que les codes en minuscules. Garder cette forme dans les textes colorés.

`DeltaSim-0.20.0.zip` contient 104 fichiers identiques aux sources, SHA-256 `62272a7965513701666775ca5d4a160443aa3e6163618ad6f44cff08d59f2cfb`. Aucune règle de simulation ne change. La vérification sur le client Forever reste à faire.

### 21 décembre 2026 • 0.21.0, pièces à porter

- **Rappel de niveau.** Les pièces possédées qui deviennent portables et dépassent les pièces portées sont nommées deux secondes après la montée de niveau, hors combat. [Règles et limites](docs/RAPPELS.md).
- **Banque mémorisée.** Liens et emplacements de la dernière ouverture, avant le niveau 60.
- **Réponse du client.** `C_PlayerInfo.CanUseItem` confirme un type d’armure. Son refus est ambigu et ne sert jamais seul.
- **CurseForge.** Projet repoussé à la demande du joueur. Les deux conditions restantes sont notées dans la [fiche](docs/CURSEFORGE.md).
- **Retour de jeu.** Aucun bug signalé à cette date.

`DeltaSim-0.21.0.zip` contient 105 fichiers identiques aux sources, SHA-256 `846ca50b841378ec6a1df17ef549a0b94bab6daaf166510c7bb9518737c755bd`. Aucune règle de simulation ne change. La vérification sur le client Forever reste à faire.

### 21 décembre 2026 • 0.21.1, premier retour en jeu

- **Fenêtre de quête vue sur le client Forever**, Voleur niveau 60. Place, texte et conseil corrects.
- **Emplacement choisi par le hasard.** À 60 combats, un bijou pouvait être comparé au mauvais emplacement avec une perte exagérée. Le calcul se prolonge en arrière-plan tant que l’écart entre les deux emplacements reste dans leurs marges. [Scène et règles](docs/QUETES.md).
- **Bijoux à recharge partagée.** L’ordre d’activation vient d’une mesure et non de l’emplacement. Écart volontaire avec WoWSims, limité aux paires qui partagent une recharge.

`DeltaSim-0.21.1.zip` contient 106 fichiers identiques aux sources, SHA-256 `a94a0f832fd650a1f2ee1ddee6113e012320d0bf3398090589f419b53c08e79c`. La correction reste à revoir en jeu.

### 21 décembre 2026 • 0.21.2, fenêtre de butin

- La règle de la 0.21.1 s’applique aux jets de groupe. L’objet affiché passe en premier, et un jet passe avant une quête. [Règles](docs/QUETES.md).

`DeltaSim-0.21.2.zip` contient 106 fichiers identiques aux sources, SHA-256 `595fe540a315b4c78146f1ad9d6602c983ade87e8e0fb163bee382f03654efdc`.

### 22 décembre 2026 • 0.22.0, le Sanctuaire

- **Priorité donnée à la compréhension.** Le joueur demande une interface plus visuelle, dans l’ambiance de WoW, et choisit cette direction sur maquettes.
- **Première étape.** Récompenses de quête, jet de butin et pièces à porter. Remplacé par [la fenêtre actuelle](docs/FENETRE.md).
- **Les combats de leveling enregistrés sont repoussés** après la refonte et la version anglaise.

`DeltaSim-0.22.0.zip` contient 115 fichiers identiques aux sources, SHA-256 `6a2837f49e7e6d67f3cbbcd234537905cf2b748477a987b081ac946f4466641a`. Aucune règle de simulation ne change.

### 22 décembre 2026 • 0.23.0, la fenêtre principale

- **Le Sanctuaire, deuxième étape.** Mon personnage, Mes objets, Progresser et Réglages. Remplacé par [la fenêtre actuelle](docs/FENETRE.md). L’ancienne vue Essentiel, ses deux textures et leur script sont retirés. Les neuf onglets ne changent pas.
- **Ouverture par défaut.** Les anciennes sauvegardes passent une fois à cette fenêtre. Le choix explicite d’un personnage est respecté.
- **Retour en jeu.** Aucune fenêtre pour une quête à récompense unique. [Cause et correction](docs/QUETES.md).
- **Deux défauts trouvés par les tests.** Avant le niveau 60, une pièce unique déjà portée affichait « Calcul partiel » sur le bouton pour le second emplacement. L’accueil pouvait dire « Rien à comparer » avant la première lecture des sacs.

`DeltaSim-0.23.0.zip` contient 115 fichiers identiques aux sources, SHA-256 `d75032724aebd762bcc8e4d65d530dee2d8e6476a747f1f06b38ec6c73ea9244`. Aucune règle de simulation ne change.

### 22 décembre 2026 • 0.23.1, crash signalé en jeu

- **Ce que dit le rapport du client.** Deux plantages, l’un à la connexion, l’autre après `/dsim`. Celui dont le rapport est connu est un `ACCESS_VIOLATION` dans `Wow_loader.dll+0x38A59F`, sur le fil « Async Pending », build 71542. Ce fichier appartient au jeu. Les addons s’exécutent sur le fil principal, et le rapport n’en nomme aucun.
- **Contexte.** Des joueurs décrivent des plantages dans ce module, certains avec tous leurs addons désactivés, et un message du 21 décembre cite le build 71542 ([sujet](https://eu.forums.blizzard.com/en/wow/t/wow-forever-%E2%80%93-frequent-error-132-accessviolation-crashes-%E2%80%93-wowloaderdll-%E2%80%93-extensive-troubleshooting-completed/642117)). Aucune réponse de Blizzard n’y figure. Des modules d’Overwolf étaient aussi chargés dans le jeu.
- **Ce que l’on ne sait pas.** Le lien avec DeltaSim n’est ni établi ni exclu. L’essai avec et sans l’addon reste à faire.
- **Vérifié hors jeu.** Même mémoire (26 Mo au maximum) et mêmes durées d’image que la 0.21.0 sur une connexion avec 100 objets, arrêt des calculs à la fin, valeurs d’affichage finies.
- **Trouvé en cherchant.** La comparaison des sacs s’arrêtait si le client répondait à une demande d’objet pendant la lecture. Corrigé.
- **« Rien n’avait changé ».** Un personnage qui avait déjà choisi les neuf onglets ne voyait pas la nouvelle fenêtre. Chaque personnage la voit maintenant une fois. La version est affichée.

`DeltaSim-0.23.1.zip` contient 115 fichiers identiques aux sources, SHA-256 `04f60b55abc7d3eedf9a9173333f8e0c7e19db305f171bba701ad5c87d16198b`. Aucune règle de simulation ne change.

### 22 décembre 2026 • 0.24.0, une seule fenêtre

Le joueur a trouvé le mode Expert trop chargé et différent du reste. Il a choisi sur maquettes un mélange de deux propositions, l’idée d’un voyage et la matière du jeu, puis a laissé carte blanche.

- **Une fenêtre, cinq pages.** Équipement, Objectifs, Combat, Atelier, Réglages. [Règles et fichiers](docs/FENETRE.md). Elle s’accroche à celle du personnage. Les neuf onglets et la fenêtre du Sanctuaire sont retirés. Leurs fonctions sont dans les cinq pages, y compris les enchantements de tout le personnage par pièce d’or, les favoris, les profils et l’échange de tenues.
- **Où trouver mieux.** Les lieux sont rangés par difficulté, selon les boss déjà tués et l’équipement porté. Un lieu montre le gain de ses pièces portées ensemble. [Règles](docs/OBJECTIFS.md).
- **La tenue idéale.** La meilleure tenue de tout le jeu pour ce personnage, gardée comme but. Pour trois personnages mesurés, elle égale ou dépasse les modèles publiés par WoWSims.
- **L’Atelier.** Chaque pièce, talent, potion, affaiblissement, habitude de jeu et lieu montre ce qu’il rapporte avant le clic. [Les cinq salles](docs/ATELIER.md).
- **Compagnon de progression.** Une carte par niveau, la voie vers une spécialisation, la compétence d’arme, et dès le niveau 50 « Garde cette pièce pour le niveau 60 ». [Règles](docs/PROGRESSION.md).
- **Moteur.** Une source de hasard par type de jet : les deux tenues comparées ont la même chance. À précision égale, il faut 7 à 17 fois moins de combats, et chacun se calcule environ deux fois plus vite. [Mesures](docs/MOTEUR.md).
- **Lieux du combat.** Trente-quatre objets valent plus en forêt, dans la neige ou de nuit. Les règles de WoWSims sont reprises, et vérifiées sur 233 fiches.
- **Chaque nombre s’explique.** Techniques qui portent l’écart, « au moins » quand un effet n’est pas compté, et un « ? » qui dit d’où vient le nombre.
- **Tout ensemble.** Quand plusieurs pièces sont mieux, un bouton cherche la meilleure tenue parmi ce que le joueur possède : des gains mesurés un par un ne s’additionnent pas toujours.
- **Relecture contre le code du jeu.** Treize défauts trouvés et corrigés avant livraison. Les plus graves : une ouverture qui aurait bloqué la barre de vie du joueur, une erreur à chaque quête rendue, un clic qui pouvait essayer une autre pièce que celle visée. `tests/client_api.py` refuse maintenant tout nom, événement ou méthode que le client n’a pas.
- **Relecture par deux joueurs imaginés**, un débutant et un raideur. Un seul nom par chose, une unité près de chaque nombre, techniques et ensembles en français, et un signe pour chaque sorte de réserve.
- **Données retirées.** Les quantités de composants relevées dans un autre addon ne sont plus dans DeltaSim. Le jeu les donne.
- **Accès.** Menu d’addons de la mini-carte, raccourci clavier, visite de cinq étapes, noms d’objets, de quêtes, de boss et de factions dans la langue du jeu, table publique pour d’autres addons.

`DeltaSim-0.24.0.zip` contient 82 fichiers identiques aux sources, SHA-256 `ddcd2b88159fb3e2606c85d0a61a30cdbee71c69a4388775dd9a4aab0c9f931a`. Hors jeu seulement : aucune de ces nouveautés n’a encore été vue dans le client.

### 22 décembre 2026 • 0.25.0, les outils du joueur expérimenté, et l’anglais

- **Mes meilleurs talents.** Pour la tenue, la préparation et le combat choisis, l’Atelier trouve quels points déplacer et ce que cela rapporte. Trois réponses au plus, de quelques points au meilleur arbre. Les talents sans effet sur les dégâts simulés sont nommés, et un clic les garde. Mesuré sur neuf personnages et combats : de 0 à 5 % de mieux que la meilleure spécialisation connue, 0,3 % en dessous au pire. [Méthode et mesures](docs/ATELIER.md#mes-meilleurs-talents).
- **Régler ma façon de jouer.** La même recherche pour les habitudes de jeu. La meilleure tenue peut enchaîner les trois.
- **La tenue d’un autre joueur.** Lue sur la cible de la même classe, à la demande, puis comparée pièce par pièce avec les talents du joueur. Aucun nom n’est enregistré sans qu’il garde la tenue.
- **Partager.** Une phrase et ses liens dans la ligne de discussion. C’est toujours le joueur qui envoie.
- **Ma progression.** Une marche par changement de tenue au niveau 60, refaite avec les règles du jour. Avant, le niveau d’objet moyen, comme repère.
- **Anglais.** L’interface entière, choisie d’après le jeu ou dans les réglages. Le français n’a pas bougé : 1,47 million de textes comparés avant et après.

Défauts plus anciens corrigés au passage : une infobulle fermée au milieu d’un combat pouvait reprendre sa série sur le hasard d’un autre calcul, le total restait vide après un changement d’équipement fenêtre ouverte, et la comparaison de butin avec WoWSims (`tests/loot_reference.py`) ne démarrait plus.

`DeltaSim-0.25.0.zip` contient 88 fichiers identiques aux sources, SHA-256 `aec9337383c734e63942068b7b42e9998b9ba86661878bc8d67a5b0c5548b769`. Les 33 contrôles passent sur l’archive. Hors jeu seulement.

### 22 décembre 2026 • 0.26.0, les neuf classes

- **Six classes de plus**, du niveau 1 au niveau 60 : Guerrier, Mage, Démoniste, Prêtre, Chaman, Druide. Sacs, butin, quêtes, jets, infobulles, carte de niveau, lieux, voie des talents, compétences d’armes et Atelier. Aucun combat simulé, et DeltaSim le dit : le mot DPS n’apparaît jamais pour elles. [Ce que chaque classe reçoit](docs/CLASSES.md).
- **Le rôle.** Les statistiques utiles dépendent de la façon de jouer. Le rôle vient du choix du joueur, sinon de la destination de ses talents, sinon de ses talents. Au niveau 60, les poids publiés par WoWSims donnent des points quand ils existent.
- **Une seule table d’objets.** 11 484 pièces écrites une fois, au lieu de quatre fichiers. L’addon se charge en 89 ms au lieu de 130 pour le Voleur, avec 16 Mo au plus fort au lieu de 23 (client de test). Les tables du Voleur, du Chasseur et du Paladin sont identiques champ par champ, et leurs écrans aussi : 2,6 millions de lignes comparées.

`DeltaSim-0.26.0.zip` contient 95 fichiers identiques aux sources, SHA-256 `34bb1cead04aed08fb080d7e15d1ce62a6a0a7023e5061e2e14ef91abf0fb302`. Les 34 contrôles passent sur l’archive. Hors jeu seulement.

### 22 décembre 2026 • 0.26.1, premier retour en jeu sur la nouvelle fenêtre

Le joueur a filmé deux minutes de la 0.26.0 : Voleur de niveau 60, client en anglais, fenêtre accrochée à celle du personnage. La fenêtre s’accroche, les textures et les polices s’affichent, les infobulles natives restent à leur place. Ses mots : il n’avait pas compris que le personnage se clique, ne savait ni comment essayer une pièce ni comment revenir à la sienne, et voyait trop de chargements.

- **Essayer et revenir.** Tant que quelque chose est à l’essai, la barre du bas est dorée sur toutes les pages, avec une image par essai et « Reprendre ma tenue ». Le bouton n’existait que sous le mannequin de DeltaSim, donc jamais quand la fenêtre est accrochée. « Essayer » devient « Remettre la mienne », et la pièce du joueur reste au-dessus de la liste de l’Atelier. [Le détail](docs/FENETRE.md#ce-qui-est-à-lessai).
- **Un vrai défaut trouvé au passage.** Vider une main puis revenir à sa tenue perdait le poison et la pierre de cette main. Le total affiché était trop bas, et les sacs étaient comparés à une référence fausse. Ils attendent maintenant dans la fiche et reviennent avec l’arme.
- **Tous les emplacements dans la page**, avec ce que chacun peut gagner. Une pièce glissée sur la fenêtre reçoit sa réponse.
- **Le DPS de la tenue** sous le niveau, sur la fiche du personnage.
- **Des images** pour les raids, les donjons, les cibles et les étapes de la carte : quarante-six icônes du jeu, vérifiées dans ses données.
- **La visite** ne couvre plus ce qu’elle montre, et ne coupe plus de texte.
- **La meilleure tenue** disait « déjà parmi les meilleures » à côté d’un gain de +82 DPS, quand une pièce avait un effet non compté. Elle dit maintenant quoi changer, avec le signe « à vérifier ».
- **Adversaire** : les habitudes du Voleur ont leurs icônes, comme celles des autres classes. Les choix entre plusieurs mots ont la place d’écrire leur nombre dessous, et les noms longs ne sont plus coupés.
- **Page d’un emplacement** : la barre d’une pièce trop proche pour trancher est ambre. Le vert reste aux gains sûrs.

### 22 décembre 2026 • 0.27.0, des réponses sans attendre

Le même joueur trouve que DeltaSim « charge pas mal ». Sa capture de `/dsim perf` le confirme : 11 220 combats pour la page Objectifs en raid, sur une machine deux à trois fois plus lente que le client de test.

- **Une estimation d’abord.** La valeur de chaque statistique est mesurée une fois autour du personnage, par des combats qui partagent leur hasard. Toutes les pièces reçoivent alors un nombre, en gris et avec « ≈ ». Seules celles qui comptent combattent ensuite. En raid, les premiers conseils demandent environ 370 combats au lieu de 1 878, et la carte entière 1 140 au lieu de 6 606 ([le détail](docs/MOTEUR.md)).
- **Fenêtre fermée**, DeltaSim prépare doucement le total de la tenue portée, puis les objectifs. Un total déjà calculé s’affiche sans barre.
- **Le [Mage](docs/MAGE.md)** a son moteur : 72 cas à une cible, 0,20 % d’écart moyen avec WoWSims, 0,93 % au pire. La partie commune aux lanceurs de sorts est prête pour les classes suivantes.
- **Le [Guerrier](docs/GUERRIER.md) Armes et Fureur** aussi : 46 cas à une cible, 0,20 % d’écart moyen, 0,82 % au pire. Ses 218 pièces à effet ont été jouées une par une contre la référence.
- **Raid complet.** Le bouton promettait des consommables au Chasseur et au Paladin, qui n’en recevaient aucun. Ils ont maintenant ceux de WoWSims, le Guerrier aussi. Seize cas, mêmes statistiques au centième. Un Paladin préparé passe de 636 à 920 DPS sur la tenue d’avant raid.
- **Élixirs et parchemins.** Deux pièces de la même statistique s’additionnaient. Le jeu ne garde que la plus forte. La limite de trois élixirs n’existe pas non plus. Les combats enregistrés ne changent que pour les profils concernés, preuve faite sur 1 464 profils.
- **Les peuples.** La vue Race proposait ceux du Voleur à toutes les classes. Un Chasseur tauren avait les statistiques d’un humain.
- **Poisons.** Le joueur a vu « Deadly Poison I » annoncé aussi bon que le rang V en main droite. Comme la référence, DeltaSim donnait aux deux mains le rang le plus haut. Chaque main lance maintenant son propre rang, et deux rangs de Poison mortel ne se cumulent pas. L’Atelier compare les paires de poisons, plus une main à la fois : pour ses talents, le meilleur choix était l’inverse du sien, et la liste ne le montrait pas. L’infobulle dit combien de charges tiennent en moyenne. Quatorze paires contrôlées contre WoWSims.
- **Page Combat** : une icône devant chaque source de dégâts, celle de l’arme pour les coups de chaque main.
- **Les pièces de l’autre faction.** Un Voleur de l’Alliance voyait les armes « High Warlord » de la Horde dans l’Atelier. Seules 233 pièces portaient leur camp. Il est maintenant déduit des vendeurs, des quêtes, puis du grade écrit dans le nom : 2 040 pièces sont réservées à un camp, aucune que l’autre peut obtenir.
- **Paladin de niveau 39 (vidéo du joueur).** Les dégâts des sorts n’étaient pas dans les statistiques utiles de sa classe, et une pièce qui coûtait une seule statistique était écartée : « Rien de mieux » pour la moitié de ses emplacements. Les compromis qui paient clairement sont maintenant proposés, les pièces d’un niveau plus haut ont leur colonne, l’Atelier s’ouvre sur « Mon niveau », et les réglages sans effet avant le niveau 60 se taisent. Règle et mesures dans [PROGRESSION.md](docs/PROGRESSION.md).
- **Vidéo du Voleur, 111 secondes regardées image par image.** Sa tenue rejouée donne 1 021,7 DPS pour 1 024 à l’écran, et chaque barre de dégâts tombe à 1 ou 2 DPS près : les nombres tiennent. Ce qui n’allait pas, c’étaient des phrases et des dessins :
  - Barres de défilement, courbe d’effort et liens entre talents étaient dessinés sous leur panneau. Les aperçus empilaient les couches autrement que le client et le cachaient. La table des couches est maintenant unique (`S.layers`, `Widgets.lua`), et les aperçus la lisent.
  - L’infobulle de « Solo » et de « Donjon » décrivait le raid. « À zéro, la statistique ne sert plus » était faux pour le toucher. « Tu portes déjà le meilleur » s’affichait au-dessus de « +25 ».
  - La Préparation montre l’effet d’un clic : Langue de feu, qui prend la place de Furie-des-vents, passe de +11 à −74. « Surtout » demande la moitié de l’écart, et dit ce qui l’a payé.
  - Moins de vingt-quatre combats donnent « ≈ », en gris, partout. Les lignes d’une liste restent sous la souris. Les infobulles d’objets se posent à côté de la page.
  - La visite guidée a sa propre fenêtre et ne cache plus ce qu’elle décrit. Un « ? » à côté de chaque titre en garde l’essentiel. Les Tenues s’ouvrent sur les modèles connus.
  - Le client dit combien de pièces d’artisan un personnage peut porter : une seule avant le déblocage, là où la référence en compte deux. Un type d’arme peu monté est signalé au niveau 60.
- **L’hôtel des ventes est un lieu de la carte.** Avec Auctionator, les pièces vendues par d’autres joueurs sont comparées comme les autres : prix connu, vu depuis moins d’une semaine, et dans le budget du personnage. Sans prix, rien n’est proposé. L’Atelier écrit le prix à côté de la source.
- **Les trois rôles du [Paladin](docs/CLASSES.md).** Vindicte garde ses combats et ses nombres, identiques sur 300 profils inhabituels. Sacré et Protection sont comparés par leurs statistiques, à tous les niveaux : le joueur de la vidéo soignait, et l’addon ne lui montrait jamais la puissance des soins. Ses talents choisissent, un clic change, une sauvegarde de 0.26 garde tout.
- **« Essayer » garde l’enchantement.** Dans la page d’un emplacement, une pièce à aller chercher était posée sans l’enchantement de celle qu’elle remplace, alors que son chiffre le comptait : le total d’essai était trop bas. Une seule règle maintenant pour tous les essais et tous les chiffres, écrite sous la pièce (« Avec ton enchantement · Crusader »). Quand il ne va pas dessus, elle est comparée sans, et la page le dit. Un contrôle clique chaque « Essayer » et compare le profil à celui qui a été mesuré.
- **Ce que tu peux gagner sans nouvelle pièce.** La page Équipement compare les poisons vraiment posés sur tes lames aux autres paires, et tes deux armes à la même tenue main échangée. Avec Poison mortel V des deux côtés, elle répond « Change tes poisons, +18 DPS » et montre les deux mains, aujourd’hui et en mieux. Les pièces sans enchantement et les points de talent oubliés ont leur ligne, sans nombre.
- **La liste de l’Atelier est triée tout de suite.** Chaque pièce a son estimation, en gris avec « ≈ », avant tout combat : les 507 armes ont un nombre, contre 49 avant. Une vingtaine se battent ensuite.
- **Le graphique d’un emplacement** montre la marge par une bande légère derrière la pièce, et le nom de la pièce remplacée n’est plus coupé.
- **La fiche [CurseForge](docs/CURSEFORGE.md)** et [sa publication](docs/PUBLIER.md) sont prêtes. À la fusion d’une nouvelle version, GitHub refait l’archive, la contrôle, crée la version et l’envoie si la clé existe.

**Mal comptés chez le Voleur, à corriger dans la version suivante.** 110 pièces ont été jouées une par une contre WoWSims, en raid de 180 secondes. Douze effets ne sont pas justes :

| Pièce | Gain dans WoWSims | Gain dans DeltaSim | Pourquoi |
| --- | ---: | ---: | --- |
| Gnomish Battle Chicken | +17,8 | +3,4 | sa furie manque |
| Scented Runewood Brooch | −12,2 | −0,2 | ne marche que contre les Furbolgs |
| Ragged John's Neverending Cup | −12,2 | −19,8 | DeltaSim la boit, pas WoWSims |
| Barman Shanker, main droite | −9,8 | −18,4 | doublée dans le dos |
| Bolt's Charged Eyeball | +16,1 | +11,1 | entend aussi les dégâts sur la durée |
| Prism of Duality | −7,0 | −0,9 | cause à trouver |
| Highborne Research Tablet | +0,1 | +3,5 | cause à trouver |
| Darkmoon Card: Maelstrom | +3,7 | +2,4 | entend aussi les techniques sans coup d’arme |
| Gut Ripper, main droite | −34,1 | −35,5 | deux fois plus profonde sous 25 % de vie |
| Everlook Pathcarver | −7,6 | −7,4 | ignore l’armure |
| Torturing Poker, main droite | −80,0 | −80,4 | entend les coups sans dégâts |
| Demonfork, main droite | −2,0 | −2,6 | ses ticks ne sont jamais critiques |

`DeltaSim-0.27.0.zip` contient 106 fichiers identiques aux sources, SHA-256 `2ed4f21e10ffe84cbc9685d746543eb6903a7a640f604c25875586d55efaf080`. Les 42 contrôles passent sur l’archive. Les comparaisons avec WoWSims des cinq moteurs donnent les mêmes nombres qu’avant. Hors jeu seulement.
