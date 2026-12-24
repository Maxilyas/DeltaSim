[![DeltaSim, l’addon qui dit si une pièce améliore ton personnage](docs/media/deltasim.gif)](docs/GUIDE.md)

<p align="center">
  <strong>0.33.0</strong>　·　<a href="docs/GUIDE.md">Guide de jeu</a>　·　<a href="docs/GUIDE.en.md">English guide</a>　·　<a href="VALIDATION.md">Précision</a>　·　<a href="CONTRIBUTING.md">Contribuer</a>　·　<a href="LICENSE">MIT</a>
</p>

**DeltaSim** te dit dans WoW Forever si une pièce améliore ton personnage, où trouver mieux, et ce que donnerait n’importe quelle tenue. Les neuf classes, du niveau 1 au niveau 60.

- **Au survol d’un objet**, dans tes sacs, sur un butin ou une récompense de quête : mieux, moins bien ou incertain, sur une barre de couleur, dès le niveau 1. Au niveau 60, le gain de DPS et sa marge, calculés par de vrais combats simulés dans le jeu, pour tous les rôles qui font des dégâts sauf le Prêtre Châtiment. Lui, les tanks et les soigneurs comparent les statistiques, [selon le rôle que tu joues](docs/GUIDE.md#ta-classe-et-ton-rôle). Cinq classes ont en plus, dès le niveau 10, un [DPS à leur niveau, en bêta](docs/GUIDE.md#un-dps-à-ton-niveau-en-bêta) : Paladin Vindicte, Voleur, Guerrier, Mage et Chasseur.
- **À chaque niveau**, une petite carte : quoi mettre, quel talent placer, quoi apprendre, quel donjon est à ta portée.
- **Dans tes vrais combats**, ton DPS lu dans le compteur du jeu, à tous les niveaux : technique par technique, arme par arme, niveau après niveau.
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
2. À la main : ferme WoW, prends **DeltaSim-0.33.0.zip** dans les [versions publiées](https://github.com/Maxilyas/DeltaSim/releases) et décompresse-le dans `Interface/AddOns`, ou copie le [dossier DeltaSim](DeltaSim) depuis les sources. Vérifie le chemin `Interface/AddOns/DeltaSim/DeltaSim.toc`.
3. Connecte ton personnage et tape **`/dsim`** hors combat. Cinq étapes te font visiter.

| Tu veux… | Commande |
| --- | --- |
| Savoir où trouver mieux | `/dsim objectifs` |
| Essayer une pièce, un talent, une potion | `/dsim atelier` |
| Chercher la meilleure tenue | `/dsim tenue` |
| Comparer un objet que tu n’as pas | `/dsim butin` suivi du lien |

Tes réglages sont conservés d’une version à l’autre.

<sub>Modèles adaptés de <a href="https://github.com/wowsims/forever">WoWSims Forever</a> · <a href="docs/MOTEUR.md">Moteur</a> · <a href="docs/CLASSES.md">Classes</a> · <a href="docs/VOLEUR-CHASSEUR-PALADIN.md#les-effets-qui-ne-sont-pas-comptés">Effets non comptés</a> · <a href="ETAT.md">État du projet</a> · <a href="ROADMAP.md">Feuille de route</a></sub>
