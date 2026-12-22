# DeltaSim 0.23.1 • WoW Forever

[Accueil](../README.md) · [Rapport des simulations](../VALIDATION.md) · [Contribuer](../CONTRIBUTING.md)

DeltaSim répond à une question : **cette pièce améliore-t-elle mon personnage maintenant ?** Survole un objet dans tes sacs, à la banque ouverte ou sur un butin. Il n’est pas nécessaire d’ouvrir la fenêtre. Pour le détail, tape **/dsim** hors combat. Les changements restent dans la fiche de l’addon. Ils ne modifient ni les pièces portées ni les talents en jeu.

| Niveau | Réponse | Ce que DeltaSim n’affirme pas |
| --- | --- | --- |
| 1 à 59 | Écarts avec la pièce portée : arme, statistiques, armure, niveau requis | Aucun DPS. La référence de calcul ne couvre que le niveau 60 |
| 60 | Gain ou perte de DPS simulé, avec sa marge | Un écart plus petit que la marge est dit incertain |

## La fenêtre principale

![Mon personnage](media/essentiel-personnage.jpg)

| Page | Ce qu’elle te dit |
| --- | --- |
| **Mon personnage** | Ce que tu possèdes de mieux que ta tenue. Une pierre verte marque l’emplacement concerné. En bas, ton DPS au niveau 60 et le combat simulé : solo, donjon ou raid |
| **Mes objets** | Sacs, butin et banque ouverte, rangés de « Mieux » à « Moins bien ». À droite, la réponse, ce que tu portes, ce que tu porterais et pourquoi |
| **Progresser** | Où trouver mieux : donjons, quêtes, artisans et marchands |
| **Réglages**, la roue dentée | Alertes, combat, taille des fenêtres, vitesse du calcul, et tous les onglets détaillés |

| Pierre | Réponse |
| --- | --- |
| Verte | C’est mieux |
| Rouge | Moins bien |
| Ambre | Trop proche pour trancher, compromis, effet non chiffré, ou pareil |
| Grise | Pas encore de réponse, ou niveau trop bas |

Sur la jauge, le milieu correspond à ta pièce actuelle. La partie vive va jusqu’au résultat, la partie pâle montre la marge d’erreur.

![Comparer une pièce](media/essentiel-equipement.jpg)

| Lecture avant le niveau 60 | Signification |
| --- | --- |
| Statistiques supérieures | Toutes les statistiques utiles égalent ou dépassent celles de la pièce portée |
| Compromis | La pièce gagne d’un côté et perd de l’autre. À toi de choisir |
| Plus d’armure | Seule l’armure change |
| Niveau 32 requis | Les écarts sont donnés, la pièce attendra |
| Type d’arme différent | DeltaSim ne tranche pas entre une dague et une épée |
| Armure à vérifier | Mailles ou plaques que le jeu ne confirme pas encore pour ton personnage |

- **Essayer sur la fiche** pose la pièce sur ton modèle. Rien n’est équipé en jeu. **Remettre ma vraie tenue** reprend l’équipement porté.
- **Suivre cette pièce** l’ajoute à tes favoris. DeltaSim la signale dans le butin et à l’entrée de son instance.
- **Maj** au survol d’un objet affiche l’enchantement utilisé, les bonus d’ensemble, la marge et les limites.
- **Tous les chiffres** ouvre la comparaison détaillée. **Réglages**, puis **Mode expert** mène aux neuf onglets décrits plus bas, pour une visite ou pour de bon. Le bouton **Essentiel** fait le chemin inverse. Ta fiche et tes résultats ne changent pas.

## Récompenses de quête

![Le choix d’une récompense au niveau 27](media/quete-27.png)

Quand une quête propose plusieurs objets, une fenêtre les compare à côté du personnage. Le choix se fait toujours dans la fenêtre de quête du jeu. Si la quête donne une seule pièce, la fenêtre dit si elle est mieux que la tienne.

| Titre | Signification |
| --- | --- |
| Seule pièce supérieure | Une seule dépasse ce que tu portes. Les compromis éventuels sont comptés à côté |
| Meilleur choix | Une pièce fait au moins aussi bien que toutes les autres, ou son DPS les devance au-delà de la marge |
| 2 pièces supérieures | Pour des emplacements différents, ou sans gagnante évidente. À toi de choisir |
| Ruban « À prendre » | Le choix conseillé pour tes dégâts |
| Pierre verte, ambre ou rouge | Mieux, trop proche ou compromis, moins bien |
| En tête, écart incertain | Au niveau 60. **Départager** prolonge les combats |
| Calcul prolongé… | Au niveau 60. Le résultat affiché est valable et se précise en arrière-plan |
| Rien pour maintenant | Une pièce te servira à un niveau supérieur |
| Aucune amélioration | La pièce la mieux payée par les marchands est indiquée, si tous les objets ont pu être lus |

Clique sur une ligne pour voir le détail. La croix ferme la fenêtre pour cette quête. **/dsim quetes off** l’arrête, **/dsim quetes on** la rétablit et **/dsim quetes** la rouvre.

## Pièces oubliées

![Une pièce débloquée à la montée de niveau](media/rappel-23.png)

À la montée de niveau, DeltaSim nomme les pièces de tes sacs que tu peux enfin porter et qui dépassent les tiennes. Il se souvient aussi de ce que contenait ta banque à ta dernière visite. Rien n’est équipé pour toi.

- Clique sur une ligne pour comparer. La croix de la ligne écarte cette pièce pour de bon.
- À la connexion, une ligne dans le chat te dit si tu as oublié une pièce meilleure.
- **/dsim oublis** ouvre la liste. **/dsim oublis off** arrête les rappels. **/dsim oublis tout** fait revenir les pièces écartées.

## Commandes

Chaque personnage ouvre la fenêtre principale la première fois. `/dsim expert` ramène les neuf onglets et ce choix est gardé. La version installée est écrite en bas des Réglages.

