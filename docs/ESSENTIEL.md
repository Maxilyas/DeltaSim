# DeltaSim · Fenêtre principale

`Essential.lua` prépare une table, `Sanctuary.lua` la dessine avec les pièces de `Forge.lua` ([le Sanctuaire](SANCTUAIRE.md), [rapport F4](F4.md)). Sous le niveau 60, les mêmes pages affichent des écarts d’objets ([rapport F5](F5.md)). Le nom, les sacs et les choix du client de test sont fictifs. Les valeurs de combat viennent des simulations de ce client.

![Mon personnage](media/essentiel-personnage.jpg)

[Mes objets](media/essentiel-equipement.jpg) · [Progresser](media/essentiel-progression.jpg) · [Réglages](media/essentiel-reglages.jpg)

## Raccordement à F4

Définir `DeltaSim.essentialModel()` dans le contrôleur. `Layout.lua` l’appelle à chaque dessin normal avant la construction du profil Expert. Renvoyer `nil` en Expert ou la table ci-dessous en Essentiel. Ne pas lancer de simulation dans cette fonction. Utiliser les résultats déjà disponibles. Le rendu de secours reste indépendant de cette table.

| Champ | Attendu |
| --- | --- |
| `page`, `navigate(i)`, `expert()` | 1 Mon personnage, 2 Mes objets, 3 Progresser, 4 Réglages. Le contrôleur conserve le contexte et la fiche. |
| `name, class, level, gear` | Identité et table des identifiants par emplacement pour le mannequin. |
| `slots[slot]` | Objet de la fiche. Fournir `inventory=slot` uniquement pour une pièce réellement portée, sinon `changed=true, slot=slot` et le lien de prévisualisation. `enchantInfo` vient de `M.enchant`. |
| `unit, value, subtitle, summaryTip` | DPS ou EP, nombre facultatif, précision ou motif d’indisponibilité, complément au survol. Laisser la valeur absente si inconnue. |
| `context, contextTip, setContext()` | Libellé de la situation de combat, détail, action éventuelle. |
| `items, selected, source, setSource(i)` | Tableau des objets visibles, entrée sélectionnée par référence, origine 1 Sacs, 2 Butin, 3 Banque. |
| `first, scroll(step), empty` | Première ligne visible, déplacement à la molette si plus de six entrées, message de liste vide. |
| `action={label,run,tip}, reset(), hint` | Action principale facultative, rappel de la fiche et texte d’aide. Sans `run` le bouton est inactif. |

Une entrée fournit `id, link, name, caption, origin, infoText, tip, open` selon les données disponibles. `rows` contient au plus deux emplacements et `focus` désigne la ligne sélectionnée. Pour Progression, ajouter `location={zone,boss,note,art,tip,open}` avec un indice d’illustration de 0 à 5. Conserver les liens complets pour les suffixes et les enchantements. L’infobulle de l’objet et celle de la pièce portée réutilisent les cadres privés de `Widgets.lua`.

**Depuis la 0.23.0**

| Champ | Attendu |
| --- | --- |
| `gains, close, better` | Pièces des sacs et de la banque nettement meilleures, puis celles à regarder. `better[slot]` pose une pierre verte sur l’emplacement |
| `rest={wait,unknown,total}` | Pièces pas encore comparées, pièces sans réponse, pièces à comparer. L’accueil n’écrit « Tu portes déjà le meilleur » que si `wait` et `unknown` valent zéro |
| `contexts[]={label,on,tip,run}` | Solo, Donjon, Raid, et Perso si le joueur a ses propres réglages |
| `missing` | Ce qui empêche le calcul, par exemple les talents |
| `numbers()` | Ouvrir la même comparaison dans les neuf onglets |
| `settings={index,title,about,names,rows,pick(i)}` | Une ligne est `switch`, `choice` ou `note`. Chacune agit sur une option qui existait déjà, sauf `windowScale` |

**Avant le niveau 60**, les champs suivants remplacent le nombre et les marges.

| Champ | Attendu |
| --- | --- |
| `title, headline` | Titre du premier panneau et phrase affichée à la place du nombre |
| `heading` | Titre au-dessus de la comparaison mise en avant |
| `row.view={label, tone, reading, cells, note}` | Libellé, ton (`gain, loss, equal, mixed, later, closed`), lecture des écarts, cases `{text, tip, tone}` et avertissement. Sa présence choisit la carte d’écarts |
| `location.zoneId` | Zone de l’illustration, partagée avec le journal par `S.journal.scene` |

Une carte de l’accueil nomme deux écarts, la page Mes objets six. Le reste est compté et lisible au survol. L’autre main, l’autre anneau ou l’autre bijou est à un clic.

Une ligne reprend le verdict de F4 avec `slot, unit, status, delta, margin, samples, partial, reasons, warnings`. Ajouter `old={id,enchantInfo}, enchant, selected, choose` pour afficher et sélectionner l’emplacement. Les statuts prévus sont `gain, loss, equal, uncertain, partial, stopped, preview, pending, unavailable, unusable, missing`. Le rendu évite un gain affirmatif si l’intervalle touche zéro. Un score EP n’affiche aucune marge statistique. Les mesures de la fiche et de la comparaison peuvent porter sur des nombres de combats différents.

## Reproduire les aperçus

```sh
python tests/essential.py --demo
python tests/ui.py --audit
python tests/scenarios.py
```

Le premier script écrit les images et le parcours autonome dans `apercus/DeltaSim-Essentiel.html`. `tools/preview_fonts.sh` installe les polices des aperçus dans `.ref/fonts`. Le HTML s’ouvre hors ligne et ne lance aucun calcul. On peut parcourir 15 états, changer de main et survoler les objets. Les icônes, le mannequin et les infobulles du navigateur sont des substituts. Les commandes de modification, de fermeture et d’accès à Expert ne sont pas actives dans ce parcours.

## Vérification

- `tests/display.py` : navigation, accueil image par image depuis la connexion, chaque réglage, contextes, sauvegardes de la 0.18.2, contrat des 29 verdicts.
- `tests/progression.py` : les trois pages avant le niveau 60, pour les trois classes.
- `tests/forge.py` : les quatre pages avec les noms les plus longs du catalogue, au niveau 27 et au niveau 60.
- `tests/essential.py` : choix des mains, réponse qui suit les nombres, infobulles à 820 × 560.

Restent à voir en jeu : la police, le modèle 3D devant le portail, l’ordre des couches et les infobulles près des bords.
