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

### Tâches ouvertes

1. **Esprit et rotations à faible mana.** Le profil des classes à mana ignore le bonus racial humain de 10 % et l’Esprit de la Marque du fauve : 86 au lieu de 114 avec buffs. Avec la correction, la mana dépensée et régénérée par combat rejoint la référence (Précision : 6 614 et 2 087 contre 6 578 et 2 079), l’hybride revient à −1,2 % et la mêlée à −0,9 %, mais Précision monte à +3,8 % et le Paladin Horion classe mal le retrait du torse (−46 DPS contre −11). Deux priorités sont à porter d’abord : la Morsure de serpent à faible mana (11,9 lancers contre 9,8) et le Jugement du Paladin Horion (14 à 16 contre 18, réponse non monotone à la mana). Corriger l’Esprit dans le même chantier, puis ajouter l’Esprit aux caractéristiques vérifiées par `tests/combat_check.py`.
2. **Chasseur hybride.** Attaque du raptor sur 42 % des coups contre 51 %. Dépend du point 1.
3. **Voleur.** 0,55 % contre 0,30 % visé. Les profils Death Mark restent entre −0,7 et −1,5 %.
4. **Torse retiré**, Précision et Vindicte : perte surestimée de 13 et 9 DPS, cause non isolée.
5. **Multicible.** Techniques de zone des familiers, Consécration du Paladin Horion 16 % trop forte par lancer, Chasseur en mêlée à huit cibles (−4,3 %). Renforts temporaires et pause sans référence.
6. **Client.** Rien n’a été essayé en jeu : rendu des trois nouvelles vues, `C_DamageMeter` réel (dégâts du familier, identifiants de session), temps de calcul de Tenue.
7. **Reproductibilité.** `tests/check.py --jit` change un profil sur 28 ; Lua 5.1 fait foi. `--parallel` est plus lent que l’exécution séquentielle sur ce poste.