| Commande | Effet |
| --- | --- |
| `/dsim essentiel`, `/dsim expert` | Choisir la fenêtre principale ou les neuf onglets |
| `/dsim contexte solo`, `donjon`, `raid` ou `perso` | Changer le combat simulé au niveau 60, puis retrouver tes réglages |
| `/dsim oublis`, `on`, `off` ou `tout` | Voir les pièces à porter, régler le rappel, reprendre les pièces écartées |
| `/dsim quetes`, `on` ou `off` | Rouvrir, activer ou arrêter la comparaison des récompenses |
| `/dsim verdict` suivi d’un lien | Écrire la comparaison détaillée dans ton chat, pour toi seul |

Avant le niveau 60, les suggestions excluent les butins mondiaux, les récompenses d’honneur et de réputation et les objets à suffixe aléatoire, dont le résultat est inconnu à l’avance. Le niveau d’obtention d’une récompense de quête est estimé à partir de son niveau d’objet.

# Affichage Expert

DeltaSim détecte la classe du personnage à la connexion. Les neuf onglets sont conçus pour le niveau 60.

| Classe | Mesure | Profils |
| --- | --- | --- |
| Voleur | Simulation de combats en DPS | Talents, rotations et préparation du Voleur |
| Chasseur | Simulation DPS ou EP | Précision, Maîtrise des bêtes, Survie à distance, en mêlée ou hybride |
| Paladin DPS | Simulation DPS ou EP | Vindicte (Unsealed Wrath) et Horion (Holy Shock) |

## Chasseur et Paladin

Les deux classes démarrent en **DPS**. Les calculs se font dans WoW, sans connexion à un simulateur externe. Les essais, sauvegardes et favoris de la version 0.12 sont repris sur la même fiche. **Revenir à mon personnage** relit les objets et talents puis réactive les buffs de raid, sans consommables. Si le client ne fournit pas de talents exploitables, un avertissement signale le modèle de secours, Précision ou Vindicte. Importe ton code WoWSims dans **Talents** pour le remplacer.

- Dans **Modèles**, le bouton **Talents** conserve les pièces et la préparation de la fiche. **Pré-raid** et **Phase 1** chargent une tenue complète de référence. **Comparer** mesure les différentes rotations à équipement constant. Horion sacré dispose uniquement de la tenue pré-raid.
- Dans **Combat**, le Chasseur choisit la position, les tirs, les munitions, le carquois et le familier. Le modèle simule les attaques, la focalisation du familier, les faucons, les temps de recharge, les dégâts périodiques et le passage à des rangs plus économiques. En position hybride ou mêlée, il suit les déplacements de la rotation de référence : marche d’approche depuis 25 yards entre deux tirs, va-et-vient entre le point de tir et le corps à corps, sortie pour reposer la Morsure de serpent. L’enchantement de vitesse des bottes y compte. Le bouton de réglage automatique déduit une rotation des talents. Le bouton du familier donne accès aux 19 familles, à l’option sans familier, au taux de présence et aux Réflexes du cobra. Vérifie la sélection à la première connexion.
- Pour le Paladin, **Auto** utilise les sceaux disponibles et alterne Commandement et Piété avec Unsealed Wrath. Tu peux imposer un sceau et régler Jugement du Croisé, Consécration, Horion sacré et l’exécution. Exorcisme dépend du type de cible.
- **Dégâts** affiche les sources, les techniques et le poids des statistiques mesuré par simulation. La marge statistique concerne la dispersion des combats du modèle. Elle ne mesure pas l’écart avec le jeu.
- **Sacs & butin**, le survol automatique et **Améliorer** utilisent les pièces portées, avec les talents et la préparation de la fiche. Le comparatif conserve les enchantements par emplacement, y compris les emplacements vides. Une arme à deux mains enlève la main gauche du calcul. Les suggestions filtrent le contenu sorti par défaut.

**Périmètre** — Simulation de dos au niveau 60, sur une cible par défaut. Les priorités, déplacements, la régénération, le comportement du familier et certains effets d’objets sont des approximations des règles de Forever. Les catalogues incluent aussi des pièces dont les effets spéciaux et bonus d’ensemble ne sont pas tous simulés. Les effets identifiés comme partiels sont signalés. La survie, les soins, les blocages subis et les changements d’arme pendant le combat ne sont pas couverts. Les résultats des 48 scénarios à une cible, des 63 cas de 1 à 8 cibles, des 19 essais de familiers et les écarts sur les changements de pièce figurent dans [VALIDATION.md](../VALIDATION.md).

**Mode rapide** — **/dsim ep** active le calcul par poids fixes des statistiques permanentes. Dans ce mode, **/dsim profils** permet de choisir les coefficients WoWSims et les effets temporaires sont exclus du score. Un EP correspond au poids d’un point d’agilité pour le Chasseur ou de puissance d’attaque pour le Paladin. **/dsim dps** revient à la simulation. La préférence est enregistrée par personnage.

## Voleur

Les fonctions de combat, de préparation et de talents décrites ci-dessous concernent le Voleur. Les outils de sélection de pièces et de comparaison du butin sont communs aux trois classes.

### Démarrage

Pour une première installation, ferme WoW et déplace l’ancien dossier `RogueSim` hors de `Interface\AddOns`. La nouvelle sauvegarde `DeltaSimDB` démarre vide. Les réglages de l’ancien addon ne sont pas importés.

