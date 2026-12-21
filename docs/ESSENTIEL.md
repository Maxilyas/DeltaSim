# DeltaSim · Interface Essentiel

Le rendu Lua est raccordé au contrôleur `Essential.lua` ([rapport F4](F4.md)). Sous le niveau 60, les mêmes trois pages affichent des écarts d’objets ([rapport F5](F5.md)). Le nom, les sacs et les choix du client de test sont fictifs. Les valeurs de combat viennent des simulations de ce client.

![Fiche du personnage de test](media/essentiel-personnage.png)

[Voir la comparaison des mains](media/essentiel-equipement.png) · [Voir la progression](media/essentiel-progression.png)

## Raccordement à F4

Définir `DeltaSim.essentialModel()` dans le contrôleur. `Layout.lua` l’appelle à chaque dessin normal avant la construction du profil Expert. Renvoyer `nil` en Expert ou la table ci-dessous en Essentiel. Ne pas lancer de simulation dans cette fonction. Utiliser les résultats déjà disponibles. Le rendu de secours reste indépendant de cette table.

| Champ | Attendu |
| --- | --- |
| `page`, `navigate(i)`, `expert()` | 1 Personnage, 2 Équipement, 3 Progression. Le contrôleur conserve le contexte et la fiche. |
| `name, class, level, gear` | Identité et table des identifiants par emplacement pour le mannequin. |
| `slots[slot]` | Objet de la fiche. Fournir `inventory=slot` uniquement pour une pièce réellement portée, sinon `changed=true, slot=slot` et le lien de prévisualisation. `enchantInfo` vient de `M.enchant`. |
| `unit, value, subtitle, summaryTip` | DPS ou EP, nombre facultatif, précision ou motif d’indisponibilité, complément au survol. Laisser la valeur absente si inconnue. |
| `context, contextTip, setContext()` | Libellé de la situation de combat, détail, action éventuelle. |
| `items, selected, source, setSource(i)` | Tableau des objets visibles, entrée sélectionnée par référence, origine 1 Sacs, 2 Butin, 3 Banque. |
| `first, scroll(step), empty` | Première ligne visible, déplacement à la molette si plus de six entrées, message de liste vide. |
| `action={label,run,tip}, reset(), hint` | Action principale facultative, rappel de la fiche et texte d’aide. Sans `run` le bouton est inactif. |

Une entrée fournit `id, link, name, caption, origin, infoText, tip, open` selon les données disponibles. `rows` contient au plus deux emplacements et `focus` désigne la ligne sélectionnée. Pour Progression, ajouter `location={zone,boss,note,art,tip,open}` avec un indice d’illustration de 0 à 5. Conserver les liens complets pour les suffixes et les enchantements. L’infobulle de l’objet et celle de la pièce portée réutilisent les cadres privés de `Widgets.lua`.

**Avant le niveau 60**, les champs suivants remplacent le nombre et les marges.

| Champ | Attendu |
| --- | --- |
| `title, headline` | Titre du premier panneau et phrase affichée à la place du nombre |
| `heading` | Titre au-dessus de la comparaison mise en avant |
| `row.view={label, tone, reading, cells, note}` | Libellé, ton (`gain, loss, equal, mixed, later, closed`), lecture des écarts, cases `{text, tip, tone}` et avertissement. Sa présence choisit la carte d’écarts |
| `location.zoneId` | Zone de l’illustration, partagée avec le journal par `S.journal.scene` |

Une carte affiche six écarts pour deux emplacements, douze pour un seul. Le reste est compté et lisible au survol.

Une ligne reprend le verdict de F4 avec `slot, unit, status, delta, margin, samples, partial, reasons, warnings`. Ajouter `old={id,enchantInfo}, enchant, selected, choose` pour afficher et sélectionner l’emplacement. Les statuts prévus sont `gain, loss, equal, uncertain, partial, stopped, preview, pending, unavailable, unusable, missing`. Le rendu évite un gain affirmatif si l’intervalle touche zéro. Un score EP n’affiche aucune marge statistique. Les mesures de la fiche et de la comparaison peuvent porter sur des nombres de combats différents.

## Reproduire les aperçus

```sh
python tools/essential_skin.py
python tests/essential.py --demo
python tests/ui.py --audit
python tests/scenarios.py
```

Le premier script reconstruit les deux textures si nécessaire. Le second écrit les images et le parcours autonome dans `apercus/DeltaSim-Essentiel.html`. Le rendu Python utilise Segoe UI sous Windows. Ailleurs, `tools/preview_fonts.sh` installe Selawik, police libre de mêmes mesures, dans `.ref/fonts`. Le HTML s’ouvre hors ligne et ne lance aucun calcul. On peut parcourir 15 états, changer de main et survoler les objets. Les icônes, le mannequin et les infobulles du navigateur sont des substituts. Les commandes de modification, de fermeture et d’accès à Expert ne sont pas actives dans ce parcours.

## Vérification

Sur la base `295f62b`, le test Lua vérifie la navigation, le choix des mains, la précision, les noms longs, la banque vide, les liens d’objet, le placement de deux infobulles à 820 × 560 et le retour à Expert. La fiche de démonstration Voleur donne 1 018,4 DPS sur 200 combats. Pour Deathbringer sur 60 combats, le résultat est +40,2 ± 14,2 DPS en main droite et −1,5 ± 14,1 en main gauche. La seconde ligne est incertaine. Ces chiffres décrivent le personnage de test.

L’audit de l’interface existante et les scénarios Tenue, Combat et Bilan des trois classes passent. Après intégration de F4, vérifier en jeu la police, le mannequin des trois classes, les infobulles près des bords, le changement de mode pendant un calcul et les données de banque. La comparaison sous le niveau 60 dépend de F5 et F6.
