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
| Plus tard | Guerrier et Mage (0.19), puis stabilisation et diffusion (1.0) | Hors du périmètre actuel |

Les objectifs d’écart absolu moyen avec WoWSims sur profils de référence sont de 0,30 % pour le Voleur et 0,50 % pour le Chasseur et le Paladin. Ce sont des cibles de travail. Comparer également les écarts **entre pièces** en DPS et la fiabilité des petits gains. Une moyenne ne suffit pas pour garantir un verdict en jeu. Ne pas ajouter de coefficient arbitraire pour faire passer un test.

## Point de départ

- `v0.13.0` reproduit le contenu de l’archive installée, avec ses données et son rapport. Les outils de développement et les jeux de tests entrent dans le dépôt au chantier suivant.
- Sur 28 références Voleur, 35 Chasseur et 13 Paladin, écarts absolus moyens respectifs de 0,55 %, 1,12 % et 2,37 %. Deux défauts à isoler concernent le choix des rangs économiques du Chasseur et les dégâts du Paladin après retrait du torse. Les 21 tests de changements de pièces des classes à mana avaient le bon signe.
- Conserver le dossier technique `RogueSim`, le manifeste `RogueSim.toc` et la variable `RogueSimDB`. Le jeu retrouve ainsi ses sauvegardes sans déplacement de fichiers WTF. Le titre affiché est DeltaSim. Une seule copie de l’addon doit être installée.
- Reprendre le développement à partir du dernier commit de main. Lire README.md, VALIDATION.md, les tests et le journal ci-dessous. Maintenir à chaque livraison les limites, la révision de référence, les tests exécutés et les tâches ouvertes.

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

### Tâches ouvertes

1. **Paladin Vindicte.** Phase 1 à +2,7 %, torse retiré −36,7 DPS contre −28,1. Causes non isolées.
2. **Chasseur hybride** (−1,8 à −2,7 %) : environ 4 % de coups de mêlée en moins que la référence, Entailles lacérantes qui perdent leurs dégâts restants à chaque renouvellement, Tir visé trop fréquent. À remesurer technique par technique.
3. **Chasseur en mêlée** (−1,1 à −1,9 %) et **Précision torse retiré** (−31,1 DPS contre −26,2).
4. **Régimes à faible mana.** Mesurer la sensibilité des profils à quelques points de mana avant de conclure sur un écart ; envisager de l’afficher quand un combat finit sans mana.
5. **Voleur.** 0,55 % contre 0,30 % visé. Les profils Death Mark restent entre −0,7 et −1,5 %.
6. **Multicible.** Chasseur en mêlée −4,7 % à huit cibles, techniques de zone des familiers. Renforts temporaires et pause sans référence.
7. **Client.** Rien n’a été essayé en jeu : rendu des trois nouvelles vues, `C_DamageMeter` réel (dégâts du familier, identifiants de session), temps de calcul de Tenue et coût des réévaluations à 0,25 s.
8. **Reproductibilité.** `tests/check.py --jit` change un profil sur 28 ; Lua 5.1 fait foi. `--parallel` est plus lent que l’exécution séquentielle sur ce poste.