1. Décompresse **DeltaSim.zip** (identique à **DeltaSim-0.23.0.zip**) dans **Interface\AddOns** de WoW Forever si la mise à jour n’est pas encore installée. Vérifie le chemin `Interface\AddOns\DeltaSim\DeltaSim.toc` et la présence du dossier `Art`.
2. Redémarre complètement WoW pour charger les nouveaux fichiers. Connecte ton personnage puis tape **/dsim** hors combat. Le calcul démarre automatiquement si la fiche est complète.
3. Clique sur l’un des 17 emplacements autour du personnage. Sélectionne une pièce, un enchantement, un suffixe ou une pierre. Recherche par nom ou par identifiant, même pour les objets absents de tes sacs. Quand le client ne connaît pas encore le nom français, utilise le nom anglais ou l’identifiant.
4. **Clic droit dans la liste** applique le choix et lance immédiatement le calcul. Un clic gauche applique le choix et te laisse poursuivre les modifications. **Terminer** referme la liste. **Calculer le DPS** actualise le résultat.
5. La **miniature encadrée de turquoise** montre l’enchantement. Les listes d’enchantements, de pierres et d’huiles affichent leurs icônes. La **coche violette** repère un emplacement modifié. Survole une pièce pour lire son infobulle WoW. Pour une pièce simulée, DeltaSim affiche aussi l’infobulle de la pièce réellement portée dans cet emplacement. Par exemple, si tu remplaces l’anneau 2, la comparaison montre uniquement l’anneau 2 porté. Si les données tardent à charger, une description locale prend le relais.

Fais glisser le modèle pour le tourner. La molette zoome et le clic droit sur le modèle recentre la vue. L’apparence vient du personnage en jeu. Le choix de race dans Modèles affecte le calcul. Les emplacements sans représentation visuelle, les effets cosmétiques et les objets non chargés peuvent rester invisibles.

## Revenir en arrière

- **Clic droit sur une pièce modifiée** rétablit uniquement cet emplacement et son enchantement.
- **Annuler** restaure le dernier état de la fiche.
- **Revenir à mon personnage** relit ton équipement et tes talents, réactive la préparation du raid et recalcule le DPS. Les réglages de combat et tes sauvegardes sont conservés.
- **Sauvegardes** ouvre la bibliothèque. Nomme ta fiche puis clique sur **Enregistrer**. Charger une sauvegarde ou un modèle remplace la fiche affichée. Les sauvegardes de la version 0.4 sont conservées et son dernier essai rejoint la bibliothèque avec le préfixe « 0.4 ».
- La fiche courante reste enregistrée par personnage. Les emplacements non modifiés suivent les changements de ton inventaire. Si le client ne fournit pas les talents, importe un code WoWSims ou choisis un modèle dans **Talents**.

## Réglage initial de raid

La première ouverture et le retour au personnage utilisent les conditions de raid choisies pour le simulateur. La préparation est une hypothèse de combat. Elle peut différer des effets présents en jeu.

- **9 buffs et 11 consommables** du jeu de référence WoWSims, avec une pierre à aiguiser élémentaire sur chaque arme compatible.
- **Poison instantané VI et Poison mortel IV**. Pour Mutilate et Combat Venom, le poison instantané va en main droite. Pour les autres modèles, le poison mortel va en main droite. Les choix explicites de la commande `/dsim poison` ont priorité.
- Par défaut, boss niveau 63 de dos, 3 731 d’armure, durée 180 ± 5 secondes et 200 combats. Les affaiblissements par défaut sont Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas.
- **Préparation** permet de personnaliser ou désactiver chaque effet. **Tout retirer** vide aussi les poisons et les pierres. **Appliquer le raid** rétablit le préréglage. Les paramètres de cible et de durée sont dans **Combat**.

## Lire le DPS

Le nombre principal est le DPS de la fiche actuelle. Après une modification, la petite variation indique le gain ou la perte par rapport au dernier calcul terminé sur la même cible, avec la même durée et le même nombre de combats. Survole-la pour lire sa marge à 95 %. Si l’intervalle englobe zéro, augmente le nombre de combats. La marge statistique ne mesure pas les erreurs du modèle.

Une première estimation apparaît après 20 combats pour les séries de 60 ou plus. Les douze derniers résultats de la session sont réutilisables. **Nouvelle série** renouvelle le tirage aléatoire et vide ce cache. Dans **Combat**, le bouton **Calcul** alterne entre 3, 5 et 8 ms de travail visé par image. Choisis 3 ms pour privilégier la fluidité ou 8 ms pour terminer plus vite. Le calcul s’arrête si tu entres en combat.

Dans **Dégâts**, chaque source est accompagnée d’une icône. Les coups blancs affichent les armes de ta fiche. Survole une ligne pour voir son détail. DeltaSim demande l’icône du sort ou de l’objet au client WoW et utilise une texture de secours si elle est indisponible.

## Améliorer

Ouvre **/dsim up** hors combat. Les comparaisons partent de ton équipement porté en jeu et reprennent les talents, la rotation et la préparation de ta fiche. **Essayer** applique le choix dans le simulateur et conserve tes autres essais. Le DPS de la fiche peut donc différer du classement si tu as modifié d’autres emplacements. **Revenir à mon personnage** rétablit la référence.

