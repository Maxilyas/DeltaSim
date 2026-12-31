# Plusieurs tenues

Un Paladin frappe en solo, protège et soigne en donjon. La même hache est un gain pour l’une de ces tenues et rien pour les autres. `Wardrobe.lua` lit les tenues du **gestionnaire d’équipement du jeu** et répond pour chacune, d’une ligne.

![Une ligne par tenue](media/tenues.png)

## Ce que le joueur voit

- **Dans l’infobulle.** D’abord la réponse pour ce qu’il porte, avec sa barre et son DPS. Puis une ligne par autre tenue : son image, son nom, une flèche, un mot. Quatre au plus, les gains d’abord. Maj les montre toutes, avec l’image de la pièce remplacée et ce qui change le plus.
- **Dans les sacs, sur une récompense et sur un jet de butin.** Une flèche bleue : pas mieux pour ce qu’il porte, mieux dans une autre tenue.
- **Partout ailleurs**, le rôle suit la tenue portée.
- **Dans Réglages, Tes tenues** : à quoi sert chacune, et un clic pour corriger ou ignorer.

![À quoi sert chaque tenue](media/tenues-reglages.jpg)

Sans tenue enregistrée, ou avec la seule qu’il porte, rien ne change.

## Pourquoi un mot, et pas un nombre

