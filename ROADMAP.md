# DeltaSim • feuille de route et historique

## Ce qui vient

Sans date. L’ordre peut changer avec les retours des joueurs.

1. **Confirmer la 0.27 en jeu.** Presque tout a été vérifié dans un client simulé : [ce qui reste à voir](ETAT.md#à-essayer-en-jeu).
2. **Sortir sur CurseForge.** La fiche existe et GitHub y envoie chaque version, en bêta : CurseForge doit encore les approuver. Le passage à stable vient après l’essai en jeu ([le réglage](docs/PUBLIER.md#5-les-réglages-facultatifs)).
3. **Corriger [douze effets du Voleur](docs/VOLEUR-CHASSEUR-PALADIN.md#douze-effets-du-voleur-mal-comptés)** mal comptés, dans la prochaine version.
4. **Un DPS avant le niveau 60 ?** Rien ne permet encore de le vérifier. [Ce qu’il faudrait](ETAT.md#décision-ouverte--un-dps-avant-le-niveau-60), à commencer par des combats de progression enregistrés sur la machine du joueur, à sa demande.
5. **Des combats simulés pour le Démoniste, le Prêtre, le Chaman et le Druide**, l’un après l’autre, comparés à WoWSims comme les cinq premières classes. Pas de moteur sans cette mesure.
6. **La 1.0**, quand l’addon aura servi à d’autres joueurs sans surprise.

Le reste du travail est dans [ETAT.md](ETAT.md#à-faire-dans-le-code). Une idée ou un défaut se signale dans les [demandes GitHub](https://github.com/Maxilyas/DeltaSim/issues).

## Historique

Les mêmes notes en anglais, version par version, sont dans [la fiche CurseForge](docs/CURSEFORGE.md).

### 0.27.1 · 22 décembre 2026 · Une page qui ne se perd plus

- Corrigé : au niveau 60, « Sur la carte » pouvait perdre la page Objectifs jusqu’au prochain `/reload`.
- Corrigé : passer des points aux DPS, ou atteindre le niveau 60 fenêtre ouverte, perdait la même page un moment.
- Corrigé : la race des Skyborne n’était pas reconnue. Un Voleur lisait « Race inconnue », les autres classes prenaient les statistiques d’un humain.
- Le total de la dernière session revient dès la connexion, même quand le client arrondit les nombres qu’il enregistre.

### 0.27.0 · 22 décembre 2026 · Des réponses sans attendre

- Une estimation d’abord, en gris avec « ≈ », puis des combats pour les seules pièces qui comptent : environ cinq fois moins de combats pour le même conseil ([comment](docs/MOTEUR.md#lestimation)).
- Fenêtre fermée, DeltaSim prépare ton total et tes objectifs. Le plus souvent, tout est là quand tu l’ouvres.
- Combats simulés pour le [Mage](docs/MAGE.md) et pour le [Guerrier](docs/GUERRIER.md) Armes ou Fureur.
- « Raid complet » donne leurs consommables au Chasseur, au Paladin et au Guerrier. Deux élixirs de la même statistique ne s’additionnent plus.
- Trois rôles pour le Paladin : Vindicte, Sacré, Protection.
- Avant le niveau 60, une pièce qui coûte un peu et rapporte clairement plus est proposée. Celles des niveaux suivants ont leur colonne.
- Les poisons du Voleur se comparent par paire, une main avec l’autre.
- « Essayer » garde l’enchantement de la pièce remplacée, et la page le nomme.
- La page Équipement dit ce que tu peux gagner sans nouvelle pièce : poisons, armes échangées, enchantements et talents oubliés.
- Avec Auctionator, l’hôtel des ventes est un lieu de la carte. Les pièces réservées à l’autre faction ne sont plus proposées.

### 0.26.1 · 22 décembre 2026 · Essayer et revenir

- Tant qu’une pièce est à l’essai, la barre du bas est dorée, avec « Reprendre ma tenue ».
- Tous les emplacements sur une rangée, avec ce que chacun peut gagner. Une pièce glissée sur la fenêtre reçoit sa réponse.
- Ton DPS sous ton niveau, sur la fiche du personnage. Des images pour les lieux.
- Corrigé : vider une main puis revenir à sa tenue perdait le poison et la pierre de cette main.

### 0.26.0 · 22 décembre 2026 · Les neuf classes

- Guerrier, Mage, Démoniste, Prêtre, Chaman et Druide, du niveau 1 au niveau 60, comparés par leurs statistiques ([ce que chacun reçoit](docs/CLASSES.md)).
- Le rôle décide des statistiques qui comptent. Il suit les talents, et le joueur peut le changer.
- Une seule table d’objets, 11 484 pièces : l’addon se charge un tiers plus vite.

### 0.25.0 · 22 décembre 2026 · Talents, tenue d’un autre, anglais

- [Mes meilleurs talents](docs/ATELIER.md#mes-meilleurs-talents) et « Régler ma façon de jouer ».
- La tenue d’un autre joueur, lue à la demande et comparée pièce par pièce.
- Partager une réponse dans la discussion. Ma progression, une marche par changement de tenue.
- Toute l’interface en anglais.

### 0.24.0 · 22 décembre 2026 · Une seule fenêtre

- [Cinq pages](docs/FENETRE.md) à côté de la fenêtre du personnage, à la place des neuf onglets d’avant.
- [Les lieux du plus facile au plus dur](docs/OBJECTIFS.md), et la tenue idéale.
- [L’Atelier](docs/ATELIER.md) : chaque pièce, talent, potion et adversaire montre ce qu’il rapporte avant le clic.
- [La progression](docs/PROGRESSION.md) : une carte par niveau, une voie de talents, et dès le niveau 50 les pièces à garder pour le 60.
- [Un moteur refait](docs/MOTEUR.md) : deux tenues comparées partagent la même chance. Il faut 7 à 17 fois moins de combats pour la même précision.

### 0.22 et 0.23 · 22 décembre 2026

- Un nouveau dessin des petites fenêtres, puis une fenêtre principale. Remplacés par la 0.24.0.
- Une quête qui ne donne qu’une récompense est comparée aussi.

### 0.20 et 0.21 · 21 décembre 2026 · Quêtes et pièces oubliées

- [Les récompenses de quête](docs/QUETES.md) comparées à côté du donneur de quête.
- À la montée de niveau, [les pièces déjà possédées](docs/RAPPELS.md) qui deviennent portables et font mieux.
- Les combats se prolongent quand le hasard décidait de l’emplacement d’un bijou ou d’un anneau. Deux bijoux à recharge partagée s’activent dans le meilleur ordre.

### 0.19.0 · 21 décembre 2026 · Du niveau 1 au niveau 60

- Le Voleur, le Chasseur et le Paladin comparent les statistiques des pièces avant le niveau 60, sans DPS inventé.
- 3 500 objets de progression de plus. Solo, Donjon et Raid en un clic.

### 0.18 · 20 et 21 décembre 2026 · Les combats vérifiés

- Les moteurs du Voleur, du Chasseur et du Paladin relus règle par règle contre WoWSims ([ce qu’il faut en retenir](docs/VOLEUR-CHASSEUR-PALADIN.md)).
- Une à huit cibles, la recherche d’une tenue dans les sacs, la comparaison avec un vrai combat.
- L’addon s’appelle DeltaSim. Avant, il s’appelait RogueSim.

### La précision, d’une version à l’autre

Écart moyen avec WoWSims, à une cible :

| | 0.13 | 0.18.0 | 0.18.2 | Depuis la 0.24 |
| --- | ---: | ---: | ---: | ---: |
| Voleur | 0,55 % | 0,24 % | 0,24 % | 0,24 % |
| Chasseur | 1,12 % | 0,41 % | 0,32 % | 0,30 % |
| Paladin | 2,37 % | 0,48 % | 0,38 % | 0,47 % |

La hausse du Paladin vient du tirage, pas des règles ([explication](docs/MOTEUR.md#écart-avec-wowsims)).
