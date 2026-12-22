# DeltaSim · Préparation de la fiche CurseForge

| Champ | Valeur |
| --- | --- |
| Nom du projet | DeltaSim |
| Jeu | World of Warcraft · Forever |
| Langues de l’interface | Français, anglais |
| Avatar | [PNG 400 × 400](media/deltasim.png) |
| Animation de présentation | [GIF anglais](media/en/deltasim.gif), [GIF français](media/deltasim.gif) · écrans de l’addon avec un personnage de démonstration |
| Archive | `DeltaSim-0.26.0.zip` · dossier unique `DeltaSim` |
| Licence | [MIT, mentions du projet et de WoWSims](../LICENSE) |
| Version proposée | 0.26.0 · bêta en attendant les vérifications sur le client Forever |

## Summary

Is this item an upgrade? Compare gear and loot in WoW Forever, from your first dagger to raid gear.

## Description

**Is this drop an upgrade?** DeltaSim answers on the item tooltip for all nine classes, without leaving the game. The interface is in English or in French.

- **Any item, right where you see it.** Better, worse or too close to call. At level 60, for the Rogue, the Hunter and the Paladin, the DPS gain comes from full fights simulated inside the game, with its margin of error and the abilities behind it.
- **As you play it.** Warrior, Mage, Warlock, Priest, Shaman and Druid compare stats at every level, with the ones that count for your role: to kill, to survive or to heal. At level 60, the roles whose weights WoWSims publishes also get points. No DPS is claimed for them.
- **From level 1.** Before level 60, the stats of both pieces are compared. No DPS is claimed, because the reference simulator only covers level 60. From level 50, a piece worth keeping for 60 says so.
- **Every level up**, one small card: what to wear, which talent comes next, what to learn, and the dungeon now within your reach.
- **Where to go next.** Places sorted from easy to hard, based on the bosses you already killed. Follow one and it stays on screen.
- **Your ideal gear.** The best outfit in the whole game for your talents, your race and your fights, found in a minute or two and kept as a goal.
- **The workshop.** Try any piece, enchant, talent, potion, raid buff, target or place. Each choice shows what it brings before you click.
- **Quest rewards and loot rolls** compared side by side. DeltaSim never equips, buys, learns or rolls for you.

Type **`/dsim`** out of combat, or use the addon menu beside the minimap. Everything is computed on your computer.

**Upgrading from RogueSim?** Move the old folder out of `Interface/AddOns` before installing. Simulations are estimates checked against WoWSims. The few effects that are not counted are named on the pieces that have them.

---

**Ce butin améliore ton DPS ?** DeltaSim répond au survol pour les neuf classes, du niveau 1 au niveau 60.

- **N’importe quel objet, là où tu le vois.** Mieux, moins bien ou trop proche pour trancher. Au niveau 60, pour le Voleur, le Chasseur et le Paladin, le gain vient de combats complets simulés dans le jeu, avec sa marge et les techniques qui le portent.
- **Comme tu joues.** Guerrier, Mage, Démoniste, Prêtre, Chaman et Druide comparent les statistiques à tous les niveaux, celles qui comptent pour leur rôle : tuer, tenir ou soigner. Au niveau 60, les rôles dont WoWSims publie les poids ont aussi des points. Aucun DPS n’est annoncé pour eux.
- **Dès le niveau 1.** Avant le niveau 60, les statistiques des deux pièces sont comparées, sans inventer de DPS. À partir du niveau 50, une pièce à garder pour la suite est signalée.
- **À chaque niveau**, une petite carte : quoi mettre, quel talent placer, quoi apprendre, et le donjon à ta portée.
- **Où aller ensuite.** Les lieux du plus facile au plus dur, selon les boss que tu as déjà tués.
- **Ta tenue idéale.** La meilleure de tout le jeu pour tes talents, ta race et tes combats, gardée comme but.
- **L’Atelier.** Essaie une pièce, un enchantement, un talent, une potion, un adversaire ou un lieu. Chaque choix montre ce qu’il rapporte avant le clic.

Tape **`/dsim`** hors combat, ou passe par le menu d’addons de la mini-carte. Tout est calculé sur ton ordinateur. DeltaSim ne modifie jamais ton personnage.

