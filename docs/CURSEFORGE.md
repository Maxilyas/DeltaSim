# DeltaSim · Préparation de la fiche CurseForge

| Champ | Valeur |
| --- | --- |
| Nom du projet | DeltaSim |
| Jeu | World of Warcraft · Forever |
| Langue de l’interface | Français |
| Avatar | [PNG 400 × 400](media/deltasim.png) |
| Animation de présentation | [GIF](media/deltasim.gif) · exemples de simulation, chiffres du [banc d’essai](../tests/loot_comparison.json) |
| Archive | `DeltaSim-0.23.1.zip` · dossier unique `DeltaSim` |
| Licence | [MIT, mentions du projet et de WoWSims](../LICENSE) |
| Version proposée | 0.23.1 · bêta en attendant les vérifications sur le client Forever |

## Summary

Is this item an upgrade? Compare gear and loot in WoW Forever, from your first dagger to raid gear.

## Description

**Is this drop an upgrade?** DeltaSim answers on the item tooltip for your Rogue, Hunter or Paladin, without leaving the game. The interface is in French.

- **Levels 1 to 59.** See what changes against the piece you wear: weapon damage, stats, armor and required level. The Progression page shows where to find better gear within your reach. No DPS is claimed, because the reference simulator only covers level 60.
- **Level ups.** Pieces you already own are named the moment they become wearable and better than yours.
- **Quest rewards.** Choices are compared side by side next to the quest giver. If nothing helps you, the best vendor price is shown.
- **Level 60.** See the simulated DPS gain or loss with its margin of error.

- Hover over loot or items in your bags and open bank. Each candidate uses the enchant already on that slot, including an empty enchant.
- Test gear you do not own. Compare talents, raid buffs, consumables, target types and fight lengths.
- Look for gear combinations and review damage by ability. When two options are too close to call, run more simulations.

Type **`/dsim`** out of combat to start. Try **`/dsim tenue`** for gear sets and **`/dsim up`** to browse upgrades. Calculations run locally. DeltaSim never equips, buys or rolls for items.

**Upgrading from RogueSim?** Move the old folder out of `Interface/AddOns` before installing. DeltaSim starts with new settings. Simulations are estimates. Some effects still need measurements and are marked as partial.

---

**Ce butin améliore ton DPS ?** DeltaSim répond au survol pour ton Voleur, Chasseur ou Paladin. Du niveau 1 au 59, il montre les écarts avec la pièce portée et où trouver mieux. Au niveau 60, il simule le gain ou la perte de DPS avec sa marge.

- Survole un objet dans tes sacs, à la banque ouverte ou dans le butin. Les deux pièces gardent le même enchantement.
- Essaie du matériel que tu ne possèdes pas. Modifie tes talents, tes buffs, tes consommables et la durée du combat.
- Compare des tenues et consulte les dégâts par technique. Si le résultat est incertain, augmente le nombre de combats.

Ouvre **`/dsim`** hors combat. Essaie **`/dsim tenue`** pour les combinaisons de pièces et **`/dsim up`** pour les améliorations. Tout est calculé localement. DeltaSim ne modifie pas ton personnage et ne choisit jamais un jet de butin à ta place.

**Ancienne installation de RogueSim** — Déplace l’ancien dossier hors de `Interface/AddOns` avant d’installer DeltaSim. Les réglages repartent de zéro. Les résultats restent des estimations. Les effets qui demandent encore des mesures sont signalés dans l’interface.

## Changelog · 0.23.1

- Every character opens the new main window once, even if the nine tabs had been chosen in an earlier version.
- The installed version is shown in the window.
- Bag comparisons no longer stop when the client answers an item request at once.

## Changelog · 0.23.0

- New main window: your character in front of the portal, the pieces you own that beat yours, and a Settings page in plain words.
- Everyone now opens this window. The nine detailed tabs are one page away, and a character that chose them keeps them.
- Quests with a single reward are now compared with the piece you wear.
- Window size can be set from 80 to 110 %.

## Changelog · 0.22.0

- New look for quest rewards, group loot and level-up reminders: engraved gold, leather and parchment, with original textures.
- The answer comes first: an emerald, amber or ruby stone and a few words, then a gauge that shows the margin.
- Quest rewards are shown side by side, with a ribbon on the one to take.

## Changelog · 0.21.2

- Group loot window: the comparison keeps running in the background when sixty fights cannot tell which slot is better. The roll on screen goes first.
- Long item names no longer run over the numbers.

## Changelog · 0.21.1

- Quest rewards at level 60: the comparison keeps running in the background when sixty fights cannot tell which trinket or ring slot is better.
- Two on-use trinkets with a shared cooldown: the stronger one is used first, in either slot.
- Each slot shows its margin in the tooltip of a reward.

## Changelog · 0.21.0

- Level-up reminder: owned pieces that become wearable and beat the ones you wear, from your bags and the last known content of your bank.
- One chat line at login when a better piece was forgotten.
- Mail and plate warnings disappear when the game confirms that your character can wear them.

## Changelog · 0.20.0

- Quest reward choices are compared next to the quest giver, before and at level 60. DeltaSim never selects a reward.
- When no choice is an upgrade, the piece with the best vendor price is pointed out.

## Changelog · 0.19.0

- New Essential view with three pages: Character, Equipment and Progression. The nine expert tabs stay one click away, and your settings are kept.
- Leveling support for Rogue, Hunter and Paladin: stat differences on every tooltip from level 1, 3,500 more leveling items, and suggestions with their source.
- Named combat contexts at level 60: solo, dungeon, raid or your own settings.

## Changelog · 0.18.2

- New DeltaSim folder and independent settings. Open with `/dsim` or `/deltasim`.
- Reviewed 59 item effects and Grand Crusader. Added target families and support for measured summon damage.
- Improved Hunter projectile and trap timing. Updated weapon comparison tooltips and added elapsed simulation time.

## Avant envoi · notes pour la maintenance

**Projet repoussé le 21 décembre 2026.** Reprendre après des essais en jeu. Restent à faire : retirer ou remplacer les composants d’enchantement (point 2), par exemple avec `C_TradeSkillUI.GetRecipeSchematic`, et traduire l’interface en anglais.

1. Vérifier la [politique de modération](https://support.curseforge.com/support/solutions/articles/9000197279-moderation-policies) pour le nom, l’avatar et la présentation bilingue. Utiliser les textes Summary et Description ci-dessus. Choisir la branche et les versions de jeu proposées par le portail uniquement si elles correspondent au client Forever testé. Vérifier le [nom du dossier et du manifeste](https://support.curseforge.com/support/solutions/articles/9000209856-multi-toc-for-world-of-warcraft-addons).
2. Conserver les crédits de WoWSims. Les quantités numériques des recettes d’enchantement ont été relevées dans NaowhForever ProfessionsData. Confirmer les conditions de réutilisation de cette source avant diffusion publique ou régénérer les quantités depuis une source autorisée. Aucun fichier de cet addon n’est embarqué. Vérifier les liens publics avant de les ajouter à la fiche.
3. Rejouer les [contrôles en jeu](../tests/README.md#liste-de-contrôle-sur-le-client) sur une installation propre. Ajouter les captures du client après avoir masqué les informations personnelles.
4. Utiliser l’archive de distribution vérifiée et l’avatar séparé. Le ZIP automatique du dépôt contient aussi les outils et ne convient pas à l’installation directe.
