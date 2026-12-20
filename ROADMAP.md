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
