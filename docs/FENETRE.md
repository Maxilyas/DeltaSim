# La fenêtre de DeltaSim

Refaite en 0.24.0. Une seule fenêtre remplace la fenêtre principale du [Sanctuaire](../ROADMAP.md) et les neuf onglets du mode Expert. Le joueur a choisi ce mélange sur maquettes le 21 décembre 2026 : l’idée d’un voyage, dans la matière du jeu.

![Ce que tes sacs contiennent de mieux](media/equipement.jpg)

## Cinq pages

| Page | Question à laquelle elle répond | Fichiers |
| --- | --- | --- |
| Équipement | Qu’est-ce que je possède de mieux ? Et pour un emplacement, qu’est-ce qui existe ? | `Essential.lua` |
| Objectifs | Où trouver mieux, du plus facile au plus dur ? | `Goals.lua`, [règles](OBJECTIFS.md) |
| Combat | D’où viennent mes dégâts ? Que vaut chaque statistique ? | `Fight.lua`, `Review.lua` |
| Rôle, à la place de Combat quand rien ne se bat pour le personnage | Comment est-ce que je joue, et qu’est-ce qui compte alors ? | `Roles.lua`, `Fight.lua`, [les neuf classes](CLASSES.md) |
| Atelier | Et si je changeais ceci ? | `Workshop.lua`, [les cinq salles](ATELIER.md) |
| Réglages | Quand et comment être prévenu ? | `Essential.lua` |

La fenêtre s’accroche à celle du personnage (`Dock.lua`). Les emplacements du jeu répondent alors à la place du mannequin. Sans cadre du personnage, sans place à l’écran ou en cas d’erreur, elle s’ouvre seule, avec son mannequin, et se déplace. Quand le personnage montre une autre page, réputation ou monnaies, elle s’ouvre seule aussi, et s’accroche dès que l’équipement revient.

`Dock.lua` ouvre la fenêtre du personnage par `ShowUIPanel`, jamais par `ToggleCharacter` : appelée par un addon, cette fonction laisse une marque que le jeu relit au moment de toucher la barre de vie, dont la valeur est cachée aux addons. Il s’arrêterait alors sur une erreur, à l’ouverture puis à chaque changement de vie.

## Règles d’écriture

- **La réponse avant les chiffres.** `V.answer` donne un signe, un mot et une couleur, jamais plus affirmatifs que le verdict : un écart plus petit que sa marge est « Trop proche ». Le texte seul suffit, la couleur n’est jamais la seule information.
- **Chaque nombre s’explique.** « Surtout : … » nomme les techniques qui portent l’écart (`V.because`). « Au moins » signale un effet qui n’est pas compté et ne peut qu’ajouter (`L.limits`). Le petit « ? » dit d’où vient le nombre : combats, conditions, marge, écart avec WoWSims (`V.origin`, `Proof.lua`).
- **Aucun DPS avant le niveau 60, ni sans moteur.** Les pages montrent alors des écarts de statistiques. Une phrase qui parle de combats a sa version `plain.` dans `Texts.lua`, que `S.text` choisit pour une classe sans moteur.
- **Une page n’est jamais vide.** Sans pièce à comparer, elle nomme l’emplacement qui a le plus à gagner. Sans fiche complète, elle dit ce qui manque et mène à la correction.
- **Un signe par sorte de réserve.** `V.badge` choisit entre « = » (trop proche ou pareil), « ± » (compromis) et « ? » (un effet n’est pas compté). Le même dessin sert dans la fenêtre, sur les emplacements du jeu et dans les sacs.
- **Les noms sont ceux du jeu.** `Names.lua` demande au client les objets, les quêtes, les créatures et les factions affichés, et redessine quand ils arrivent. Une créature inconnue du serveur garde son nom anglais après trois lectures.

## Dessiner une page

`S.essentialModel()` prépare une table, sans rien calculer. `S.essentialView(ui,v)` la dessine. `S.compose` transforme les commandes en une liste, que `Widgets.lua` pose sur des cadres réutilisés. Une page qui échoue laisse le cadre et ses onglets : on peut toujours en sortir.

| Champ du modèle | Contenu |
| --- | --- |
| `page`, `navigate(i)` | 1 à 5, dans l’ordre du tableau ci-dessus |
| `title`, `sub`, `message` | Titre, phrase du sous-titre, message passager |
| `items`, `selected`, `advice`, `hint` | Page 1 : la liste, la pièce montrée, ou ce qui la remplace quand il n’y en a pas |
| `chart` | Page 1, un emplacement : l’effort en abscisse, le gain en ordonnée |
| `map` | Page 2 : lieux, lieu choisi, tenue visée |
| `fight`, `real` | Page 3 : simulation ou vrais combats |
| `settings` | Page 4 : `switch`, `choice` ou `note`, une par ligne |
| `marks[slot]` | Ce que montre chaque emplacement du personnage, et l’effet d’un clic |
| `value`, `gain`, `contexts` | La barre du bas : total, écart avec la vraie tenue, combat choisi |

`Native.lua` donne les briques : `window`, `well`, `button`, `tab`, `slot`, `check`, `gauge`, `mark`, `input`, `scroll`, `help`. Un cadre est coupé en neuf pour changer de taille sans déformer ses coins. Les couches vont de `skin1`, la pierre, à `skin7`, au-dessus des icônes.

