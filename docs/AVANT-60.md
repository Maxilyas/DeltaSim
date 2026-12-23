# Un DPS avant le niveau 60

Une étude, pas une fonction : avant le niveau 60, DeltaSim compare toujours les statistiques et ne donne aucun DPS. Un petit combat de Voleur, hors de l’addon (`tools/below60/`), dit si ce serait possible, avec quelle marge, et ce que le joueur y gagnerait.

**Décidé le 23 décembre 2026** : les statistiques restent, de vrais combats seront d’abord enregistrés, et un DPS « bêta » suivra là où ils le confirment ([ETAT.md](../ETAT.md#un-dps-avant-le-niveau-60--décidé-le-23-décembre-2026)).

## La réponse

1. **Oui, c’est possible** : un combat au niveau 30 suit les règles du niveau 60 avec d’autres nombres, et presque toutes ces règles sont connues.
2. **Le total serait donné à 10 % près**, parce que personne n’a encore mesuré un Voleur avant le niveau 60. Ce qu’une pièce apporte serait plus sûr, à un point de pourcentage près.
3. **Le Voleur d’abord**, puis le Guerrier, le Paladin et le Mage. Le Chasseur en dernier, à cause de son familier.
4. **Il manque une demi-heure de vrais combats, à deux niveaux**, pour compter les coups ratés avec deux armes et les poisons qui partent. La marge tomberait vers 3 %.
5. **Le conseil changerait très peu.** Les statistiques, la vitesse et le type des armes choisissent déjà la même pièce que les combats, ou une autre à moins de 0,1 % du DPS en moyenne.

## Ce qui le prouve

Le petit combat ne joue que ce qui compte à ces niveaux : les coups des deux armes, Attaque pernicieuse ou Attaque sournoise, Éviscération, Débiter, Shank et le Poison instantané. Il est comparé à trois choses.

| Comparé à | Combien | Écart |
| --- | --- | --- |
| Ce que WoWSims a relevé en jeu avant le niveau 60 | 126 nombres, 22 fiches | tous dans leur marge |
| WoWSims lui-même, dans une copie qui accepte un autre niveau | 19 combats de Voleur, niveaux 20 à 50 | 0,21 % en moyenne, 1,15 % au plus |
| Le moteur de DeltaSim, avec les mêmes règles simples | 15 combats, niveaux 20 à 60 | 0,11 % en moyenne, 0,27 % au plus |

Les deux dernières lignes disent que trois programmes tirent le même nombre des mêmes règles. Elles ne disent rien du jeu. Seule la première vient du jeu, et **aucun de ses 126 nombres n’est celui d’un Voleur** : ce sont les règles qu’il partage avec les autres classes.

| Règle mesurée avant le niveau 60 | Sur qui | Niveaux | Nombres | Écart |
| --- | --- | ---: | ---: | --- |
| Ce que frappe un sort, rang par rang et niveau par niveau | Paladin, un sceau | 13 à 48 | 51 | 0,47 % en moyenne, 1,67 % au plus |
| La part de la puissance d’attaque, la même à tous les rangs | Guerrier, Druide | 4 à 59 | 37 | dans la précision de la mesure |
| Le mana rendu par l’Esprit | sept classes | 10 à 60 | 12 | à l’arrondi près |
| Les effets par minute, selon la vitesse de l’arme | Paladin, quatre armes | 30 à 60 | 8 | dans le hasard |
| Les points d’un rang, et ce qu’un niveau y ajoute | quatre classes | 11 à 30 | 7 | 0,06 % au plus |
| La résistance aux sorts | toutes | 20 à 50 | 5 | dans la marge |
| Ce que l’armure retient | toutes | 20 à 57 | 2 | dans la marge |
| La puissance d’attaque dans un coup | Druide | 27 | 2 | 0,5 % |
| La rage d’un coup | Druide | 36 | 2 | à l’arrondi près |

- Huit de ces nombres viennent de relevés qui vont jusqu’au niveau 60 compris.
- Une règle faussée exprès de 12 % est refusée par les 37 parts de puissance d’attaque, mais par un seul effet par minute sur quatre : trop peu de coups comptés.
- Le plus grand écart avec WoWSims est au niveau 30 avec Débiter, où Éviscération fait un quart de dégâts en moins. La cause n’est pas trouvée.

## Ce que cela changerait pour un joueur

Douze tenues plausibles par niveau. Un Voleur seul, face à une créature de son niveau, 15 à 25 secondes, avec les talents d’une voie que l’addon lit aussi. Pour chaque emplacement, la première pièce de l’addon (`W.balance` et `W.extra`) contre la meilleure des combats, parmi celles que la page propose. Les bijoux et l’arme à distance n’ont pas été joués.

| Niveau | DPS | Autres emplacements : à moins de 0,5 % | Main droite : à moins de 0,5 % | Perdu en moyenne | Au pire | Main gauche : à moins de 0,5 % | Perdu en moyenne | Au pire |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 40 | 131 sur 132 | 12 sur 12 | 0,0 % | 0,0 % | 9 sur 12 | 0,4 % | 0,7 % |
| 30 | 84 | 138 sur 144 | 12 sur 12 | 0,0 % | 0,0 % | 12 sur 12 | 0,1 % | 0,2 % |
| 40 | 135 | 144 sur 144 | 11 sur 12 | 0,2 % | 0,5 % | 8 sur 12 | 0,3 % | 0,6 % |
| 50 | 200 | 144 sur 144 | 4 sur 12 | 0,8 % | 3,3 % | 12 sur 12 | 0,0 % | 0,0 % |

- **Tous emplacements réunis**, la première pièce est exactement la même 549 fois sur 660, et à moins de 0,5 % du DPS 637 fois. Deux pièces que les combats départagent sont dans le même ordre 95 fois sur 100.
- **Au niveau 20, c’est la vitesse qui compte.** Cruel Barb (2,8 s) bat Butcher’s Cleaver (1,7 s) de 9 %, à dégâts par seconde presque égaux : Attaque pernicieuse frappe avec le coup entier. L’addon la lit pour la main droite d’un Voleur, dès le niveau 1.
- **Aux niveaux 40 et 50, c’est surtout un talent.** Avec Hack and Slash (`HackAndSlash`), une masse ignore 15 % de l’armure, dans une main ou dans l’autre. L’addon le lit dès qu’il est appris ([ses nombres](VOLEUR-CHASSEUR-PALADIN.md#le-voleur-avant-le-niveau-60)). Sans la vitesse ni ce talent, sa première arme perdait en moyenne 5,2 % à droite au niveau 20, et de 2 à 4 % dans chaque main aux niveaux 40 et 50.
- **Peu d’armes en cause** : les mêmes dix paires environ reviennent d’une tenue à l’autre. Ces moyennes valent pour elles, pas pour toutes les armes. L’effet d’une arme est ajouté tel que l’addon le lit, sans être joué. Le pire cas, 3,3 %, est une arme à effet : Thrash Blade.
- **Les poids de l’addon font aussi bien que ceux de ces combats.** Sur tous les emplacements, la perte moyenne est de 0,06, 0,04, 0,04 et 0,07 % aux niveaux 20, 30, 40 et 50. Avec les poids que ces combats donnent (`TUNED`, dans `study.py`), qui ne lisent pas le talent, elle est de 0,09, 0,01, 0,19 et 0,25 %.

## Les règles, une à une

**Prouvées avant le niveau 60.** Les neuf du tableau plus haut. Et les points de toucher, de critique, de hâte et d’expertise pour un pour cent : les fichiers du jeu donnent les mêmes du niveau 1 au niveau 69.

**Lues dans le client, au niveau du joueur.** Il n’y a rien à supposer.

| Ce que dit le client | Où | L’addon le lit déjà |
| --- | --- | --- |
| Les attributs, la puissance d’attaque, les rangs connus, la compétence de l’arme | la fiche du personnage, le livre des sorts | oui |
| Le critique d’un point d’Agilité ou d’Intelligence | `GetCritChanceFromStat` | oui |
| Les coups qui éraflent, et ce qu’ils perdent | `GetGlancingBlowChance`, `GetGlancingBlowPenalty` | non |
| Ce que l’armure retient face à un attaquant de ce niveau | `C_PaperDollInfo.GetArmorEffectiveness` | non |
| L’énergie rendue par seconde, le mana rendu par l’Esprit | `GetPowerRegen`, `GetManaRegenFromSpirit` | non |
| L’esquive et les sorts ratés, selon l’écart de niveau | `Blizzard_UIPanels_Game/Camelot/PaperDollFrameStats.lua` | non |

**Mesurées au niveau 60 seulement.** Rien n’y dépend du niveau, elles devraient donc tenir plus bas : 5 % de coups ratés contre une créature du même niveau, 19 % de plus avec deux armes, la parade de face, la part de la puissance d’attaque dans Éviscération et dans le poison.

**Inconnues.**

- La fréquence du Poison instantané : 20 %, vérifiée en jeu par un contributeur de WoWSims qui n’a noté aucun compte (EV-0087).
- Un point de compétence d’arme qui manque : 0,04 % pour la page du client, 0,1 % pour WoWSims.
- Les coups ratés contre une créature d’un à trois niveaux de plus : 5,2, 5,4 et 9 % dans une table du client, 5,5, 6 et 8 % dans WoWSims.
- Le familier du Chasseur : les dégâts des créatures ont monté d’un cinquième depuis les mesures.

## Ce que pèse ce qui n’est pas mesuré

Chaque règle poussée jusqu’où elle pourrait aller, sur trois tenues par niveau. La dernière colonne dit de combien bouge ce qu’apporte une pièce, en points de pourcentage du DPS, dix-neuf fois sur vingt.

| Ce qui change | Total, niveau 20 | 30 | 40 | 50 | Une pièce |
| --- | ---: | ---: | ---: | ---: | ---: |
| Le poison part une fois sur trois, pas sur cinq | +4,9 % | +4,2 % | +4,1 % | +4,0 % | 0,3 à 0,8 |
| Avec deux armes, 24 % de coups ratés en plus, pas 19 | −3,2 % | −2,6 % | −2,4 % | −2,0 % | 0,1 à 0,3 |
| Éviscération n’utilise pas la puissance d’attaque | −2,5 % | −2,2 % | −2,2 % | −2,0 % | 0,1 à 0,3 |
| Quatre éraflures sur dix coups, pas une | −0,8 % | −0,7 % | −0,6 % | −0,5 % | 0,0 à 0,1 |
| **Toutes les règles au pire** | **−9,8 %** | **−8,1 %** | **−7,9 %** | **−7,0 %** | **0,3 à 0,9** |
| **Toutes les règles au mieux** | **+7,7 %** | **+6,5 %** | **+6,3 %** | **+5,9 %** | **0,3 à 0,9** |
| Au pire, une fois comptées en jeu | −2,9 % | −2,7 % | −2,6 % | −2,3 % | 0,1 à 0,3 |
| Au mieux, une fois comptées en jeu | +3,3 % | +2,7 % | +2,6 % | +2,3 % | 0,1 à 0,2 |
| Dix points de compétence manquent, selon le client | −3,7 % | −3,4 % | −3,6 % | −3,3 % | 0,2 |
| Les mêmes, selon WoWSims | −6,2 % | −5,5 % | −5,7 % | −5,1 % | 0,2 à 0,3 |
| Une créature qui lance des sorts, moitié moins d’armure | +15 % | +15 % | +18 % | +22 % | 0,2 à 0,3 |
| Une élite, moitié plus d’armure | −11 % | −12 % | −13 % | −15 % | 0,2 à 0,3 |
| Un combat de 10 secondes | +16 % | +16 % | +13 % | +9 % | 0,4 à 1,1 |
| Un combat de 40 secondes | −8 % | −9 % | −7 % | −7 % | 0,2 à 0,5 |

- **La meilleure pièce reste la même**, à 0,1 % près, dans les 165 emplacements, avec toutes les règles au pire comme au mieux.
- **L’adversaire pèse plus que les règles.** Un DPS sans le nom de la créature et la durée du combat ne voudrait rien dire.
- **Débiter ferait perdre 9 à 14 %** à un Voleur seul de ces niveaux : Éviscération emploie mieux ses points. C’est un résultat de ces combats, à vérifier en jeu.

## Ce qu’il faudrait enregistrer

| Question | Quoi compter | Combien |
| --- | --- | --- |
| Les coups ratés avec deux armes | les coups des deux mains, ceux qui ratent | 600 coups, pour séparer 19 de 24 % |
| La fréquence du poison | les coups qui touchent, les poisons | 1 600 coups, pour 2 points près |
| Éviscération à un rang d’avant le niveau 60 | ses dégâts, les points de combo, la puissance d’attaque | 50 coups sans critique |

Une demi-heure passée à se battre donne à peu près les trois : une fois vers le niveau 20, une fois vers le niveau 40, avec `/combatlog`. Le fichier contient des noms, il ne va pas dans le dépôt.

**L’addon ne peut pas le faire seul.** Après un combat, `C_DamageMeter` donne les dégâts de chaque technique, la durée et les cibles, mais ni les coups, ni les ratés, ni les critiques. `PLAYER_SWING` compte les coups des deux mains, `UNIT_SPELLCAST_SUCCEEDED` les techniques. Le journal de combat est fermé aux addons. L’addon peut donc dire si un total est juste, pas quelle règle est fausse. Rien de cela n’a été essayé en jeu.

## Classe par classe

| Ordre | Classe | Déjà mesuré avant le niveau 60 | Ce qui manque |
| ---: | --- | --- | --- |
| 1 | Voleur | les règles communes | les trois comptes du tableau précédent |
| 2 | Guerrier | trois techniques du niveau 4 au niveau 59, la rage d’un coup, celle des coups reçus | la rage des coups reçus dans son moteur : il en vit quand il est seul |
| 3 | Paladin | un sceau du niveau 13 au niveau 48, ses effets par minute, le mana | ses autres sceaux et jugements à leurs premiers rangs |
| 4 | Mage | le mana. Les premiers rangs gardent leur part de la puissance des sorts, mesurée au niveau 60 | la baguette, et le temps passé à boire, qui compte plus que le DPS |
| 5 | Chasseur | ses tirs aux niveaux 34 et 36, avant un changement du jeu | son familier à tous les niveaux |

Les cinq moteurs ont des nombres écrits pour le niveau 60. Celui du Voleur en a le moins : l’armure, le personnage nu, le dernier rang de six techniques, et aucune parade.

## Le plan

1. **Les armes du Voleur, sans DPS** : fait. L’addon compte la vitesse de la main droite et le type d’arme que ses talents récompensent. C’est l’essentiel de ce que le joueur gagnerait à choisir ses pièces en DPS.
2. **Un carnet de combats** : fait, depuis la 0.30 ([sa page](CARNET.md)). Si le joueur le demande, l’addon note chacun de ses combats dans ses propres fichiers, à tous les niveaux et pour toutes les classes. `tools/measures.py` les compte hors du jeu.
3. **Le moteur du Voleur à tout niveau.** Au niveau 60, il doit rendre les mêmes nombres au dernier chiffre. En dessous, il doit retrouver `reference.json`.
4. **La page**, en « bêta » : en mode expert, éteinte au départ, « ≈ 85 DPS, à 10 % près, contre une créature de ton niveau », en gris, à côté du DPS réel du joueur. Une pièce s’écrit en part du DPS, jamais « mieux » ni « moins bien ».
5. **Classe par classe**, quand les combats enregistrés retrouvent le calcul à 10 % près.
6. **Les autres classes**, dans l’ordre du tableau, chacune avec sa copie de WoWSims et ses propres mesures.

### Les risques

- **Un nombre se croit plus qu’une phrase.** Un total faux de 10 % ferait douter de ceux du niveau 60, qui sont à moins de 0,5 % de WoWSims en moyenne.
- **Un joueur qui monte de niveau ne joue pas comme le calcul** : il ouvre camouflé, étourdit, change de cible, s’enfuit. Le petit combat ne fait rien de tout cela. Le compteur du joueur dirait moins.
- **WoWSims ne prend pas ces niveaux en charge.** La copie est à refaire à chaque révision, et une erreur commune aux deux programmes ne se verrait pas.
- **Le jeu change encore.** Une mesure faite aujourd’hui peut être à refaire.
- **Aucun vrai combat n’a encore été comparé**, même au niveau 60 ([ce qui reste à essayer](../ETAT.md#à-essayer-en-jeu)).

## Refaire l’étude

~~~sh
python tools/below60/study.py evidence                                # les 126 nombres
python tools/below60/study.py engine                                  # le moteur de DeltaSim
python tools/below60/reference.py                                     # WoWSims, aux mêmes niveaux
python tools/below60/study.py order 40 --outfits 12 --fights 500      # l’ordre de l’addon et celui des combats
python tools/below60/study.py unknown 40 --outfits 3 --fights 250     # ce que pèse chaque inconnue
~~~

`evidence.json` garde chaque nombre avec sa fiche de WoWSims, et dit lesquelles sont laissées de côté. `fight.lua` est le petit combat, chaque règle avec sa source. `reference.py --make` refait la copie de WoWSims avec trois changements : le niveau, le dernier rang connu, le personnage nu. Il demande Go et la [référence installée](../tests/README.md#la-référence).
