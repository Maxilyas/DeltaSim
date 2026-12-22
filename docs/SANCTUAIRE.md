# Le Sanctuaire

Refonte graphique commencée en 0.22.0, choisie par le joueur sur maquettes le 21 décembre 2026. But : comprendre la réponse avant de lire, dans une matière proche de celle du jeu.

![Mon personnage](media/essentiel-personnage.jpg)
![Récompense de quête](media/quete-bijoux.png)

## Où en est la refonte

| Étape | Fenêtres | État |
| --- | --- | --- |
| 0.22.0 | Récompenses de quête, jet de butin, pièces à porter | Fait, hors jeu |
| 0.23.0 | Mon personnage, Mes objets, Progresser, Réglages | Fait, hors jeu |
| Enfin | Habillage du mode Expert, sans retirer d’option | À faire |

## La réponse avant les chiffres

Chaque verdict devient une pierre et un ou deux mots. `V.answer` dans `Verdict.lua` fait ce choix, avec une règle : **jamais plus affirmatif que le verdict**.

| Pierre | Mot | Quand |
| --- | --- | --- |
| Émeraude | C’est mieux | Gain dont la marge exclut zéro, ou toutes les statistiques utiles supérieures avant le niveau 60 |
| Rubis | Moins bien | Perte dont la marge exclut zéro |
| Ambre | Trop proche | La marge contient zéro |
| Ambre | À vérifier | Un effet manque au calcul, ou le type d’armure n’est pas confirmé |
| Ambre | Compromis, Pareil | Des gains et des pertes, ou aucune différence utile |
| Grise | Calcul en cours, Plus tard | Pas encore de réponse, ou niveau trop bas |

Dans la fenêtre de butin, les pierres du cadre prennent la couleur de la réponse. Le nombre, sa marge et le détail par emplacement restent affichés. Les infobulles gardent tous leurs textes.

**La jauge.** Zéro est au milieu. La partie vive va jusqu’au résultat, la partie pâle montre la marge. La moitié de la jauge vaut 5 % des dégâts de la tenue portée, ou davantage si l’écart est plus grand.

## La fenêtre principale

`Sanctuary.lua` dessine ce que `Essential.lua` prépare ([contrat](ESSENTIEL.md)).

- **Une phrase d’abord.** « 2 pièces que tu possèdes sont mieux », « Je compare tes sacs », « Il me manque une information ». L’accueil ne conclut pas avant la dernière comparaison, et ne dit pas que tu portes le meilleur si une pièce reste sans réponse.
- **Toujours une suite.** Sans pièce à montrer, un bouton mène à Mes objets, à Progresser ou à ce qui manque.
- **Peu à l’écran, tout à portée.** Les réglages courants tiennent en cinq pages. Chaque option détaillée reste dans les neuf onglets, ouverts depuis Réglages ou par « Tous les chiffres ».
- **Taille.** 1 128 × 768 points, réduite sur un petit écran. Le joueur choisit aussi 80, 90, 100 ou 110 % pour toutes les fenêtres.
- **Anciennes sauvegardes.** Chaque personnage voit cette fenêtre une fois, avec une ligne dans le chat, même s’il avait choisi les neuf onglets avant qu’elle n’existe (0.23.1). Son choix suivant est gardé.

## La matière

`tools/forge/forge.py` dessine toutes les pièces en SVG, avec leur relief et leur lumière, puis les range dans `DeltaSim/Art/forge*.tga` et `DeltaSim/ForgeAtlas.lua`. Rien ne vient des images du jeu. La commande demande Node avec Playwright, Chromium, NumPy et Pillow.

- `forge.tga` : coins, pierres, boutons, cadres, ruban, jauge. Les pièces sont dessinées au double de leur taille à l’écran.
- `forge_leather`, `forge_edgeh`, `forge_edgev` : cuir et bords du cadre, qui se répètent.
- `forge_parchment`, `forge_page` : papiers.
- `forge_hall`, `forge_hero` : le portail derrière le personnage, et la silhouette montrée quand le jeu ne fournit pas de modèle.

`Forge.lua` assemble ces pièces : `window`, `panel`, `card`, `slot`, `gem`, `gauge`, `timer`, `button`, `ribbon`. Un cadre est coupé en neuf pour changer de taille sans déformer ses coins. `Widgets.lua` les place sur sept couches, `skin1` sous le cuir à `skin7` au-dessus des icônes.

## Vérifications

`python tests/forge.py` : fichiers lisibles par le client, atlas sans chevauchement, découpes exactes, réponses, deux à huit récompenses avec les noms les plus longs du catalogue, jets à un et deux emplacements, quatre pages de la fenêtre principale au niveau 27 et au niveau 60. Chaque texte est mesuré avec 16 % de marge : c’est l’écart relevé entre la police du jeu et celle des aperçus sur une capture du joueur.

## Limites

- Aucun essai sur le client Forever. Vérifier l’ordre des couches, la répétition du cuir et des bords, et la lisibilité à une petite échelle d’interface.
- Les aperçus utilisent des icônes de démonstration et la police Marcellus. En jeu, ce sont les vraies icônes et la police du client.
- Les textures ajoutent environ 9 Mo à l’addon installé. Après une mise à jour qui en ajoute, il faut relancer WoW : `/reload` ne suffit pas.