- **Contenu sorti** est actif par défaut pour les améliorations, les enchantements, les favoris et **Où aller ?**. Il retient les phases confirmées jusqu’à la phase active de WoWSims Forever. Une instance apparaît si elle propose au moins un objet de cette sélection. Les compteurs sont calculés avant les autres filtres.
- Clique sur **Contenu sorti** puis **Tout le contenu** pour inclure aussi les phases futures et inconnues. Le choix est mémorisé par personnage. Un clic droit sur ce filtre ou **Effacer** rétablit le contenu sorti. Les favoris masqués restent enregistrés. **Duos**, les comparaisons des sacs et les infobulles de butin restent utilisables quelle que soit la phase.
- **Améliorations** classe les gains et pertes mesurés. Saisis un nom, un identifiant exact ou un boss, puis valide avec Entrée. Un clic ouvre une liste illustrée. Clique sur une option pour l’appliquer, ou fais un clic droit sur le filtre pour l’effacer. La liste des instances propose une recherche et des vues Donjons et Raids. Tu peux croiser emplacement, source, instance, phase et possession. Les objets des sacs et de la banque ouverte comptent comme possédés. Pour retrouver une pièce dont la provenance manque, passe de **Sources connues** à **Possédés ou non**.
- **Duos** essaie deux pièces ensemble. Survole une ligne pour voir l’effet de chacune séparément et les changements de bonus d’ensemble. Le calcul vérifie les contraintes des deux emplacements et conserve leurs enchantements. A1 et A2 désignent les anneaux, B1 et B2 les bijoux, MD et MG les mains. Pour partir d’un objet précis, sélectionne-le dans **Sacs & butin**, puis clique sur **Duos**. Ouvre la banque pour inclure ses objets.
- **Enchantements** compare les changements offensifs, y compris sur les emplacements sans enchantement. Survole la pièce à gauche pour voir l’équipement porté. L’icône au centre affiche le sort d’application ou l’objet qui fournit l’enchantement. Le coût détaille les composants et la colonne DPS explique la comparaison. Active **Toutes les options** pour voir les alternatives. Un gain négatif signifie que le changement ferait perdre du DPS. **Trier par DPS / po** utilise les derniers prix locaux d’Auctionator. Le coût correspond aux composants nécessaires ou au produit à poser, hors main-d’œuvre. Si une cotation manque, le prix reste inconnu.
- **Favoris** suit les objets étoilés pour ce personnage. L’étoile s’applique au modèle d’objet, tous suffixes confondus. Active **Toutes les variantes** pour les distinguer. Le chat local signale les favoris repérés dans le butin ou à l’entrée d’une instance connue. Les gains déjà mesurés dans cette zone sont signalés si leur marge exclut zéro. Les infobulles WoW compatibles peuvent afficher le favori à l’hôtel des ventes ou dans AtlasLoot.
- **Où aller ?** classe les instances selon la meilleure pièce testée. Clique sur le titre, le visuel ou l’objet d’une carte pour ouvrir les résultats de cette zone. Le bouton **Où aller ?** permet de revenir au classement. Un clic sur le DPS lance la vérification à 1 000 combats. Le nombre de gains représente les objets distincts qui ont donné un écart positif, avec une part d’incertitude. Les gains ne se cumulent pas nécessairement. Les taux de butin et le temps de parcours ne sont pas inclus.

### Précision et durée de l’analyse

La sélection rapide retient des candidats selon leurs caractéristiques, leur niveau, les ensembles et les favoris. Elle teste en général quatre choix par emplacement, 24 si un seul emplacement est demandé, trois par instance dans **Où aller ?** ou douze par famille de duos. Un objet peut donc manquer dans cette première sélection. Les chiffres de DPS affichés proviennent toujours de simulations. La **Recherche complète** inclut toutes les variantes compatibles du filtre, y compris les suffixes et les duos moins évidents. Choisis d’abord un emplacement ou une instance pour limiter le temps de calcul.

Chaque résultat débute sur 24 combats. Le classement est réexaminé à 200 combats pour les premiers résultats. Clique sur un écart de DPS pour passer à **1 000 combats**. La mention **Écart incertain** invite à vérifier le résultat. **Calcul partiel** indique qu’une mécanique peut manquer au calcul. Fermer la fenêtre, changer d’onglet ou entrer en combat interrompt l’analyse. Les résultats terminés peuvent être réutilisés.

La base indique au moins une provenance pour 3 076 des 4 132 objets. La phase suit la version de WoWSims intégrée à l’addon. Une ouverture récente ou une restriction de serveur peut être reflétée avec du retard.

### Scénarios de combat

Dans **Combat**, sélectionne **Raid** (180 ± 5 s, niveau 63), **Donjon** (45 s, niveau 62), **Trash** (15 s, niveau 60) ou **Burst** (30 s, niveau 63). Les boutons conservent l’armure et les affaiblissements et remettent la cible sur le type générique, seule et sans pause.

**Suivre ma cible hors combat** est facultatif. Pour les créatures de niveau 60 à 63, DeltaSim reprend le niveau et le type reconnus par le client. Les données des rencontres incluent Onyxia, Umbrinoth et trois créatures associées. Le suivi reprend leurs valeurs d’armure lorsqu’elles sont disponibles. Les autres cibles utilisent ton réglage manuel.

## Sacs et butin

### Mode auto

**Activé par défaut** pour le Voleur, le mode auto fonctionne même si DeltaSim est fermé. Survole une pièce dans tes sacs, à la banque ouverte, dans le butin ou sur un lien d’objet. DeltaSim ajoute ses lignes en bas de l’infobulle de WoW. Les addons qui utilisent les infobulles standard du jeu peuvent en profiter. Une interface qui remplace complètement l’infobulle peut masquer ces données.