Le DPS d’une tenue restée dans un sac demanderait ses propres combats, donc autant d’attente à chaque survol que de tenues. Un soigneur et la plupart des tanks n’ont de toute façon pas de DPS à comparer. Ces lignes viennent des statistiques, avec les mêmes seuils que [le verdict avant le niveau 60](CLASSES.md#les-poids-de-chaque-classe-avant-le-niveau-60) : « Incertain » et « À vérifier » restent des réponses. Le nombre arrive dès qu’il porte la tenue.

Une même réponse pour tous les rôles, « bon pour toi », a été écartée : elle mélange ce qui sert à tuer et ce qui sert à tenir.

## À quoi sert une tenue

`settle` retient, dans l’ordre :

1. **Le choix du joueur** (`state.outfits`), un rôle ou « Ignorer ». Il est oublié avec la tenue : le jeu redonne son numéro à une autre.
2. **Son nom**, en français ou en anglais : un rôle (« Vindicte », « Resto »), un côté (« Tank », « Soins », « DPS », « Solo »). Un nom qui dit deux choses ne dit rien.
3. **Ses pièces**, comparées entre toutes les tenues : ce que chaque rôle trouve dans l’une plutôt que dans l’autre. Il faut 3 points d’écart sur 100. Sinon, le côté qui trouve le moins dans les autres tenues l’emporte : un soigneur à bouclier n’est pas un tank.
4. **Ses talents**, faute de mieux. La page le dit : « À toi de le dire ».

Les pièces distinguent frapper, tenir et soigner. Elles ne distinguent pas deux façons de frapper, Armes et Fureur par exemple : seuls le nom ou le joueur le font.

**Une tenue où personne ne se bat n’a aucune ligne** et ne change aucun rôle : un soigneur qui pêche reste un soigneur. Elle se reconnaît, quel que soit son nom :

- à son nom : pêche, monture, ville, RP ;
- à un outil : une canne à pêche dans la main, d’après le genre que donne le client, ou la carotte d’un cavalier ;
- à sa faiblesse : moins de la moitié de ce que vaut une autre de ses tenues, pour chaque rôle. Seulement si toutes ses pièces sont connues.

La page des réglages dit pourquoi, et un clic sur un rôle la ramène.

**La tenue portée** est celle que le jeu dit complète. Remplacer une pièce ne la quitte pas : la dernière reste tant que la moitié de ses pièces est portée, ou qu’aucune autre n’est portée aux trois quarts. **Le dernier geste gagne** : choisir un rôle passe avant la tenue, puis changer de tenue efface ce choix. Reprendre ses points de talents pour un autre côté (tuer, tenir, soigner) l’efface aussi, et fait taire un modèle de talents suivi pour l’ancien (`respent`, `Roles.lua`).

**Une tenue laissée ne parle plus.** Quand il en porte moins de la moitié et que ses talents sont d’un autre côté, elle ne donne le rôle que si ce qu’il porte lui ressemble encore : le rôle des talents ne doit pas y gagner 20 % de plus que le sien (`suits`, `Wardrobe.lua`). Un tank qui améliore sa tenue pièce par pièce reste un tank. Vu le 30 décembre 2026 : un Prêtre aux talents de soin a soigné dix-huit combats, et tout lui répondait en Ombre.

**Un rôle choisi contre ses talents**, ou au niveau 60 un modèle suivi contre eux, reste son choix. La page Équipement le rappelle au-dessous des sacs, avec un bouton : « Suivre mes talents » (`astray`, `Tips.lua`).

## Une tenue date du jour où elle a été enregistrée

Le jeu ne la met pas à jour quand le joueur change une pièce. En montée de niveau, elle vieillit en quelques heures.

- **Un gain doit battre tout ce qu’il possède** (`useful`). Avant d’écrire « Mieux », chaque pièce de ses sacs et ce qu’il porte prennent la place de celle de la tenue, si elles la battent. S’il ne reste aucun emplacement à améliorer, la ligne dit « Tu as mieux » et le sac ne porte pas de flèche. Deux anneaux ont deux emplacements à remplir. Une arme n’est comparée qu’à une arme tenue pareil : l’épée à deux mains d’une autre tenue n’enlève rien à celle qui va avec un bouclier. La banque ne compte pas.
- **Quand la réenregistrer** (`W.stale`) : des pièces manquent, ou il en porte d’autres à leur place. Maj et la page des réglages le disent.

## Ce qui reste comparé à la pièce portée

- Un emplacement que la tenue laisse de côté : le jeu aussi y garde ce qui est porté.
- Une pièce vendue ou détruite.

Une pièce à suffixe que personne ne peut lire ne donne aucune ligne pour son emplacement.

## Une tenue rangée à la banque

Banque fermée, le jeu dit perdue chaque pièce qui s’y trouve : c’est ce qu’il a répondu en jeu, pour dix pièces d’une tenue de soin. DeltaSim retient donc, pour chaque tenue, ce qu’il y a vu banque ouverte (`state.banked`, sinon les pièces vues à la banque, `state.bankSeen`).

- La pièce reste celle de la tenue : l’infobulle dit « Déjà dedans », banque ouverte ou fermée, et la page des réglages compte « 10 pièces à la banque ».
- Personne n’est invité à réenregistrer la tenue : il perdrait ces pièces.
- La mémoire est relue à chaque ouverture. Ce qui n’y est plus est perdu pour de bon, et la mémoire d’une tenue effacée part avec elle.
- Tant que la banque n’a pas été ouverte une fois avec DeltaSim, rien ne distingue une pièce rangée d’une pièce vendue.

## Règles

- DeltaSim ne crée, ne change et n’équipe jamais une tenue.
- Aucun combat ne part pour une autre tenue (`under`, `B.quiet`) : [le moteur n’a qu’une source de hasard](ATELIER.md#doù-viennent-les-nombres-dune-liste).
- Rien n’est lu ni compté en combat. Les réponses déjà connues restent.
- Les sacs demandent une pièce par image. Dans le client simulé, avec trois tenues et 117 pièces dans les sacs, une réponse coûte 1,7 ms en moyenne et 19 ms au pire. Elle est ensuite gardée jusqu’à ce que les sacs ou la tenue changent.
- Le [diagnostic](DIAGNOSTIC.md) dit combien de tenues, leur rôle et leurs manques, jamais leur nom.

## Ce que le client doit répondre

Lu dans le code de l’interface du client, puis confirmé en jeu par le diagnostic d’un joueur pour deux tenues, dont une à la banque. `tests/outfits.py` en imite les réponses.

- `C_EquipmentSet.GetEquipmentSetIDs`, `GetEquipmentSetInfo`, `GetItemIDs`, `GetItemLocations`, `GetIgnoredSlots`, dix tenues au plus.
- Un lieu est un nombre : 0 vide, 1 laissé de côté, -1 perdu ou dans une banque fermée, sinon `0x100000` pour le personnage, `0x200000` pour un sac, `0x400000` pour la banque, puis le sac et la place.
- `EQUIPMENT_SETS_CHANGED` et `EQUIPMENT_SWAP_FINISHED`.

L’onglet de ces tenues marche sur Forever, vu en jeu par l’auteur. Le code du client le grise tant que le joueur n’a aucune tenue et que le jeu ne lui ouvre pas la recherche de donjon (`C_LFGInfo.CanPlayerUseLFD`) : le niveau où il s’ouvre reste à relever. Avant, l’addon n’affiche aucune ligne de plus, et la page des réglages dit qu’aucune tenue n’est enregistrée.
