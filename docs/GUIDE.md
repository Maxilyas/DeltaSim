# DeltaSim 0.49.0 • Guide de jeu

[Accueil](../README.md) · [Précision](../VALIDATION.md) · [Contribuer](../CONTRIBUTING.md) · [English](GUIDE.en.md)

DeltaSim répond à une question : **cette pièce améliore-t-elle mon personnage ?** Il accompagne les neuf classes du niveau 1 au niveau 60. Les rôles qui font des dégâts ont en plus un combat simulé au niveau 60 : [ta classe et ton rôle](#ta-classe-et-ton-rôle). Il ne modifie jamais ton personnage : rien n’est équipé, acheté, appris ni jeté aux dés à ta place.

## Installer

1. Ferme WoW.
2. Installe DeltaSim avec l’application CurseForge ([sa fiche](https://www.curseforge.com/wow/addons/deltasim)), ou décompresse le [ZIP](https://github.com/Maxilyas/DeltaSim/releases) dans `Interface/AddOns`. Vérifie le chemin `Interface/AddOns/DeltaSim/DeltaSim.toc`.
3. Lance WoW, connecte ton personnage et tape **`/dsim`** hors combat.

Après une mise à jour, redémarre le jeu entièrement : `/reload` ne charge pas les nouvelles images. Tes réglages, tes tenues et tes favoris sont gardés.

## Sans ouvrir la fenêtre

![L’infobulle d’un objet](media/infobulles.png)

| Où | Ce que DeltaSim ajoute |
| --- | --- |
| Au survol d’un objet | Une flèche, « Mieux » ou « Moins bien », le DPS gagné ou perdu, et la barre. **Maj** montre le reste en images : la marge, ce que tu gagnes à gauche et ce que tu perds à droite, ce que vaut chacune quand elles se contredisent, « +3 Force (+0,4 DPS) », ce que ça fait à tes techniques, l’enchantement utilisé, les bonus d’ensemble et les limites. L’infobulle est la même dans tes sacs et dans la fenêtre de DeltaSim |
| Dans tes sacs et ta banque | Une flèche verte sur ce qui est mieux, une bleue sur ce qui améliore [une autre de tes tenues](#plusieurs-tenues), un signe ambre sur ce qui mérite un regard. Aussi dans les sacs de Bagnon, BetterBags ou ElvUI |
| Sur les récompenses d’une quête | La même flèche, sur celle à prendre, quand tu acceptes la quête comme quand tu la rends |
| Sur un jet de butin | La même flèche, sur l’objet mis aux dés |
| En combat | Une pièce aux dés ou sous la souris a sa réponse. Tout le reste attend la fin du combat |
| À l’entrée d’un donjon | Une ligne dans le chat : ce qu’il peut encore améliorer |

**Pour quel rôle ?** Une petite ligne grise le dit sous les premières infobulles, puis chaque fois que ton rôle change : « Rôle : Vindicte ». Maj le dit toujours, avec d’où il vient. Tant que tes talents ne nomment aucun rôle, c’est le plus courant de ta classe, « par défaut » : si tu soignes ou si tu protèges, choisis le tien en bas de la fenêtre, sinon les réponses sont pour quelqu’un d’autre. Un Voleur et un Chasseur n’ont qu’un rôle : rien n’est écrit.

![La même infobulle avec Maj : ce qui change, et ce que ça fait à tes dégâts](media/infobulles-detail.png)

Deux lignes te suffisent ? Tu n’as rien à régler. Tu en veux plus sans appuyer sur Maj : **Réglages**, **Affichage**, **Longueur des infobulles**.

### Plusieurs tenues

![Une ligne par tenue : dégâts, tank, soins](media/tenues.png)

Tu frappes en solo, et tu protèges ou tu soignes en donjon ? Enregistre une tenue pour chaque rôle dans la fenêtre du personnage, avec le gestionnaire d’équipement du jeu. Chaque infobulle y répond d’une ligne : la pièce est comparée à celle de cette tenue, même si elle dort dans un sac.

- **La barre et le DPS sont pour ce que tu portes.** Les autres tenues ont une flèche et un mot. Maj dit à la place de quoi, et ce qui change.
- **Change de tenue** dans le jeu, et tout DeltaSim change de rôle avec toi.
- **La flèche bleue** d’un sac veut dire : pas mieux pour ce que tu portes, mais mieux dans une autre tenue. Ne la vends pas.
- **Rien à régler** : une tenue enregistrée, renommée ou supprimée dans le jeu l’est aussi ici. Son rôle est deviné avec son nom (« Tank », « Soins », « Vindicte »), sinon avec ses pièces.
- **« Tu as mieux »** : la pièce bat celle de cette tenue, mais tu en portes ou tu en transportes une meilleure pour ce rôle. Le jeu ne met pas tes tenues à jour : **Tes tenues** dit quand en réenregistrer une.
- **Une tenue de pêche, de monture ou de ville est ignorée**, même sans nom qui le dise.
- **Une erreur ?** **Réglages**, **Tes tenues** : un clic corrige un rôle, ignore une tenue ou la ramène.

### Être accompagné

**Réglages**, **Accompagne-moi**, ou `/dsim guide on`. Trois fenêtres s’ouvrent alors d’elles-mêmes, et chacune peut être choisie seule :

- **Quêtes** : les objets au choix, comparés côte à côte, ou le seul objet comparé au tien. Un clic sur une carte la choisit dans la fenêtre du jeu, et tu termines la quête toi-même.
- **Butin** : l’objet, ta pièce, la réponse et le temps restant. Le jet se fait avec les boutons du jeu.
- **Niveaux** : une petite carte, avec quoi mettre, quoi placer, quoi apprendre, l’huile, la pierre ou le poison de ton arme, la quête de ta classe et le nouveau donjon à ta portée.

Sans elles, rien n’est perdu : `/dsim quetes` ouvre les récompenses devant une quête, et un bouton « Niveau 27 : du nouveau » attend en haut de la page Équipement.

## Lire une réponse

![Une pièce comparée à celle portée](media/equipement.jpg)

| Signe | Mot | Ce que cela veut dire |
| --- | --- | --- |
| Flèche verte | C’est mieux | Le gain dépasse sa marge d’erreur |
| Petite image et sa flèche, sur une pièce portée | Tu as mieux | Cette autre pièce, dans tes sacs ou ta banque, vaut mieux que celle que tu portes. Le survol dit son nom et le gain |
| Flèche rouge | Moins bien | La perte dépasse sa marge d’erreur |
| « = » ambre | Trop proche, Pareil | L’écart est plus petit que la marge. Les deux se valent, ou il faut plus de combats |
| « ? » ambre | Lis son effet, À vérifier | Un effet de la pièce n’est pas compté : lis-le, et à toi de juger. « Lis l’effet de la tienne » quand c’est ta pièce qui en a un |
| « ± » ambre | Compromis · -10 Endurance | Le nombre est sûr, et il a un prix : les mots disent ce qui pèse le plus de l’autre côté. À toi de choisir |
| « ± » ambre | Incertain | La pièce gagne d’un côté et perd de l’autre, et rien ne l’emporte clairement |
| Trois points | Plus tard, Calcul en cours | Niveau trop bas, ou réponse pas encore prête |

Le milieu de la barre est ta pièce. La partie vive montre l’écart, la partie pâle sa marge.

- **Surtout** nomme les techniques qui portent l’écart.
- **Au moins** signale un effet de la pièce qui n’est pas compté : le vrai gain ne peut qu’être plus grand.
- Le petit **?** explique d’où vient le nombre : combien de combats, lesquels, quelle marge, et l’écart mesuré avec WoWSims.

**Partager.** Le petit bouton à côté du « ? » écrit la réponse dans ta ligne de discussion, avec le lien de la pièce : « … au lieu de … : +31 DPS pour moi en raid, à 4 près ». Tu l’envoies avec Entrée, ou tu l’effaces. DeltaSim n’envoie jamais rien lui-même. **Maj + clic** sur le nombre fait pareil. Une tenue de l’Atelier et un vrai combat se partagent aussi.

**À enchantement égal.** La pièce essayée reçoit l’enchantement de celle que tu portes, ou aucun si la tienne n’en a pas. S’il ne va pas dessus, elle est comparée sans, et la page le dit.

## Avant le niveau 60

![Un Voleur de niveau 27](media/niveau-27.jpg)

Dès le niveau 10, chaque pièce a [son DPS à ton niveau](#un-dps-à-ton-niveau-en-bêta). Un tank y lit [combien de temps il tiendrait](#combien-de-temps-tu-tiendrais), un soigneur [combien de vie il rendrait](#combien-de-vie-tu-rendrais). Avant, DeltaSim compare les statistiques des deux pièces, avec la même barre.

- **La barre répond d’un coup d’œil** : vert, c’est mieux ; rouge, c’est moins bien ; ambre, c’est incertain. Sa partie sombre montre la marge. Sans DPS, à droite se lit l’écart qui pèse le plus.

![La barre : moins bien, mieux, incertain](media/barre-38.png)

- Une réponse incertaine range ses écarts en **Pour tuer** et **Pour tenir** : à toi de choisir.
- Une arme d’un autre type est signalée, avec ta compétence dans ce type. Une arme que tu n’as pas appris à manier est nommée comme telle. Si elle vaut vraiment le détour, la page de l’emplacement la montre avec « À apprendre », chez un maître d’armes.
- **Dès le niveau 50**, certaines pièces portent aussi une réponse pour plus tard : « Garde cette pièce pour le niveau 60 ». Ce calcul suppose le niveau 60, ton équipement actuel et les talents de ta destination.

### Un DPS à ton niveau, en bêta

Les neuf classes ont un DPS dès le niveau 10, dans chaque rôle qui fait des dégâts. Seul un Druide Chat attend le niveau 20, où il apprend sa forme. Il n’y a rien à allumer : chaque pièce dit combien de DPS elle t’ajoute ou te retire, et ton total se lit en bas de la fenêtre.

![Moins bien, mieux, compromis, en DPS](media/beta-infobulles.png)

- **Le combat** : toi, seul contre une créature de ton niveau, une vingtaine de secondes, avec tes pièces, tes talents et les rangs que tu as appris. Au corps à corps, elle te fait face.
- **La réponse compte aussi ce qui t’aide à tenir** : une pièce qui gagne un peu de DPS et perd beaucoup d’Endurance est un compromis, « Compromis · -11 Endurance » : à toi de choisir.
- **C’est une estimation**, celle d’un combat joué seul, sans temps mort. De vrais joueurs ont été rejoués : la moitié d’entre eux fait entre 0,8 et 1,1 fois ce nombre en Paladin, 0,7 et 0,9 fois en Chasseur, en Guerrier et en Voleur, 0,6 et 0,9 fois dans les autres classes ([ce qui a été vérifié](AVANT-60.md#ce-qui-le-prouve)).
- **Et toi ?** Page Combat, **Mes vrais combats** : ton DPS, l’estimation, et une barre verte pour la moitié du milieu des vrais joueurs de ta classe. Au bout d’une minute de combats, une phrase te situe parmi eux. Le carnet les additionne.
- **Pour l’éteindre** : Réglages, **Mon combat**. Les statistiques reprennent alors leur place.

![Ton DPS, l’estimation, et les vrais joueurs de ta classe](media/vrais-joueurs.jpg)

#### Combien de temps tu tiendrais

Un Guerrier ou un Paladin Protection et un Druide Ours lisent « ≈ +4 % survie » dès le niveau 10 : sans soins, dans un donjon de ton niveau, tu resterais debout 4 % plus longtemps avec cette pièce. Même barre, même bêta.

- **Tu montes seul ?** La réponse vaut aussi pour toi : la marge le compte. Et l’arme, la Force, tout ce qui t’aide à tuer reste dans la réponse. Une arme qui frappe plus fort et tient moins est un compromis : à toi de choisir.
- **« Incertain » entre la vie et l’armure** veut souvent dire que ça dépend de ton soigneur : plus il te soigne, plus l’armure compte. Maj le dit.
- **Tu veux frapper plus fort en restant tank ?** **Réglages**, **Mon combat**, puis **Ton but** : **Dégâts**. Chaque pièce porte alors ton DPS de tank, contre deux élites d’un donjon de ton niveau. Avec Maj, tu lis aussi ce qu’elle change à ta survie.

#### Combien de vie tu rendrais

Un Prêtre Discipline ou Sacré, un Paladin Sacré, un Chaman et un Druide Restauration lisent « ≈ +3,4 % de soins » dès le niveau 10 : sur le même donjon, sans une pause de plus, tes soins rendraient 3,4 % de vie en plus avec cette pièce. Même barre, même bêta, aucun DPS.

- **« Incertain » entre les soins et la mana** : la pièce t’aide quand ton groupe est en danger et te coûte des pauses, ou l’inverse. Maj dit lequel. Si tu bois souvent, garde l’Esprit et la mana ; si quelqu’un meurt, prends les soins.
- **L’Intelligence vaut moins qu’on ne croit** avant le niveau 60 : un demi-point de soin, environ. Elle remplit ta barre une fois, quand l’Esprit la remplit tout le donjon.

Page Combat, ou Rôle selon ta classe, **Ma progression** montre niveau après niveau le niveau moyen de tes pièces, celui de ta fiche de personnage, et ce que tu as trouvé à chaque étape. C’est un repère, pas une note.

Dans l’Atelier, salle **Talents**, choisis **où tu veux arriver**. Les arbres montrent les prochains points, dans un ordre proposé, et la carte de niveau les rappelle. Dès le niveau 10, chaque talent où un point peut aller dit ce que ce point ajoute à ton DPS.

## Ta classe et ton rôle

![La page Rôle d’un Druide de niveau 27](media/role.jpg)

Au niveau 60, DeltaSim simule les combats des neuf classes, dans tous leurs rôles.

![Un Guerrier qui tient, un Prêtre qui soigne : la même infobulle, leur propre mesure](media/tenir-soigner.png)

**Un Guerrier ou un Paladin Protection, un Druide Ours** de niveau 60 lit s’il tiendrait mieux : « +4 % survie » veut dire que sans soins, avec cette pièce, il resterait debout 4 % plus longtemps. Une pièce meilleure qui coûte cher ailleurs le dit : « Mais -12 % de menace ». Avec Maj, il lit ce qu’elle change à sa menace (TPS, la menace par seconde) et à son DPS. Tu veux d’abord tenir l’ennemi, ou frapper plus fort en restant tank ? **Réglages**, **Mon combat**, puis **Ton but** : c’est cette mesure qui juge alors chaque pièce. Seul devant une créature, ce sont tes dégâts.

**Un Prêtre Discipline ou Sacré, un Paladin Sacré, un Chaman ou un Druide Restauration** de niveau 60 lisent des HPS : les soins par seconde que leur mana peut tenir jusqu’à la fin du combat. La durée décide donc de ce que vaut la mana : choisis ton combat en bas de la page **Combat**. En quinze secondes, seule la force compte ; en trois minutes, l’Intelligence, l’Esprit et la mana pèsent autant que les soins. Un clic sur **Atelier**, puis **Adversaire**, dit si tu soignes une personne ou un groupe de cinq. Un Chaman y choisit aussi son totem d’eau, un Druide à qui va son Innervation. C’est ce que tu peux soigner, pas ce qu’affichera un compteur : l’addon ne sait pas qui sera blessé. Pour un Druide, aucun simulateur ne sert de référence : ses combats sont vérifiés sur ceux de [58 vrais Druides](DRUIDE.md#ses-soins-à-côté-de-vrais-raids).

Un Druide qui tient et qui frappe a souvent les mêmes talents en ours et en chat : clique alors sur **Ours** dans les réglages, ou porte une tenue enregistrée dont le nom le dit.

Tant que ton rôle n’a pas de combat à ton niveau, une page **Rôle** prend la place de **Combat**. Un Druide peut être un chat, un ours, un lanceur de sorts ou un soigneur, un Paladin peut tuer, soigner ou tenir, et chacun regarde d’autres statistiques.

- **Ton rôle** suit la destination de tes talents, sinon les talents que tu as appris. Clique sur un autre rôle pour choisir toi-même, sur cette page ou dans la barre du bas. Au niveau 60, si ton rôle a ses combats, un clic sur son nom dans la barre ouvre le choix. Dans les réglages, **Auto** revient à tes talents.
- **En vert et en rouge**, ce qui compte pour ton rôle. En gris, ce qui ne compte pas.
- **« À savoir »** dit ce qu’aucune statistique n’écrit : l’arme lente ou rapide, ce qui change à un niveau. Avant le niveau 60, un Voleur et un Chasseur lisent la même chose sur la page Combat. Un Chasseur y voit aussi s’il lui manque un carquois, ou de meilleures munitions chez les marchands.
- **Au niveau 60, avec des points**, la page dit où tu en es du plafond : « 7 / 8 % » à côté du toucher. Au-delà, un point de plus vaut moins, ou rien.
- **Une réponse incertaine** range ses écarts en **Pour tuer**, **Pour tenir** et **Pour soigner**.
- **Un bonus d’ensemble** fait de statistiques est compté avec elles. **Un effet spécial** ne l’est pas : quand il peut changer la réponse, la pièce est « à vérifier ».
- **L’Atelier** garde les salles **Pièces** et **Talents**.

**Des points au niveau 60.** WoWSims publie le poids de chaque statistique pour certains rôles : le Guerrier Protection, tous ceux du Prêtre, le Druide Équilibre, Chat et Ours. DeltaSim s’en sert pour résumer une pièce en un nombre. Sous un point d’écart, il ne tranche pas. **Réglages**, puis **Calcul**, permet de revenir aux statistiques. Les autres rôles n’ont pas de poids publié : ils gardent les statistiques.

## La fenêtre

Tape `/dsim`, ou clique sur le petit bouton DeltaSim de la fenêtre du personnage. DeltaSim s’accroche à côté, et les emplacements du jeu deviennent cliquables. Quand ton rôle a un DPS, celui de ta tenue est aussi écrit sous ton niveau, sur la fiche du personnage : un clic ouvre DeltaSim. En bas à gauche de la même fiche, à tout niveau, ton **GearScore**, que certains groupes demandent : il ne compte que le niveau d’objet, la rareté et la place, et DeltaSim ne s’en sert jamais pour te répondre. **Réglages**, **Alertes** le coupe.

### Essayer une pièce, puis revenir à la tienne

![Une pièce à l’essai : la barre du bas devient dorée](media/essai.jpg)

1. Clique sur un emplacement, dans la rangée du haut ou sur ton personnage. **Ta pièce** est à gauche, à zéro. Les autres sont plus haut quand elles rapportent plus.
2. Clique sur une pièce, puis sur **Essayer**. Elle est sur ton personnage d’essai. Rien n’est équipé en jeu.
3. La barre du bas devient dorée : ton nouveau total, l’écart avec ta vraie tenue, et une image par essai. Essaie d’autres pièces, elles s’ajoutent.
4. **Reprendre ma tenue** retire tout. Un clic sur une image, ou un clic droit sur l’emplacement, ne remet que cette pièce-là.

**Une pièce de tes sacs ?** Glisse-la sur la fenêtre : DeltaSim dit ce qu’elle vaut. Elle ne quitte pas ton sac. Dans l’Atelier, salle **Pièces**, elle est aussitôt mise à l’essai.

### Équipement

![Tout ce qui peut aller sur les épaules](media/emplacement.jpg)

La rangée du haut montre chaque pièce que tu portes et, dessous, ce que tu peux y gagner avec ce que tu possèdes ou ce qui est à ta portée. Clique sur l’une d’elles pour voir tout ce qui peut la remplacer : à droite le plus dur à obtenir, en haut le plus gros gain. **Toutes les pièces** ouvre la liste complète.

En dessous, ce que tu possèdes de mieux, dans tes sacs, ton butin récent et ta banque ouverte.

**Avec ce que tu portes déjà.** Au niveau 60, DeltaSim dit aussi ce que tu peux gagner avec ce que tu as déjà : d’autres poisons que ceux posés sur tes lames, tes deux armes échangées de main, le meilleur enchantement de chaque pièce qui n’en a pas, avec son gain et son prix, un point de talent oublié. Un gain n’est annoncé qu’une fois plus grand que sa marge. Avant le niveau 60, c’est l’huile, la pierre ou le poison qui manque sur ton arme : +16 dégâts des sorts au niveau 30, souvent plus qu’une nouvelle pièce. Avec **Mon DPS (bêta)**, chacun dit combien de DPS il rapporte, et DeltaSim te prévient quand tes deux armes sont dans la mauvaise main, ou quand un meilleur rang d’une technique t’attend chez l’entraîneur, avec ce qu’il rapporte.

Plusieurs pièces sont mieux ? Leurs gains ne s’additionnent pas toujours. **Et si je les mets ensemble ?** cherche la meilleure tenue parmi tout ce que tu possèdes.

### Objectifs

![Où trouver mieux](media/objectifs.jpg)

Les lieux vont du plus facile au plus dur, selon ce que tu as déjà vaincu. Le lieu conseillé est le plus facile qui donne l’essentiel du gain. Il montre ses deux meilleures pièces et le gain de toutes ses pièces portées ensemble. **Suivre** le garde affiché sous la mini-carte.

**Ma tenue idéale** cherche la meilleure tenue de ton personnage parmi tout ce qui existe. Garde-la comme but : la carte compte les pièces déjà obtenues.

### Combat

![Le même personnage dans trois combats](media/combat.jpg)

*Pour les rôles qui ont un combat simulé. Les autres trouvent ici leur [rôle](#ta-classe-et-ton-rôle).*

Tes dégâts par technique, le même personnage en solo, en donjon et en raid, et ce que vaut chaque statistique. Quand ton mana est presque vide avant la fin, la page dit vers quel moment : quelques points de mana comptent alors autant que des dégâts. **Mes vrais combats** compare ce que tu fais en jeu à ce que ta tenue permet, avec les améliorations que tu avais vraiment sur toi.

**À tous les niveaux et pour tous les rôles**, le même bouton montre ton vrai DPS, lu dans le compteur du jeu : chaque technique, combien de fois elle a servi, et combien elle a fait par coup. Un soigneur y lit ses soins, sort par sort, et ce qu’il lui restait de mana. Au niveau 60, un clic met à côté ce que sa mana permettait : ce n’est pas une note, personne n’a toujours quelqu’un à soigner ([ce que ça dit, et ce que ça ne dit pas](CARNET.md#le-combat-dun-soigneur)).

![Ton vrai DPS, technique par technique](media/vrais-combats.jpg)

![Les vrais soins d’un Druide sur un boss de raid, à côté de ce que sa mana permettait](media/vrais-soins.jpg)

**Le carnet de combats** est éteint au départ. Allume-le pour garder tous tes combats dans tes propres fichiers, puis **Copier mes mesures** si tu veux aider la bêta ([ce qu’il garde](CARNET.md#ce-qui-est-gardé)) : tes combats depuis ta dernière connexion, ou **Tout**. Tes derniers combats, eux, partent avec le texte de **Réglages**, **Un souci ?**, sans rien allumer. Aucun nom n’y est écrit, et rien ne part tout seul. Il montre aussi ce que donne chacune de tes armes, et ton DPS ou tes soins niveau après niveau, dans **Ma progression** :

![Ton vrai DPS, niveau après niveau](media/vrai-dps.jpg)

![Ce que chaque changement de tenue a apporté](media/progression.jpg)

**Ma progression** raconte ton chemin depuis le niveau 60 : une marche par tenue portée, et ce que chacune t’a apporté. Survole une marche pour la lire, clique pour voir les pièces. Tes anciennes tenues combattent à nouveau, avec le même calcul, la même préparation et le combat choisi en bas : seul ton équipement fait monter la courbe. DeltaSim note une tenue quand son total est calculé, une par heure au plus.

### Atelier

![L’Atelier](media/atelier-pieces.jpg)

Mets ce que tu veux sur ton personnage d’essai. Chaque ligne montre ce qu’elle rapporte avant même que tu cliques.

| Salle | Pour |
| --- | --- |
| **Pièces** | N’importe quel objet du jeu, son enchantement, son suffixe, ses poisons et ses pierres. **Tout le personnage** classe tes enchantements par gain ou par or. Les poisons se comparent par paire, une main avec l’autre |
| **Talents** | Les trois arbres, avec la valeur de chaque talent. **Mes meilleurs talents** dit quels points déplacer pour ta tenue et ton combat. Les spécialisations connues, ou un code WoWSims |
| **Préparation** | Les améliorations de ton groupe, tes potions, les affaiblissements de l’ennemi. **Comme en ce moment** lit ce que tu as sur toi |
| **Adversaire** | Une cible ou un lieu en image, la durée, le niveau, l’armure, le nombre de cibles, et tes habitudes de jeu. **Régler ma façon de jouer** trouve celles qui rapportent le plus |
| **Tenues** | Comparer des tenues entières et ce que rapporte chaque pièce, lire celle d’un autre joueur, chercher la meilleure, comparer les pièces de ton choix, puis les talents qui lui vont, importer et exporter |

**Revenir en arrière** défait le dernier changement, jusqu’à vingt fois. La croix d’un essai n’annule que lui. Dans **Pièces**, ta pièce reste toujours au-dessus de la liste : un clic la remet.

**Avant de chercher tes meilleurs talents**, choisis ton combat : un talent marqué « = » ne rapporte rien dans celui-ci, mais il peut servir ailleurs. Clique dessus pour le garder. La réponse nomme les points que tu perds. **Garder l’utilitaire**, quand il reste un gain, n’en perd aucun.

![Les points à déplacer, et ce qu’ils rapportent](media/meilleurs-talents.jpg)

![Ce que la tenue d’un autre donnerait sur toi](media/tenue-d-un-autre.jpg)

![Tes bijoux, deux par deux, du meilleur au moins bon](media/combinaisons.jpg)

**Quels bijoux ensemble ?** Dans **Tenues**, ouvre **Combinaisons**. Coche les pièces que tu veux départager, celles que tu as et celles dont tu rêves : bijoux, anneaux, armes, ce que tu veux. DeltaSim joue toutes les façons de les porter et les classe. Tu choisis 1 000 ou 5 000 combats pour les premières. Quand deux lignes portent le même numéro, elles se valent : prends celle qui te plaît. Au niveau 60 seulement.

**La tenue d’un autre joueur.** Cible un joueur de ta classe, à côté de toi, et clique sur **Lire sa tenue** dans la salle **Tenues**. Tu vois ce qu’elle donnerait sur toi, avec tes talents, puis ce que chaque pièce changerait. Clique sur une pièce pour l’essayer seule. **Garder** enregistre la tenue, sinon elle est oubliée quand tu quittes le jeu. La fenêtre d’inspection du jeu porte aussi un petit bouton DeltaSim. L’autre joueur ne reçoit rien.

### Réglages

Alertes, combat, affichage, calcul. La visite guidée peut être revue, et les fenêtres agrandies jusqu’à 130 %. DeltaSim suit la langue du jeu, français ou anglais. **Affichage**, **Langue** permet d’en choisir une autre, au `/reload` suivant.

## Solo, donjon, raid

Ce choix, en bas de la fenêtre, règle la durée du combat et la cible. Une pièce peut être meilleure en raid et moins bonne en solo : le toucher compte davantage contre un boss, et un bijou à utiliser pèse plus lourd dans un combat court.

| Choix | Combat simulé |
| --- | --- |
| Solo | Un monstre de ton niveau, seul et de face, une quinzaine de secondes |
| Donjon | Un boss de niveau 62, environ 45 secondes |
| Raid | Un boss de niveau 63, 3 minutes |
| Autre | Tes propres réglages, faits dans **Adversaire** |

**Ton DPS en raid est un sommet.** Il suppose toutes les améliorations du groupe et aucun temps mort. De vrais joueurs ont été rejoués : la moitié d’entre eux fait entre 0,5 et 0,8 fois ce nombre, et DeltaSim écrit à côté ce que cela donne avec ton équipement. Faire moins que lui est normal. Pour choisir une pièce, c’est l’écart entre les deux qui compte. Sur Ancient of Decay et Chillhowl, **Mes vrais combats** te place parmi eux ([ce qui a été vérifié](MOTEUR.md#de-vrais-raids)).

**Peut-on s’y fier ?** Les règles de combat sont vérifiées contre WoWSims, le simulateur de référence de la communauté : quelques dixièmes de pour cent d’écart en moyenne selon la classe, détaillés dans [VALIDATION.md](../VALIDATION.md). La simulation suppose un joueur qui enchaîne bien ses techniques, toujours au contact, sans déplacement ni mort. Le DPS affiché est donc un maximum raisonnable. L’**écart** entre deux pièces, lui, est ce que DeltaSim mesure le mieux : les deux tenues jouent le même combat.

Ce qu’un DPS ne compte pas : ta survie et tes soins, qui ont [leur propre mesure](#ta-classe-et-ton-rôle), les déplacements, les changements d’arme, et quelques effets rares signalés sur chaque pièce concernée.

## Sources, noms et prix

- Un objet, une quête, un enchantement, un ensemble, un boss, une faction : leur nom vient du jeu, dans ta langue. Un nom anglais apparaît le temps que le client réponde, et reste s’il ne connaît pas la créature.
- Les lieux viennent de la base de WoWSims Forever. Un objet sans source connue n’est pas proposé sur la carte.
- Le prix d’un enchantement ou d’une pièce demande Auctionator et des cotations récentes. Sans prix, rien n’est inventé. Avec lui, les pièces que d’autres joueurs vendent entrent dans la carte, dans ton budget.
- **À l’hôtel des ventes**, une case sous la liste du jeu, « Seulement ce qui m’améliore », cache tout le reste. Une flèche se pose devant le prix, et le nombre au bout de la ligne dit ce que tu y gagnes, en DPS, en soins ou en survie selon ton rôle. Le plus grand gain est en haut ; un clic sur la colonne du prix revient à l’ordre du jeu. Tu cherches et tu achètes comme avant.
- Avant le niveau 60, l’hôtel des ventes est toujours sur la carte : quel suffixe chercher sur une pièce verte, emplacement par emplacement, comme « … du Tigre ». Personne ne sait ce qui y est en vente aujourd’hui : ce n’est jamais « Commence ici ».
- Seul le contenu sorti est proposé. **Réglages**, puis **Mon combat**, permet de voir la suite.

## Mode EP

Pour le Chasseur, le Paladin Vindicte, le Guerrier et le Chaman Élémentaire ou Amélioration, **Réglages**, puis **Calcul**, propose une comparaison par points : chaque statistique est multipliée par un poids publié par WoWSims. Le résultat est immédiat et ne simule aucun combat. Le mode DPS reste conseillé.

## Commandes

| Commande | Effet |
| --- | --- |
| `/dsim` | Ouvrir ou fermer la fenêtre |
| `/dsim objectifs`, `combat`, `atelier`, `talents`, `preparation`, `boss`, `tenue`, `reglages` | Aller directement à une page ou à une salle |
| `/dsim bilan`, `progression` | Tes vrais combats et leur carnet, ton chemin |
| `/dsim sacs`, `banque`, `butin` | Ouvrir la liste correspondante |
| `/dsim butin` suivi d’un lien | Comparer un objet que tu n’as pas |
| `/dsim verdict` suivi d’un lien | Écrire la comparaison complète dans ton chat, pour toi seul |
| `/dsim contexte solo`, `donjon`, `raid`, `perso` | Changer le combat simulé |
| `/dsim oublis`, `on`, `off`, `tout` | Revoir la carte de niveau et les pièces oubliées, la régler, reprendre ce que tu avais écarté |
| `/dsim quetes`, `on`, `off` | Rouvrir la comparaison des récompenses, la régler |
| `/dsim favori` suivi d’un lien | Suivre une pièce, ou ne plus la suivre |
| `/dsim role`, `role` suivi d’un nom, `role auto` | Voir ton rôle, le choisir, suivre tes talents (Guerrier, Paladin, Mage, Démoniste, Prêtre, Chaman, Druide) |
| `/dsim points`, `stats` | Comparer par points ou par statistiques au niveau 60 (les mêmes classes) |
| `/dsim auto` | Activer ou couper les comparaisons automatiques |
| `/dsim perf` | Mémoire et temps de calcul utilisés |
| `/dsim diagnostic` | Un texte à copier, quand quelque chose ne va pas ou pour aider : ce que le jeu répond à DeltaSim, et tes derniers combats |

## Si quelque chose ne va pas

- **« Il manque une information »** : la page dit laquelle. Le plus souvent, les talents n’ont pas pu être lus. Choisis une spécialisation dans l’Atelier, ou colle un code WoWSims.
- **Les images par seconde baissent pendant un calcul** : Réglages, Calcul, Vitesse **Douce**. En combat, seules les pièces aux dés et celle sous la souris sont calculées.
- **Une réponse reste « Trop proche »** : ouvre la pièce et clique sur **Affiner**. Si l’écart reste plus petit que sa marge, les deux pièces se valent pour ce combat.
- **La fenêtre ne s’accroche pas** : elle s’ouvre seule quand l’écran est trop étroit, qu’une quête, un marchand ou la banque est ouvert, ou que ton personnage montre une autre page que l’équipement.
- **Un message d’erreur, ou un conseil qui te paraît faux** : **Réglages**, puis **Un souci ?**. La page dit ce que le jeu ne donne pas à DeltaSim. **Sélectionner**, puis Ctrl+C, copie un texte qui le dit aussi, avec tes derniers combats. Colle-le dans les [demandes GitHub](https://github.com/Maxilyas/DeltaSim/issues), avec une phrase : ce que tu faisais, ce que tu attendais. Aucun nom n’y est écrit. `/console scriptErrors 1` affiche le texte des erreurs.