- En affichage Essentiel, la première ligne répond à la question : **Mieux que ta hache**, **Moins bien**, **Trop proche**, **Pareil** ou **À vérifier**. La jauge part de zéro au milieu. La partie vive va jusqu’au résultat, la partie pâle montre sa marge. Dessous, la précision et le type de combat. Avant le niveau 60, les écarts de statistiques remplacent le DPS et la jauge.
- Dans tes sacs et ta banque, une **flèche verte** signale un gain net et un **signe ambre** une pièce à regarder de près. Seules les pièces déjà comparées en portent un. Les autres addons de sacs ne les affichent pas.
- Le montant signé mesure le changement de DPS par rapport à ton équipement porté en jeu. Les talents, les réglages de combat et la préparation viennent de ta fiche. Une ligne correspond à chaque emplacement compatible, y compris pour les deux mains, les bijoux et les anneaux.
- Le nombre après **±** indique la marge statistique approximative à 95 %. Le **vert** indique un gain de DPS et le **rouge** une perte. Un écart affiché à zéro reste gris. Quand l’intervalle atteint ou traverse zéro, l’infobulle affiche **Écart incertain**. **DPS identique** suppose un écart et une marge tous deux nuls avant arrondi. Les mentions **Estimation** et **Calcul partiel** restent visibles. Un calcul partiel peut ignorer un effet spécial. Ouvre le détail dans **Sacs & butin** pour vérifier les limites et relancer une comparaison plus longue.
- Garde la souris sur l’objet pour obtenir sa comparaison en priorité. Une première estimation arrive après 12 combats. Le résultat passe à 24 combats pour un grand écart net sur un seul emplacement ou à 60 dans les autres cas. Si la marge dépasse 1,5 DPS et les deux tiers de l’écart, le calcul se prolonge au survol jusqu’à 200 combats. À 200 combats, une marge supérieure à 0,5 DPS qui englobe zéro déclenche un dernier passage à 600 si tu maintiens le survol. La priorité revient aux calculs manuels et aux jets de groupe. Le mode auto se met en pause en combat.
- Maintiens **Maj** pour lire les écarts de caractéristiques, les changements de risque de raté des techniques et les effets reconnus. Le seuil des techniques ne garantit pas que tous les coups blancs touchent. Un duo déjà simulé peut apparaître avec son gain. Une suggestion **Duo à tester** indique qu’une seconde pièce du même ensemble est disponible.
- Le compteur indique le nombre d’objets distincts traités parmi les sacs, le butin récent et la banque ouverte. Deux exemplaires d’un même modèle avec le même suffixe partagent le résultat, même si leurs enchantements diffèrent. Les infobulles WoW conservent les liens d’origine. À la déconnexion, DeltaSim conserve jusqu’à 96 comparaisons automatiques et 180 résultats du guide, terminés et sans avertissement. La reprise vérifie les conditions de simulation, les pièces, les talents et la version de l’addon.
- Dans **Sacs & butin**, décoche **Mode auto** pour désactiver les calculs en arrière-plan et les lignes d’infobulle. Le réglage est conservé. La petite fenêtre des jets de groupe dispose de son propre bouton.

Pour les objets donnant de la puissance d’attaque ou des dégâts des sorts contre un type de créature, l’infobulle précise si le bonus est actif. Dans **Combat**, sélectionne **Draconien** pour appliquer les 18 PA supplémentaires de Wyrmhide Spaulders. **Cible générique** applique les 12 PA et les 1,5 % de toucher qui fonctionnent contre toutes les cibles.

### Consulter les objets

**Mes sacs** s’ouvre avec `/dsim sacs`. Clique sur une pièce pour la comparer à ce que tu portes. La liste lit les objets du catalogue dans le sac à dos et les sacs portés. Elle se met à jour quand tu déplaces un objet. Survole une pièce pour voir son infobulle. Cherche un nom, un emplacement ou un identifiant. Les objets absents du catalogue sont exclus.

**Banque** s’ouvre avec `/dsim banque`. Ouvre d’abord ta banque en jeu. DeltaSim lit les onglets personnels et de compte accessibles au personnage. La liste est vidée à la fermeture de la banque. Si un autre addon affiche hors banque un lien d’objet complet dans une infobulle WoW standard, le survol peut aussi déclencher sa comparaison.

**Butin récent** s’ouvre avec `/dsim butin`. Il garde en mémoire les dernières pièces reconnues dans les fenêtres de butin et les jets de groupe de cette session. Pour vérifier une pièce depuis le chat, saisis `/dsim butin ` puis insère un lien d’objet avec Maj + clic. DeltaSim cherche le suffixe dans les bonus du lien Forever ou dans l’ancien champ dédié. Sur un lien abrégé, le nom anglais complet peut suffire. Par exemple, **Wanderer’s Cloak of Power** apporte 26 PA. L’enchantement de cape +3 Agilité s’applique séparément aux deux pièces si tu le portes. Si le suffixe de l’une des pièces reste illisible, la comparaison pour cet emplacement est indisponible.

### Pendant un jet de groupe

Une petite fenêtre déplaçable s’ouvre hors combat pour les objets reconnus. Elle affiche le temps restant, le gain moyen de DPS et sa marge à 95 %. Si plusieurs jets sont ouverts, utilise les flèches. La croix ferme l’aperçu de ce jet. Tu fais ton choix de Besoin, Cupidité ou Passer avec les boutons de WoW. DeltaSim ne lance aucun jet. Tu peux couper la fenêtre automatique dans **Sacs & butin**.

- La première estimation utilise 12 combats par configuration. La comparaison rapide passe ensuite à 60. **Affiner** prolonge le calcul sur 200 à 500 combats selon ton réglage. **Voir le détail** ouvre l’onglet complet. Le bouton **Comparer** de cet onglet utilise le nombre de combats réglé dans **Combat**.
- **Gain probable** et **Perte probable** indiquent que la marge exclut zéro. **Écart incertain** signifie que les simulations ne permettent pas de trancher. **Calcul partiel** signale une limite de calcul. Survole l’avertissement avant de conclure.
- Si le jet démarre en combat, le calcul attend la sortie de combat et vérifie que le jet est encore ouvert. La comparaison partage le temps de calcul de DeltaSim. Un nouveau test peut interrompre un calcul en cours.
- Un partage manuel dans le chat ne déclenche pas la fenêtre. Utilise le lien d’objet avec `/dsim butin`. Le résultat mesure le DPS sur ta cible. Il ne tient pas compte des règles de distribution du groupe, de la survie, des résistances ou d’un changement futur de spécialisation.

### Ce que la comparaison garde fixe

La référence est **l’équipement porté en jeu** avec la race du personnage, les talents, la rotation et la préparation de ta fiche, ainsi que la cible et la durée du combat simulé. Les autres pièces essayées dans la fiche sont exclues de la comparaison. Si tu veux aussi retrouver tes talents actuels, clique sur **Revenir à mon personnage**. La comparaison teste les deux emplacements pour les anneaux, les bijoux et les armes compatibles, avec les contraintes d’unicité et d’armes. L’en-tête reprend le meilleur écart mesuré.