**Largeur des textes.** Les lettres du jeu sont jusqu’à 16 % plus larges que celles des aperçus, d’après une capture du joueur. `F.width` compte cette marge, `F.fit` coupe avec « … », `F.lay` coupe sur plusieurs lignes. Les aperçus stricts refusent un texte qui déborde. Un signe comme « : » reste avec le mot qui le précède.

**Taille.** 80, 90, 100, 115 ou 130 %, réduite d’elle-même si l’écran est trop petit.

## Deux langues

Le français pour un client français, l’anglais pour tous les autres, ou le choix fait dans **Réglages**, **Affichage**, **Langue**. Une seule langue par session : le choix est gardé dans `DeltaSimDB.language` et s’applique au `/reload` suivant.

| Fichier | Contenu |
| --- | --- |
| `Texts.lua` | Tous les textes en français, une clé chacun. C’est la référence |
| `TextsEN.lua` | Les mêmes clés en anglais, et les notes des effets, que les fichiers de données écrivent en français |
| `Language.lua` | Le choix de la langue, et ce qui change avec elle : virgule, milliers, « % », guillemets, pluriel, élision |

- **Un texte nouveau** s’ajoute aux deux fichiers, sous la même clé et avec les mêmes `%s` et `%d` dans le même ordre. Une clé oubliée en anglais s’affiche en français et fait échouer `tests/english.py`.
- **Écrire un nombre** : `S.comma` pour un nombre seul, `S.numbers` pour ceux d’une phrase, `S.whole` pour les milliers, `S.percent`, `S.count` devant un nom de statistique, `S.quote` pour un titre, `S.many` pour choisir le pluriel. Jamais de virgule ni de « % » écrits à la main.
- **Une table de mots gardée par un fichier** se remplit dans `S.language.follow(fonction)`. Les fichiers se chargent avant la sauvegarde : la langue choisie n’est connue qu’à `ADDON_LOADED`, et ces fonctions repassent si elle diffère de celle du client.
- **Ce qui est enregistré avec des mots** (réponses gardées, origine d’une pièce en banque, lieu suivi, destination) est refait ou redit par `S.language.renew` quand la langue change. Un nom tapé par le joueur reste tel quel.
- **Les commandes** françaises et anglaises marchent dans les deux langues (`D.words` dans `Modes.lua`).
- **Restent des données**, comparées et jamais affichées telles quelles : les métiers de `Sources.lua`, les noms de modèles et de familiers de `Hunter.lua` et `Paladin.lua`, les types de créature et les lieux lus dans le client (`Insights.lua`, `Kills.lua`).

## La matière

`tools/forge/forge.py` dessine toutes les pièces en SVG ou les calcule. Rien ne vient des images du jeu. La commande demande Node avec Playwright et Chromium, NumPy et Pillow.

| Texture | Contenu |
| --- | --- |
| `native.tga` | Cadres, boutons, onglets, signes, pastilles, paysages. Plan dans `NativeAtlas.lua` |
| `native_stone.tga` | La pierre du fond, qui se répète |
| `native_relief.tga` | La carte de la page Objectifs |
| `native_hero.tga` | La silhouette, quand le client ne fournit pas de modèle |

Un nouveau fichier de texture demande un redémarrage complet de WoW. Un simple `/reload` ne suffit pas.

## Première ouverture

Une nouvelle installation voit une visite de cinq étapes (`Tour.lua`), chacune sur la vraie page. Les réglages permettent de la revoir. Une ancienne sauvegarde reçoit une ligne dans le chat, une seule fois, et garde sa fiche, ses tenues et ses favoris.

## Pour les autres addons

`Api.lua` publie une table `DeltaSimAPI`. Elle lit des réponses déjà calculées et ne lance jamais un combat.

```lua
DeltaSimAPI.GetAnswer(link)  -- "up", "same" ou "down", puis écart, marge, unité, emplacement
DeltaSimAPI.IsUpgrade(link)  -- true, false, ou nil si rien n’est connu
DeltaSimAPI.OnChanged(fn)    -- fn() quand de nouvelles réponses sont prêtes
```

DeltaSim s’inscrit auprès de Baganator quand cet addon propose `RegisterUpgradePlugin`. Ce branchement n’a pas été essayé en jeu.

## Vérifications

- `tests/essential.py` : mots et nombres de la page 1, page vide, visite guidée, petit écran.
- `tests/display.py`, `tests/progression.py` : navigation, réglages, anciennes sauvegardes, niveaux 1 à 60.
- `tests/dock.py` : accrochage, refus, combat, touches, retour à la fenêtre libre.
- `tests/explain.py`, `tests/names.py`, `tests/api.py` : explications, noms du client, table publique.
- `tests/english.py` : clés et formats des deux langues, choix de la langue, commandes, et une marche dans toutes les vues en anglais, sans mot français ni texte qui déborde.
- `tests/forge.py` : textures lisibles par le client, plan sans chevauchement, découpes exactes.

## À confirmer en jeu

L’ordre des couches avec les sacs ouverts, Échap et les touches quand la fenêtre est accrochée, le clic droit sur un emplacement marqué, les noms demandés au client, et le confort à 115 et 130 %.
