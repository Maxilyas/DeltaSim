-- Generated from WoWSims Forever (github.com/wowsims/forever, MIT) at 928ed73 2026-12-17. Do not edit by hand.
-- Item, enchant and set effects that DeltaSim simulates; see tools/effects_test.go and tools/effect_rules.py.
DeltaSimItems = {
  source = "wowsims/forever 928ed73 2026-12-17",
  items = {
    [647] = { name = "Destiny", procs = {
      { spell = 17152, label = "Destiny", hears = "weapon", ppm = 1, icd = 0, kind = "buff", stats = { str = 200 }, dur = 12, stacks = 0 },
    } },
    [754] = { name = "Shortsword of Vengeance", procs = {
      { spell = 13519, label = "Holy Smite", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Holy", magic = true, canCrit = true, alwaysHits = false, min = 30, max = 30 },
    } },
    [809] = { name = "Bloodrazor", procs = {
      { spell = 17504, label = "Rend", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 31, period = 3, dur = 15 } },
    } },
    [810] = { name = "Hammer of the Northern Wind", procs = {
      { spell = 13439, label = "Frostbolt", hears = "weapon", ppm = 4.65, icd = 0, kind = "damage", school = "Frost", magic = true, canCrit = true, alwaysHits = false, min = 40, max = 60 },
    } },
    [811] = { name = "Axe of the Deep Woods", procs = {
      { spell = 18104, label = "Wrath", hears = "weapon", ppm = 1.9, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 105, max = 147 },
    } },
    [869] = { name = "Dazzling Longsword", procs = {
      { spell = 13752, label = "Faerie Fire", hears = "weapon", ppm = 2.75, icd = 0, kind = "armor", amount = 100, stacks = 1, dur = 30, category = "item" },
    } },
    [870] = { name = "Fiery War Axe", procs = {
      { spell = 18796, label = "Fireball", hears = "weapon", ppm = 0.95, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 231, max = 293, dot = { tick = 20, period = 2, dur = 6 } },
    } },
    [871] = { name = "Flurry Axe", procs = {
      { spell = 18797, label = "Flurry Axe", hears = "weapon", ppm = 1.75, icd = 0, kind = "extra", count = 1 },
    } },
    [899] = { name = "Venom Web Fang", procs = {
      { spell = 18077, label = "Poison", hears = "weapon", ppm = 1.1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 3, period = 3, dur = 15 } },
    } },
    [1263] = { name = "Brain Hacker", procs = {
      { spell = 17148, label = "Brain Hacker", hears = "weapon", ppm = 0.95, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 200, max = 300 },
    } },
    [1982] = { name = "Nightblade", procs = {
      { spell = 18211, label = "Shadow Bolt", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 161, max = 301 },
    } },
    [2163] = { name = "Shadowblade", procs = {
      { spell = 18138, label = "Shadow Bolt", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 110, max = 140 },
    } },
    [2164] = { name = "Gut Ripper", procs = {
      { spell = 18107, label = "Wound", hears = "weapon", ppm = 1.5, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 92, max = 118 },
    } },
    [2291] = { name = "Kang the Decapitator", procs = {
      { spell = 17153, label = "Rend", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 100, period = 3, dur = 15 } },
    } },
    [2915] = { name = "Taran Icebreaker", procs = {
      { spell = 16415, label = "Fireball", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 270, max = 330, dot = { tick = 25, period = 2, dur = 8 } },
    } },
    [3336] = { name = "Flesh Piercer", procs = {
      { spell = 18078, label = "Rend", hears = "weapon", ppm = 0.95, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 6, period = 6, dur = 30 } },
    } },
    [3822] = { name = "Runic Darkblade", procs = {
      { spell = 16409, label = "Shadow Bolt", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 35, max = 35 },
    } },
    [4449] = { name = "Naraxis' Fang", procs = {
      { spell = 16400, label = "Poison", hears = "weapon", ppm = 2.1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 6, period = 3, dur = 15 } },
    } },
    [5752] = { name = "Wyvern Tailspike", procs = {
      { spell = 16400, label = "Poison", hears = "weapon", ppm = 2.1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 6, period = 3, dur = 15 } },
    } },
    [6831] = { name = "Black Menace", procs = {
      { spell = 1293407, label = "Shadow Bolt", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 77, max = 77 },
    } },
    [7284] = { name = "Red Whelp Gloves", procs = {
      { spell = 9057, label = "Firebolt", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 0.1, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 30, max = 50 },
    } },
    [7959] = { name = "Blight", procs = {
      { spell = 9796, label = "Blight", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 100, max = 100, dot = { tick = 30, period = 5, dur = 60 } },
    } },
    [7961] = { name = "Phantom Blade", procs = {
      { spell = 9806, label = "Phantom Strike", hears = "weapon", ppm = 2, icd = 0, kind = "armor", amount = 100, stacks = 1, dur = 20, category = "item" },
    } },
    [8190] = { name = "Hanzo Sword", procs = {
      { spell = 16405, label = "Wound", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 75, max = 75 },
    } },
    [8708] = { name = "Hammer of Expertise", procs = {
      { spell = 1317432, label = "Forging Strike", hears = "weapon", ppm = 1.85, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 112, max = 112 },
    } },
    [9372] = { name = "Sul'thraze the Lasher", procs = {
      { spell = 1294430, label = "Rage of Sul'thraze", hears = "weapon", ppm = 1.45, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 95, max = 223 },
    } },
    [9418] = { name = "Stoneslayer", procs = {
      { spell = 12731, label = "Strength of Stone", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 196, max = 196 },
    } },
    [9425] = { name = "Pendulum of Doom", procs = {
      { spell = 10373, label = "Fatal Wound", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 259, max = 363 },
    } },
    [9449] = { name = "Manual Crowd Pummeler", onUse = { spell = 13494, label = "Manual Crowd Pummeler", stats = { haste = 50 }, dur = 30, cd = 180, category = 0, categoryCd = -0.001 } },
    [9467] = { name = "Gahz'rilla Fang", procs = {
      { spell = 3742, label = "Gahz'rilla Fang", hears = "weapon", ppm = 2.05, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 84, max = 84 },
    } },
    [9475] = { name = "Diabolic Skiver", procs = {
      { spell = 18206, label = "Fatal Wound", hears = "weapon", ppm = 1.85, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 164, max = 184 },
    } },
    [9477] = { name = "The Chief's Enforcer", procs = {
      { spell = 1294339, label = "Farraki Enforcement", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 294, max = 294 },
    } },
    [9478] = { name = "Ripsaw", procs = {
      { spell = 1292573, label = "Wound", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 70, max = 70 },
    } },
    [9639] = { name = "The Hand of Antu'sul", procs = {
      { spell = 13532, label = "Thunder Clap", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 42, max = 42 },
    } },
    [9651] = { name = "Gryphon Rider's Stormhammer", procs = {
      { spell = 18081, label = "Lightning Bolt", hears = "weapon", ppm = 1.9, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 77, max = 105 },
    } },
    [10623] = { name = "Winter's Bite", procs = {
      { spell = 13439, label = "Frostbolt", hears = "weapon", ppm = 3, icd = 0, kind = "damage", school = "Frost", magic = true, canCrit = true, alwaysHits = false, min = 40, max = 60 },
    } },
    [10626] = { name = "Ragehammer", procs = {
      { spell = 12686, label = "Enrage", hears = "weapon", ppm = 2, icd = 0, kind = "buff", stats = { ap = 102, haste = 6 }, dur = 15, stacks = 0 },
    } },
    [10627] = { name = "Bludgeon of the Grinning Dog", procs = {
      { spell = 1300209, label = "Bludgeon", hears = "weapon", ppm = 2.95, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 126, max = 126 },
    } },
    [10628] = { name = "Deathblow", procs = {
      { spell = 1300185, label = "Fatal Wound", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 132, max = 186 },
    } },
    [10758] = { name = "X'caliboar", procs = {
      { spell = 1293787, label = "Holy Cleaver", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Holy", magic = true, canCrit = true, alwaysHits = false, min = 33, max = 51 },
    } },
    [10761] = { name = "Coldrage Dagger", procs = {
      { spell = 1293790, label = "Frostbolt", hears = "weapon", ppm = 2.95, icd = 0, kind = "damage", school = "Frost", magic = true, canCrit = true, alwaysHits = false, min = 34, max = 50 },
    } },
    [10772] = { name = "Glutton's Cleaver", procs = {
      { spell = 18075, label = "Rend", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 10, period = 1, dur = 7 } },
    } },
    [10797] = { name = "Firebreather", procs = {
      { spell = 16413, label = "Fireball", hears = "weapon", ppm = 2.05, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 77, max = 77, dot = { tick = 2, period = 1, dur = 7 } },
    } },
    [10803] = { name = "Blade of the Wretched", procs = {
      { spell = 18088, label = "Corruption", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 30, period = 1, dur = 3 } },
    } },
    [10804] = { name = "Fist of the Damned", procs = {
      { spell = 18084, label = "Drain Life", hears = "weapon", ppm = 3.05, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 56, max = 56 },
    } },
    [10805] = { name = "Eater of the Dead", procs = {
      { spell = 1299869, label = "Corpse Eater", hears = "weapon", ppm = 1.8, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 21, max = 21 },
    } },
    [11635] = { name = "Hookfang Shanker", procs = {
      { spell = 13526, label = "Corrosive Poison", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 13, period = 2, dur = 14 } },
    } },
    [11684] = { name = "Ironfoe", procs = {
      { spell = 1301046, label = "Ironfoe", hears = { mhWhite = true, ohWhite = false, mhSpecial = true, ohSpecial = false }, chance = 0.03, icd = 0.1, kind = "extra", count = 2 },
    } },
    [11744] = { name = "Bloodfist", procs = {
      { spell = 16433, label = "Wound", hears = "weapon", ppm = 3.2, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 35, max = 35 },
    } },
    [11803] = { name = "Force of Magma", procs = {
      { spell = 18086, label = "Firebolt", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 182, max = 182 },
    } },
    [11809] = { name = "Flame Wrath", procs = {
      { spell = 16559, label = "Flame Wrath", hears = "weapon", ppm = 1.9, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 133, max = 175 },
    } },
    [11815] = { name = "Hand of Justice", procs = {
      { spell = 15600, label = "Hand of Justice", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 0.01, icd = 2, kind = "extra", count = 1 },
    } },
    [11816] = { name = "Angerforge's Battle Axe", procs = {
      { spell = 1300783, label = "Slaughter", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 109, max = 109 },
    } },
    [11817] = { name = "Lord General's Sword", procs = {
      { spell = 15602, label = "Lord General's Sword", hears = "weapon", ppm = 2, icd = 0, kind = "buff", stats = { ap = 84 }, dur = 10, stacks = 0 },
    } },
    [11902] = { name = "Linken's Sword of Mastery", procs = {
      { spell = 18089, label = "Lightning Bolt", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 74, max = 122 },
    } },
    [11920] = { name = "Wraith Scythe", procs = {
      { spell = 16414, label = "Drain Life", hears = "weapon", ppm = 3.8, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 49, max = 49 },
    } },
    [12463] = { name = "Drakefang Butcher", procs = {
      { spell = 14118, label = "Rend", hears = "weapon", ppm = 1.5, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 23, period = 1, dur = 7 } },
    } },
    [12531] = { name = "Searing Needle", procs = {
      { spell = 16454, label = "Searing Blast", hears = "weapon", ppm = 2.8, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 56, max = 56 },
    } },
    [12582] = { name = "Keris of Zul'Serak", procs = {
      { spell = 16528, label = "Numbing Pain", hears = "weapon", ppm = 1.7, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 10, period = 1, dur = 10 } },
    } },
    [12583] = { name = "Blackhand Doomsaw", procs = {
      { spell = 16549, label = "Fatal Wound", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 373, max = 523 },
    } },
    [12590] = { name = "Felstriker", procs = {
      { spell = 16551, label = "Felstriker", hears = "weapon", ppm = 0.5, icd = 0, kind = "buff", stats = { crit = 100, hit = 100 }, dur = 3, stacks = 0 },
    } },
    [12631] = { name = "Fiery Plate Gauntlets", procs = {
      { spell = 7714, label = "Fire Strike", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 1, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 4, max = 4 },
    } },
    [12632] = { name = "Storm Gauntlets", procs = {
      { spell = 16614, label = "Lightning Strike", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 3, max = 3 },
    } },
    [12777] = { name = "Blazing Rapier", procs = {
      { spell = 16898, label = "Blaze", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 20, period = 3, dur = 30 } },
    } },
    [12790] = { name = "Arcanite Champion", procs = {
      { spell = 16916, label = "Strength of the Champion", hears = "weapon", ppm = 1, icd = 0, kind = "buff", stats = { str = 120 }, dur = 30, stacks = 0 },
    } },
    [12791] = { name = "Barman Shanker", procs = {
      { spell = 1300787, label = "Rend", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 14, period = 1, dur = 7 } },
    } },
    [12792] = { name = "Volcanic Hammer", procs = {
      { spell = 18082, label = "Fireball", hears = "weapon", ppm = 0.5, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 200, max = 256, dot = { tick = 12, period = 2, dur = 6 } },
    } },
    [12794] = { name = "Masterwork Stormhammer", procs = {
      { spell = 16921, label = "Chain Lightning", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 105, max = 145 },
    } },
    [12795] = { name = "Blood Talon", procs = {
      { spell = 13318, label = "Rend", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 10, period = 3, dur = 30 } },
    } },
    [12797] = { name = "Frostguard", procs = {
      { spell = 16927, label = "Chilled", hears = "weapon", ppm = 1, icd = 0, kind = "buff", stats = { haste = -25 }, dur = 5, stacks = 0 },
    } },
    [12798] = { name = "Annihilator", procs = {
      { spell = 16928, label = "Armor Shatter", hears = "weapon", ppm = 1, icd = 0, kind = "armor", amount = 165, stacks = 3, dur = 45, category = "minor" },
    } },
    [12805] = { name = "Orb of Fire", procs = {
      { spell = 13441, label = "Firebolt", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 0.01, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 50, max = 70 },
    } },
    [12969] = { name = "Seeping Willow", procs = {
      { spell = 17196, label = "Seeping Willow", hears = "weapon", ppm = 2.1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 51, period = 2, dur = 10 } },
    } },
    [13035] = { name = "Serpent Slicer", procs = {
      { spell = 17511, label = "Poison", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 8, period = 2, dur = 20 } },
    } },
    [13051] = { name = "Witchfury", procs = {
      { spell = 18214, label = "Shadow Bolt", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 150, max = 150 },
    } },
    [13053] = { name = "Doombringer", procs = {
      { spell = 18211, label = "Shadow Bolt", hears = "weapon", ppm = 0.75, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 161, max = 301 },
    } },
    [13054] = { name = "Grim Reaper", procs = {
      { spell = 14126, label = "Wound", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 130, max = 130 },
    } },
    [13060] = { name = "The Needler", procs = {
      { spell = 16405, label = "Wound", hears = "weapon", ppm = 2.6, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 75, max = 75 },
    } },
    [13183] = { name = "Venomspitter", procs = {
      { spell = 18203, label = "Poison", hears = "weapon", ppm = 1.7, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 7, period = 1, dur = 15 } },
    } },
    [13204] = { name = "Bashguuder", procs = {
      { spell = 17315, label = "Puncture Armor", hears = "weapon", ppm = 3, icd = 0, kind = "armor", amount = 100, stacks = 3, dur = 30, category = "minor" },
    } },
    [13218] = { name = "Fang of the Crystal Spider", procs = {
      { spell = 17331, label = "Fang of the Crystal Spider", hears = "weapon", ppm = 1.05, icd = 0, kind = "buff", stats = { haste = -9 }, dur = 10, stacks = 0 },
    } },
    [13246] = { name = "Argent Avenger", procs = {
      { spell = 17352, label = "Argent Avenger", hears = "weapon", ppm = 1.05, icd = 0, kind = "buff", stats = { ap = 100 }, dur = 10, stacks = 0 },
    } },
    [13285] = { name = "The Blackrock Slicer", procs = {
      { spell = 17407, label = "Wound", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 50, max = 150, dot = { tick = 13, period = 1, dur = 10 } },
    } },
    [13286] = { name = "Rivenspike", procs = {
      { spell = 17315, label = "Puncture Armor", hears = "weapon", ppm = 1.95, icd = 0, kind = "armor", amount = 100, stacks = 3, dur = 30, category = "minor" },
    } },
    [13348] = { name = "Demonshear", procs = {
      { spell = 17483, label = "Shadow Bolt", hears = "weapon", ppm = 1.1, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 150, max = 150, dot = { tick = 34, period = 2, dur = 6 } },
    } },
    [13393] = { name = "Malown's Slam", procs = {
      { spell = 17499, label = "Surge of Strength", hears = "weapon", ppm = 2, icd = 0, kind = "buff", stats = { str = 53 }, dur = 20, stacks = 0 },
    } },
    [13399] = { name = "Gargoyle Shredder Talons", procs = {
      { spell = 1320824, label = "Rend", hears = "weapon", ppm = 2.05, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 20, period = 2, dur = 14 } },
    } },
    [13401] = { name = "The Cruel Hand of Timmy", procs = {
      { spell = 17505, label = "Hand of Timmy", hears = "weapon", ppm = 2.05, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 85, max = 85 },
    } },
    [13408] = { name = "Soul Breaker", procs = {
      { spell = 17506, label = "Soul Breaker", hears = "weapon", ppm = 1.85, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 10, period = 1, dur = 10 } },
    } },
    [13965] = { name = "Blackhand's Breadth", onUse = { spell = 1318944, label = "Blackhand's Breadth", stats = { crit = 5 }, dur = 20, cd = 300, category = 1141, categoryCd = 20 } },
    [13982] = { name = "Warblade of Caer Darrow", procs = {
      { spell = 1298499, label = "Warblade of Caer Darrow", hears = { mhWhite = true, ohWhite = false, mhSpecial = true, ohSpecial = false }, chance = 1, icd = 0, kind = "damage", school = "Frost", magic = false, canCrit = true, alwaysHits = true, min = 22, max = 33 },
    } },
    [13983] = { name = "Gravestone War Axe", procs = {
      { spell = 18289, label = "Creeping Mold", hears = "weapon", ppm = 1.9, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 42, period = 3, dur = 12 } },
    } },
    [13984] = { name = "Darrowspike", procs = {
      { spell = 18276, label = "Frost Blast", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Frost", magic = true, canCrit = true, alwaysHits = false, min = 105, max = 105 },
    } },
    [14487] = { name = "Bonechill Hammer", procs = {
      { spell = 18276, label = "Frost Blast", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Frost", magic = true, canCrit = true, alwaysHits = false, min = 105, max = 105 },
    } },
    [14531] = { name = "Frightskull Shaft", procs = {
      { spell = 18633, label = "Weakening Disease", hears = "weapon", ppm = 3, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 15, period = 2, dur = 14 } },
    } },
    [14541] = { name = "Barovian Family Sword", procs = {
      { spell = 18652, label = "Siphon Health", hears = "weapon", ppm = 1.9, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 49, period = 1, dur = 5 } },
    } },
    [14554] = { name = "Cloudkeeper Legplates", onUse = { spell = 18787, label = "Cloudkeeper Legplates", stats = { ap = 100 }, dur = 30, cd = 900, category = 1141, categoryCd = 30 } },
    [14555] = { name = "Alcor's Sunrazor", procs = {
      { spell = 18833, label = "Firebolt", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 94, max = 116 },
    } },
    [14576] = { name = "Ebon Hilt of Marduk", procs = {
      { spell = 18656, label = "Corruption", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 28, period = 3, dur = 9 } },
    } },
    [15418] = { name = "Shimmering Platinum Warhammer", procs = {
      { spell = 19874, label = "Lightning Bolt", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 211, max = 293 },
    } },
    [15814] = { name = "Hameya's Slayer", procs = {
      { spell = 16406, label = "Rend", hears = "weapon", ppm = 1.05, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 8, period = 3, dur = 30 } },
    } },
    [15853] = { name = "Windreaper", procs = {
      { spell = 20586, label = "Windreaper", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 21, period = 2, dur = 10 } },
    } },
    [15873] = { name = "Ragged John's Neverending Cup", onUse = { spell = 20587, label = "Ragged John's Neverending Cup", stats = { agi = -10, str = -10 }, dur = 125, cd = 600, category = 0, categoryCd = 0 } },
    [17068] = { name = "Deathbringer", procs = {
      { spell = 1305398, label = "Shadow Bolt", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 105, max = 175 },
    } },
    [17075] = { name = "Vis'kag the Bloodletter", procs = {
      { spell = 1305394, label = "Fatal Wound", hears = "weapon", ppm = 0.95, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 197, max = 275 },
    } },
    [17111] = { name = "Blazefury Medallion", procs = {
      { spell = 7712, label = "Fire Strike", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 1, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 2, max = 2 },
    } },
    [17182] = { name = "Sulfuras, Hand of Ragnaros", procs = {
      { spell = 21162, label = "Fireball", hears = "weapon", ppm = 0.7, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 273, max = 333, dot = { tick = 15, period = 2, dur = 10 } },
    } },
    [17193] = { name = "Sulfuron Hammer", procs = {
      { spell = 21159, label = "Fireball", hears = "weapon", ppm = 1, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 83, max = 101, dot = { tick = 4, period = 2, dur = 8 } },
    } },
    [17223] = { name = "Thunderstrike", procs = {
      { spell = 21179, label = "Chain Lightning", hears = "weapon", ppm = 1.5, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 150, max = 250 },
    } },
    [17705] = { name = "Thrash Blade", procs = {
      { spell = 21919, label = "Thrash", hears = "weapon", ppm = 1, icd = 0, kind = "extra", count = 1 },
    } },
    [17730] = { name = "Gatorbite Axe", procs = {
      { spell = 21949, label = "Rend", hears = "weapon", ppm = 1.2, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 30, period = 1, dur = 7 } },
    } },
    [17738] = { name = "Claw of Celebras", procs = {
      { spell = 21952, label = "Poison", hears = "weapon", ppm = 2.05, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 13, period = 1, dur = 7 } },
    } },
    [17752] = { name = "Satyr's Lash", procs = {
      { spell = 1292155, label = "Shadow Bolt", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 55, max = 85 },
    } },
    [17766] = { name = "Princess Theradras' Scepter", procs = {
      { spell = 21961, label = "Wound", hears = "weapon", ppm = 1.8, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 168, max = 168 },
    } },
    [18202] = { name = "Eskhandar's Left Claw", procs = {
      { spell = 22639, label = "Eskhandar's Rake", hears = "weapon", ppm = 2.05, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 21, period = 1, dur = 5 } },
    } },
    [18203] = { name = "Eskhandar's Right Claw", procs = {
      { spell = 22640, label = "Eskhandar's Rage", hears = "weapon", ppm = 1.5, icd = 0, kind = "buff", stats = { haste = 10 }, dur = 6, stacks = 0 },
    } },
    [18324] = { name = "Waveslicer", procs = {
      { spell = 1302166, label = "Waveslicer", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 70, max = 70 },
    } },
    [18348] = { name = "Quel'Serrar", procs = {
      { spell = 22850, label = "Sanctuary", hears = "weapon", ppm = 2, icd = 0, kind = "buff", stats = { ap = 30 }, dur = 10, stacks = 0 },
    } },
    [18383] = { name = "Force Imbued Gauntlets", procs = {
      { spell = 1302247, label = "Force Imbued", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 1, icd = 0, kind = "damage", school = "Arcane", magic = true, canCrit = true, alwaysHits = false, min = 2, max = 2 },
    } },
    [18498] = { name = "Hedgecutter", procs = {
      { spell = 1302344, label = "Hedgecutter", hears = "weapon", ppm = 2.05, icd = 0, kind = "damage", school = "Arcane", magic = true, canCrit = true, alwaysHits = false, min = 33, max = 51 },
    } },
    [18538] = { name = "Treant's Bane", procs = {
      { spell = 1302354, label = "Treant Slayer", hears = "weapon", ppm = 2.05, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 138, max = 212 },
    } },
    [19019] = { name = "Thunderfury, Blessed Blade of the Windseeker", procs = {
      { spell = 21992, label = "Thunderfury", hears = "weapon", ppm = 6, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 300, max = 300 },
    } },
    [19099] = { name = "Glacial Blade", procs = {
      { spell = 18398, label = "Frost Blast", hears = "weapon", ppm = 1.35, icd = 0, kind = "damage", school = "Frost", magic = true, canCrit = true, alwaysHits = false, min = 45, max = 45 },
    } },
    [19100] = { name = "Electrified Dagger", procs = {
      { spell = 23592, label = "Lightning Bolt", hears = "weapon", ppm = 1.35, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 45, max = 45 },
    } },
    [19170] = { name = "Ebon Hand", procs = {
      { spell = 18211, label = "Shadow Bolt", hears = "weapon", ppm = 0.4, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 161, max = 301 },
    } },
    [19289] = { name = "Darkmoon Card: Maelstrom", procs = {
      { spell = 23687, label = "Lightning Strike", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, ppm = 1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 200, max = 300 },
    } },
    [19324] = { name = "The Lobotomizer", procs = {
      { spell = 1290950, label = "Brain Damage", hears = "weapon", ppm = 0.5, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 200, max = 300 },
    } },
    [19343] = { name = "Scrolls of Blinding Light", onUse = { spell = 23733, label = "Scrolls of Blinding Light", stats = { haste = 25 }, dur = 20, cd = 300, category = 1141, categoryCd = 20 } },
    [21180] = { name = "Earthstrike", onUse = { spell = 25891, label = "Earthstrike", stats = { ap = 280 }, dur = 20, cd = 120, category = 1141, categoryCd = 20 } },
    [22321] = { name = "Heart of Wyrmthalak", procs = {
      { spell = 27655, label = "Flame Lash", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true, bowWhite = true, bowSpecial = true }, ppm = 1.95, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 112, max = 168 },
    } },
    [22954] = { name = "Kiss of the Spider", onUse = { spell = 28866, label = "Kiss of the Spider", stats = { haste = 20 }, dur = 15, cd = 120, category = 1141, categoryCd = 15 } },
    [23041] = { name = "Slayer's Crest", onUse = { spell = 28777, label = "Slayer's Crest", stats = { ap = 260 }, dur = 20, cd = 120, category = 1141, categoryCd = 20 } },
    [23570] = { name = "Jom Gabbar", onUse = { spell = 29602, label = "Jom Gabbar", stats = { ap = 65 }, every = 2, maxStacks = 10, dur = 20, cd = 120, category = 1141, categoryCd = 20 } },
    [249470] = { name = "Molten Heart of the Mountain", onUse = { spell = 1249113, label = "Molten Heart of the Mountain", stats = { ap = 55 }, dur = 15, cd = 300, category = 1141, categoryCd = 15 } },
    [270226] = { name = "Golden Banana", onUse = { spell = 1287571, label = "Golden Banana", stats = { agi = 16, str = 16, int = 16, spi = 16 }, dur = 15, cd = 300, category = 1141, categoryCd = 15 } },
    [272438] = { name = "Weakness Analyzer", onUse = { spell = 1291101, label = "Weakness Analyzer", stats = { crit = 5 }, dur = 20, cd = 360, category = 1141, categoryCd = 20 } },
    [274265] = { name = "Brush Cutter", procs = {
      { spell = 1293518, label = "Grass Killer", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 50, max = 76 },
    } },
    [274270] = { name = "Weed Whacker", procs = {
      { spell = 1293568, label = "Grass Killer", hears = "weapon", ppm = 1.1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 100, max = 152 },
    } },
    [274271] = { name = "Deadhead Blade", procs = {
      { spell = 1293518, label = "Grass Killer", hears = "weapon", ppm = 1.9, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 50, max = 76 },
    } },
    [274484] = { name = "Axe of Inevitable Ruin", procs = {
      { spell = 1294226, label = "Wound", hears = "weapon", ppm = 2.1, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 140, max = 196 },
    } },
    [274603] = { name = "Dreadfrost Saber", procs = {
      { spell = 1294940, label = "Dreadfrost Saber", hears = { mhWhite = true, ohWhite = false, mhSpecial = true, ohSpecial = false }, chance = 1, icd = 0, kind = "damage", school = "Frost", magic = true, canCrit = true, alwaysHits = false, min = 1, max = 1 },
    } },
    [274963] = { name = "Rot-Covered Harpoon", procs = {
      { spell = 1295744, label = "Rot", hears = "weapon", ppm = 1.45, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 24, period = 1, dur = 7 } },
    } },
    [276419] = { name = "Lightcrest Hammer", procs = {
      { spell = 1299631, label = "Smite", hears = "weapon", ppm = 3.6, icd = 0, kind = "damage", school = "Holy", magic = true, canCrit = true, alwaysHits = false, min = 105, max = 105 },
    } },
    [278217] = { name = "Wyr'raendor, the Rotcleaver", procs = {
      { spell = 1306622, label = "Rotcleaver", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 105, max = 147 },
    } },
    [278218] = { name = "Rumination", procs = {
      { spell = 1306683, label = "Rumination", hears = "weapon", outcome = "whiteMiss", chance = 0.5, icd = 6, kind = "strike" },
    } },
    [278219] = { name = "Featherstorm Longbow", procs = {
      { spell = 1306765, label = "Storm Shot", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 90, max = 134 },
    } },
    [278224] = { name = "Yjn'raathma, Sword of the Still Wind", procs = {
      { spell = 1306933, label = "Yjn'raathma, Sword of the Still Wind", hears = "weapon", ppm = 2, icd = 0, kind = "damage", school = "Frost", magic = true, canCrit = true, alwaysHits = false, min = 84, max = 84 },
    } },
    [278461] = { name = "Secare'alas, Edge of Shattering Skies", procs = {
      { spell = 1307696, label = "Skyshatter", hears = "weapon", ppm = 2.9, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 51, max = 71 },
    } },
    [279480] = { name = "Bigger Rock on Bigger Stick", procs = {
      { spell = 1306816, label = "Bigger Rock to the Face", hears = "weapon", ppm = 1.5, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 14, period = 2, dur = 20 } },
    } },
    [279852] = { name = "Rock on Stick", procs = {
      { spell = 1309967, label = "Rock to the Face", hears = "weapon", ppm = 1.85, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 7, period = 2, dur = 20 } },
    } },
    [279895] = { name = "Ironforge Greathammer", procs = {
      { spell = 1322295, label = "Firebolt", hears = "weapon", ppm = 2.95, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 42, max = 42 },
    } },
    [280206] = { name = "Abysswalker Greathammer", procs = {
      { spell = 1307940, label = "Light in the Dark", hears = "weapon", ppm = 1.5, icd = 0, kind = "damage", school = "Holy", magic = true, canCrit = true, alwaysHits = false, min = 151, max = 185 },
    } },
    [280207] = { name = "Amalgamation Splitter", procs = {
      { spell = 1308463, label = "Split", hears = "weapon", ppm = 2.25, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 14, period = 1, dur = 5 } },
    } },
    [281665] = { name = "Twilight Forgehammer", procs = {
      { spell = 1312176, label = "Forge Blast", hears = "weapon", ppm = 2.95, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 51, max = 51 },
    } },
    [282703] = { name = "Needletooth's Needletooth", procs = {
      { spell = 1314305, label = "Puncture", hears = "weapon", ppm = 4, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 21, max = 21 },
    } },
    [285102] = { name = "Darkmist Dirk", procs = {
      { spell = 1317583, label = "Poison", hears = "weapon", ppm = 3.65, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 8, period = 3, dur = 9 } },
    } },
    [286430] = { name = "Toofbreaker", procs = {
      { spell = 1320269, label = "Toofbreak", hears = "weapon", ppm = 2, icd = 0.1, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 42, max = 42 },
    } },
    [286650] = { name = "Pyromancer's Baton", procs = {
      { spell = 1320925, label = "Ablaze", hears = "weapon", ppm = 1.95, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 0, max = 0, dot = { tick = 30, period = 3, dur = 9 } },
    } },
    [287005] = { name = "Sword of Dismemberment", procs = {
      { spell = 1324687, label = "Dismember", hears = "weapon", ppm = 0.6, icd = 0, kind = "damage", school = "Physical", magic = false, canCrit = true, alwaysHits = false, min = 335, max = 1005 },
    } },
  },
  enchants = {
    [36] = { name = "Enchant: Fiery Blaze", procs = {
      { spell = 6297, label = "Fiery Blaze", hears = "weapon", chance = 0.15, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 9, max = 13 },
    } },
    [803] = { name = "Enchant Weapon - Fiery Weapon", procs = {
      { spell = 13897, label = "Fiery Weapon", hears = "weapon", ppm = 6, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 40, max = 40 },
    } },
    [912] = { name = "Enchant Weapon - Demonslaying", procs = {
      { spell = 13907, label = "Smite Demon", hears = "weapon", mob = 2, ppm = 1.2, icd = 0, kind = "damage", school = "Holy", magic = true, canCrit = true, alwaysHits = false, min = 75, max = 125 },
    } },
    [1894] = { name = "Enchant Weapon - Icy Chill", procs = {
      { spell = 20005, label = "Chilled", hears = "weapon", ppm = 1, icd = 0, kind = "buff", stats = { haste = -25 }, dur = 5, stacks = 0 },
    } },
    [1898] = { name = "Enchant Weapon - Lifestealing", procs = {
      { spell = 20004, label = "Life Steal", hears = "weapon", ppm = 4, icd = 0, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 30, max = 30 },
    } },
    [1900] = { name = "Enchant Weapon - Crusader", procs = {
      { spell = 20007, label = "Holy Strength", hears = "weapon", ppm = 1, icd = 0, kind = "buff", stats = { str = 100 }, dur = 15, stacks = 0, perHand = true },
    } },
  },
  sets = {
    [141] = { name = "Volcanic Armor", bonuses = {
      [3] = { procs = { { spell = 9057, label = "Firebolt", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 0.1, icd = 0, kind = "damage", school = "Fire", magic = true, canCrit = true, alwaysHits = false, min = 30, max = 50 } }, mods = {  } },
    } },
    [142] = { name = "Stormshroud Armor", bonuses = {
      [2] = { procs = { { spell = 18980, label = "Lightning", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 0.1, icd = 0, kind = "damage", school = "Nature", magic = true, canCrit = true, alwaysHits = false, min = 15, max = 25 } }, mods = {  } },
      [3] = { procs = { { spell = 23864, label = "Revitalize", hears = { mhWhite = true, ohWhite = true, mhSpecial = true, ohSpecial = true }, chance = 0.03, icd = 0, kind = "energy", amount = 18 } }, mods = {  } },
    } },
    [184] = { name = "Shadowcraft Armor", bonuses = {
      [5] = { procs = { { spell = 27788, label = "Rogue Armor Energize", hears = { mhWhite = true, ohWhite = true, mhSpecial = false, ohSpecial = false }, ppm = 0.8, icd = 0, kind = "energy", amount = 20 } }, mods = {  } },
    } },
    [281] = { name = "Champion's Battlegear", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -5000, spells = { "BladeFlurry", "ColdBlood" } } } },
    } },
    [282] = { name = "Lieutenant Commander's Battlegear", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -5000, spells = { "BladeFlurry", "ColdBlood" } } } },
    } },
    [343] = { name = "Lieutenant Commander's Regalia", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -1500, spells = { "DeadlyPoison" } } } },
    } },
    [383] = { name = "Warlord's Battlegear", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -5000, spells = { "BladeFlurry", "ColdBlood" } } } },
    } },
    [384] = { name = "Field Marshal's Battlegear", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -5000, spells = { "BladeFlurry", "ColdBlood" } } } },
    } },
    [387] = { name = "Warlord's Regalia", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -1500, spells = { "DeadlyPoison" } } } },
    } },
    [388] = { name = "Field Marshal's Regalia", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -1500, spells = { "DeadlyPoison" } } } },
    } },
    [401] = { name = "Lieutenant Commander's Aegis", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -10000, spells = { "Vanish" } } } },
    } },
    [402] = { name = "Field Marshal's Aegis", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -10000, spells = { "Vanish" } } } },
    } },
    [474] = { name = "Vindicator's Battlegear", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -15000, spells = { "SliceAndDice" } } } },
    } },
    [478] = { name = "Madcap's Outfit", bonuses = {
      [5] = { procs = {  }, mods = { { kind = "cost", op = "flat", value = -5, spells = { "Eviscerate", "Rupture" } } } },
    } },
    [495] = { name = "Battlegear of Unyielding Strength", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cost", op = "flat", value = -20, spells = { "BladeFlurry", "ColdBlood" } } } },
    } },
    [497] = { name = "Deathdealer's Embrace", bonuses = {
      [5] = { procs = {  }, mods = { { kind = "damage", op = "pct", value = 15, spells = { "Eviscerate" } } } },
    } },
    [498] = { name = "Emblems of Veiled Shadows", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cost", op = "flat", value = -10, spells = { "SliceAndDice" } } } },
    } },
    [505] = { name = "Avenger's Battlegear", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "duration", op = "pct", value = 20, spells = { "Shank" } } } },
    } },
    [537] = { name = "Champion's Battlearmor", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -5000, spells = { "BladeFlurry", "ColdBlood" } } } },
    } },
    [542] = { name = "Champion's Arcanum", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -1500, spells = { "DeadlyPoison" } } } },
    } },
    [544] = { name = "Lieutenant Commander's Redoubt", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -10000, spells = { "Vanish" } } } },
    } },
    [545] = { name = "Lieutenant Commander's Battlearmor", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -5000, spells = { "BladeFlurry", "ColdBlood" } } } },
    } },
    [546] = { name = "Champion's Regalia", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -1500, spells = { "DeadlyPoison" } } } },
    } },
    [1676] = { name = "Darkmantle Armor", bonuses = {
      [4] = { procs = { { spell = 27788, label = "Rogue Armor Energize", hears = { mhWhite = true, ohWhite = true, mhSpecial = false, ohSpecial = false }, ppm = 0.8, icd = 0, kind = "energy", amount = 20 } }, mods = {  } },
    } },
    [2082] = { name = "Champion's Aegis", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -10000, spells = { "Vanish" } } } },
    } },
    [2083] = { name = "Warlord's Aegis", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -10000, spells = { "Vanish" } } } },
    } },
    [2084] = { name = "Champion's Vindication", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -10000, spells = { "Vanish" } } } },
    } },
    [2085] = { name = "Warlord's Vindication", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -10000, spells = { "Vanish" } } } },
    } },
    [2086] = { name = "Lieutenant Commander's Vindication", bonuses = {
      [4] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -10000, spells = { "Vanish" } } } },
    } },
    [2087] = { name = "Field Marshal's Vindication", bonuses = {
      [3] = { procs = {  }, mods = { { kind = "cooldown", op = "flat", value = -10000, spells = { "Vanish" } } } },
    } },
    [2099] = { name = "Grimstitch Armor", bonuses = {
      [5] = { procs = {  }, mods = { { kind = "cost", op = "flat", value = -5, spells = { "Eviscerate", "DeathMark" } } } },
    } },
    [2130] = { name = "Rider of the Plaguelands", bonuses = {
      [3] = { procs = { { spell = 1315077, label = "Lash of the Dark Rider", hears = { mhWhite = true, ohWhite = false, mhSpecial = false, ohSpecial = false }, chance = 0.15, icd = 45, kind = "damage", school = "Shadow", magic = true, canCrit = true, alwaysHits = false, min = 140, max = 140 } }, mods = {  } },
    } },
  },
  unsupportedItems = { [744]=1,[833]=1,[867]=1,[934]=1,[937]=1,[940]=1,[942]=1,[1168]=1,[1204]=1,[1265]=1,[1315]=1,[1318]=1,[1404]=1,[1447]=1,[1481]=1,[1482]=1,[1490]=1,[1713]=1,[1726]=1,[1727]=1,[1728]=1,[1973]=1,[1979]=1,[1986]=1,[2099]=1,[2205]=1,[2243]=1,[2256]=1,[2299]=1,[2801]=1,[2802]=1,[2820]=1,[2824]=1,[2825]=1,[2912]=1,[2942]=1,[3078]=1,[3194]=1,[3416]=1,[3456]=1,[3854]=1,[4090]=1,[4130]=1,[4262]=1,[4264]=1,[4446]=1,[4696]=1,[4984]=1,[5028]=1,[5079]=1,[5197]=1,[5243]=1,[5426]=1,[5443]=1,[5616]=1,[5756]=1,[6220]=1,[6331]=1,[6469]=1,[6472]=1,[6622]=1,[6660]=1,[6681]=1,[6898]=1,[6904]=1,[6909]=1,[6953]=1,[6972]=1,[7133]=1,[7189]=1,[7391]=1,[7515]=1,[7710]=1,[7717]=1,[7726]=1,[7730]=1,[7734]=1,[7736]=1,[7747]=1,[7753]=1,[7936]=1,[7939]=1,[7954]=1,[7960]=1,[8006]=1,[8223]=1,[8225]=1,[8346]=1,[8348]=1,[8367]=1,[9379]=1,[9386]=1,[9394]=1,[9397]=1,[9404]=1,[9412]=1,[9419]=1,[9423]=1,[9446]=1,[9453]=1,[9458]=1,[9465]=1,[9483]=1,[9485]=1,[9486]=1,[9492]=1,[9511]=1,[10030]=1,[10418]=1,[10455]=1,[10518]=1,[10543]=1,[10567]=1,[10588]=1,[10625]=1,[10721]=1,[10724]=1,[10725]=1,[10726]=1,[10750]=1,[10760]=1,[10844]=1,[10847]=1,[11086]=1,[11121]=1,[11302]=1,[11603]=1,[11607]=1,[11608]=1,[11625]=1,[11702]=1,[11750]=1,[11808]=1,[11810]=1,[11811]=1,[11819]=1,[11832]=1,[11861]=1,[11905]=1,[11923]=1,[12243]=1,[12469]=1,[12528]=1,[12532]=1,[12592]=1,[12621]=1,[12628]=1,[12641]=1,[12769]=1,[12781]=1,[12796]=1,[12802]=1,[12974]=1,[12992]=1,[13016]=1,[13032]=1,[13040]=1,[13057]=1,[13143]=1,[13146]=1,[13164]=1,[13171]=1,[13198]=1,[13213]=1,[13243]=1,[13262]=1,[13353]=1,[13361]=1,[13375]=1,[13379]=1,[13382]=1,[13515]=1,[13544]=1,[13937]=1,[13952]=1,[13953]=1,[13955]=1,[13966]=1,[13968]=1,[14022]=1,[14023]=1,[14024]=1,[14134]=1,[14145]=1,[14152]=1,[14153]=1,[14557]=1,[15107]=1,[15108]=1,[15867]=1,[16004]=1,[16022]=1,[16768]=1,[17002]=1,[17064]=1,[17067]=1,[17073]=1,[17744]=1,[17753]=1,[17759]=1,[17774]=1,[17780]=1,[17943]=1,[18047]=1,[18082]=1,[18168]=1,[18321]=1,[18340]=1,[18370]=1,[18371]=1,[18388]=1,[18396]=1,[18410]=1,[18483]=1,[18537]=1,[18634]=1,[18637]=1,[18638]=1,[18639]=1,[18671]=1,[18755]=1,[18820]=1,[18825]=1,[18826]=1,[18834]=1,[18845]=1,[18846]=1,[18849]=1,[18850]=1,[18851]=1,[18852]=1,[18853]=1,[18854]=1,[18856]=1,[18857]=1,[18858]=1,[18859]=1,[18862]=1,[18863]=1,[18864]=1,[19024]=1,[19141]=1,[19166]=1,[19169]=1,[19287]=1,[19288]=1,[19323]=1,[19336]=1,[19337]=1,[19339]=1,[19340]=1,[19341]=1,[19342]=1,[19344]=1,[19345]=1,[19948]=1,[19949]=1,[19950]=1,[19951]=1,[19952]=1,[19953]=1,[19954]=1,[19955]=1,[19956]=1,[19957]=1,[19958]=1,[19959]=1,[19990]=1,[19991]=1,[19992]=1,[20036]=1,[20071]=1,[20072]=1,[20130]=1,[20503]=1,[20512]=1,[20525]=1,[20534]=1,[20636]=1,[21115]=1,[21116]=1,[21117]=1,[21118]=1,[21119]=1,[21120]=1,[21134]=1,[21181]=1,[21190]=1,[21326]=1,[21473]=1,[21488]=1,[21579]=1,[21625]=1,[21647]=1,[21670]=1,[21685]=1,[21891]=1,[22194]=1,[22198]=1,[22268]=1,[22332]=1,[22678]=1,[23001]=1,[23004]=1,[23005]=1,[23027]=1,[23040]=1,[23042]=1,[23046]=1,[23047]=1,[23201]=1,[23558]=1,[209611]=1,[209612]=1,[209613]=1,[209614]=1,[209615]=1,[209616]=1,[209617]=1,[209618]=1,[209619]=1,[209620]=1,[209621]=1,[209622]=1,[209623]=1,[209624]=1,[209625]=1,[209626]=1,[219326]=1,[219345]=1,[221315]=1,[228162]=1,[228175]=1,[249441]=1,[249469]=1,[249473]=1,[260186]=1,[260205]=1,[260819]=1,[260820]=1,[260821]=1,[260824]=1,[267369]=1,[268873]=1,[269741]=1,[272437]=1,[272439]=1,[272440]=1,[272591]=1,[272838]=1,[272999]=1,[273003]=1,[273044]=1,[273046]=1,[273089]=1,[273137]=1,[273293]=1,[273643]=1,[273817]=1,[273819]=1,[273827]=1,[273840]=1,[273841]=1,[274152]=1,[274159]=1,[274290]=1,[274293]=1,[274386]=1,[274425]=1,[274430]=1,[274444]=1,[274445]=1,[274608]=1,[274609]=1,[274641]=1,[274647]=1,[274651]=1,[274759]=1,[274760]=1,[274761]=1,[274952]=1,[275009]=1,[275347]=1,[275439]=1,[275441]=1,[275630]=1,[275645]=1,[275647]=1,[275671]=1,[275729]=1,[276337]=1,[276631]=1,[276632]=1,[276742]=1,[276744]=1,[276786]=1,[277559]=1,[277844]=1,[278202]=1,[278208]=1,[278229]=1,[278419]=1,[278456]=1,[278476]=1,[278551]=1,[278661]=1,[278665]=1,[278938]=1,[278939]=1,[278957]=1,[278975]=1,[278990]=1,[279519]=1,[280060]=1,[280065]=1,[280071]=1,[280074]=1,[280573]=1,[282561]=1,[282632]=1,[282700]=1,[282778]=1,[284042]=1,[284050]=1,[284231]=1,[284262]=1,[284386]=1,[284587]=1,[284667]=1,[285277]=1,[285278]=1,[285281]=1,[285332]=1,[286556]=1,[286612]=1,[286982]=1,[287026]=1,[287045]=1,[288900]=1 },
  unsupportedEnchants = { [7940]=1,[7941]=1,[7942]=1,[7943]=1,[8217]=1 },
  setItems = {
    [15053] = 141,
    [15054] = 141,
    [15055] = 141,
    [15056] = 142,
    [15057] = 142,
    [15058] = 142,
    [16707] = 184,
    [16708] = 184,
    [16709] = 184,
    [16710] = 184,
    [16711] = 184,
    [16712] = 184,
    [16713] = 184,
    [16721] = 184,
    [19577] = 474,
    [19617] = 478,
    [19822] = 474,
    [19823] = 474,
    [19824] = 474,
    [19834] = 478,
    [19835] = 478,
    [19836] = 478,
    [19951] = 474,
    [19954] = 478,
    [21278] = 142,
    [21359] = 497,
    [21360] = 497,
    [21361] = 497,
    [21362] = 497,
    [21364] = 497,
    [21387] = 505,
    [21388] = 505,
    [21389] = 505,
    [21390] = 505,
    [21391] = 505,
    [21392] = 495,
    [21393] = 495,
    [21394] = 495,
    [21404] = 498,
    [21405] = 498,
    [21406] = 498,
    [22858] = 537,
    [22860] = 542,
    [22868] = 537,
    [22870] = 542,
    [22872] = 537,
    [22873] = 537,
    [22883] = 542,
    [22886] = 542,
    [23243] = 537,
    [23244] = 537,
    [23263] = 542,
    [23264] = 542,
    [23272] = 544,
    [23273] = 544,
    [23274] = 544,
    [23275] = 544,
    [23276] = 544,
    [23277] = 544,
    [23286] = 545,
    [23287] = 545,
    [23300] = 545,
    [23301] = 545,
    [23314] = 545,
    [23315] = 545,
    [226825] = 1676,
    [226826] = 1676,
    [226827] = 1676,
    [226828] = 1676,
    [226829] = 1676,
    [226830] = 1676,
    [226831] = 1676,
    [226832] = 1676,
    [272453] = 546,
    [272455] = 546,
    [272457] = 546,
    [272458] = 546,
    [272459] = 546,
    [272477] = 281,
    [272478] = 281,
    [272479] = 281,
    [272480] = 281,
    [272481] = 281,
    [272498] = 387,
    [272499] = 387,
    [272500] = 387,
    [272501] = 387,
    [272504] = 387,
    [272505] = 387,
    [272506] = 383,
    [272507] = 383,
    [272508] = 383,
    [272509] = 383,
    [272510] = 383,
    [272513] = 383,
    [272637] = 281,
    [272680] = 546,
    [272701] = 343,
    [272703] = 343,
    [272716] = 282,
    [272717] = 282,
    [272718] = 2086,
    [272719] = 2086,
    [272722] = 343,
    [272723] = 343,
    [272724] = 343,
    [272725] = 343,
    [272738] = 282,
    [272739] = 282,
    [272740] = 282,
    [272741] = 282,
    [272742] = 2086,
    [272743] = 2086,
    [272744] = 2086,
    [272745] = 2086,
    [272746] = 388,
    [272749] = 388,
    [272750] = 388,
    [272751] = 388,
    [272752] = 388,
    [272753] = 388,
    [272780] = 2087,
    [272781] = 2087,
    [272782] = 2087,
    [272783] = 2087,
    [272784] = 2087,
    [272785] = 2087,
    [272786] = 384,
    [272787] = 384,
    [272788] = 384,
    [272789] = 384,
    [272792] = 384,
    [272793] = 384,
    [272852] = 401,
    [272853] = 401,
    [272854] = 401,
    [272855] = 401,
    [273329] = 402,
    [273330] = 402,
    [273331] = 402,
    [273332] = 402,
    [273333] = 402,
    [273334] = 402,
    [273363] = 401,
    [273365] = 401,
    [273928] = 2099,
    [273929] = 2099,
    [273930] = 2099,
    [273931] = 2099,
    [274226] = 2084,
    [274227] = 2084,
    [274230] = 2084,
    [274231] = 2084,
    [274232] = 2084,
    [274233] = 2084,
    [274236] = 2085,
    [274237] = 2085,
    [274238] = 2085,
    [274239] = 2085,
    [274240] = 2085,
    [274241] = 2085,
    [274244] = 2082,
    [274245] = 2082,
    [274246] = 2082,
    [274247] = 2082,
    [274250] = 2083,
    [274251] = 2083,
    [274252] = 2083,
    [274253] = 2083,
    [274254] = 2083,
    [274255] = 2083,
    [274256] = 2082,
    [274258] = 2082,
    [280872] = 2099,
    [280875] = 2099,
    [280876] = 2099,
    [280877] = 2099,
    [280878] = 2099,
    [280879] = 2099,
    [284100] = 2130,
    [284101] = 2130,
    [284102] = 2130,
  },
}