**La comparaison se fait toujours à enchantement égal.** Le simulateur reprend l’enchantement permanent porté sur l’emplacement testé. Sans enchantement sur la pièce portée, les deux variantes sont simulées sans enchantement, même si la pièce du sac est enchantée. Chaque main est traitée séparément. Si un enchantement porté est inconnu, incompatible ou en attente de chargement, l’écart de DPS de cet emplacement est indisponible.

Cette règle s’applique aux sacs, à la banque, au butin, aux jets de groupe et aux liens. Les poisons et pierres ou huiles suivent les choix de préparation compatibles. **Essayer** applique la pièce et l’enchantement comparés à la fiche. Tu peux ensuite changer manuellement l’enchantement dans **Personnage**. Les autres modifications de ta fiche sont conservées. **Annuler** restaure le dernier état. Aucun objet du personnage n’est déplacé.

## Bonus d’ensemble

Survole une pièce de **Personnage** pour voir le nombre de pièces dans la simulation et les paliers modélisés. Le sélecteur montre le résultat du remplacement. Les infobulles WoW restent celles du jeu. Les lignes ajoutées par DeltaSim précisent quels bonus seraient activés ou perdus. Les pièces simplement présentes dans les sacs et à la banque ne comptent pas.

- **Devilsaur Armor** donne 2 % de toucher lorsque les gants et les jambières sont équipés ensemble.
- **Darkmantle Armor** donne une chance de récupérer 20 points d’énergie à partir de quatre pièces. À six pièces, 40 PA s’ajoutent au regain d’énergie. Les paliers défensifs et utilitaires à deux, trois et cinq pièces n’apportent pas de DPS dans ce modèle.
- Pour chaque essai, le simulateur retire la pièce remplacée avant de compter la nouvelle. Un seul remplacement peut retirer un bonus et en activer un autre. Le DPS affiché tient compte de ces deux changements. La couverture des effets rares et conditionnels reste partielle.

## Comparer les talents et la rotation

Dans **Modèles**, choisis **Comparer les talents et rotations sur ma fiche** ou saisis `/dsim modeles`. DeltaSim compare ta fiche aux sept modèles de talents de référence avec les mêmes pièces, poisons, livres de sorts, buffs et conditions de combat. Les priorités d’action sont celles des modèles WoWSims. Les armes incompatibles sont signalées. **Essayer** applique uniquement le modèle choisi à la fiche simulée. La meilleure estimation de cette liste dépend du combat et du matériel. Il reste possible de modifier un modèle à la main.

## Ajuster la rotation

Dans **Combat**, tu peux fixer le seuil d’Éviscération à 3, 4 ou 5 points, avec des exceptions pour Sang froid et la fin du combat. Pour Rupture, **Priorité** essaie de la poser dès 4 points si elle est absente et que les autres conditions le permettent. **Jamais** la désactive. **Auto** suit les règles WoWSims pour le coup de grâce concerné.

## Effets spéciaux

Les avertissements apparaissent en bas à gauche. Survole-les pour voir la liste entière. Un objet peut apporter ses caractéristiques permanentes même si un effet spécial manque.

- **Chained Essence of Eranikus** apparaît sous son nom dans **Dégâts**. Lorsque la cible reste dans le nuage, le bijou tente neuf pulsations de 140 dégâts de Nature à deux secondes d’intervalle. Dans **Combat**, fais défiler le type de cible jusqu’à **Troll** pour doubler ces dégâts. La race du voleur ne change pas ce bonus.
- La simulation suppose le bijou disponible au début du combat. Elle suit la rotation pendant Débiter ou Marque de mort. Sans ces deux fenêtres, elle utilise le bijou dès que possible. Il se recharge en 10 minutes et bloque les bijoux de la même catégorie pendant 20 secondes. Seuls les dégâts sur la cible simulée sont comptés.
- **Fréquence à régler** signifie que les données ne fournissent pas de fréquence fiable. Sélectionne l’objet ou l’enchantement puis indique une hypothèse entre 0 et 60 déclenchements par minute dans le champ qui apparaît. Valide avec Entrée. Zéro désactive l’effet. Ce réglage est enregistré par identifiant.
- **Grand Crusader** simule un bonus de 120 Force pendant 20 secondes après saisie de la fréquence. WoWSims ne fournit pas de taux vérifié. Chaque arme enchantée teste ses propres coups. **Grand Sorcerer** modélise le bonus de puissance des sorts via les poisons, intéressant notamment pour les huiles. **Dismantle** modélise le déclenchement via les poisons contre une cible mécanique. Les déclenchements de mêlée de Dismantle restent à préciser.
- Pour les neuf invocations sans dégâts connus, sélectionne l’objet dans **Équipement**. Saisis les dégâts cumulés de toutes les créatures sur la durée indiquée, pour une activation complète. Par exemple, trois créatures qui infligent chacune 400 dégâts donnent 1 200. La simulation tient compte du temps restant. Zéro désactive l’apport.
- Dans **Combat**, sélectionne la famille de la cible pour les effets conditionnels comme *Cursed Murloc Eye* et *Swine Fists*. **Je saigne** concerne le porteur de *Fingerbreaker Stamp*. La neige modifie le nombre de coups requis par *Everlook Delivery Bot*.
- Certains effets sont approximatifs, notamment les gardiens invoqués et les dégâts périodiques. [EFFETS.csv](../EFFETS.csv) détaille les 391 avertissements de la version 0.3.0. [Effets-a-verifier.csv](../Effets-a-verifier.csv) liste les cas qui demandent encore une fréquence ou une règle.

## Boss, cibles et pause

Dans **Combat**, le bouton **Boss, cibles et seuils** (ou `/dsim boss`) ouvre les modèles de combat. Disponible pour les trois classes en mode DPS.