**Ancienne installation de RogueSim** — Déplace l’ancien dossier hors de `Interface/AddOns` avant d’installer DeltaSim. Les résultats sont des estimations vérifiées contre WoWSims. Les quelques effets qui ne sont pas comptés sont nommés sur les pièces concernées.

## Changelog · 0.27.0

- Try an item and come back: while something is on trial, the bar at the bottom turns gold on every page, with one picture for each trial and “Back to my gear”.
- All your slots in one row, with what each one can gain. Your own item is the zero line of every comparison.
- Drop an item from your bags on the window: DeltaSim tells you what it is worth.
- Your DPS under your level, on the character sheet.
- Pictures for raids, dungeons, targets and the stages of the map.
- Fixed: emptying a hand, then going back to your gear, lost its poison and its sharpening stone.

## Changelog · 0.26.0

- All nine classes, from level 1 to 60. Warrior, Mage, Warlock, Priest, Shaman and Druid get everything that needs no simulated fight: bags, loot, quest rewards, the card of each level, places to go, talent road. At level 60, WoWSims weights give points where they exist.
- Your role decides which stats count: a Druid can be a cat, a bear, a moonkin or a healer. DeltaSim reads it from your talents, and you can change it.
- Lighter: the addon loads about a third faster and needs less memory while loading.

## Changelog · 0.25.0

- My best talents: which points to move for your gear, your buffs and your fight, and what they bring. Utility points are named, and one click keeps them.
- Tune the way I play: the same search for the habits of your rotation. The best outfit can chain all three.
- The outfit of another player of your class, read on request and compared item by item.
- Share: one sentence with its links in your chat line. You decide to send it.
- My progress: one step for each change of gear at level 60.
- The whole interface in English. It follows the language of the game, and the settings can change it.

## Changelog · 0.24.0

- One window, five pages: Gear, Goals, Fight, Workshop, Settings. It docks beside the character window. The nine expert tabs are gone, and everything they did is in these pages.
- Goals: places sorted by difficulty from the bosses you already killed, the gain of all their pieces worn together, and your ideal outfit in the whole game.
- Workshop: every piece, enchant, talent, consumable, debuff, habit and place shows what it brings before you click.
- One card per level: what to wear, talent to place, spells to learn, new dungeon. A way to any known build, point by point. From level 50, pieces worth keeping for level 60.
- Engine: both sides of a comparison now share the same luck, so the same certainty needs 7 to 17 times fewer fights, and each fight runs about twice as fast.
- Items that are stronger in a forest, in the snow, in a city or at night are now counted when you choose the place of the fight.
- Every number explains itself: the abilities behind it, "at least" when an effect is not counted, and a small "?" that tells where it comes from.
- Reagents of enchants are read from the game.
- Entry in the addon menu of the minimap, key binding, guided tour, item and quest names in the language of the game, window size up to 130 %.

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

**Projet repoussé le 21 décembre 2026.** Reprendre après des essais en jeu et la version anglaise de l’interface.

1. Vérifier la [politique de modération](https://support.curseforge.com/support/solutions/articles/9000197279-moderation-policies) pour le nom, l’avatar et la présentation bilingue. Utiliser les textes Summary et Description ci-dessus. Choisir la branche et les versions de jeu proposées par le portail uniquement si elles correspondent au client Forever testé. Vérifier le [nom du dossier et du manifeste](https://support.curseforge.com/support/solutions/articles/9000209856-multi-toc-for-world-of-warcraft-addons).
2. Conserver les crédits de WoWSims. Depuis la 0.24.0, aucune donnée d’un autre addon n’est embarquée : les composants d’enchantement sont lus dans le jeu avec `C_TradeSkillUI.GetRecipeSchematic`. Vérifier les liens publics avant de les ajouter à la fiche.
3. Rejouer les [contrôles en jeu](../tests/README.md#liste-de-contrôle-sur-le-client) sur une installation propre. Ajouter les captures du client après avoir masqué les informations personnelles.
4. Utiliser l’archive de distribution vérifiée et l’avatar séparé. Le ZIP automatique du dépôt contient aussi les outils et ne convient pas à l’installation directe.
