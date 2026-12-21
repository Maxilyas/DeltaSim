# DeltaSim · Relais Claude et Codex

> **Missions F4, F5 et F6 livrées dans la 0.19.0**, avec le lot visuel. Rapports : [F4](F4.md), [F5](F5.md), [F6](F6.md), [vues](ESSENTIEL.md). Ce document garde le point de départ et les critères. Le DPS sous le niveau 60 reste ouvert, voir [F5](F5.md#reste-à-faire-pour-f5).

## Démarrer ici

Objectif du joueur pendant le leveling, du niveau 1 au 60 inclus **« Cette pièce améliore-t-elle mon personnage maintenant ? »** Il doit pouvoir le savoir au survol, même si la fenêtre n’a jamais été ouverte. Conserver toute la profondeur de la version expert.

**Claude prend F4 à F6. Codex garde la direction artistique et le rendu des écrans.** Commencer par F4 et livrer une première PR testable. Continuer par petites étapes sans attendre les maquettes. Ce document est une proposition de découpage technique. Aucun nouveau mode n’est encore implémenté.

- Dépôt [Maxilyas/DeltaSim](https://github.com/Maxilyas/DeltaSim), branche principale `main`. Base testée [v0.18.2](https://github.com/Maxilyas/DeltaSim/tree/v0.18.2), commit `295f62b`, PR 8 fusionnée. L’addon installé a 91 fichiers vérifiés. Les derniers tests de cette version ont tourné dans un client simulé. La vérification manuelle de la 0.18.2 reste ouverte.
- Lire `AGENTS.md`, `CLAUDE.md`, `COLLABORATION.md`, `ETAT.md` et les PR en cours. Les missions F1–F3 et C1–C3 sont terminées. Les 25 objets et Grand Crusader encore partiels sont documentés dans `docs/C3.md`.
- WoW Forever, Lua 5.1. Dossier `DeltaSim/`, manifeste `DeltaSim/DeltaSim.toc`, sauvegarde `DeltaSimDB`, commandes `/dsim` et `/deltasim`. Conserver cette sauvegarde. Aucun accès web en jeu. Aucune action sur le personnage, les récompenses ou les jets.
- Partir du dernier `origin/main` dans une branche par mission, par exemple `claude/f4-essentiel`. Si le relais est encore dans une PR, lire le document sur sa branche sans intégrer les fichiers de coordination à la branche de code. Ne pas écraser les travaux locaux. Si deux sessions travaillent sur la même machine, utiliser deux copies de travail distinctes.

## F4 · Mode Essentiel et interface avec le moteur, cible 0.19

1. **Une seule fiche** et une préférence d’affichage par personnage, distincte du choix DPS/EP existant. Proposer Essentiel aux nouveaux utilisateurs. Pour les utilisateurs actuels, conserver leurs réglages et ouvrir Expert par défaut. Changement instantané et réversible, sans modifier l’équipement simulé, les talents, la préparation, les favoris ni les sauvegardes. Une préférence visuelle seule ne doit pas provoquer de nouveau calcul.
2. Préparer les actions de trois vues. **Personnage** donne le résultat et l’action prioritaire. **Équipement** compare les sacs, la banque ouverte et le butin. **Progression** réutilise les suggestions disponibles et explique les restrictions de niveau. Expert conserve les neuf onglets. Les raccourcis avancés restent accessibles. Prévoir un retour clair à la fiche.
3. Distinguer affichage, contexte de combat et méthode de calcul. Prévoir Solo, Donjon, Raid et Personnalisé. En progression, privilégier Solo avec une cible de niveau adapté, sans buffs de raid implicites. Préserver la configuration du joueur au niveau 60. Ne pas changer sa préparation personnalisée à son insu.
4. Fournir une fonction Lua pure qui expose le verdict d’une comparaison au rendu et aux infobulles. Réutiliser les données de `Loot.lua` et les règles de `Insights.lua`. Pour F4, brancher d’abord le calcul existant au niveau 60. Exposer honnêtement l’indisponibilité des autres cas en attendant F5. Ajouter des exemples de données reproductibles et un accès testable par commande ou maquette minimale. Documenter les noms définitifs des fonctions pour Codex.

**Contrat proposé**, à adapter aux conventions du projet. Les nombres restent bruts avant rendu. Un champ inconnu reste absent. Conserver les lignes par emplacement, y compris les cas où une seule main a un avertissement.

~~~lua
-- Exemple de résultat sur un seul emplacement au niveau 60
{ slot=16, method="simulation", unit="DPS", status="gain",
  delta=35.56, margin=2.74, samples=2000, partial=false,
  reasons={}, warnings={} }
~~~

Distinguer gain, perte, égalité, incertitude, données partielles, calcul en cours, objet inutilisable et données manquantes. Un score de statistiques reste un score. Sans échantillon de combats, ne pas afficher de marge à 95 %. Réserver le pourcentage aux bases strictement positives. Une marge qui touche zéro donne un résultat incertain. L’infobulle courte indique le verdict, l’écart et l’emplacement. Le détail expose les raisons, les limites et le contexte. Respecter les comparaisons natives de WoW.

**Critères F4** — À fiche, graine et conditions identiques, les deux modes donnent le même résultat. Tester une première connexion, une sauvegarde 0.18.2, une reconnexion, deux personnages, un changement pendant un calcul et une bascule aller-retour sans perte. Fournir à Codex des exemples pour les états critiques et le mode de lecture du résultat, sans imposer de coordonnées ni de couleurs.

## F5 · Comparateur de progression, Voleur 1–60, cible 0.20

### Reproduction minimale vérifiée sur la 0.18.2

Exécuter ce Python depuis la racine avec Lupa. Ce diagnostic force le niveau sur une fiche de démonstration. Il isole le verrou de niveau. Il ne valide pas la possibilité d’équiper l’objet 8250 au niveau 27.

~~~python
import sys
sys.path.insert(0, "tests")
import modules
for token in ("ROGUE", "HUNTER", "PALADIN"):
    print(token, modules.load(token).execute('''
        function UnitLevel() return 27 end
        mockEvent("ADDON_LOADED","DeltaSim")
        DeltaSimDB.lootAuto=false
        mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
        local s=DeltaSim
        s.read()
        local a=s.profile()
        local l=s.loot
        local it=l.parse(mockItem(8250))
        return s.live.level,a.level,a.error,it and l.plan(it).error
    '''))
~~~

Les trois classes renvoient `27, 60, Niveau 60 requis., Niveau 60 requis.`. Le niveau lu est correct. La construction du profil et les garde-fous sont à traiter ensemble.

| Zone | Points à examiner dans `DeltaSim/` |
| --- | --- |
| Lecture | `Character.lua`, `UI.lua` (`read`, `profile`, `changed`), `Classes.lua`. Niveau, race, compétences, sorts appris, équipement et talents réels. |
| Construction | `Profiles.lua` et `ManaProfiles.lua` imposent 60. `EquipmentPoints.lua` vérifie également le niveau. Examiner les constantes de caractéristiques, de toucher et de critique. |
| Combat | `Engine.lua`, `Abilities.lua`, `Extras.lua`, `Rotation.lua`, `Encounter.lua`. Auditer les rangs, coûts, compétences d’armes et défenses de la cible. |
| Comparaison | `Loot.lua` (`parse`, `baseline`, `replacement`, `plan`, `score`), `Insights.lua` (`dpsVerdict`, `summary`), `Auto.lua`, `Planner.lua`, `Outfit.lua`. Vérifier aussi les limites de `Review.lua`. |
| Catalogue | `tools/generate.py` et `tools/gear_modules.py` filtrent sur `reqLvl`. Préserver le niveau requis dans les données utiles. `ilvl` est le niveau d’objet. Examiner le cas d’un objet absent du catalogue via le lien et les informations du client. |

### Ordre conseillé

1. Créer des tests avec des objets réellement utilisables aux niveaux étudiés, arme unique, deux armes si apprises, emplacements vides et personnage sans talent. Vérifier ce que contient réellement la référence Forever pour les niveaux inférieurs. Consigner les sources, les hypothèses et les trous de données. Le niveau 60 reste la référence de non-régression.
2. Livrer d’abord une comparaison locale utile au survol, même sans fenêtre ouverte. Quand les données suffisent, montrer les variations factuelles pertinentes, par exemple les dégâts de l’arme, la vitesse, l’agilité ou l’endurance. Signaler les restrictions d’équipement et les compromis. Si le DPS n’est pas défendable, afficher les différences disponibles sans fabriquer de gain global. Une pièce incompatible ou non chargée ne vaut pas zéro DPS.
3. Développer les règles de combat par niveau avec les techniques apprises et les bonnes conditions. Ne jamais substituer au joueur un modèle de raid complet. Séparer temps pour tuer, dégâts soutenus et survie. Comparer à des références compatibles ou à des observations en jeu. Distinguer dans le rapport les hypothèses, les cas testés et ceux réellement validés.
4. Invalider les résultats au changement de niveau, sort appris, arme, compétence, talent, équipement, contexte ou cible. Vérifier le retour après rechargement et la transition 59 → 60. `Auto.lua` inclut déjà le niveau dans le contexte. Les autres constantes 60 concernent aussi le nombre de combats. Éviter les remplacements globaux.
5. Conserver l’enchantement de chaque emplacement équipé, ou aucun s’il est vide. Gérer les deux mains, anneaux, bijoux, suffixes, ensembles, objets uniques, incompatibilités et cache incomplet. Ne jamais compter un objet deux fois. Continuer à suspendre les calculs en combat et à rendre la main entre images.

**Critères F5** — Cas aux niveaux 1, 10, 20, 27, 40, 59 et 60, y compris un changement de niveau à chaud, un sort absent, un objet requis plus tard et un objet inconnu. Même verdict dans les sacs et au survol. Aucun bonus de niveau 60 accordé par défaut au niveau 1. Documenter les bornes de validité par classe.

## F6 · Chasseur et Paladin, cible 0.21

Réutiliser le contrat F4 et les règles communes F5. Pour le Chasseur, traiter l’absence de familier, les compétences disponibles, les munitions et les armes à distance. Pour le Paladin, traiter la mana, les rangs des sceaux et jugements, la main gauche et les armes à deux mains. Vérifier les changements de type d’armure et de compétences au niveau où ils s’appliquent dans Forever. Rejouer les trois classes, y compris les profils à faible mana.

## Lot visuel réservé à Codex

Proposition de départ **Hybrid**, à valider sur une maquette. Bleu nuit, turquoise de la marque, touches métalliques discrètes, icônes et infobulles natives. Vert et rouge accompagnés d’un signe et d’un libellé. Priorité au verdict, puis à l’explication et à l’action. Un seul bouton principal, trois destinations en Essentiel, passage à Expert visible. Les trois premières maquettes seront la fiche, le survol d’un butin et la comparaison de deux mains. Vérifier les noms longs, les petits écrans et le cas incertain. Les animations restent courtes et indépendantes du moteur.

Codex pilote `Layout.lua`, `Widgets.lua`, `EquipmentViews.lua`, `ManaViews.lua`, `Guide.lua`, `Journal.lua`, `Icons.lua`, `Art/` et `tools/skin.py`. Claude peut modifier la logique et les points de branchement nécessaires dans `UI.lua`, `Auto.lua`, `Loot.lua`, `Insights.lua` et le manifeste. Si une vue doit être touchée, isoler le branchement dans un commit explicite et laisser la composition graphique à Codex. Fournir des clés de texte traduisibles. Les visuels actuels sont dans `docs/media/`.

## Tests et livraison de chaque lot

~~~sh
python -m pip install lupa Pillow
python tests/ui.py --audit
python tests/scenarios.py
python tests/combat_ui.py
python tests/combat_effects.py
python tests/check.py 1000 --parallel --strict
~~~

Ajouter les tests ciblés au dépôt et au parcours de validation approprié. Consulter `tests/README.md` pour les outils par classe. Sur Windows avec les polices Segoe UI, ajouter `--render` aux scripts qui le prennent en charge. Pour mesurer la réactivité, utiliser `python tests/responsiveness.py --repeat 3`. Distinguer le temps hors jeu du temps réellement observé sur le client. Les références Go et données locales supplémentaires ne sont pas toutes disponibles sur un clone neuf.

Révision épinglée WoWSims Forever `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. Les écarts absolus moyens à une cible au niveau 60 étaient de 0,24 % sur 28 cas Voleur, 0,32 % sur 35 cas Chasseur et 0,38 % sur 13 cas Paladin. Ces mesures ne couvrent pas le leveling. Expliquer tout changement, en particulier une inversion d’un verdict de butin. Ne pas modifier les références pour faire passer un test.

Garder les fins de ligne avec `tools/eol.py`. Modifier les générateurs avec leurs données. Si une dépendance locale manque, le signaler et continuer sur les parties indépendantes. Publier chaque branche en PR brouillon vers `main`, avec résultats, commandes, écarts, points non vérifiés et éléments utiles à Codex. Ne pas écraser l’archive 0.18.2. L’intégration finale, le changement de version, le ZIP, le tag et l’installation suivent `CONTRIBUTING.md`.

## Suite proposée, hors du premier lot

Après F6, traiter les récompenses de quête et l’explication des gains (0.22), le guide de progression et les améliorations oubliées (0.23), la précision adaptative et le cache (0.24), les traductions et l’accessibilité (0.25), puis le budget avec les prix disponibles et les préférences dégâts, équilibre ou survie (0.26). Les nouvelles classes viendront après stabilisation. La diffusion publique demande encore une vérification en jeu et la revue des sources décrites dans `docs/CURSEFORGE.md`.