- Six cartes reprennent le niveau, la famille et l’armure de référence d’une cible de raid, d’Onyxia, d’Umbrinoth et de trois créatures associées. La durée et le nombre de cibles proposés sont des hypothèses de DeltaSim, modifiables.
- **1 à 8 cibles** identiques, avec la même armure et les mêmes affaiblissements. **Arrivée des renforts** et **Départ** limitent leur présence à une fenêtre du combat.
- **Pause de frappe** suspend les attaques directes du personnage pendant la durée indiquée. Les effets périodiques et le familier continuent.
- **Table d’attaque** affiche ce qu’il reste de ratés, d’esquive et de marge de critique sur la cible choisie, de dos et sans effets temporaires.
- Voleur : Déluge de lames recopie les coups de mêlée, frappe de Furie-des-vents comprise, sur une seule autre cible. Chasseur : Flèches multiples dès deux cibles (trois au plus), Morsure de serpent sur trois cibles, Salve dès quatre cibles à distance ou cinq en mêlée, Piège explosif en mêlée dès deux cibles. Paladin : la Consécration accorde son bonus aux quatre premières cibles. Les bombes, l’Huile d’immolation, le Piment souffle-de-dragon et Chained Essence of Eranikus touchent toutes les cibles.
- Les écarts avec WoWSims de 1 à 8 cibles sont dans [VALIDATION.md](../VALIDATION.md). Renforts temporaires et pause n’existent pas dans le moteur de référence : ils ne sont pas comparés.

## Tenue complète

Dans **Améliorer**, **Tenue** (Voleur, Chasseur et Paladin en mode DPS) cherche la meilleure combinaison parmi les pièces portées, les sacs et la banque **ouverte**.

- Chaque exemplaire physique compte une fois. Deux anneaux identiques ne remplissent les deux doigts que si tu en possèdes deux et qu’ils ne sont pas uniques.
- Chaque emplacement garde l’enchantement porté. Une pièce qui ne peut pas le recevoir est écartée, par exemple une arme à une main face à un enchantement d’arme à deux mains.
- Une arme à deux mains libère la main gauche. Les deux mains sont essayées ensemble, pour comparer une paire à une arme à deux mains. Les ensembles possédés sont essayés complets, même si chaque pièce seule fait perdre du DPS.
- Échanger les deux anneaux ou les deux bijoux portés n’est pas une tenue : ces permutations sont ignorées quand leurs enchantements sont identiques.
- Jusqu’à 160 combinaisons (800 avec **Recherche approfondie**), toutes sont simulées. Au-delà, la recherche progresse emplacement par emplacement et peut manquer une combinaison. Les cinq meilleures tenues sont vérifiées sur 200 combats, dix sur 1 000 en recherche approfondie.
- La vérification finale indique la tenue en cours et la progression. Le réglage **Combat → Calcul** vaut aussi pour Tenue. Choisis 3 ms pour privilégier la fluidité, 5 ms par défaut ou 8 ms pour avancer plus vite.
- **Essayer sur la fiche** remplace la tenue simulée. Aucun objet n’est équipé en jeu. Un enchantement porté illisible arrête la recherche avec le nom de l’emplacement.

## Bilan de combat

L’onglet **Bilan** compare un combat réel à sa simulation. Tout reste sur ton poste, par personnage.

- **Après chaque combat**, DeltaSim lit le compteur de dégâts Blizzard (`C_DamageMeter`) une fois le combat terminé, jamais pendant. Seules tes propres lignes sont conservées : total, durée, dégâts par sort, tes techniques lancées, la tenue portée au début et le nom de la rencontre. Rien n’est gardé sur les autres joueurs.
- Pour le Chasseur, le total reprend les dégâts de ta ligne dans le compteur. Les dégâts de familier présentés séparément ne sont pas ajoutés. Vérifie comment le compteur les regroupe avant de comparer.
- Les dix derniers bilans restent enregistrés. **Effacer** demande une confirmation et ne touche pas au compteur Blizzard.
- Si le client masque les valeurs ou si la durée ne correspond pas au combat, DeltaSim l’indique et n’utilise pas le combat précédent à la place. **Saisir** accepte ton DPS et la durée relevés ailleurs.
- **Simuler ce combat** rejoue la tenue du début sur la durée mesurée, avec la préparation et la cible de la fiche. Le détail par technique associe les sorts par identifiant ; un tiret signale une source sans correspondance.
- Le rapport compare un combat réel à un modèle : buffs, déplacements, temps sans contact et nombre de cibles expliquent souvent l’écart. Cette fonction n’a pas encore été essayée sur le client.

## Les neuf onglets

| Onglet | Utilisation |
|---|---|
| Personnage | 17 emplacements, 4 132 objets, 204 entrées d’enchantement correspondant à 182 identifiants d’effet et 269 suffixes. Les objets uniques et certaines limites de catégorie sont contrôlés. |
| Dégâts | DPS, caractéristiques, répartition des dégâts par source et poids des statistiques. Les barres sont proportionnelles à la première source. |
| Talents | 54 talents répartis entre Assassinat, Combat et Finesse. Clic gauche pour ajouter un point, clic droit pour le retirer. Le code WoWSims se copie ou se colle dans le champ du bas. Valide avec Entrée. |
| Préparation | 57 choix d’améliorations, variantes comprises. Les 410 entrées de consommables de la base se répartissent notamment entre la liste, le choix des poisons et les pierres ou huiles. Certains effets n’ont aucune incidence sur le DPS modélisé. |
| Combat | Durée, variation, nombre de combats, armure, niveau, type de créature, affaiblissements et options de rotation de la fiche. Les rangs 9 de Backstab et Éviscération se cochent si le personnage possède les livres. |
| Modèles | 14 configurations pré-raid ou BiS, choix de race, chargement des seuls talents et sauvegardes par personnage. Un profil complet remplace ta fiche et inclut les conditions de raid. |
| Sacs & butin | Comparaison des objets des sacs, de la banque ouverte et du butin avec les pièces portées. Mode auto et infobulles. |
| Améliorer | Classement des pièces, duos, enchantements, favoris, instances à cibler et tenue complète. |
| Bilan | Combat réel lu après coup ou saisi, comparé à sa simulation. |

