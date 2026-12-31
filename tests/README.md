# Les contrôles de DeltaSim

Le jeu ne charge que le dossier `DeltaSim/`. Tout ce qui est ici tourne hors du jeu, en Lua 5.1, avec un client simulé (`tests/mock.lua`). Pour préparer sa machine : [CONTRIBUTING.md](../CONTRIBUTING.md#préparer-sa-machine).

## Lancer les suites

```sh
python tools/suites.py                      # toutes, sur les fichiers de travail
python tools/suites.py dock rolls           # seulement celles-ci
python tools/suites.py --zip <archive>      # sur une archive, comme avant une livraison
python tools/suites.py --part 2/4           # une part de la liste, comme sur GitHub
python tests/window.py stream               # une partie d’une suite, par le nom de la fonction
```

Chaque suite se lance aussi seule et accepte `--zip`. Sa première ligne dit ce qu’elle couvre et ses options. `tools/suites.py` tient la liste : un fichier Python de `tests/` qui n’y est pas doit s’y déclarer avec sa raison, sinon la commande s’arrête.

`DELTASIM_CLOCK=8 python tests/auction.py` la joue comme sur une machine huit fois plus lente, `0.1` dix fois plus rapide. `auction`, `combos`, `goals`, `workshop`, `beta` et `essential` passent aux deux. Un essai qui échoue alors compte des images ou des secondes : lui faire attendre ce qui doit arriver (`mockUntil`, dans `tests/mock.lua`), ou découper pareil partout ce qu’il coupe au milieu (`mockTicks`).

Une suite, `ready`, lit la base de WoWSims ([la poser](#la-référence)). `mage`, `warlock`, `priest`, `shaman`, `druid` et `enhancement` comparent en plus leurs nombres aux lignes de sorts quand elle est là.

## Ce que couvre chaque suite

| Suite | Ce qu’elle garantit |
| --- | --- |
| **La fenêtre** | |
| `window` | Toutes les vues, toutes les commandes, et une seule source de hasard quoi que fasse le joueur : chaque nombre est refait par le moteur seul |
| `display` | Les connexions : première installation, sauvegardes des versions 0.18.2, 0.23.1 et 0.26.1, deux personnages, réglages, contrat du verdict |
| `login` | Ce que retrouve un joueur qui revient : des talents que le jeu donne un peu tard, une sauvegarde abîmée de douze façons, un calcul de fond qui casse |
| `essential`, `goals`, `fight`, `workshop` | Les pages Équipement, Objectifs, Combat et Atelier contre leurs nombres |
| `clicks` | Un joueur qui clique n’importe où, dans un jeu qui oublie, répond tard ou pas du tout : les neuf classes, aucune page perdue, aucune erreur |
| `dock`, `ingame` | L’accrochage à la fenêtre du personnage, puis les infobulles, les signes sur les sacs et l’objectif suivi |
| `gearscore` | Le GearScore de la fenêtre du personnage : chaque rareté et chaque place contre des nombres faits à la main, un Chasseur à deux armes, une pièce que le client ne connaît pas encore, et rien qui le lise ailleurs |
| `auction` | L’hôtel des ventes avec seulement ce qui améliore le personnage : huit personnages, des résultats par paquets, chaque réponse contre l’infobulle de la pièce, un combat, une fenêtre fermée, et rien d’acheté | 1 min |
| `melee` | Une réponse pendant un combat : jets de dés et pièce sous la souris, comparés mot pour mot à la réponse d’après, rien d’autre qui travaille, rien du personnage de lu | 1 min |
| `words` | Les mots d’une infobulle, lus avec l’œil d’un joueur, sur huit personnages : une réponse nette ne contredit jamais son nombre, un compromis nomme ce qui tire de l’autre côté, un effet que rien ne compte est dit, un écart nul n’est pas « +0,0 ». Puis le Chasseur contre ses propres combats, un bonus contre un type de créature, les mots les plus longs dans les petites fenêtres, l’arme pas encore maîtrisée et la place à renouveler | 1 min |
| `shares` | Avec Maj, ce que vaut chaque statistique : sur onze personnages, jamais une ligne de plus, les deux côtés présents, une somme qui tombe sur le nombre affiché, et chaque valeur contre des milliers de combats. Une arme, une tenue changée en cours de mesure, une tenue à l’essai, un lien du chat |
| `hover` | L’infobulle, la même partout : chaque ligne dans sa largeur, rien dit deux fois, le même bloc dans les sacs et dans la fenêtre, pour un Voleur de niveau 60 et un Paladin de niveau 42, en français et en anglais. `--draw` la dessine |
| `ui --audit` | Les scénarios Lua de `tests/`, puis chaque objet, enchantement, consommable et talent passé au moteur |
| `english`, `names` | Aucun mot français en anglais, aucun texte hors de sa boîte. Les noms demandés au client |
| `forge`, `explain`, `api` | Les textures, les explications d’une réponse, ce que lisent les autres addons |
| `scenarios` | Ce que l’addon ne fait jamais, puis la recherche d’une tenue, les cibles multiples et les vrais combats |
| `stage` | Une classe à deux moteurs : un seul en place à la fois, chacun comme s’il était seul, et le rôle qui appelle le bon |
| `present` | « Comme en ce moment » : les auras du joueur deviennent sa préparation, celles que le jeu cache aussi, et un vrai combat se compare avec ce qu’il portait. Au niveau 60, la place parmi de vrais raids, sur deux boss seulement |
| `logbook` | Le vrai DPS à tous les niveaux, les soins de qui soigne, le carnet de combats : rien sans l’avoir demandé, aucun nom, les mêmes nombres relus par `tools/measures.py` |
| `checkup` | Le diagnostic : le texte à copier dit tout ce qu’il doit dire et ne nomme personne, même quand le client n’a rien, cache tout ou refuse tout. Les derniers combats y sont joints, et `tools/measures.py` les relit : sans carnet, avec, sans aucun combat, un soigneur, un tank. La liste des fonctions demandées au client est entière. `--draw` dessine la page |
| **La progression** | |
| `progression` | Les écarts de statistiques des niveaux 1 à 59, le passage au niveau 60, aucun combat simulé avant |
| `leveling`, `reminders` | La carte de niveau, l’entrée d’un donjon, les compétences d’armes, la voie des talents, les pièces à porter |
| `quests`, `rolls` | Les récompenses de quête et les jets de butin, dans leur fenêtre |
| `healers` | Un soigneur avant le niveau 60, la bêta allumée ou éteinte : un échange de soins contre de la mana n’est net que s’il l’est en danger et sur tout un donjon, et les mots le disent. Le détail d’une autre tenue parle de son rôle |
| `combos` | Les pièces que le joueur coche, et toutes leurs combinaisons : quinze paires contre 3 000 autres combats chacune, les anneaux uniques, une ou deux mains, trop de tenues, un combat, les autres rôles, chaque état de la page dans les deux langues | 2 min |
| `outfits` | Les tenues du gestionnaire d’équipement : une ligne chacune, la même réponse qu’une fois portée, le rôle deviné sur cinq classes, les pièces à la banque ou perdues, la flèche bleue, la page des réglages |
| `simple` | Ce que voit un joueur qui vient d’installer l’addon : l’infobulle de deux lignes avec son DPS, la flèche sur la récompense à prendre et sur un jet de butin, rien qui s’ouvre tout seul, « Accompagne-moi » |
| `classes` | Les rôles sans combat, à cinq niveaux : aucun DPS, aucun mot d’une autre classe |
| `experts` | Les conseils attendus pour chaque classe (`tests/experts/`) |
| `bar` | Avant le niveau 60, la barre : l’échange montré par un joueur le 23 décembre, ce qui doit être net, ce qui doit rester incertain, et un échantillon contre les combats du niveau 60 (`tools/tilt.py`) |
| `beta` | Les talents placés, repris, placés ailleurs, dans une ou deux spécialisations (`tree`), et la fiche d’une vieille version (`kept`). Le DPS bêta avant le niveau 60 : éteint, les mêmes mots qu’avant ; allumé, chaque estimation contre ses propres combats, une huile, un poison et deux armes échangées aussi, un vrai combat à côté du sien, et rien n’en reste au niveau 60 |
| **Les calculs** | |
| `engine --class ROGUE`, puis les huit autres, `SHAMAN.enhancement`, `DRUID.cat`, `DRUID.tank`, `PRIEST.smite`, `WARRIOR.tank`, `PALADIN.tank`, `PRIEST.disc`, `PALADIN.holy`, `SHAMAN.restoration` et `DRUID.restoration` | Le hasard, les empreintes de `tests/engine_prints.json`, la reprise d’une série, les fausses annonces, la vitesse |
| `low_rogue` | Le Voleur à tout niveau : 112 combats de WoWSims aux niveaux 1 à 59, le niveau 60 intact au dernier chiffre, aucune erreur avec n’importe quels talents et n’importe quelles armes |
| `memory` | Ce que l’addon garde, puis ce que laissent les gestes de tous les jours : survoler des pièces, ouvrir la fenêtre, tourner les pages, changer une pièce, un DPS complet. Un Voleur de niveau 60 et un Paladin de niveau 42, les combats à part, jamais une durée. `--table` donne les nombres sans juger |
| `estimate` | Les estimations contre 200 combats, pour quarante pièces de chaque classe |
| `ideal`, `search`, `social` | La tenue idéale, les meilleurs talents et habitudes, la tenue d’un autre, le partage, la progression |
| `mage`, `warlock`, `priest`, `smite`, `shaman`, `druid`, `enhancement`, `cat`, `warrior`, `rogue`, `hunter_melee`, `hunter_pets`, `paladin_vindicte` | Les règles de chaque classe, une par une, sur des combats lus événement par événement ou dont la chance est fixée |
| `tank` | Les tanks : un coup du boss contre sa formule, chaque technique et sa menace, les trois mesures d’un même combat, chaque pièce jouée ou annoncée, puis toutes les pages d’un tank de niveau 60, où DPS ne veut dire que dégâts |
| `paladin_tank` | Le Paladin Protection : son bouclier, ses techniques, ce qui est du Sacré, sa mana, ses ensembles et ses reliques, contre leurs nombres, puis les contrôles et les pages de `tank` pour lui |
| `druid_tank` | Le Druide Ours : sa peau et son esquive, ses techniques, sa rage, sa menace, ses idoles et ses ensembles, contre leurs nombres, puis les quatre rôles l’un après l’autre sans que rien ne reste du précédent, et les contrôles et les pages de `tank` pour lui |
| `heals` | Les soigneurs du niveau 60 : les nombres de leurs sorts contre les lignes de la référence, dix règles, la mana (un combat court est tout en force, un long se ménage, aucune statistique ne fait perdre), les deux côtés de la classe, ce que donne chaque pièce, puis toutes les pages dans les deux langues, où aucun soin ne s’appelle DPS |
| `paladin_holy` | Le Paladin qui soigne, avec les mêmes contrôles : les nombres de ses sorts, neuf règles, sa mana, son moteur à côté de celui qui frappe, chaque pièce, toutes les pages |
| `shaman_heal` | Le Chaman qui soigne, avec les mêmes contrôles : les nombres de ses sorts, dix règles, sa mana, ses trois rôles l’un après l’autre, chaque pièce, toutes les pages |
| `druid_heal` | Le Druide qui soigne, avec les mêmes contrôles : les nombres de ses soins et de leurs rangs, huit règles, sa mana, ses quatre rôles l’un après l’autre, chaque pièce, toutes les pages |
| `heal_druid` | Le même à côté de 168 combats de vrais raids, rejoués sort par sort : son total, chaque soin, sa mana, sa puissance de soin. `--detail` montre chaque combat, `--save` écrit ce que lit `tools/proof.py` |
| `swings` | Ce qui relance le coup d’arme dans les six moteurs qui frappent, huile, lasso et Heurtoir : chaque attente, événement par événement |
| `low_paladin` | Le Paladin à tout niveau : 167 personnages des niveaux 10 à 60 contre les mêmes combats dans WoWSims, aucune erreur du niveau 1 au niveau 59, les rangs de ses sorts, les nombres mesurés en jeu. Au niveau 60, ce que les fiches publiées ne montrent pas : un arbre sans Champion de la Lumière complet, un Nain contre une bête, un départ sans Jugement du Croisé |
| `low_warrior` | Le Guerrier qui tue, avant le niveau 60 : 134 personnages des niveaux 10 à 58 contre les mêmes combats dans WoWSims, aucune erreur du niveau 1 au niveau 59, les rangs de ses techniques, la rage mesurée dans de vrais combats, et le niveau 60 qui ne bouge pas |
| `low_hunter` | Le Chasseur à tout niveau : 193 personnages des niveaux 10 à 60 contre les mêmes combats dans WoWSims, ses trois façons de se battre, dix-neuf familles de familiers, des groupes, des ensembles. Aucune erreur du niveau 1 au niveau 59, les rangs de ses techniques et de son familier, les nombres de vrais combats, et le côté de la créature que chacun rencontre |
| `low_mage` | Le Mage avant le niveau 60, dans ses trois arbres : 144 personnages des niveaux 10 à 58 contre les mêmes combats dans WoWSims, avec leur fiche, aucune erreur du niveau 1 au niveau 59, les rangs de ses sorts, sa baguette, les nombres mesurés en jeu. Le niveau 60 intact pour les cinq classes à sorts |
| `low_casters --class X` | Les quatre autres classes à sorts avant le niveau 60 : `WARLOCK` (149 personnages, trois arbres, son démon), `PRIEST` (122 en Ombre, 63 au Châtiment), `SHAMAN` (111, Élémentaire) et `DRUID` (112, Équilibre), des niveaux 5 à 58, contre les mêmes combats dans WoWSims, avec leur fiche. Aucune erreur du niveau 1 au niveau 59, les rangs de leurs sorts, ce que leurs talents apprennent plus tôt, les nombres mesurés en jeu, et ce qu’un vrai combat change à leur façon de jouer. `--detail` montre chaque combat technique par technique, `--jit 60000` en joue autant que la référence |
| `low_enhancement` | Le Chaman qui frappe, avant le niveau 60 : 157 personnages des niveaux 10 à 60 contre les mêmes combats dans WoWSims, avec leur fiche, aucune erreur du niveau 1 au niveau 59, les rangs de ses sorts, 62 moyennes de coups de vrais Chamans, et le niveau 60 qui ne bouge pas |
| `low_cat` | Le Druide en félin, avant le niveau 60 : la même chose dès le niveau 20, qui apprend la forme, sur 109 personnages, avec 19 moyennes de coups de vrais félins |
| `low_tank` | Les trois tanks avant le niveau 60 : ce qu’un coup leur prend et leur vie, chez 72 personnages des niveaux 12 à 50, contre WoWSims. Puis leurs réponses du niveau 10 au niveau 59 : jamais un DPS, plus de défense ne dit jamais moins de survie, rien de sûr quand un soigneur retourne la réponse |
| `low_healer` | Les quatre soigneurs avant le niveau 60 : le calcul contre la même formule écrite à part, puis contre 189 donjons entiers de vrais joueurs, à un tiers près ; les poids des listes en sont le milieu, ceux du niveau 60 n’ont pas bougé. Puis leurs réponses : rien de sûr quand un groupe en danger et un donjon calme ne sont pas d’accord, jamais contre le nombre, aucun DPS |
| `low_tank_dps` | Leurs dégâts, s’ils les demandent : 210 combats des niveaux 10 à 58 contre WoWSims, technique par technique, des tanks de tous talents sans une erreur, puis « Ton but » : deux réponses, aucune menace, et rien ne change pour qui veut tenir. `beta` leur pose les mêmes questions qu’à ceux qui frappent |
| `turns` | Ce qui reste quand autre chose change : un rôle, le but d’un tank, l’interrupteur de la bêta, un retour en arrière, une ancienne version. Un combat frappé et un combat soigné gardent chacun leur lecture. Un soigneur qui regarde un ami n’écrit jamais un combat contre un joueur, et rien n’est dit de sa mana qui ne soit su. Aucune page perdue, aucune phrase d’un autre rôle, aucune phrase contre le nombre qu’elle accompagne |
| `short` | Les combats des boutons Solo et Donjon, et l’ouverture d’un raid : chaque build publié de chaque classe contre 20 000 combats de WoWSims. `--refs` les refait, `--detail` montre chaque ligne |
| `combat_ui`, `combat_effects`, `ready`, `use_order`, `biomes` | Les pages en combat et en points, les effets, la préparation de raid, l’ordre de deux bijoux, les bonus de lieu |
| **Les fichiers** | |
| `docs` | Les documents : liens, images, fichiers et commandes nommés, version |
| `publish` | L’archive et son envoi, contre un faux CurseForge |

Le client simulé est français : `mockLocale` en choisit un autre. Une table `E.trace`, posée avant de préparer un combat, en reçoit les événements : les suites des règles s’en servent.

## Comparer à WoWSims

Les combats de la référence sont enregistrés. Ces scripts rejouent les mêmes dans DeltaSim. Avec `--save`, les cinq premiers écrivent les résultats que lisent [VALIDATION.md](../VALIDATION.md), [ETAT.md](../ETAT.md) et `tools/proof.py`, qui donne son écart au « ? » de la fenêtre.

| Script | Cas |
| --- | --- |
| `check.py 1000 --strict` | 28 profils du Voleur, une cible |
| `combat_check.py` | 95 cas du Chasseur, du Paladin et du Guerrier, 233 des cinq classes qui lancent des sorts |
| `multi_check.py` | Une à huit cibles |
| `varied_check.py` | Les mêmes cas, durée tirée à ± 5 s |
| `pets.py` | Les dix-neuf familles de familiers |
| `warrior_check.py --strict` | Habitudes, races, talents et chaque pièce du Guerrier |
| `tank_check.py --strict` | Les tanks, sur ce qu’ils encaissent, leur menace et leurs dégâts : leurs cas, la durée tirée, plusieurs cibles, un talent, une habitude ou un peuple à la fois, un Ours seul à faire saigner le boss (`own`), puis un changement de pièce à la fois (`wear`). `WARRIOR refs 2000 --only=balanced --case="page raid 45" --detail` montre un cas technique par technique, `PALADIN wear 1500 --case="…"` un seul changement. Un combat court est joué plus souvent, comme dans la référence |
| `heal_check.py --save` | Les soigneurs, sur leurs soins par seconde : une personne ou cinq, de 15 à 300 secondes, seul ou en raid, puis un talent, une pièce, une statistique ou une aide du raid à la fois. `--only "holy 5 180"` montre ces cas sort par sort, `cases <fichier>` écrit ceux que joue `tools/heal_bench.go`. `heal_paladin.py`, avec les mêmes mots, fait de même pour le Paladin Sacré, `heal_shaman.py` pour le Chaman Restauration |
| `enhancement_check.py all 3000 --save --strict` | Le Chaman Amélioration : ses cas, plusieurs cibles, la durée tirée, puis chaque changement de pièce, d’habitude et de talent. `wear` joue ses pièces à effet une par une, `--case="pre raid 180" --detail` montre un cas technique par technique |
| `priest.py gaps`, `smite.py gaps` | Talents et choix de jeu du Prêtre Ombre, puis du Châtiment, un par un. Les suites `priest` et `smite` les jouent aussi |
| `rogue_check.py --strict` | Chaque pièce, enchantement, huile et ensemble du Voleur, un par un, pour trois façons de jouer. `--only=hemo --id=17075,s184,e803,o3824` en choisit |
| `class_check.py --strict` | Chaque pièce à effet du Chasseur et du Paladin, une par une. `--only=mm` choisit une façon de jouer, `--all` montre chaque ligne |
| `../tools/below60/reference.py` | Le Voleur avant le niveau 60 : les 112 combats de `low_rogue_refs.json`, aussi longs que ceux de la référence. `30 40 --detail` montre ces niveaux technique par technique, `--make <dossier vide>` refait la copie de WoWSims et ses combats |
| `any_check.py PALADIN 24` | Des personnages tirés au hasard : tenue, enchantements, groupe, consommables, race, niveau, adversaire. La référence les joue sur le moment. `--one=9` met un personnage source par source, `--only=race,level` ne tire que cela. `--odd` tire aussi des talents que personne ne conseille et une arme quelconque, `--swaps=1` mesure ce que change une pièce, `--each --build=1` prend ou retire chaque talent d’un modèle |
| `lists.py MAGE --all` | La liste que DeltaSim choisit d’après les talents, contre toutes celles de la classe : ce qu’elle laisse à la meilleure, sur chaque modèle moins un talent et sur 72 arbres ordinaires, en 180 puis en 45 secondes, puis contre deux à cinq ennemis. Mage, Démoniste, Chasseur et Guerrier, en une minute. Le contrôle échoue au-delà de ce qui a été mesuré. `--all` montre chaque arbre |
| `odd.py HUNTER --all` | Des talents que personne ne publie, contre les nombres de WoWSims gardés dans `odd_refs.json` : huit personnages tirés pour chaque classe, et ceux qui ont eu tort un jour, avec la raison. `--save` les redemande à WoWSims, après une nouvelle liste ou une nouvelle révision |
| `cat_check.py --strict` | Le Druide Chat : ses statistiques au dernier chiffre, puis ses cas habituels, ses habitudes, ses talents et chaque pièce à effet. `--only=cat --case="page raid 180" --detail` montre un cas technique par technique, `--save 3000` écrit ses résultats |
| `biomes.py 1000` | Trente combats dans et hors d’un lieu |
| `planner_reference.py`, `loot_reference.py`, `set_reference.py`, `capture_reference.py`, `c3_reference.py` | Une pièce, un effet ou un ensemble à la fois, pour le Voleur |

- `RS_SAMPLES` règle le nombre de combats et `RS_DETAILS=all` montre les techniques côte à côte. Un seul profil : `RS_ONLY=sv_weave python tests/combat_check.py`, ou `python tests/multi_check.py --profile sv_melee --samples 1000 --details`. Un profil seul ne s’enregistre pas.
- `--casters` limite `combat_check`, `multi_check` et `varied_check` aux classes qui lancent des sorts. `--jit` accélère `check.py` mais change un profil sur 28 : Lua 5.1 fait foi.
- Chaque cas a sa graine (`luck`, dans `tests/check.py`) : une seule pour tous ferait bouger tous les écarts ensemble.
- `python tools/refresh.py release` les rejoue tous avant une livraison.

### Corriger un écart

1. **Localiser.** `python tests/detail.py holy_shock pre 180 1` met les techniques des deux moteurs côte à côte, `python tests/check.py 1000 3 --detail` fait de même pour le Voleur. Compare d’abord le nombre de lancers, puis les dégâts par lancer.
2. **Lire la référence.** Les règles sont dans `sim/<classe>/`, les rotations dans `ui/specs/<classe>/`, les valeurs des sorts dans `sim/core/spelldata/spells_auto_gen.go`. Pour voir ses combats, depuis `.ref/forever` :

   ```sh
   ../bin/trace holy_shock holy_shock Spent Casting        # un combat, ligne à ligne
   TRACE_TARGETS=8 TRACE_SEEDS=24 ../bin/trace sv_melee melee 'Casting {SpellID: 14295}'
   RS_TRACE=3 go test -tags=with_db ./sim/rogue -run '^TestDeltaSimTrace$' -count=1 -v
   RS_TRACE=3 RS_ONLY=sv_melee RS_WEAR="14:13952" RS_OUT=/dev/null ../bin/class_bench 'Casting'   # avec une autre pièce
   ```

   `TRACE_SEEDS` donne les instants des lancers sur plusieurs combats, `TRACE_DURATION` et `TRACE_SOLO=1` changent la rencontre. `python tests/timeline.py` imprime un combat de DeltaSim. Les deux moteurs ne tirent pas les mêmes nombres : compare le rythme, pas les coups. Pour savoir quels effets réagissent à un coup sans dégâts, compte sur une douzaine de combats ce qui suit chaque lancer quand rien d’autre ne frappe au même instant.
3. **Corriger** dans `DeltaSim/*.lua`, avec en commentaire le fichier qui justifie la règle.
4. **Vérifier** les suites, puis les comparaisons avec `--save`. Un changement voulu du modèle refait les empreintes : `python tests/engine.py --class ROGUE --save`.

`python tests/engine.py --class PALADIN --since <commit>` dit quels combats une règle corrigée a changés depuis cette révision, et quel effet corrigé chacun porte. `python tests/display.py --make-save` refait les vieilles sauvegardes : il lit d’anciennes révisions dans Git, dont certaines ne sont pas dans l’historique publié.

## La référence

La base seule, assez pour toutes les suites, à la révision de `DeltaSim/Catalog.lua` :

```sh
git clone --filter=blob:none --no-checkout https://github.com/wowsims/forever.git .ref/forever
git -C .ref/forever checkout e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb
```

Pour refaire des combats de référence, `tools/setup_reference.sh` ajoute les bancs d’essai et affiche toutes les commandes (Linux, macOS ou WSL, avec Git, Go et Python).

**Changer de révision.** `python tools/refresh.py check` dit ce qui a changé dans WoWSims. `build <SHA>`, `validate` et `package` refont les données, les combats et l’archive ; ces trois étapes attendent Go sous Windows, dans `.ref/go`. Lis les changements avant de compiler, et avant de renouveler une valeur de référence.

| Outil | Ce qu’il écrit |
| --- | --- |
| `tools/generate.py`, `tools/rotation.py` | `Catalog.lua`, `Presets.lua`, `Rotation.lua` |
| `tools/rogue_ranks.py` | `RogueRanks.lua` : ce que les premiers rangs du Voleur ont de plus que `Data.lua`, qu’il vérifie en passant. `--check` ne fait que le dire |
| `tools/gear.py`, `tools/gear_modules.py` | `Gear.lua`, puis le fichier de chaque classe |
| `tools/raids.py`, `tools/raid_tanks.py` | Rien : le premier rejoue de vrais raids et donne la table `B.raid`, à recopier dans `Beta.lua`. Le second fait de même pour les tanks, et compare chaque coup reçu à la table de `Foe.lua`. Ils demandent une clé Warcraft Logs |
| `tools/heal_raids.py` | Rien : `save` écrit les combats que rejoue `heal_druid`, `stand` donne les soigneurs de la table `B.raid`, à recopier dans `Beta.lua`. Les pages lues restent dans `.ref/logs` |
| `tools/roads.py` | Rien : il mesure l’ordre des talents d’une voie et cherche mieux. L’ordre s’écrit ensuite dans `gear_modules.py` ou `generate.py` |
| `tools/sources.py`, `tools/areas.py`, `tools/releases.py`, `tools/auras.py` | Les lieux et les noms, les bonus de lieu, la phase en cours, les auras que porte un joueur |
| `tools/warrior_rotation.py`, `tools/use_order.py`, `tools/proof.py` | Les listes du Guerrier, l’ordre des bijoux, l’écart que montre le « ? » |
| `tools/paladin_ranks.py`, `tools/below60/paladin.py` | Les rangs des sorts du Paladin (`PaladinRanks.lua`), puis les combats de référence de `low_paladin` |
| `tools/hunter_ranks.py`, `tools/below60/hunter.py` | Les rangs des techniques du Chasseur et de son familier, les carquois (`HunterRanks.lua`), puis les combats de référence de `low_hunter` |
| `tools/tank_effects.py` | Ce qu’une pièce fait pour qui est frappé (`FoePieces.lua`), lu dans la référence |
| `tools/below60/tank.py`, `tools/below60/tanks.py` | Les combats de référence de `low_tank` et de `low_tank_dps`, puis de vrais tanks à côté de leur estimation (`--list` : ce qu’ils pressent) |
| `tools/warrior_ranks.py`, `tools/below60/warrior.py` | Les rangs des techniques du Guerrier (`WarriorRanks.lua`), puis les combats de référence de `low_warrior`. `warrior_ranks.py --check` relit aussi les coups des créatures (`Growth.lua`) |
| `tools/below60/healing.py` | Les donjons de `low_healer` (`low_healer_refs.json`) : les sorts et la mana de vrais soigneurs, et ce que vaut un point de chaque statistique |
| `tools/caster_ranks.py`, `tools/below60/mage.py`, `warlock.py`, `priest.py`, `shaman.py`, `druid.py` | Les rangs des sorts des cinq classes à sorts (`MageRanks.lua`, `WarlockRanks.lua`, `PriestRanks.lua`, `ShamanRanks.lua`, `DruidRanks.lua`) et l’école de chaque baguette, puis les combats de référence de `low_mage` et de `low_casters`. Les quatre derniers partagent `casters.py`. `tools/below60/spells.py` lit les vrais combats de ces classes pour `logs.py` ; `rules SHAMAN --spells` n’y garde que les Chamans qui lancent des sorts |
| `tools/striker_ranks.py`, `tools/below60/enhancement.py`, `tools/below60/cat.py` | Les rangs des sorts du Chaman qui frappe (`ShamanStrikeRanks.lua`) et des techniques du félin et de l’ours (`CatRanks.lua`), puis les combats de référence de `low_enhancement` et de `low_cat` |
| `tools/warrior_wear.py`, `tools/rogue_wear.py`, `tools/class_wear.py`, `tools/enhancement_wear.py`, `tools/cat_wear.py`, `tools/tank_wear.py` | Les pièces du Guerrier, du Voleur, du Chasseur et du Paladin, puis du Chaman Amélioration, du Druide Chat et des tanks, jouées une par une dans la référence |

`Data.lua` et `Items.lua` viennent d’un premier outil qui n’est pas dans le dépôt : ils se corrigent à la main. Les effets écrits depuis sont dans `tools/effect_rules.py`. Un poids ou une phase que ces outils ne reconnaissent pas arrête la génération.

`data_check.py` et `modules.py` relisent les données contre la base, `client_api.py` les appels au client contre le [code d’interface de Forever](https://github.com/Gethe/wow-ui-source/tree/forever), à poser dans `.ref/wow-ui-source`. À lancer après tout nouvel appel.

## Les aperçus

`bash tools/preview_fonts.sh` installe les polices. `python tests/pictures.py` dessine ensuite dans `apercus/` chaque page, chaque salle de l’Atelier et chaque petite fenêtre, `python tests/pictures.py classes DRUID 27` les pages d’une classe à un niveau. `--publish` met à jour les images du guide. Les noms français des objets sont inventés, les nombres sont ceux de l’addon.

Le même dessin sert de contrôle sans rien peindre : chaque texte tient dans sa boîte, avec les largeurs de la police du jeu.

## Liste de contrôle sur le client

Hors combat, sauf mention. [ETAT.md](../ETAT.md#à-essayer-en-jeu) dit ce qui n’a encore jamais été vu.

**La fenêtre.** `/dsim` s’ouvre sans erreur pour chacune des neuf classes, et ses cinq pages se dessinent. **La meilleure tenue** termine avec les sacs réels et la banque ouverte, et aucun objet ne bouge. **Mes meilleurs talents** et **Régler ma façon de jouer** terminent sans saccade, se reprennent après un combat, et n’apprennent rien. Noter le temps de 200 combats.

**Un vrai combat.** **Mes vrais combats** affiche une ligne dont le DPS correspond au compteur du jeu, avec le détail par sort. En combat, la lecture est refusée avec son message.

**Une classe sans combat simulé**, à trois niveaux au moins. Le rôle suit les talents, puis la destination, puis le choix. Les pièces proposées peuvent être portées. Une baguette, un totem ou une idole se compare dans son emplacement. Au niveau 60, aucune page ne montre de DPS. Noter les statistiques d’une infobulle du jeu que DeltaSim ne reprend pas.

**Hors des fenêtres.** Sous un objet, la jauge est d’un seul tenant et le nombre finit au bord droit. Dans les sacs et la banque, les signes suivent la bonne pièce quand elle change de place. Un objet marqué se vend et s’utilise sans message d’action bloquée. Suivre un objectif, le déplacer, recharger l’interface, le masquer d’un clic droit.
