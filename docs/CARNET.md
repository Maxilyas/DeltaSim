# Le carnet de combats

`Review.lua` lit le compteur de dégâts du jeu après chaque combat et montre les dix derniers. `Logbook.lua` les garde tous, quand le joueur le demande. Ces mesures aident à vérifier [le DPS bêta](AVANT-60.md) d’avant le niveau 60.

## Ce que voit le joueur

La page **Combat**, bouton **Mes vrais combats**, à tous les niveaux et pour tous les rôles (`/dsim bilan`) :

- son vrai DPS, technique par technique : combien de fois, et combien par coup, ratés compris ;
- au niveau 60, pour les rôles qui ont des combats simulés, le même combat rejoué par la simulation, à côté, avec [ce que le joueur avait sur lui](ATELIER.md#comme-en-ce-moment) ;
- avec le carnet, une ligne de plus : tout son niveau, en moyenne, avec le plus petit et le plus grand combat.

Avant le niveau 60, ce DPS est mesuré, jamais calculé. Rien ne dit « mieux » ni « moins bien ». Quand [la bêta](AVANT-60.md) est allumée, l’estimation du même combat se place à côté : même créature, même durée, mêmes pièces, et les techniques que le joueur y a vraiment lancées. Une barre verte y montre où se situe la moitié du milieu des vrais joueurs de sa classe. Le total de tout un niveau l’y situe mieux qu’un seul combat. Au niveau 60, la même barre apparaît pour [deux boss de raid](MOTEUR.md#de-vrais-raids), les seuls où de vrais joueurs ont été rejoués.

**Le carnet est éteint au départ.** Allumé, il garde les 400 derniers combats du personnage, d’au moins quatre secondes, dans les fichiers du joueur (`WTF/Account/…/SavedVariables/DeltaSim.lua`). **Copier mes mesures** ouvre une case où le texte se copie, et donne l’adresse d’une [demande GitHub](https://github.com/Maxilyas/DeltaSim/issues/new?template=mesures.yml). L’addon n’envoie rien : le jeu ne donne aucun accès à Internet.

## Ce qui est gardé

| Pour la tenue | Pour chaque combat |
| --- | --- |
| Le niveau, le rôle, les talents | La créature : son niveau, son rang, son numéro |
| Les pièces, leurs enchantements, leurs suffixes | Combien d’adversaires visés, combien dans le groupe |
| Le poison, la pierre ou l’huile de chaque arme | La durée et le total |
| Les chiffres de la fiche : attributs, puissance d’attaque, critique, toucher, dégâts des sorts, armes, mana, posture ou forme | Chaque technique : ses dégâts, combien de fois elle a servi |
| | Les coups de chaque main, et les tirs |

**Jamais** : un nom, un royaume, un identifiant, un lieu, une date. Un combat contre un joueur, ou contre son familier, n’est pas gardé. Le nom de la créature reste dans la liste des dix derniers, sur l’ordinateur du joueur. `tests/logbook.py` relit tout ce qui est écrit et refuse chacun de ces mots.

## Le texte copié

Une seule ligne, dont les parties sont séparées par une espace : une case du jeu perd les fins de ligne.

~~~text
DeltaSim-carnet-1;0.30.0;ROGUE;NightElf;2 T1;23;;16=2140,17=…;talents;323/;str=41,agi=87,ap=200,crit=12.35,mh=31.5-48.25/2.4 C1;22;normal;1190;1;1;20;822.5;0=400,1752=212.5/3,2098=90/1;8/11/0 C1;…
~~~

- **L’en-tête** : la version du format, celle de l’addon, la classe, le peuple, le nombre de combats.
- **`T` et son numéro** : une tenue. Niveau ; rôle ; pièces ; talents ; revêtements ; chiffres de la fiche. Une tenue n’est écrite qu’une fois.
- **`C` et le numéro de sa tenue** : un combat. Niveau, rang et numéro de la créature ; adversaires ; groupe ; secondes ; total ; `sort=dégâts/fois` ; coups de la main droite, de la gauche, tirs. Le sort 0 est celui des coups simples.

Le texte s’arrête à 60 000 lettres, ce qu’accepte une demande GitHub : au-delà, les combats les plus récents.

## Lire des mesures

~~~sh
python tools/measures.py mesures.txt                       # le texte copié
python tools/measures.py DeltaSim.lua --level 20-29        # le fichier du jeu, quelques niveaux
python tools/measures.py a.txt b.txt --class ROGUE         # plusieurs joueurs ensemble
~~~

Un combat reçu deux fois compte une fois : chaque copie contient tout le carnet. Pour chaque classe et chaque niveau : le DPS, puis chaque technique avec sa part, ses emplois, et ce que rapporte un emploi avec sa marge. Les mesures reçues ne vont pas dans le dépôt : seuls les nombres qu’on en tire y entrent.

## Ce que ces mesures ne disent pas

- **Ni les ratés, ni les critiques.** Le compteur donne des totaux. La moyenne par coup les contient tous les deux, et c’est elle qu’un calcul doit retrouver.
- **Le dernier sort lancé** peut partir sans toucher, quand la créature meurt avant. Le premier, lancé avant que le combat ne commence, est compté s’il est parti moins de trois secondes plus tôt.
- **Ce qui part tout seul** (un poison, un effet d’arme, un sceau) n’a pas de nombre d’emplois.
- **Le familier** est dans le total, parce que le jeu l’y met. Ses coups ont leurs propres lignes, et le carnet les écrit à part : `p0=300,p17253=120/4`. Personne ne compte ses coups simples.
- **Deux combats à moins d’une demi-seconde l’un de l’autre** : le premier manque, parce que le compteur se tait dès que le second commence.
- **Le client peut cacher les chiffres de la fiche** dans certains combats : ils manquent alors dans la tenue.

Rien de cela n’a encore été vu en jeu.