**Poids des stats** calcule l’effet moyen de six changements de la fiche, puis ramène le résultat à un point ou un point de pourcentage. Les variantes ajoutent 100 PA, 50 agilité, 2 points de critique, 2 de toucher, 2 d’expertise ou 3 % de hâte. Les caps et interactions peuvent modifier ces valeurs. Pour trancher entre deux objets, simule les pièces directement.

## Commandes

| Commande | Fonction |
|---|---|
| `/dsim` ou `/deltasim` | Ouvrir ou fermer la fenêtre. Échap la ferme aussi. |
| `/dsim read` | Revenir au personnage avec la préparation de raid. |
| `/dsim run` | Simuler la fiche et écrire le résultat dans le chat local. |
| `/dsim fresh` | Renouveler les tirages et recalculer le DPS. |
| `/dsim modeles` | Comparer les talents et les rotations des modèles compatibles. |
| `/dsim up` | Consulter les améliorations. |
| `/dsim boss` | Ouvrir les modèles de combat, le nombre de cibles et la pause. |
| `/dsim duos` | Tester des combinaisons de deux pièces. |
| `/dsim enchants` | Comparer les enchantements. |
| `/dsim favori` suivi d’un lien ou d’un ID | Ajouter ou retirer un favori. |
| `/dsim favoris` | Retrouver la liste du personnage. |
| `/dsim auto` | Activer ou désactiver le mode auto. |
| `/dsim auto on` ou `/dsim auto off` | Choisir explicitement le réglage. |
| `/dsim banque` | Consulter les pièces de la banque ouverte. |
| `/dsim sacs` | Comparer un objet du sac à dos ou des sacs portés. |
| `/dsim butin` | Consulter le butin récent et les jets en cours. |
| `/dsim butin` suivi d’un lien | Comparer un objet partagé dans le chat. |
| `/dsim poids` | Calculer les poids de la fiche. |
| `/dsim talents` | Afficher le code des talents actuels. |
| `/dsim talents 00530320201-3200132202012321551` | Exemple de saisie manuelle pour ton Voleur si le client ne fournit pas ses talents. |
| `/dsim talents auto` | Revenir à la lecture automatique. |
| `/dsim poison mh ip6` ou `/dsim poison oh dp4` | Forcer le poison actuel en main droite ou gauche. IP désigne le poison instantané, DP le poison mortel et TX1 la toxine instantanée. |
| `/dsim poison mh auto` ou `/dsim poison oh auto` | Réactiver la détection sur la main concernée. |
| `/dsim debug` | Afficher les talents, les caractéristiques et les avertissements. |
| `/dsim reset` | Rétablir la fiche depuis le personnage et appliquer le raid. Les sauvegardes et réglages de combat sont conservés. |

## Périmètre et limites

- Le calcul vise un Voleur **niveau 60**, de dos, sur une cible unique par défaut. Il modélise les coups des deux mains, l’énergie, les points de combo, les poisons, les saignements, les temps de recharge, les effets temporaires pris en charge et les priorités d’action. Il inclut notamment Mutilate, Backstab, Hemorrhage, Ghostly Strike, Death Mark, Ambush, Rupture, Seal Fate et Boot Knife.
- Le modèle reconstruit les caractéristiques à partir de la race, des pièces, des enchantements, des talents et des conditions choisies. Les buffs et consommables de raid sont modifiables. La fiche du jeu peut afficher d’autres valeurs si ses auras diffèrent.
- Les objets hors catalogue, certains suffixes, les mécaniques de déclenchement rares, les bonus conditionnels et les usages de consommables peuvent provoquer des différences. Les effets utilitaires ou défensifs des talents, les déplacements, les changements de cible, les dégâts subis et le PvP sortent du modèle. Les cibles supplémentaires sont identiques à la cible principale. La disponibilité des objets selon la faction, la profession et la phase du serveur reste à vérifier.
- La comparaison technique et les résultats détaillés figurent dans [VALIDATION.md](../VALIDATION.md). La [liste des avertissements d’effets](../Effets-a-verifier.csv) couvre les objets et enchantements identifiés. Le rendu et les tests ont été réalisés hors jeu. Les icônes de l’interface viennent du client WoW à l’exécution.

## Actualisation

Les calculs fonctionnent hors ligne dans WoW. Le contrôle de mise à jour s’exécute séparément depuis le projet de développement. Il compare le catalogue installé à la branche principale de WoWSims Forever. Une nouvelle version doit repasser la génération du catalogue, les comparaisons des moteurs Go et Lua, les tests des infobulles et les contrôles d’archive. Les modifications de mécanique nécessitent parfois une adaptation du moteur. Une annonce de changement ne modifie pas les résultats en jeu avant intégration et vérification.

Les visuels d’instance utilisent les identifiants de textures du client également répertoriés par le journal de NaowhForever, avec des illustrations locales pour les zones sans visuel. Les aperçus hors jeu utilisent des icônes et des prix de démonstration.

## Sources et licence

Cette version reprend le prototype DeltaSim 0.2.0, notamment ses données de sorts et sa première table d’effets issues de WoWSims à la révision `928ed73`. Le catalogue, les profils et les priorités ont été régénérés à partir de [WoWSims Forever, révision a7ab36f9](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527). Le moteur Go de cette révision sert de référence aux tests. Les quantités de composants des recettes d’enchantement proviennent des données locales de NaowhForever ProfessionsData. Les prix proviennent d’Auctionator lorsque celui-ci est disponible. Les données de catalogue restent figées jusqu’à une nouvelle génération. Voir [LICENSE](../LICENSE) pour les mentions MIT.
