[![DeltaSim · Ce butin augmente ton DPS ? Trois comparaisons simulées sur 2 000 combats.](docs/media/deltasim.gif)](docs/GUIDE.md)

<p align="center">
  <strong>0.18.2</strong>　·　<a href="docs/GUIDE.md">Guide de jeu</a>　·　<a href="VALIDATION.md">Précision</a>　·　<a href="CONTRIBUTING.md">Contribuer</a>　·　<a href="LICENSE">MIT</a>
</p>

**DeltaSim** estime le gain ou la perte de DPS directement dans WoW Forever. Survole un objet dans tes sacs, à la banque ou sur un butin. Les deux pièces sont comparées avec l’enchantement porté, ou sans enchantement si la pièce équipée n’en a pas.

<details>
<summary>Voir la fiche et la comparaison de butin</summary>

![Comparer la main droite et la main gauche dans Sacs et butin](docs/media/sacs.png)
![Fiche de simulation du personnage](docs/media/resume.png)

*Aperçus hors jeu avec une fiche et des icônes de démonstration.*

</details>

### Premier essai

1. Ferme WoW. Si tu utilisais RogueSim, déplace son dossier hors de `Interface/AddOns`.
2. Décompresse **DeltaSim-0.18.2.zip** dans `Interface/AddOns`, ou copie le [dossier DeltaSim](DeltaSim) depuis les sources. Vérifie le chemin `Interface/AddOns/DeltaSim/DeltaSim.toc`.
3. Connecte ton **Voleur**, **Chasseur** ou **Paladin** de niveau 60. Tape **`/dsim`** hors combat.

| Tu veux… | Commande |
| --- | --- |
| Comparer un objet, même absent de tes sacs | `/dsim butin` suivi du lien |
| Chercher une tenue dans tes sacs et ta banque ouverte | `/dsim tenue` |
| Choisir les prochains donjons à viser | `/dsim up` |

Les essais laissent ton personnage intact. La 0.18.2 démarre avec une sauvegarde neuve. Si la marge d’erreur recouvre zéro, affine le calcul avant de départager les pièces.

<sub>Modèles adaptés de <a href="https://github.com/wowsims/forever">WoWSims Forever</a> · <a href="docs/C3.md">Effets encore partiels</a> · <a href="ROADMAP.md">Journal</a></sub>
