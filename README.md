[![DeltaSim · Ce butin augmente ton DPS ? Trois comparaisons simulées sur 2 000 combats.](docs/media/deltasim.gif)](docs/GUIDE.md)

<p align="center">
  <strong>0.23.1</strong>　·　<a href="docs/GUIDE.md">Guide de jeu</a>　·　<a href="VALIDATION.md">Précision</a>　·　<a href="CONTRIBUTING.md">Contribuer</a>　·　<a href="LICENSE">MIT</a>
</p>

**DeltaSim** te dit dans WoW Forever si une pièce améliore ton personnage. Survole un objet dans tes sacs, à la banque ou sur un butin.

- **Du niveau 1 au niveau 59**, les écarts avec la pièce portée : arme, statistiques, armure, niveau requis. Et où trouver mieux.
- **À la montée de niveau**, les pièces de tes sacs que tu peux enfin porter et qui dépassent les tiennes.
- **Devant un donneur de quête**, les récompenses comparées côte à côte, ou une seule comparée à ta pièce.
- **Au niveau 60**, le gain ou la perte de DPS simulé, avec sa marge d’erreur.

Les deux pièces sont comparées avec l’enchantement porté, ou sans enchantement si la pièce équipée n’en a pas.

<details>
<summary>Voir la progression, la fiche et la comparaison de butin</summary>

![Ce que tes sacs contiennent de mieux](docs/media/essentiel-personnage.jpg)
![Un Voleur de niveau 27](docs/media/progression-personnage.jpg)
![Où trouver mieux au niveau 27](docs/media/progression-pistes.jpg)
![Comparer la main droite et la main gauche dans Sacs et butin](docs/media/sacs.png)
![Fiche de simulation du personnage](docs/media/resume.png)

*Aperçus hors jeu avec une fiche et des icônes de démonstration.*

</details>

### Premier essai

1. Ferme WoW. Si tu utilisais RogueSim, déplace son dossier hors de `Interface/AddOns`.
2. Décompresse **DeltaSim-0.23.1.zip** dans `Interface/AddOns`, ou copie le [dossier DeltaSim](DeltaSim) depuis les sources. Vérifie le chemin `Interface/AddOns/DeltaSim/DeltaSim.toc`.
3. Connecte ton **Voleur**, **Chasseur** ou **Paladin**. Tape **`/dsim`** hors combat.

| Tu veux… | Commande |
| --- | --- |
| Comparer un objet, même absent de tes sacs | `/dsim butin` suivi du lien |
| Chercher une tenue dans tes sacs et ta banque ouverte | `/dsim tenue` |
| Savoir où trouver mieux | `/dsim up` |
| Ouvrir les neuf onglets détaillés, puis revenir | `/dsim expert`, `/dsim essentiel` |

Les essais laissent ton personnage intact. Tes réglages sont conservés d’une version à l’autre. Si la marge d’erreur recouvre zéro, affine le calcul avant de départager les pièces.

<sub>Modèles adaptés de <a href="https://github.com/wowsims/forever">WoWSims Forever</a> · <a href="docs/C3.md">Effets encore partiels</a> · <a href="ROADMAP.md">Journal</a></sub>
