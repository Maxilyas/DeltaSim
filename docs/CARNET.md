# Le carnet de combats

`Review.lua` lit le compteur du jeu après chaque combat et montre les dix derniers. `Logbook.lua` les garde tous, quand le joueur le demande. Les dix derniers partent aussi avec [le diagnostic](DIAGNOSTIC.md#ses-derniers-combats), carnet éteint ou non. Ces mesures aident à vérifier [le DPS bêta](AVANT-60.md) d’avant le niveau 60.

## Ce que voit le joueur

La page **Combat**, bouton **Mes vrais combats**, à tous les niveaux et pour tous les rôles (`/dsim bilan`) :

- son vrai DPS, technique par technique : combien de fois, et combien par coup, ratés compris ;
- là où ses combats sont simulés, au niveau 60 et dans la bêta, le même combat rejoué à côté avec [ce que le joueur avait sur lui](ATELIER.md#comme-en-ce-moment) : le rang exact de chaque amélioration et les bonus du monde. L’infobulle des barres les nomme. La [compétence de son arme](PROGRESSION.md#compétences-darmes) est celle qu’il avait (`F.lacking`). Quand elle manquait de quinze points ou plus, la page dit ce que l’estimation serait avec une compétence pleine ;
- la technique qui manque le plus, quand le joueur la connaît, qu’elle pèse au moins 8 % de l’estimation et qu’il ne l’a jamais lancée : « Jamais lancé ici : Horion sacré. L’estimation en tire 33 DPS. » C’est un constat. Rien n’est dit d’un sceau, d’un poison, d’un totem ou d’une aura, qui peuvent être là avant le combat, ni quand le jeu ne dit pas ce qui a été lancé ;
- ou ce qu’il a oublié de mettre sur lui, quand cela compte davantage : « Sans Aspect du faucon : l’estimation en tire 14 DPS. » Sur tout un niveau : « dans 37 de tes 68 combats ». [Le détail](#ce-quil-avait-oublié-de-mettre-sur-lui) ;
- avec le carnet, une ligne de plus : tout son niveau, en moyenne, avec le plus petit et le plus grand combat.

Un soigneur y lit [ses soins](#le-combat-dun-soigneur) à la place.

Avant le niveau 60, ce DPS est mesuré, jamais calculé. Rien ne dit « mieux » ni « moins bien ». Quand [la bêta](AVANT-60.md) est allumée, l’estimation du même combat se place à côté : même créature, même durée, mêmes pièces, et les techniques que le joueur y a vraiment lancées. Une barre verte y montre où se situe la moitié du milieu des vrais joueurs de sa classe. Le total de tout un niveau l’y situe mieux qu’un seul combat. Au niveau 60, la même barre apparaît pour [deux boss de raid](MOTEUR.md#de-vrais-raids), les seuls où de vrais joueurs ont été rejoués.

**Contre un autre joueur, rien ne se compare** : son armure et sa vie lui sont propres, et il s’enfuit. La page montre ce que le joueur a fait, sous « Un autre joueur », sans estimation ni vrais joueurs, et ce combat n’entre pas dans le carnet. Vu en jeu le 28 décembre 2026 : jusqu’à la 0.45.0, un combat en PvP se comparait à une créature du niveau du joueur.

**La comparaison ne porte que sur le temps où il se bat.** Le compteur du jeu commence au premier coup d’un camarade ou du familier, et finit à la mort de la dernière créature. Les vrais joueurs de la bêta, eux, ont été mesurés sur ce qu’ils faisaient. L’addon note donc l’heure de chaque sort et de chaque coup (`UNIT_SPELLCAST_SUCCEEDED`, `PLAYER_SWING`), et compte du premier geste au dernier, sans les longues pauses (`acting`, `Review.lua`). Une pause est longue quand elle dépasse ce que prend un coup de son arme la plus lente, sa hâte comprise, plus une seconde et demie pour un pas ou un sort (`S.beta.pause`) : 5,3 secondes avec une masse de 3,8. Jamais moins de 3,5, ni de 5 pour qui lance des sorts ou tient. Un sort qui agit seul, une morsure, une brûlure, compte aussi longtemps qu’il agit. Le familier a son propre temps, celui de ses techniques. Le DPS du compteur reste écrit : « 47–112 », avec « 36 s, dont 15 s à te battre », et c’est 112 qui se compare à l’estimation, aux techniques et aux vrais joueurs. Au niveau 60, un boss dure ce que dure son combat : seul [ce qui n’est pas un boss](#au-niveau-60-hors-dun-raid) se compte ainsi. Un combat sans ces heures, saisi à la main ou d’avant la 0.44.1, a sa part de l’estimation, mais aucune place parmi les vrais joueurs. Moins de quatre secondes à se battre ne se comparent à rien, et la page le dit. La phrase à partager donne le DPS, la durée et la part de ce même temps.

**La baguette** : le compteur du jeu range ses dégâts sous le numéro du tir d’un Chasseur, 75, et compte ses lancers sous le sien, 5019. La page et `tools/measures.py` les réunissent.

**Tout un niveau** se rejoue avec ce que chaque combat avait : le carnet note ce que le joueur portait, chaque sorte de combat est jouée, les quatre qui ont duré le plus longtemps, et compte pour ses secondes (`sum.had`). Un combat gardé avant la 0.44.1 ne le dit pas : la page prévient que son estimation est trop basse si le joueur avait un bonus du monde.

## Au niveau 60, hors d’un raid

La page rejouait chaque combat contre la cible réglée dans l’Atelier, d’origine un boss de raid de niveau 63 affaibli par tout un raid. Un Chaman Amélioration a envoyé 38 combats de donjon le 30 décembre 2026 : la page lui donnait 53 % de l’estimation, et 39 % pour un combat de 77 secondes où il s’était battu 54. Hors d’un groupe de raid (`r.common`, `Review.lua`) :

- **la créature est celle qu’il avait devant lui**, à son niveau, sans affaiblissement : personne ne sait lesquels son groupe a posés. Seul, ou quand il tient, il l’a de face. Plus de cinq niveaux sous lui, ou seul contre un niveau 62 ou 63, qui est un mannequin d’entraînement, la cible réglée reste ;
- **le temps est celui où il s’est battu**, comme avant le niveau 60, sauf contre un boss. Moins de dix secondes ne se comparent à rien ;
- **ce qui revient en deux minutes ou plus** ne compte que s’il s’en est servi dans ce combat (`options.cooldowns`). La page dit toujours ce qu’il n’a pas utilisé.

À conditions égales, ce Chaman est à 80 % de ce que ses propres techniques permettent.

Deux phrases se taisent depuis. « Jamais lancé ici : Horion de flammes. L’estimation en tire 70 DPS » n’est plus dit à qui a lancé un autre horion : ils partagent leur recharge, et le gain mesuré à côté d’Horion de terre était nul ou négatif sous 75 secondes. Ni « Jamais lancé ici : Summon Hawk » à un Chasseur qui lance Tir des arcanes : même recharge, et moins de 5 % entre les deux au niveau 46. Et le Totem de magma n’est plus « un familier ».

**Le nombre d’adversaires vaut souvent 0 dans un donjon** : le client y cache l’identifiant de la créature. La page écrit alors « 1 cible ». Un coup qui touche tout un groupe dépasse donc son estimation.

## Ce qu’il avait oublié de mettre sur lui

Une amélioration à soi dure plus longtemps qu’un combat, et l’estimation la compte du premier coup au dernier (`B.off`, `Beta.lua`) : l’Aspect du faucon et l’Aura de précision d’un Chasseur, le Cri de guerre d’un Guerrier, la Marque du fauve d’un Druide, l’Intelligence des arcanes d’un Mage, ce qu’un Chaman met sur son arme. Le Paladin n’y est pas : l’estimation ne compte sa bénédiction que si elle est sur lui. Un totem et un sceau non plus : ils se posent pendant le combat.

- **« Sans » est un fait lu**, au début du combat et à sa fin : elle n’est pas sur le joueur, il en connaît un rang, et il ne l’a pas lancée entre les deux. Donnée par un autre, avant ou pendant, elle ne manque pas. Cachée par le jeu, ou le joueur mort à la fin, rien n’est dit.
- **Sur tout un niveau**, le total n’est écrit que si tous ses combats le disent : ceux d’avant la 0.45 se taisent, et la phrase devient « dans 3 de tes combats ».
- **Le nombre vient du même combat**, joué avec et sans elle, talents compris. Avec Deadly Aspects, qui accélère les tirs, l’Aspect du faucon rapporte près du double de sa seule puissance d’attaque. Il n’est dit qu’au-delà de sa marge, et de 1 DPS sur l’ensemble des combats lus.
- **C’est fréquent** : dans les journaux publics qui le disent, près d’un tir sur cinq part sans l’Aspect du faucon, et un coup de Guerrier sur trois sans son cri.

Avant le niveau 60 seulement, avec la bêta.

## Le combat d’un soigneur

Qui soigne lit ses soins par seconde, sort par sort : combien de fois, et combien par lancer. Seul contre une créature, il frappe plus qu’il ne soigne : ce combat-là se lit en dégâts. Un combat garde ce qu’il était, même relu après un changement de rôle, et une liste mêlée écrit « HPS » ou « DPS » à côté de chaque nombre (`r.heals`).

- **Ce qu’il lui restait de mana** quand le combat s’arrête, quand le client le dit : « Il te restait 41 % de mana à la fin. » Une fois le combat simulé, l’addon sait ce qu’il lui serait resté sans une pause (`r.rest`). S’il lui en restait bien plus, il ajoute : « tu pouvais soigner davantage ». Un combat court laisse beaucoup de mana même à qui n’a jamais attendu : en dessous d’une minute, il ne l’ajoute jamais. D’un mort, rien n’est dit.
- **Au niveau 60, ce que sa mana permettait** dans ce combat, avec ce qu’il avait sur lui : deux nombres côte à côte, jamais un pourcentage. La simulation suppose qu’il y a toujours quelqu’un à soigner. Un vrai combat décide combien il y a à soigner : l’écart n’est pas une faute, et l’écran le dit. Dans un raid, elle suppose un groupe de cinq.
- **Sur un boss de raid**, une barre verte montre où se tient la moitié des vrais soigneurs du même rôle, et une phrase dit combien de leurs soins tombe d’ordinaire sur quelqu’un déjà guéri ([d’où viennent ces nombres](MOTEUR.md#les-soigneurs)). Aucune ne dit « mieux » : soigner davantage que les autres peut vouloir dire qu’on a soigné à leur place.

**Le jeu ne dit pas les soins en trop.** `C_DamageMeter` du client 1.60.1 donne un total par sort (`HealingDone`, boucliers compris), sans un mot pour ce qui dépasse. Il a un champ pour les coups qui dépassent, `overkillAmount` : personne ne sait encore ce qu’il vaut pour un soin, et [le diagnostic](DIAGNOSTIC.md) le relève (`over`). Le journal de combat est fermé aux addons. Une estimation a été essayée : ce qu’un lancer rend au mieux, multiplié par les lancers, moins ce que le jeu a compté. À côté de 686 combats de vrais raids, elle tombe presque toujours à moins de dix points chez un Druide et un Prêtre, mais six à côté en moyenne chez un Chaman et dix-sept chez un Paladin, dont les bénédictions renforcent un soin sans que rien ne le dise. Avant le niveau 60, un combat ne compte que quelques soins : elle n’y vaut rien. L’addon ne l’affiche donc pas.

## Le carnet

**Le carnet est éteint au départ.** Allumé, il garde les 400 derniers combats du personnage, d’au moins quatre secondes, dans les fichiers du joueur (`WTF/Account/…/SavedVariables/DeltaSim.lua`). **Copier mes mesures** ouvre une case où le texte se copie : d’abord les combats depuis sa dernière connexion, ou tout le carnet avec le bouton **Tout** (`L.session`, un nombre et aucune date ; ni un écran de chargement ni `/reload` ne comptent comme une connexion ; un carnet d’avant la 0.48.1 commence à son combat suivant). La page donne aussi l’adresse d’une [demande GitHub](https://github.com/Maxilyas/DeltaSim/issues/new?template=mesures.yml). L’addon n’envoie rien : le jeu ne donne aucun accès à Internet.

## Ce qui est gardé

Par le carnet, et pour les dix combats de la liste, qui gardent la même ligne :

| Pour la tenue | Pour chaque combat |
| --- | --- |
| Le niveau, le rôle, les talents | La créature : son niveau, son rang, son numéro. Pour un soigneur, celle que regarde l’ami qu’il a pour cible |
| Les pièces, leurs enchantements, leurs suffixes | Combien d’adversaires visés, combien dans le groupe |
| Le poison, la pierre ou l’huile de chaque arme | La durée, le temps où il s’est battu, et le total |
| Les chiffres de la fiche : attributs, puissance d’attaque, critique, toucher, dégâts des sorts, soins, armes, mana, posture ou forme | Chaque technique : ses dégâts, combien de fois elle a servi |
| Ce que le joueur portait au début du combat et que la simulation compte : le numéro du sort de chaque amélioration, bonus, élixir ou repas | |
| | Les coups de chaque main, et les tirs |
| | Si c’étaient des soins : les deux ne s’additionnent jamais |

**Jamais** : un nom, un royaume, un identifiant, un lieu, une date. Un combat contre un joueur, contre son familier, dans un champ de bataille ou une arène n’est pas gardé. Hors d’un donjon ou d’un raid, il ne l’est qu’une fois une créature vue, devant le joueur ou devant l’ami qu’il a pour cible. Le nom de la créature reste dans la liste des dix derniers, sur l’ordinateur du joueur. `tests/logbook.py` relit tout ce qui est écrit et refuse chacun de ces mots.

## Le texte copié

Une seule ligne, dont les parties sont séparées par une espace : une case du jeu perd les fins de ligne.

~~~text
DeltaSim-carnet-1;0.30.0;ROGUE;NightElf;2 T1;23;;16=2140,17=…;talents;323/;str=41,agi=87,ap=200,crit=12.35,mh=31.5-48.25/2.4 C1;22;normal;1190;1;1;20;822.5;0=400,1752=212.5/3,2098=90/1;8/11/0 C1;…
~~~

- **L’en-tête** : la version du format, celle de l’addon, la classe, le peuple, le nombre de combats.
- **`T` et son numéro** : une tenue. Niveau ; rôle ; pièces ; talents ; revêtements ; chiffres de la fiche. Une tenue n’est écrite qu’une fois.
- **`C` et le numéro de sa tenue** : un combat. Niveau, rang et numéro de la créature ; adversaires ; groupe ; secondes ; total ; `sort=dégâts/fois` ; coups de la main droite, de la gauche, tirs. Le sort 0 est celui des coups simples.
- **`on=` dans les chiffres de la fiche** : ce qu’il portait, `on=19837/22888/460939`, avec sa valeur pour un repas (`1248420:20`), ou `on=-` pour rien. Absent quand le jeu l’a caché, et avant la 0.44.1.
- **`off=` à côté** : ce qu’il met sur lui d’ordinaire et qui manquait au début du combat, par son premier rang, `off=13165`, ou `off=-` pour rien. Absent quand personne ne le sait.
- **Après les tirs, `8/11/0/15.2/30`** : les secondes où il s’est battu, puis celles de son familier. Absentes d’un combat soigné, et avant la 0.44.1.
- **`S` à la place de `C`** : la même ligne pour un combat soigné, en soins. Dans le fichier du jeu, un `s` devant le numéro de la tenue. Une version d’avant la 0.44 ne sait pas la lire et l’efface de son fichier, sans toucher au reste.

Le texte s’arrête à 60 000 lettres, ce qu’accepte une demande GitHub : au-delà, les combats les plus récents.

## Lire des mesures

~~~sh
python tools/measures.py mesures.txt                       # le texte copié, ou celui de « Un souci ? »
python tools/measures.py DeltaSim.lua --level 20-29        # le fichier du jeu, quelques niveaux
python tools/measures.py a.txt b.txt --class ROGUE         # plusieurs joueurs ensemble
~~~

Un combat reçu deux fois compte une fois : chaque copie contient tout le carnet. Pour chaque classe et chaque niveau : le DPS, puis chaque technique avec sa part, ses emplois, et ce que rapporte un emploi avec sa marge. Les mesures reçues ne vont pas dans le dépôt : seuls les nombres qu’on en tire y entrent.

## Ce que ces mesures ne disent pas

- **Ni les soins en trop**, [pour un soigneur](#le-combat-dun-soigneur).
- **Ni les ratés, ni les critiques.** Le compteur donne des totaux. La moyenne par coup les contient tous les deux, et c’est elle qu’un calcul doit retrouver.
- **Le dernier sort lancé** peut partir sans toucher, quand la créature meurt avant. Le premier, lancé avant que le combat ne commence, est compté s’il est parti moins de trois secondes plus tôt.
- **Ce qui part tout seul** (un poison, un effet d’arme, un sceau) n’a pas de nombre d’emplois.
- **Le familier** est dans le total, parce que le jeu l’y met. Ses coups ont leurs propres lignes, et le carnet les écrit à part : `p0=300,p17253=120/4`. Personne ne compte ses coups simples.
- **Deux combats à moins d’une demi-seconde l’un de l’autre** : le premier manque, parce que le compteur se tait dès que le second commence.
- **Le client peut cacher les chiffres de la fiche** dans certains combats : ils manquent alors dans la tenue.

**Vu en jeu, le 28 décembre 2026** : la lecture après chaque combat, les coups, les lancers, le texte à copier. Pour un soigneur, un seul essai : un Paladin a lancé au moins 2 317 points de soins sur lui-même, à vie pleine, et le compteur lui en a donné moins de 2 108. Il laisse donc de côté les soins lancés pour rien, au moins en partie, comme la barre verte le suppose. Personne n’a encore vu la page d’un combat soigné.

**Un donjon entier soigné, le 29 décembre 2026.** Un Paladin Sacré de niveau 44, treize combats, 573 secondes, 161 soins par seconde. Un Éclair lumineux donne 360 en moyenne, pour 349 calculés avec les nombres de WoWSims, et une Lumière sacrée qui n’est pas critique 950 à 1 036, pour 975. Horion sacré fait 42 % du total et donne 848 par lancer, pour 666 calculés sans Oath of Light. Ce talent ajoute jusqu’à 10 points par niveau à Horion sacré et à Lumière sacrée, un peu moins de 6 à Éclair lumineux, sur le seul allié qui le porte. Quatre combats de plus, à Zul’Farrak au niveau 45, donnent 1 030 pour Horion sacré : 680 sans lui, 1 292 avec. Les trois sorts tombent, dans les deux donjons, entre les deux nombres. Le jeu ne dit pas qui a reçu chaque soin : l’explication tient, elle n’est pas prouvée. Au niveau 60, [son combat](CLASSES.md#les-soins) compte ce talent.
