# Récompenses de quête et jets de butin

Une flèche marque la récompense à prendre et l’objet qui vaut un jet, sur les fenêtres du jeu. L’infobulle dit de combien. Rien ne s’ouvre tout seul. Pour qui le demande, une petite fenêtre compare aussi les récompenses à côté du donneur de quête, une autre l’objet mis aux dés. Un clic du joueur sur une carte coche cette récompense dans la fenêtre du jeu. Rien n’est accepté, terminé ni pris à sa place, et aucun jet n’est lancé. `tests/scenarios.py` interdit les fonctions correspondantes dans les sources, et le client simulé échoue si l’une d’elles est appelée.

![Trois pièces supérieures, et la meilleure](media/quete-27.png)

## La flèche sur les fenêtres du jeu

`Signs.lua` pose le signe des sacs (`Bags.lua`) sur l’image d’une récompense et d’un objet mis aux dés. Le même réglage les allume tous : **Réglages › Alertes › Flèches sur les objets**.

- **Un choix ne porte qu’une flèche**, sur la pièce à prendre. Deux pièces meilleures dont aucune ne se détache portent le signe ambre toutes les deux. Rien tant que la réponse n’est pas prête.
- **Une flèche bleue** marque ce qui n’est mieux que dans [une autre tenue](TENUES.md).
- **Un seul objet** porte le signe qu’il aurait dans les sacs. Ce qui est moins bien n’en porte pas.
- Les mêmes boutons servent à une quête proposée et à une quête à rendre (`QuestInfoFrame.rewardsFrame.RewardButtons`). La fenêtre d’un jet donne le numéro de son jet (`GroupLootFrame1` à `4`, `rollID`). Sans eux, aucun signe et aucune erreur.
- Les signes d’une quête partent en combat, celui d’un jet [reste](#pendant-un-combat). Tous partent quand la fenêtre se ferme : le jeu réemploie ses boutons.

## La fenêtre de quête

Elle s’ouvre d’elle-même avec **Réglages › Accompagne-moi**, `/dsim guide on` ou `/dsim quetes on`. `/dsim quetes` l’ouvre une fois, devant une quête.

La base de référence compte 1 239 quêtes qui donnent de l’équipement, dont 673 plusieurs pièces. Le choix est définitif.

- **Plusieurs objets au choix** : ils sont côte à côte, avec un conseil quand il est défendable.
- **Un seul objet**, au choix ou donné d’office : la fenêtre répond sur lui, « Mieux que tes gants », « Trop proche pour trancher » ou « Incertain, des gains et des pertes ». Elle ne conseille rien, puisqu’il n’y a pas de choix.
- **Dès l’offre de la quête**, avant de l’accepter, pour savoir si elle vaut le détour. La fenêtre s’appelle alors « Les récompenses de cette quête », elle montre le « Meilleur choix » et rappelle qu’il n’y a rien à choisir maintenant. « Quelle récompense choisir ? » et « À prendre » attendent le moment de la rendre.
- **Une potion, une monnaie ou de l’or** seuls n’ouvrent rien.
- **Un clic sur une carte choisit la récompense** : la même est cochée dans la fenêtre du jeu, et un clic là-bas se voit aussi sur la carte. Elle s’écrit « Choisie », et le bas de la fenêtre rappelle le dernier geste, « Terminer la quête », qui reste au joueur. Ce qui n’est qu’un conseil a la forme d’un ruban, ce qui se clique celle d’un bouton.
- **« Voir le détail »** ouvre la page de la pièce, avec les autres récompenses dans la liste « Butin ». Les deux fenêtres ne tiennent pas côte à côte : celle-ci s’écarte, et revient quand la page se ferme.
- **Si le jeu refusait** de terminer après un choix fait ici, DeltaSim le dirait une fois et laisserait cette fenêtre au joueur (`DeltaSimDB.questClick`). Personne ne l’a encore vu.
- Elle se place à droite de la fenêtre du jeu, ou du portrait que le client affiche parfois au même endroit, et reste où le joueur la déplace.

## Lecture du client

Les signatures viennent du code d’interface de Forever 1.60.1 (71542), famille *Mainline*. `tests/client_api.py` les vérifie.

| Appel | Usage |
| --- | --- |
| `QUEST_DETAIL`, `QUEST_COMPLETE` | Ouvrir. Une quête reçue d’un objet ou d’un lieu n’a pas de donneur, et n’ouvre rien. `QUEST_FINISHED`, `QUEST_PROGRESS` et `QUEST_GREETING` ferment |
| `C_QuestLog.ShouldShowQuestRewards` | À l’offre, ne pas révéler une récompense que le jeu cache |
| `GetQuestItemInfoLootType` | Écarter une monnaie parmi les choix |
| `GetQuestItemInfo`, `GetQuestItemLink` | Nom, quantité, identifiant, lien, et si ce personnage peut utiliser l’objet |
| `C_Item.GetItemInfo` | Prix au marchand |
| `QuestInfoItem_OnClick` | Le clic du jeu sur une récompense, avec son propre bouton. Seulement quand le joueur clique une carte, et tant que `QuestFrameRewardPanel` attend un choix |
| `QuestInfoFrame.itemChoice` | Celle qui est cochée |

Le client indique qu’une pièce est utilisable, type d’armure compris. « Armure à vérifier » ne s’affiche donc plus pour une récompense qu’il confirme.

## Décision

`DeltaSim.quests.decide(entrées)` est pure. Elle renvoie `status`, `pick`, `sell`, `trades` et `open`, le nombre de pièces non comparées.

| `status` | Règle |
| --- | --- |
| `only` | Une seule pièce utilisable dépasse la pièce portée |
| `best` | Avant 60 : une pièce fait au moins aussi bien que toutes les autres sur chaque statistique, dans le même emplacement, ou le bas de [sa barre](PROGRESSION.md#la-barre-du-verdict) dépasse le haut de toutes les autres. À 60 : le bas de son intervalle dépasse le haut de tous les autres |
| `several` | Plusieurs pièces supérieures sans ordre défendable |
| `lead` | À 60, la première est en tête mais les intervalles se touchent |
| `trade`, `flat` | Des compromis avant 60, aucun gain net à 60 |
| `later` | Un gain, à un niveau supérieur |
| `keep` | Rien de mieux aujourd’hui, mais une pièce le sera au niveau 60 ([dès le niveau 50](PROGRESSION.md#au-niveau-60-dès-le-niveau-50)) |
| `none` | Aucune amélioration. `sell` désigne le meilleur prix si toutes les pièces ont été lues et chiffrées |
| `unread`, `waiting` | Une pièce manque au catalogue, ou une lecture est en cours |

**Un autre rôle.** Avant le niveau 60, une pièce qui n’est pas un gain pour le rôle joué peut l’être pour un autre : le bâton de soigneur d’un Prêtre Ombre, la plaque d’un Guerrier Armes. Un choix ne se reprend pas : la fenêtre écrit alors « Pour soigner, regarde aussi … » à la place de sa dernière phrase, et `sell` reste vide. Le jet de butin, l’infobulle et la page d’une pièce le disent aussi, avec le nom du rôle : « Elle peut servir à ton rôle Protection. » Quand deux rôles font la même chose, aucun n’est nommé : « Elle peut servir pour soigner. » La règle est celle des pièces proposées (`R.other`, `Roles.lua`), et le rôle joué ne change pas.

Une pièce incertaine est toujours comptée à côté d’une pièce supérieure : elle peut valoir davantage que des gants sans défaut. DeltaSim ne tranche pas entre les deux.

## La fenêtre de butin

![Un jet, la réponse et les deux emplacements](media/jet-de-butin.png)

Chaque objet mis aux dés reçoit d’abord sa première réponse : 60 combats, ou 24 quand l’écart est net. L’objet affiché est ensuite prolongé en premier, puis les autres. Un jet passe avant une quête ouverte en même temps, car son temps est limité. Sans comparaison automatique, il reste 60 combats et le bouton **Affiner**.

## Pendant un combat

Un jet dure jusqu’à trois minutes (180 secondes dans un donjon, lu chez un joueur), et il commence souvent alors que le groupe se bat encore. Jusqu’à la 0.47, sa réponse n’arrivait qu’après.

- **Deux choses seulement** reçoivent leur première réponse en combat : la pièce sous la souris, puis celles qui sont aux dés (`pressing`, `skirmish`, `Auto.lua`). C’est la même qu’après le combat. Dans la bêta, ce qui manque à leur nombre se mesure aussi (`hushed`, `Beta.lua`).
- **2 ms par image.** Avant le niveau 60, une réponse prend une milliseconde environ, une fois. Au niveau 60, un tiers de seconde en général, deux au plus sur quatre personnages mesurés.
- **Le reste attend** : les sacs, les objectifs, les pages, la réponse plus précise, et ce que vaut chaque statistique avec Maj.
- **Aucune fenêtre ne s’ouvre.** La flèche est sur la fenêtre du jeu, le nombre dans son infobulle.
- **Rien du personnage n’est lu.** Le client peut cacher ses statistiques en combat : la réponse part de la fiche lue avant. Une arme changée au milieu du combat rend cette fiche fausse, et l’addon se tait jusqu’à la fin.
- `tests/melee.py` compare chaque réponse, mot pour mot, à celle d’après le combat.

## Quand 60 combats ne suffisent pas

L’écart reste trop près de sa marge, ou la pièce va à deux emplacements que ces combats ne départagent pas ([pourquoi](MOTEUR.md#longueur-des-séries)). Les deux fenêtres prolongent alors le calcul à 200, puis 600 combats.

- La réponse déjà affichée reste à l’écran, avec « Calcul prolongé… » en bas.
- Le calcul prolongé s’arrête quand la quête ou le jet se ferme, en combat, ou si l’équipement change.
- L’infobulle d’une ligne donne la marge de chaque emplacement.
- **Départager**, dans la fenêtre de quête, pousse à 1 000 combats et disparaît quand il n’apporterait plus rien.

La carte de niveau garde 60 combats, avec leur marge. `python tests/quests.py` et `python tests/rolls.py` contrôlent ces règles. La première rejoue une vraie scène : un Voleur, trois bijoux au choix, trois tirages.

## Limites

- La fenêtre de quête a été vue en jeu le 21 décembre 2026, avec un Voleur de niveau 60. Une récompense unique, la fenêtre de butin et les flèches sur les fenêtres du jeu n’ont pas été confirmées.
- Le journal de quêtes n’ouvre pas la fenêtre. L’infobulle y donne la comparaison de chaque objet.
- Devant un vrai choix, les objets donnés en plus ne sont pas dans la fenêtre.
- La base ne distingue pas les objets au choix des objets donnés ensemble. Seul le client le sait.
- Un addon qui remplace la fenêtre de quête peut changer l’endroit où la comparaison s’affiche. Un clic sur une carte ne coche alors rien : le choix se fait dans la fenêtre de cet addon.
