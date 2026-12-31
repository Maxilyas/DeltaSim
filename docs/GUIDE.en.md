# DeltaSim 0.49.0 • Player guide

[Home](../README.md) · [Accuracy](../VALIDATION.md) · [Contributing](../CONTRIBUTING.md) · [Français](GUIDE.md)

DeltaSim answers one question: **does this item improve my character?** It follows the nine classes from level 1 to level 60. The roles that deal damage also have simulated fights at level 60: [your class and your role](#your-class-and-your-role). It never changes your character: nothing is equipped, bought, learned or rolled on for you.

## Install

1. Close WoW.
2. Install DeltaSim with the CurseForge app ([its page](https://www.curseforge.com/wow/addons/deltasim)), or unzip the [archive](https://github.com/Maxilyas/DeltaSim/releases) into `Interface/AddOns`. Check that you have `Interface/AddOns/DeltaSim/DeltaSim.toc`.
3. Start WoW, log in and type **`/dsim`** out of combat.

After an update, restart the game completely: `/reload` does not load the new images. Your settings, your outfits and your favorites are kept.

**Language.** DeltaSim is in French on a French client and in English everywhere else. You can choose in **Settings**, **Display**, **Language**, then type `/reload`. Item, quest, spell and zone names always come from the game.

## Without opening the window

![The tooltip of an item](media/en/infobulles.png)

| Where | What DeltaSim adds |
| --- | --- |
| When you hover an item | An arrow, “Better” or “Worse”, the DPS you gain or lose, and the bar. **Shift** shows the rest in pictures: the margin, what you gain on the left and what you lose on the right, what each of them is worth when they pull both ways, “+3 Strength (+0.4 DPS)”, what it does to your abilities, the enchant that was used, the set bonuses and the limits. The tooltip is the same in your bags and in the window of DeltaSim |
| On your bags and your bank | A green arrow on what is better, a blue one on what improves [another of your outfits](#several-outfits), an amber sign on what deserves a look. In the bags of Bagnon, BetterBags or ElvUI too |
| On the rewards of a quest | The same arrow, on the one to take, when you accept the quest and when you hand it in |
| On a loot roll | The same arrow, on the item you roll for |
| In combat | A piece you roll for, or under the mouse, has its answer. The rest waits for the end of the fight |
| When you enter a dungeon | One line in the chat: what it can still improve |

**For which role?** A small grey line says it under the first tooltips, then each time your role changes: “Role: Retribution”. Shift always says it, and where it comes from. As long as your talents name no role, it is the most common one of your class, the “default”: if you heal or tank, choose yours at the bottom of the window, or the answers are for somebody else. A Rogue and a Hunter have a single role: nothing is written.

![The same tooltip with Shift: what changes, and what it does to your damage](media/en/infobulles-detail.png)

Two lines are enough for you? There is nothing to set. You want more without holding Shift: **Settings**, **Display**, **Length of the tooltips**.

### Several outfits

![One line for each outfit: damage, tank, healing](media/en/tenues.png)

You strike alone, and tank or heal in dungeons? Save one outfit for each role in the character window, with the equipment manager of the game. Each tooltip then has a line for it: the item is compared with the one of that outfit, even if it sleeps in a bag.

- **The bar and the DPS are for what you wear.** The other outfits have an arrow and a word. Shift says what the item replaces, and what changes.
- **Put another outfit on** in the game, and all of DeltaSim changes role with you.
- **The blue arrow** of a bag means: no gain for what you wear, but a gain in another outfit. Do not sell it.
- **Nothing to set up**: an outfit saved, renamed or deleted in the game is so here too. Its role is guessed from its name (“Tank”, “Healing”, “Retribution”), or from its pieces.
- **“You own better”**: the item beats the one of that outfit, but you wear or carry a better one for this role. The game does not update your outfits: **Your outfits** says when to save one again.
- **An outfit for fishing, riding or the town is ignored**, even when its name does not say so.
- **A mistake?** **Settings**, **Your outfits**: one click corrects a role, leaves an outfit out or brings it back.

### Being guided

**Settings**, **Guide me**, or `/dsim guide on`. Three windows then open by themselves, and each one can be chosen alone:

- **Quests**: the items you can choose, side by side, or the single item against yours. A click on a card chooses it in the quest window, and you complete the quest yourself.
- **Loot**: the item, yours, the answer and the time left. You roll with the buttons of the game.
- **Levels**: a small card with what to equip, which points to spend, what to learn, the oil, the stone or the poison for your weapon, the quest of your class and the new dungeon within reach.

Without them, nothing is lost: `/dsim quest` opens the rewards in front of a quest, and a button “Level 27: what’s new” waits at the top of the Gear page.

## Read an answer

![An item compared with the equipped one](media/en/equipement.jpg)

| Sign | Word | What it means |
| --- | --- | --- |
| Green arrow | Better | The gain is larger than its margin of error |
| Small picture and its arrow, on a piece you wear | You own better | That other item, in your bags or your bank, is worth more than the one you wear. Hover to read its name and the gain |
| Red arrow | Worse | The loss is larger than its margin of error |
| Amber “=” | Too close, Same | The gap is smaller than the margin. Both are worth the same, or it takes more fights |
| Amber “?” | Read its effect, Check it | One effect of the item is not counted: read it, and judge for yourself. “Read your item’s effect” when it is yours that has one |
| Amber “±” | Trade-off · -10 Stamina | The number is sure, and it has a price: the words name what weighs the most on the other side. That one is yours to make |
| Amber “±” | Uncertain | The item wins on one side, loses on the other, and nothing clearly prevails |
| Three dots | Later, Calculating | Your level is too low, or the answer is not ready yet |

The middle of the bar is your item. The bright part shows the gap, the pale part its margin.

- **Mostly** names the abilities that carry the gap.
- **At least** means that one effect of the item is not counted: the real gain can only be larger.
- The small **?** explains where the number comes from: how many fights, which ones, which margin, and how far DeltaSim is from WoWSims.

**Share.** The small button beside the “?” writes the answer in your chat line, with the link of the item: “… instead of …: +31 DPS for me in a raid, give or take 4”. You send it with Enter, or clear it. DeltaSim never sends anything by itself. **Shift-click** on the number does the same. An outfit of the Workshop and a real fight can be shared too.

**Same enchant on both.** The item on trial gets the enchant of the one you wear, or none if yours has none. If it does not fit, the item is compared without it, and the page says so.

## Before level 60

![A level 27 Rogue](media/en/niveau-27.jpg)

From level 10 on, every item has [its DPS at your level](#a-dps-at-your-level-in-beta). A tank reads [how long he would hold](#how-long-you-would-hold) there, a healer [how much life he would give back](#how-much-life-you-would-give-back). Before that, DeltaSim compares the stats of both items, on the same bar.

- **The bar answers at a glance**: green is better, red is worse, amber is uncertain. Its dark part shows the margin. Without a DPS, the difference that weighs the most stands on its right.

![The bar: worse, better, uncertain](media/en/barre-38.png)

- An uncertain answer sorts its differences into **To kill** and **To survive**: that one is yours to make.
- Another weapon type is pointed out, with your skill in it. A weapon you have not learned to use is named as such. If it is really worth the trip, the page of the slot shows it, marked “To learn”, from a weapon master.
- **From level 50 on**, some items also carry an answer for later: “Keep this item for level 60”. That calculation assumes level 60, your current gear and the talents of your build.

### A DPS at your level, in beta

All nine classes have a DPS from level 10 on, in every role that deals damage. Only a Cat Druid waits for level 20, where he learns his form. There is nothing to turn on: every item says how much DPS it adds or takes away, and your total stands at the bottom of the window.

![Worse, better, a trade-off, in DPS](media/en/beta-infobulles.png)

- **The fight**: you, alone against a creature of your level, for about twenty seconds, with your items, your talents and the ranks you have learned. In melee, it faces you.
- **The answer also counts what helps you survive**: an item that gains a little DPS and loses a lot of Stamina is a trade-off, “Trade-off · -11 Stamina”: that one is yours to make.
- **It is an estimate**, the one of a fight played alone, without a pause. Real players were played again: half of them do 0.8 to 1.1 times that number as a Paladin, 0.7 to 0.9 times as a Hunter, a Warrior or a Rogue, 0.6 to 0.9 times in the other classes ([what was checked](AVANT-60.md#ce-qui-le-prouve), in French).
- **And you?** Combat page, **My real fights**: your DPS, the estimate, and a green bar for the half in the middle of the real players of your class. After one minute of fights, a sentence places you among them. The fight log adds them up.
- **To turn it off**: Settings, **My fight**. The stats then take its place again.

![Your DPS, the estimate, and the real players of your class](media/en/vrais-joueurs.jpg)

#### How long you would hold

A Protection Warrior or Paladin and a Bear Druid read “≈ +4% survival” from level 10 on: without heals, in a dungeon of your level, you would stay up 4% longer with this item. The same bar, the same beta.

- **You level alone?** The answer holds for you too: the margin counts it. And the weapon, Strength, all that helps you kill stays in the answer. A weapon that hits harder and holds less is a trade-off: that one is yours to make.
- **“Uncertain” between health and armor** often means that it depends on your healer: the more he heals you, the more armor counts. Shift says so.
- **You want to hit harder while tanking?** **Settings**, **My fight**, then **Your aim**: **Damage**. Every item then has your DPS as a tank, against two elites of a dungeon of your level. With Shift, you also read what it changes to your survival.

#### How much life you would give back

A Discipline or Holy Priest, a Holy Paladin, a Restoration Shaman or Druid read “≈ +3.4% healing” from level 10 on: over the same dungeon, without one more pause, your heals would give back 3.4% more life with this item. The same bar, the same beta, no DPS.

- **“Uncertain” between healing and mana**: the item helps when your group is in danger and costs you pauses, or the other way round. Shift says which. If you drink often, keep Spirit and mana; if somebody dies, take the healing.
- **Intellect is worth less than people think** before level 60: about half a point of healing. It fills your bar once, when Spirit fills it over the whole dungeon.

On the Combat page, or the Role page of your class, **My progress** shows, level after level, the average level of your items, the one of your character sheet, and what you found at each step. It is a landmark, not a grade.

In the Workshop, under **Talents**, choose **the build you want**. The trees show the next points, in a suggested order, and the level card reminds you of them. From level 10 on, each talent that can take a point says what this point adds to your DPS.

## Your class and your role

![The Role page of a level 27 Druid](media/en/role.jpg)

At level 60, DeltaSim simulates the fights of all nine classes, in every role.

![A Warrior who holds, a Priest who heals: the same tooltip, their own measure](media/en/tenir-soigner.png)

**A Protection Warrior or Paladin, a Bear Druid** of level 60 reads whether he would hold better: “+4% survival” means that without heals, he would stay up 4% longer with this item. A better item that costs a lot elsewhere says so: “But -12% threat”. With Shift, he reads what it changes to his threat (TPS, threat per second) and to his DPS. Would you rather keep the enemy on you, or hit harder while tanking? **Settings**, **My fight**, then **Your aim**: that measure then judges every item. Alone in front of a creature, it is your damage.

**A Discipline or Holy Priest, a Holy Paladin, a Restoration Shaman or Druid** of level 60 reads HPS: the healing per second that his mana can keep up until the end of the fight. So the length of the fight decides what mana is worth: choose yours at the bottom of the **Combat** page. In fifteen seconds only strength counts; in three minutes, Intellect, Spirit and mana weigh as much as healing. A click on **Workshop**, then **Target**, says whether you heal one person or a group of five. A Shaman chooses his water totem there too, a Druid who gets his Innervate. It is what you can heal, not what a meter will show: the addon does not know who will be hurt. For a Druid, no simulator serves as a reference: his fights are checked against those of [58 real Druids](DRUIDE.md#ses-soins-à-côté-de-vrais-raids).

A Druid who tanks and strikes often has the same talents as a bear and as a cat: click **Bear** in the settings then, or wear a saved outfit whose name says it.

As long as your role has no fight at your level, a **Role** page takes the place of **Combat**. A Druid can be a cat, a bear, a caster or a healer, a Paladin can kill, heal or tank, and each of them looks at other stats.

- **Your role** follows the build you aim for, or else the talents you learned. Click another role to choose for yourself, on this page or in the bar at the bottom. At level 60, if your role has its fights, a click on its name in the bar opens the choice. In the settings, **Auto** goes back to your talents.
- **Green and red** show what counts for your role. Grey shows what does not.
- **“Good to know”** says what no stat tells: a slow or a fast weapon, what changes at a level. Below level 60, a Rogue and a Hunter read the same on the Combat page. A Hunter also sees there when he has no quiver, or when the shops sell better ammunition.
- **At level 60, with points**, the page tells how far you are from the cap: “7 / 8%” next to hit. Past it, one more point is worth less, or nothing.
- **An uncertain answer** sorts its differences into **To kill**, **To survive** and **To heal**.
- **A set bonus** made of stats is counted with them. **A special effect** is not: when it could change the answer, the item is marked “Check it”.
- **The Workshop** keeps the rooms **Items** and **Talents**.

**Points at level 60.** WoWSims publishes the weight of each stat for some roles: the Protection Warrior, every role of the Priest, the Balance, Cat and Bear Druid. DeltaSim uses them to sum up an item in one number. When the gap is under one point, it does not decide. **Settings**, then **Calculation**, goes back to the stats. The other roles have no published weights: they keep the stats.

## The window

Type `/dsim`, or click the small DeltaSim button of the character window. DeltaSim attaches beside it, and the slots of the game become clickable. When your role has a DPS, the one of your gear is also written under your level on the character sheet: a click opens DeltaSim. At the bottom left of the same sheet, at any level, your **GearScore**, which some groups ask for: it only counts item level, rarity and slot, and DeltaSim never uses it to answer you. **Settings**, **Alerts** turns it off.

### Try an item, then go back to yours

![An item on trial: the bar at the bottom turns gold](media/en/essai.jpg)

1. Click a slot, in the row at the top or on your character. **Your item** is on the left, at zero. The others stand higher when they bring more.
2. Click an item, then **Try it**. It is on your trial character. Nothing is equipped in the game.
3. The bar at the bottom turns gold: your new total, the gap with your real gear, and one picture for each trial. Try more items, they add up.
4. **Back to my gear** takes everything off. A click on a picture, or a right-click on the slot, only puts that item back.

**An item from your bags?** Drop it on the window: DeltaSim tells you what it is worth. It does not leave your bag. In the Workshop, in the **Items** room, it goes on trial at once.

### Gear

![Everything that can go on the shoulders](media/en/emplacement.jpg)

The row at the top shows each item you wear and, below it, what you can gain there with what you own or what is within reach. Click one of them to see everything that can take its place: the further right, the harder to get, the higher, the bigger the gain. **All items** opens the whole list.

Below, the best of what you own, in your bags, your recent loot and your open bank.

**With what you already wear.** At level 60, DeltaSim also tells what you can gain with what you already have: other poisons than those on your blades, your two weapons swapped, the best enchant for each item that has none, with its gain and its price, a talent point left behind. A gain is only told once it is larger than its margin. Below level 60, it is the oil, the stone or the poison that your weapon lacks: +16 spell damage at level 30, often more than a new item. With **My DPS (beta)**, each one says how much DPS it brings, and DeltaSim warns you when your two weapons are in the wrong hands, or when a better rank of an ability waits at your trainer, with what it brings.

Several items are better? Their gains do not always add up. **What if I wear them together?** looks for the best outfit among everything you own.

### Goals

![Where to find better](media/en/objectifs.jpg)

Places go from the easiest to the hardest, based on what you already defeated. The suggested place is the easiest one that gives most of the gain. It shows its two best items and the gain of all its items worn together. **Follow** keeps it under the minimap.

**My ideal outfit** looks for the best outfit of your character among everything that exists. Keep it as a goal: the map counts the items you already have.

### Combat

![The same character in three fights](media/en/combat.jpg)

*For the roles that have simulated fights. The others find their [role](#your-class-and-your-role) here.*

Your damage by ability, the same character in solo play, in a dungeon and in a raid, and what each stat is worth. When your mana is almost empty before the end, the page says around what moment: a little mana then counts as much as damage. **My real fights** compares what you do in the game with what your gear allows, with the buffs that you really had on you.

**At every level and for every role**, the same button shows your real DPS, read from the game’s own meter: each ability, how often you used it, and what one use dealt. A healer reads his healing there, spell by spell, and how much mana he had left. At level 60, one click puts beside it what his mana allowed: it is no grade, nobody always has somebody to heal ([what it tells, and what it does not](CARNET.md#le-combat-dun-soigneur)).

![Your real DPS, ability by ability](media/en/vrais-combats.jpg)

![The real healing of a Druid on a raid boss, beside what his mana allowed](media/en/vrais-soins.jpg)

**The fight log** is off at first. Turn it on to keep all your fights in your own files, then **Copy my measures** if you want to help the beta: your fights since you last logged in, or **All**. Your last fights go with the text of **Settings**, **A problem?**, with nothing to turn on. No name is written in it, and nothing leaves by itself. It also shows what each of your weapons gave, and your DPS or your healing level after level, in **My progress**:

![Your real DPS, level after level](media/en/vrai-dps.jpg)

![What each change of outfit brought](media/en/progression.jpg)

**My progress** tells your way since level 60: one step for each outfit you wore, and what each of them brought you. Hover a step to read it, click it to see the items. Your old outfits fight again, with the same calculation, the same preparation and the fight chosen at the bottom: only your gear makes the line go up. DeltaSim notes an outfit once its total is calculated, one per hour at most.

### Workshop

![The Workshop](media/en/atelier-pieces.jpg)

Put anything you want on your trial character. Every line shows what it brings before you even click.

| Room | For |
| --- | --- |
| **Items** | Any item of the game, its enchant, its suffix, its poisons and its stones. **Whole character** sorts your enchants by gain or by gold. Poisons are compared as pairs, one hand with the other |
| **Talents** | The three trees, with the value of each talent. **My best talents** says which points to move for your outfit and your fight. The known builds, or a WoWSims code |
| **Preparation** | The buffs of your group, your potions, the debuffs on the enemy. **As I am right now** reads what you have on you |
| **Target** | A target or a place by its picture, the length, the level, the armor, the number of targets, and how you play. **Tune the way I play** finds the habits that bring the most |
| **Outfits** | Compare whole outfits and what each item brings, read the one of another player, find the best one, compare the items of your choice, then the talents that suit it, import and export |

**Undo** goes back up to twenty steps. The cross of a trial only takes back that one. In **Items**, your own item always stays above the list: one click brings it back.

**Before you look for your best talents**, choose your fight: a talent marked “=” brings nothing in this one, but it may help you elsewhere. Click it to keep it. The answer names the points you lose. **Keep the utility**, when there is still a gain, loses none.

![The points to move, and what they bring](media/en/meilleurs-talents.jpg)

![What the outfit of another player would do on you](media/en/tenue-d-un-autre.jpg)

![Your trinkets two by two, from the best to the worst](media/en/combinaisons.jpg)

**Which trinkets together?** In **Outfits**, open **Combinations**. Tick the items that you want to compare, those that you have and those that you dream of: trinkets, rings, weapons, anything. DeltaSim plays every way to wear them and ranks them. You choose 1,000 or 5,000 fights for the first ones. When two lines carry the same number, they are equal: take the one you like. At level 60 only.

**The outfit of another player.** Target a player of your class, next to you, and click **Read outfit** in the **Outfits** room. You see what it would do on you, with your talents, then what each item would change. Click an item to try it alone. **Keep** saves the outfit, otherwise it is forgotten when you leave the game. The inspect window of the game has a small DeltaSim button too. The other player receives nothing.

### Settings

Alerts, fight, display, calculation. The guided tour can be seen again, the windows go up to 130%, and the language can be changed.

## Solo, dungeon, raid

This choice, at the bottom of the window, sets the length of the fight and its target. An item can be better in a raid and worse in solo play: hit matters more against a boss, and a trinket you use weighs more in a short fight.

| Choice | Simulated fight |
| --- | --- |
| Solo | A monster of your level, alone and facing you, about 15 seconds |
| Dungeon | A level 62 boss, about 45 seconds |
| Raid | A level 63 boss, 3 minutes |
| Custom | Your own settings, made in **Target** |

**Your raid DPS is a summit.** It assumes every buff of the group and no pause. Real players were played again: half of them do between 0.5 and 0.8 times this number, and DeltaSim writes beside it what that makes with your gear. Doing less is normal. To choose an item, the gap between the two is what counts. On Ancient of Decay and Chillhowl, **My real fights** places you among them.

**Can you trust it?** The rules of combat are checked against WoWSims, the reference simulator of the community: a few tenths of a percent apart on average, depending on the class, with details in [VALIDATION.md](../VALIDATION.md) (in French). The simulation assumes a player who chains abilities well, always in contact, without moving or dying. The displayed DPS is a reasonable maximum. The **gap** between two items is what DeltaSim measures best: both outfits play the same fight.

What a DPS does not count: your survival and your healing, which have [their own measure](#your-class-and-your-role), movement, weapon swaps, and a few rare effects pointed out on each item concerned.

## Sources, names and prices

- The names of items, quests, enchants, sets, bosses and factions come from the game, in its language. An English name shows until the client answers, and stays if it does not know the creature.
- Places come from the WoWSims Forever database. An item without a known source is not suggested on the map.
- The price of an enchant or of an item needs Auctionator and recent prices. Without a price, nothing is made up. With it, the items that other players sell join the map, within your gold.
- **At the auction house**, a box under the list of the game, “Only what makes me better”, hides everything else. An arrow stands before the price, and the number at the end of the line tells what you gain, in DPS, healing or survival with your role. The biggest gain is at the top; a click on the price column brings the order of the game back. You search and buy as before.
- Below level 60, the auction house is always on the map: which suffix to look for on a green item, slot by slot, like “… of the Tiger”. Nobody knows what is for sale there today: it is never “Start here”.
- Only released content is suggested. **Settings**, then **My fight**, lets you see what comes next.

## EP mode

For the Hunter, the Retribution Paladin, the Warrior and the Elemental or Enhancement Shaman, **Settings**, then **Calculation**, offers a comparison by points: each stat is multiplied by a weight published by WoWSims. The result is immediate and simulates no fight. DPS mode is still the better choice.

## Commands

The French words of the [French guide](GUIDE.md#commandes) work too.

| Command | Effect |
| --- | --- |
| `/dsim` | Open or close the window |
| `/dsim goals`, `fight`, `workshop`, `talents`, `buffs`, `target`, `outfit`, `settings` | Go straight to a page or a room |
| `/dsim review`, `progress` | Your real fights and their log, your way |
| `/dsim bags`, `bank`, `loot` | Open the matching list |
| `/dsim loot` followed by a link | Compare an item you do not own |
| `/dsim verdict` followed by a link | Write the whole comparison in your chat, for you alone |
| `/dsim context solo`, `dungeon`, `raid`, `custom` | Change the simulated fight |
| `/dsim forgotten`, `on`, `off`, `all` | See the level card and the forgotten items again, turn it on or off, bring back what you set aside |
| `/dsim quests`, `on`, `off` | Open the comparison of rewards again, turn it on or off |
| `/dsim favorite` followed by a link | Follow an item, or stop following it |
| `/dsim role`, `role` followed by a name, `role auto` | See your role, choose it, follow your talents (Warrior, Paladin, Mage, Warlock, Priest, Shaman, Druid) |
| `/dsim points`, `stats` | Compare by points or by stats at level 60 (the same classes) |
| `/dsim auto` | Turn the automatic comparisons on or off |
| `/dsim perf` | Memory and calculation time used |
| `/dsim diag` | One text to copy, when something is wrong or to help: what the game answers to DeltaSim, and your last fights |

## If something goes wrong

- **“Some information is missing”**: the page says what. Most of the time your talents could not be read. Choose a build in the Workshop, or paste a WoWSims code.
- **Frames per second drop during a calculation**: Settings, Calculation, **Gentle** speed. In combat, only the pieces you roll for and the one under the mouse are computed.
- **An answer stays “Too close”**: open the item and click **Refine**. If the gap stays smaller than its margin, both items are worth the same in this fight.
- **The window does not attach**: it opens alone when the screen is too narrow, when a quest, a vendor or the bank is open, or when your character window shows another page than your equipment.
- **An error message, or advice that looks wrong to you**: **Settings**, then **A problem?**. The page says what the game does not give to DeltaSim. **Select**, then Ctrl+C, copies a text that says it too, with your last fights. Paste it in the [GitHub issues](https://github.com/Maxilyas/DeltaSim/issues), with a sentence: what you were doing, what you expected. No name is written in it. `/console scriptErrors 1` shows the text of the errors.
