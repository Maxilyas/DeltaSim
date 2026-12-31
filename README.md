[![DeltaSim, l’addon qui dit si une pièce améliore ton personnage](docs/media/deltasim.gif)](docs/GUIDE.md)

<p align="center">
  <strong>0.48.4</strong>　·　<a href="docs/GUIDE.md">Guide de jeu</a>　·　<a href="docs/GUIDE.en.md">English guide</a>　·　<a href="VALIDATION.md">Précision</a>　·　<a href="CONTRIBUTING.md">Contribuer</a>　·　<a href="LICENSE">MIT</a>
</p>

**DeltaSim** te dit dans WoW Forever si une pièce améliore ton personnage, où trouver mieux, et ce que donnerait n’importe quelle tenue. Les neuf classes, du niveau 1 au niveau 60.

- **Au survol d’un objet**, deux lignes : mieux ou moins bien, de combien de DPS, et une barre de couleur. Dans tes sacs, sur un butin, devant une récompense de quête. **Tu n’as rien d’autre à faire.** Le nombre vient de combats simulés dans le jeu, à ton niveau, [dès le niveau 10](docs/GUIDE.md#un-dps-à-ton-niveau-en-bêta) et pour tous les rôles qui font des dégâts. Un Guerrier ou un Paladin Protection et un Druide Ours de niveau 60 lisent combien de temps ils tiennent sans soins, leur menace et leur DPS. Un Prêtre Discipline ou Sacré, un Paladin Sacré, un Chaman et un Druide Restauration de niveau 60 lisent les soins par seconde que leur mana peut tenir. Avant, une bêta leur dit [de combien ils tiendraient ou soigneraient de plus](docs/GUIDE.md#un-dps-à-ton-niveau-en-bêta).
- **Rien ne s’ouvre tout seul.** Une flèche marque la récompense à prendre et ce qui est mieux dans tes sacs. Tu préfères être accompagné ? [Un seul bouton](docs/GUIDE.md#être-accompagné) ouvre une fenêtre devant une quête, un jet de butin et à chaque niveau.
- **Dans tes vrais combats**, ton DPS ou tes soins lus dans le compteur du jeu, à tous les niveaux : technique par technique, arme par arme, niveau après niveau.
- **Sur la carte des objectifs**, les lieux du plus facile au plus dur, selon ce que tu as déjà vaincu. Et la meilleure tenue de tout le jeu pour ton personnage.
- **Dans l’Atelier**, tout ce que tu veux essayer : pièces, enchantements, talents, potions, adversaire, lieu. Chaque choix montre ce qu’il rapporte avant le clic.

DeltaSim n’équipe rien, n’achète rien et ne lance aucun jet de dés à ta place.

**In English.** DeltaSim tells you, inside WoW Forever, whether an item is an upgrade, where to find better, and what any outfit would do on your character. All nine classes, level 1 to 60. The addon follows the language of your game. Start with the [English guide](docs/GUIDE.en.md).

<details>
<summary>Voir la fenêtre</summary>

![Ce que tes sacs contiennent de mieux](docs/media/equipement.jpg)
![Où trouver mieux, du plus facile au plus dur](docs/media/objectifs.jpg)
![L’Atelier : tout le jeu sur ton personnage d’essai](docs/media/atelier-pieces.jpg)
![La carte d’un niveau](docs/media/carte-23.png)

*Aperçus hors jeu, avec un personnage et des icônes de démonstration.*

</details>

### Premier essai

1. Le plus simple : installe **DeltaSim** avec l’application CurseForge, depuis [sa fiche](https://www.curseforge.com/wow/addons/deltasim). Les versions suivantes arrivent toutes seules.
2. À la main : ferme WoW, prends **DeltaSim-0.48.4.zip** dans les [versions publiées](https://github.com/Maxilyas/DeltaSim/releases) et décompresse-le dans `Interface/AddOns`, ou copie le [dossier DeltaSim](DeltaSim) depuis les sources. Vérifie le chemin `Interface/AddOns/DeltaSim/DeltaSim.toc`.
3. Connecte ton personnage et tape **`/dsim`** hors combat. Cinq étapes te font visiter.

| Tu veux… | Commande |
| --- | --- |
| Savoir où trouver mieux | `/dsim objectifs` |
| Essayer une pièce, un talent, une potion | `/dsim atelier` |
| Chercher la meilleure tenue | `/dsim tenue` |
| Comparer un objet que tu n’as pas | `/dsim butin` suivi du lien |

Tes réglages sont conservés d’une version à l’autre.

<sub>Modèles adaptés de <a href="https://github.com/wowsims/forever">WoWSims Forever</a> · <a href="docs/MOTEUR.md">Moteur</a> · <a href="docs/CLASSES.md">Classes</a> · <a href="docs/VOLEUR-CHASSEUR-PALADIN.md#les-effets-qui-ne-sont-pas-comptés">Effets non comptés</a> · <a href="ETAT.md">État du projet</a> · <a href="ROADMAP.md">Feuille de route</a></sub>
