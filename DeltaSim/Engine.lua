-- DeltaSim engine: an event-driven combat simulation of a dual-wield Rogue, at any level, against one raid boss or one creature.
-- Pure Lua 5.1 with no WoW API calls, so it runs in game and offline (tests/check.py).
-- Mechanics follow WoWSims Forever (github.com/wowsims/forever, MIT): file references below point into
-- that repository. Spell numbers come from Data.lua, item effects from Items.lua.

DeltaSimEngine = DeltaSimEngine or {}
local E = DeltaSimEngine

local min, max, huge, floor, ceil = math.min, math.max, math.huge, math.floor, math.ceil

-- Chance, one stream per purpose. A stream is named after what it decides ("mh hit", "20007mh mh"), never
-- after the order in which things happen: two profiles at one seed keep sharing the luck of everything
-- they have in common after their first different roll. WoW does not let addons seed math.random.
-- Each stream is a Lehmer generator, modulus 2^35 - 31, multiplier 185852 (L'Ecuyer 1999), period 2^35 - 32.
-- Products stay below 2^53: plain Lua numbers are exact. State s, uniform draw s / MOD in (0, 1).
local MOD, MUL, PRIME = 34359738337, 185852, 67108859
local identities = {}
local function identity(name)
	local a, b = 7, 11
	for i = 1, #name do
		local c = name:byte(i)
		a = (a * 131 + c) % PRIME
		b = (b * 8191 + c) % PRIME
	end
	local id = { a, b }
	identities[name] = id
	return id
end
-- A stream starts the first time it is read in a fight, from the fight's two numbers and its own name.
-- Cubes are permutations modulo PRIME (< 2^26): neighbouring fights and streams have unrelated starts.
local starts = { __index = function(R, name)
	local id = identities[name] or identity(name)
	local x = (R[1] + id[1]) % PRIME
	x = x * x % PRIME * x % PRIME
	local y = (R[2] + x + id[2]) % PRIME
	return (x * PRIME + y * y % PRIME * y % PRIME) % (MOD - 1) + 1
end }
-- All the streams of one fight. The table R of the previous fight can be given back to be used again.
function E.Streams(seed, R)
	if R then for name in pairs(R) do R[name] = nil end else R = setmetatable({}, starts) end
	seed = floor(math.abs(seed or 1))
	local y = seed % PRIME
	local x = (seed - y) / PRIME % PRIME
	for i = 1, 3 do
		x = (x + y * y % PRIME * y + i) % PRIME
		y = (y + x * x % PRIME * x + i) % PRIME
	end
	R[1], R[2] = x, y
	return R
end
-- The next draw of a stream. Hot paths write these three lines themselves: a call costs more than the draw.
function E.roll(R, name)
	local s = R[name] * MUL % MOD
	R[name] = s
	return s / MOD
end
E.MOD, E.MUL = MOD, MUL

-------------------------------------------------------------------------------
-- Combat constants
-------------------------------------------------------------------------------
-- What is made of a hit on a creature above level 60 (a copy, a burn, a bleed, a shield) loses the health that its level adds. The hit itself
-- does not (core/health.go, LevelBasedDamageMultiplier; EV-0355). Beyond 63, the levels count as 63.
local HEALTH = { [61] = 4496, [62] = 4629, [63] = 4763 }
function E.Made(level)
	local health = HEALTH[min(63, level or 63)]
	return health and 4365 / health or 1
end
E.mech = {
	energyPerTick = 1,          -- energy.go: 1 energy every 100 ms, 10 per second
	energyTick = 0.1,
	gcd = 1.0,                  -- the rogue's abilities all carry a 1 s global cooldown that haste does not shorten
	meleeCritMult = 2.0,        -- spell.go: 2.0 for melee, 1.5 for magic
	magicCritMult = 1.5,
	armorConstant = 400 + 85 * 60, -- spell_resistances.go: armor / (armor + 400 + 85 * 60)
	minArmorMult = 0.25,
	normalizedSpeed = { Dagger = 1.7, OneHand = 2.4, TwoHand = 3.3 }, -- attack.go
	dualWieldMissPenalty = 0.19, -- spell_outcome.go: white swings only
	auraCritSuppression = 0.018, -- target.go: against targets 3 or more levels above
	missRefund = 0.8,           -- attributes.go: a miss or dodge refunds 80% where the spell is flagged
	-- Spell miss by level difference (target.go spellMissChance). Poisons and the spells of items take it whatever
	-- the skill of the weapon that throws them.
	spellMissByLevelDiff = { [0] = 0.04, [1] = 0.05, [2] = 0.06, [3] = 0.17 },
}
-- What sets some item effects apart, by spell. The Rogue and the Warrior read it (Abilities.lua, WarriorCombat.lua).
E.wounds = {
	-- Times deeper when the target has less than a quarter of its health (items_weapons.go, fatalWound).
	fatal = { [10373] = 1.5, [18206] = 1.5, [18107] = 2, [16549] = 1.5, [1300185] = 1.75, [1305394] = 1.75 },
	-- Thrown at the target: never dodged, and no strike of the weapon (spell data, ranged defense).
	thrown = { [1295736] = true, [1293183] = true },
	-- Debuffs that a weapon deals as a strike without damage: it can miss, and it is heard like a wound
	-- (spell_data_debuff_proc.go, debuffStrikes). The others are put on the target at once.
	strikes = { [17315] = true, [15280] = true, [10370] = true },
	-- The share of the armor that a bleed still meets, the others ignore it (attributes.go).
	meets = { [17407] = 1, [1306816] = 1, [1309967] = 1, [16406] = .1, [1299739] = .1 },
	-- Ticks that never crit. The spell data flags all the others Periodic Can Crit.
	steady = { [16413] = true, [1306816] = true, [1309967] = true, [16603] = true, [1294645] = true },
}
-- What a piece throws at several enemies, by spell: `most` of them, or all without it. `keep` is what each jump of a chain keeps of the
-- one before. A `split` amount is shared between them. `back`: the chain comes back to an enemy already struck, one enemy alone takes
-- one strike all the same (shared_utils.go, calcMultiTargetDamageOnAll). tests/data_check.py compares it with the reference.
E.reach = {
	[21179] = { most = 3, keep = .7 }, [16921] = { most = 3, keep = .7 }, [1293183] = { most = 2, keep = .5 }, [1306622] = { most = 2 },
	[1309005] = { most = 3, back = true }, [13532] = { most = 4 }, [11790] = { most = 3 }, [17196] = {}, [16559] = {}, [1314274] = {},
	[1318068] = {}, [1318121] = {}, [17283] = {}, [6297] = {}, [26789] = { split = true }, [1295270] = { most = 5, split = true },
	[12257] = {}, [18364] = {}, -- a breath and a fire around the one who wears it: each pulse is a spell of its own
	[18818] = {}, [22600] = {}, [1291099] = {}, -- what answers a blow, a block or a broken bubble (FoePieces.lua)
}
-- How many it strikes when so many stand there.
function E.reached(reach, enemies)
	if not reach or enemies < 2 then return 1 end
	if reach.back then return reach.most end
	return reach.most and reach.most < enemies and reach.most or enemies
end
-- Oils, by consumable (consumables_imbues_auto_gen.go): an enchant of the weapon for a while. Their damage grows up to
-- levels 17 and 12, before anybody can use them (24 and 30). Spell power adds nothing since 22 December 2026.
local OILS = {
	[3824] = { spell = 350026, label = "Shadow Oil", hears = "weapon", kind = "damage", school = "Shadow", magic = true, canCrit = true,
		chance = .15, icd = 10, min = 63.3, max = 71.3 },
	[3829] = { spell = 350025, label = "Frost Oil", hears = "weapon", kind = "damage", school = "Frost", magic = true, canCrit = true,
		chance = .10, min = 39.4, max = 43.4 },
}

local D -- DeltaSimData, bound in E.Prepare

-- Base points of effect `e` at rank `r` of ladder `name`; 0 when the rank is not taken.
local function val(name, e, r)
	local l = D.ranks[name]
	if not l or not r or r < 1 then return 0 end
	return l.e[e][r] or 0
end

-- The last rank of a ladder that a character of this level has learned, 0 when there is none: that technique is not played.
-- `unlearned` holds the ranks that he has not bought yet, by spell. The last ranks of Eviscerate and Backstab come from a book
-- (book_ranks.go): nobody is supposed to have read it.
local BOOK = { Eviscerate = 9, Backstab = 9 }
local function learned(name, level, unlearned)
	local l = D.ranks[name]
	local best = 0
	for i = 1, (BOOK[name] or #l.ids + 1) - 1 do
		if (l.lvl[i] or 0) <= level and not (unlearned and unlearned[l.ids[i]]) then best = i end
	end
	return best
end

local function clamp(v, lo, hi) return max(lo, min(hi, v)) end

-- Times are snapped to the microsecond, so that two sums landing on the same instant compare equal
-- (WoWSims counts time in whole nanoseconds).
local function snap(x) return floor(x * 1e6 + 0.5) / 1e6 end
E.snap = snap

-- One hand's attack table against the target (target.go newAttackTableHand).
local function attackTableHand(levelDiff, skillBonus)
	local h = {}
	local skillDiff = levelDiff * 5 - skillBonus
	local baseSkillDiff = levelDiff * 5 - min(skillBonus, 0)
	if skillDiff > 10 then h.miss = 0.05 + skillDiff * 0.002 else h.miss = 0.05 + skillDiff * 0.001 end
	h.dodge = 0.05 + skillDiff * 0.001
	h.glance = clamp(0.1 + baseSkillDiff * 0.02, 0, 1)
	h.glanceMin = clamp(1.3 - 0.05 * skillDiff, 0.01, 0.91)
	h.glanceMax = clamp(1.2 - 0.03 * skillDiff, 0.2, 0.99)
	if baseSkillDiff > 0 then h.critSupp = baseSkillDiff * 0.002 else h.critSupp = baseSkillDiff * 0.0004 end
	-- From the front only: the target parries, and what it blocks lands whole but is no critical strike. A creature has no
	-- block value (unit.go, BlockDamageReduction).
	h.parry = 0.05 + baseSkillDiff * (baseSkillDiff > 10 and 0.006 or 0.001)
	h.block = min(0.05, 0.05 + skillDiff * 0.001)
	return h
end

-------------------------------------------------------------------------------
-- Item effects: what the equipped items, enchants and set bonuses do (Items.lua).
-------------------------------------------------------------------------------
local HAND_OF_SLOT = { [16] = "mh", [17] = "oh" }

-- The loot panel uses the same special-attack table as the actual combat rolls.
-- The primary enemy is always present. Secondary targets share the profile's
-- defenses and can be restricted to a time window in seconds.
function E.Targets(a,t)
 if not a or not a.count or a.count<2 or t<(a.addStart or 0) or (a.addEnd and t>=a.addEnd) then return 1 end
 return min(8,floor(a.count))
end
function E.ReturnAt(a,t)
 if a and a.pauseAt and t>=a.pauseAt and t<a.pauseAt+(a.pauseLen or 0) then return a.pauseAt+a.pauseLen end
end
function E.SpecialMiss(p,hand)
 local w=p[hand]
 if not w then return end
 local hit=hand=="bow" and p.rangedHit or hand=="oh" and p.ohHit or p.hit
 return max(0,100*attackTableHand((p.target.level or 63)-(p.level or 60),w.skill or 0).miss-(hit or 0))
end

-- Resolves the profile's equipment into c.procs (listeners on landed melee hits), c.onUse (stat cooldowns)
-- and c.mods (rogue spell modifiers of set bonuses). c.effects lists what is simulated, for the window.
-- What an effect does of its damage in front of the target, for the few that depend on the place: its own points here are those from
-- behind. Barman Shanker's wound is half as deep, Toofbreaker hits twice as hard, Amalgamation Splitter three times, and four pieces
-- of the Defias Leather open no wound at all (items_weapons.go, items_sets.go of sim/common/forever).
local FACING = { [1300787] = 0.5, [1320269] = 2, [1308463] = 3, [1292029] = 0 }
-- The effect as it is played on this target: itself, a copy with its share of the damage, or nothing. For every engine.
function DeltaSimEngine.faced(def, target)
	local share = target and target.front and FACING[def.spell]
	if share == 0 then return end
	if share then
		def = DeltaSimProfiles.copy(def)
		def.min, def.max = def.min and def.min * share, def.max and def.max * share
		if def.dot then def.dot.tick = def.dot.tick * share end
	end
	return def
end
-- guards: what pieces do for whoever is struck, for a tank alone (Foe.lua). A Warrior's fight then has two more lists of listeners.
local function resolveItems(p, c, guards)
	c.procs, c.onUse, c.mods, c.effects = {}, {}, {}, {}
	local I = DeltaSimItems
	if not I then return end
	local copies = {}

	local function addProc(def, hand, source)
		if def.onlyFamily and (not p.target or def.onlyFamily~=p.target.family) then return end
		-- What waits for a harmful spell never starts here: a poison is a proc of the weapon, and only its ticks are heard
		-- by an aura that cannot proc from procs (aura_helpers.go, canProcFrom).
		if def.harmfulCast or def.hears=="spell" or def.hears=="rangedAuto" or def.kind=="mana" and not c.mana then return end
		if def.stats and (def.stats.haste or 0)<0 then return end -- slow on the target: a tank has it from Foe.lua
		if def.mob and (not p.target or p.target.mob~=def.mob) then return end
		def = DeltaSimEngine.faced(def, guards and c or p.target)
		if not def then return end
		local ppm=def.ppm
		if def.rateKey then
			ppm=p.rates and p.rates[def.rateKey]
			if not ppm or ppm<=0 then return end
		end
		local pr = { def = def, source = source, label = def.label or source }
		if def.hears=="both" then
			pr.mhWhite,pr.mhSpecial,pr.ohWhite,pr.ohSpecial=true,true,c.dw,c.dw
		elseif def.hears == "weapon" then
			if not hand or (hand == "oh" and not c.dw) then return end
			pr.mhWhite, pr.mhSpecial = hand == "mh", hand == "mh"
			pr.ohWhite, pr.ohSpecial = hand == "oh", hand == "oh"
			-- pr.hand: a "chance on hit" of the weapon, its enchant, its oil. What an aura of the weapon does is none of
			-- these (aura_helpers.go, IsWeaponProc): it only hears the blows that deal damage.
			if not def.aura then pr.hand = hand end
		else
			local h = def.hears or {}
			pr.mhWhite, pr.mhSpecial = h.mhWhite, h.mhSpecial
			pr.ohWhite, pr.ohSpecial = c.dw and h.ohWhite, c.dw and h.ohSpecial
		end
		-- Procs per minute scale with the swinging weapon's own speed (procs.go weaponProcManagers).
		if ppm then
			pr.mhChance = ppm * c.mh.speed / 60
			pr.ohChance = c.dw and ppm * c.oh.speed / 60 or 0
		else
			pr.mhChance, pr.ohChance = def.chance or 0, def.chance or 0
		end
		pr.icd = def.icd or 0
		pr.whiteMiss = def.outcome == "whiteMiss"
		-- Holy Strength has one aura per hand; every other buff is shared.
		pr.key = def.perHand and (tostring(def.spell) .. (hand or "")) or tostring(def.spell or source)
		-- The streams follow the effect and the hand that holds it, wherever it stands in this list. A second
		-- copy of one effect has streams of its own.
		local id = tostring(def.spell or source) .. (pr.hand or "")
		copies[id] = (copies[id] or 0) + 1
		pr.id = copies[id] > 1 and id .. "#" .. copies[id] or id
		pr.index = #c.procs + 1
		c.procs[pr.index] = pr
		c.effects[#c.effects + 1] = source .. ": " .. pr.label
	end

	-- One aura of a piece whose statistics are in two tables (Quel'Serrar: attack power, then armor and defense) stays one effect.
	local function joined(def)
		for _, pr in ipairs(c.procs) do
			if def.kind == "buff" and pr.def.kind == "buff" and pr.def.spell == def.spell then
				local one, stats = {}, {}
				for k, v in pairs(pr.def) do one[k] = v end
				for k, v in pairs(one.stats) do stats[k] = v end
				for k, v in pairs(def.stats) do stats[k] = v end
				one.stats, pr.def = stats, one
				return true
			end
		end
	end

	local counts = p.sets or DeltaSimProfiles.setCounts(p.equipment or {})
	local slots = {}
	for slot in pairs(p.equipment or {}) do slots[#slots + 1] = slot end
	table.sort(slots)
	local usedOnUse = {}
	for _, slot in ipairs(slots) do
		local id = p.equipment[slot]
		for turn = 1, guards and 2 or 1 do
			local it
			if turn == 1 then it = DeltaSimProfiles.itemEffect(id, p.target) else it = guards.pieces[id] end
			it = it or {}
			for _, def in ipairs(it.procs or {}) do
				if turn == 1 or not joined(def) then addProc(def, HAND_OF_SLOT[slot], it.name) end
			end
			-- What is thrown from eight yards at least never is in melee.
			if it.onUse and not usedOnUse[id] and not it.onUse.minRange and (not it.onUse.observed or p.rates and p.rates["summon"..id]) then
				usedOnUse[id] = true
				c.onUse[#c.onUse + 1] = { id = id, def = it.onUse, label = it.name }
				c.effects[#c.effects + 1] = it.name .. ": " .. (it.onUse.label or "") .. " (on use)"
			end
		end
	end
	if DeltaSimUseOrder then DeltaSimUseOrder.sort(c.onUse) end
	for _, hand in ipairs({ "mh", "oh" }) do
		local eid = p.enchants and p.enchants[hand]
		local e = I.enchants[eid]
		if e then
			for _, def in ipairs(e.procs) do addProc(def, hand, e.name) end
		end
	end
	for _, hand in ipairs(guards and { "mh", "oh", "chest" } or {}) do
		local e = guards.enchants[p.enchants and p.enchants[hand]]
		if e then addProc(e.procs[1], hand, e.procs[1].label) end
	end
	if guards and p.consumes and p.consumes[guards.brew.id] and not (p.target or {}).giftOfArthas then addProc(guards.brew.row, nil, guards.brew.row.label) end
	-- An oil on both weapons is one effect: one internal cooldown.
	for _, id in ipairs({ 3824, 3829 }) do
		local def = OILS[id]
		local mh = p.stones and p.stones[16] == id
		local oh = c.dw and p.stones and p.stones[17] == id
		if mh or oh then
			c.procs[#c.procs + 1] = { def = def, source = def.label, label = def.label, hand = "oil", mhWhite = mh, mhSpecial = mh, ohWhite = oh,
				ohSpecial = oh, mhChance = def.chance, ohChance = def.chance, icd = def.icd or 0, key = tostring(def.spell),
				id = tostring(def.spell), index = #c.procs + 1 }
			c.effects[#c.effects + 1] = def.label
		end
	end
	local worn = {}
	for setID in pairs(counts) do worn[#worn + 1] = setID end
	table.sort(worn)
	for _, setID in ipairs(worn) do
		local s, n = DeltaSimProfiles.setEffect(setID, p.target), counts[setID]
		if s then
			for pieces = 1, 10 do
				local b = s.bonuses[pieces]
				if b and n >= pieces then
					for _, def in ipairs(b.procs or {}) do addProc(def, nil, s.name .. " (" .. pieces .. ")") end
					for _, m in ipairs(b.mods or {}) do
						c.mods[#c.mods + 1] = m
						c.effects[#c.effects + 1] = s.name .. " (" .. pieces .. "): " .. m.kind
					end
				end
			end
		end
	end
end

-- Sorts the procs by the kind of hit they listen to. A listener is a proc on one hand: its chance and its stream.
local function listeners(c)
	local lists = { mhWhite = {}, mhSpecial = {}, mhCounted = {}, ohWhite = {}, ohSpecial = {}, shank = {}, mhMiss = {}, ohMiss = {},
		mhOwn = {}, bled = {}, bared = {}, marked = {}, ticks = {}, struck = {}, blocked = {} }
	c.hears = lists
	for _, pr in ipairs(c.procs) do
		local mh = { pr = pr, chance = pr.mhChance, stream = pr.id .. " mh" }
		local oh = { pr = pr, chance = pr.ohChance, stream = pr.id .. " oh" }
		local function hear(list, listener, yes) if yes then lists[list][#lists[list] + 1] = listener end end
		if pr.whiteMiss then
			hear("mhMiss", mh, pr.mhWhite)
			hear("ohMiss", oh, pr.ohWhite)
		else
			hear("mhWhite", mh, pr.mhWhite)
			hear("mhSpecial", mh, pr.mhSpecial)
			-- Windfury Totem's strike counts as a swing too: it rolls once for either kind of listener.
			hear("mhCounted", mh, pr.mhSpecial or pr.mhWhite)
			-- A technique of the main hand that deals nothing as it lands is a blow for what the weapon carries, for the
			-- few that hear all that lands (def.lands), and for those that hear a damage over time as it starts (def.dots).
			-- bled: Garrote, Rupture. bared: Expose Armor. marked: Death Mark, which carries Suppress Weapon Procs.
			if pr.mhSpecial then
				local dots, lands = pr.def.dots, pr.def.lands
				hear("mhOwn", mh, pr.hand)
				hear("bled", mh, pr.hand or dots or lands)
				hear("bared", mh, pr.hand or lands)
				hear("marked", mh, dots or lands)
			end
			if pr.def.hears == "struck" or pr.def.hears == "blocked" then hear(pr.def.hears, mh, true) end
			-- def.ticks: the ticks are heard too, those of a poison, a technique or a weapon's wound. The other effects of
			-- items carry no proc mask.
			hear("ticks", { pr = pr, chance = pr.mhChance, stream = pr.id .. " ticks" }, pr.def.ticks)
			hear("ohWhite", oh, pr.ohWhite)
			hear("ohSpecial", oh, pr.ohSpecial)
			-- The Torturing Poker counts Shank from the main hand only.
			if pr.def.torture then hear("shank", oh, pr.mhSpecial) else hear("shank", oh, pr.ohSpecial) end
		end
	end
end

-- The Warrior's fight reads the same tables and the same listeners (WarriorCombat.lua).
E.attackTable,E.resolveItems,E.listeners = attackTableHand,resolveItems,listeners

-- Applies set bonus spell modifiers to the prepared constants.
local function applyMods(c)
	for _, m in ipairs(c.mods) do
		for _, spell in ipairs(m.spells) do
			local v = m.value
			if m.kind == "cost" and m.op == "flat" then
				local key = ({ SinisterStrike = "ssCost", Eviscerate = "evisCost", SliceAndDice = "sndCost", Shank = "shankCost",
					Garrote = "garroteCost", BladeFlurry = "bfCost" })[spell]
				if key then c[key] = max(0, c[key] + v) end
			elseif m.kind == "cooldown" and m.op == "flat" then
				local key = ({ BladeFlurry = "bfCD", ColdBlood = "cbCD", Vanish = "vanishCD", AdrenalineRush = "arCD", Shank = "shankCD" })[spell]
				if key then c[key] = max(0, c[key] + v / 1000) end
			elseif m.kind == "damage" and m.op == "pct" then
				local key = ({ SinisterStrike = "ssMult", Eviscerate = "evisMult", InstantPoison = "ipMult", Shank = "shankMult" })[spell]
				if key then c[key] = c[key] * (1 + v / 100) end
			elseif m.kind == "dot" and m.op == "pct" and spell == "DeadlyPoison" then
				c.dpMult = c.dpMult * (1 + v / 100)
			elseif m.kind == "crit" then
				local key = ({ SinisterStrike = "ssCritBonus", Eviscerate = "evisCritBonus", Shank = "shankCritBonus" })[spell]
				if key then c[key] = c[key] + v end
			end
		end
	end
end

-------------------------------------------------------------------------------
-- Prepare: turn a character profile into the constants one iteration needs.
-------------------------------------------------------------------------------
-- profile = {
--   level, unlearned = { [spell id] = true }, agility, ap, crit (melee crit % as the character sheet shows it), hit (total melee hit %),
--   spellHit, spellCrit, expertise, ohHit, ohExpertise, agiCrit, hasteMult, race,
--   mh = { min, max, speed, type, skill }, oh = { ... }   -- skill: weapon skill above 5 x level, negative when points are missing
--   talents = { LadderName = rank }, poisons = { mh = { kind = "IP"|"DP", rank }, oh = { ... } },
--   equipment = { [inventory slot] = item id }, enchants = { mh = enchant id, oh = enchant id },
--   target = { level, armor, front, sunder, curseOfRecklessness, curseOfElements, giftOfArthas },   -- front: he faces it
--   duration, durationVariation, options = { useSnD, useVanishGarrote, eviscerateRank9 }
-- }
function E.Prepare(profile)
	D = DeltaSimData
	local p = profile
	local T = p.talents or {}
	local function t(name) return T[name] or 0 end
	local m = E.mech
	local c = { profile = p, encounter=p.target or {} }
	local level = p.level or 60
	local function rank(name) return learned(name, level, p.unlearned) end
	c.level, c.rank = level, rank

	-- A Rogue is born with the first ranks of these two: nobody lacks them, whatever `unlearned` says.
	c.ssRank = max(1, rank("SinisterStrike"))
	c.evisRank = (p.options and p.options.eviscerateRank9) and 9 or max(1, rank("Eviscerate"))
	c.shankRank = rank("Shank")
	c.sndRank = rank("SliceAndDice")
	c.garroteRank = rank("Garrote")

	-- Energy
	c.maxEnergy = 100 + val("Vigor", 1, t("Vigor"))
	c.poised = level >= 18
	c.poisedReduction = D.measured.poisedReduction - val("Composure", 1, t("Composure")) -- Composure states -5/-10

	-- Costs and refunds
	c.ssCost = (D.ranks.SinisterStrike.cost[c.ssRank] or 0) + val("EfficientStrikes", 1, t("EfficientStrikes"))
	c.ssRefund = D.ranks.SinisterStrike.refund[c.ssRank] and m.missRefund or 0
	c.evisCost = (D.ranks.Eviscerate.cost[c.evisRank] or 0) + (t("FlawlessExecution") > 0 and val("FlawlessExecution", 1, 1) or 0)
	c.evisRefund = D.ranks.Eviscerate.refund[c.evisRank] and m.missRefund or 0
	c.sndCost = D.ranks.SliceAndDice.cost[c.sndRank]
	c.shankCost = c.shankRank > 0 and D.ranks.Shank.cost[c.shankRank] or 999
	c.garroteCost = c.garroteRank > 0 and D.ranks.Garrote.cost[c.garroteRank] or 999
	c.garroteRefund = c.garroteRank > 0 and D.ranks.Garrote.refund[c.garroteRank] and m.missRefund or 0
	c.bfCost = D.ranks.BladeFlurry.cost[1]

	-- Weapons
	c.ap = p.ap
	c.mh, c.oh = p.mh, p.oh
	c.dw = p.oh ~= nil and (p.oh.speed or 0) > 0
	local function normSpeed(w)
		if w.type == "Dagger" then return m.normalizedSpeed.Dagger end
		if w.twoHand then return m.normalizedSpeed.TwoHand end
		return m.normalizedSpeed.OneHand
	end
	c.mhNorm = normSpeed(p.mh)
	-- Dual Wield Specialization multiplies every off-hand hit, the off-hand specials included (parse_effects_table.go).
	c.ohMult = 1 + val("DualWieldSpecialization", 1, t("DualWieldSpecialization")) / 100

	-- Spell mods multiply each other (spell_result.go): each one is its own factor.
	local aggression = 1 + val("Aggression", 1, t("Aggression")) / 100
	c.ssMult = aggression
	c.evisMult = aggression * (1 + val("CoupDeGrace", 1, t("CoupDeGrace")) / 100)
	c.shankMult = 1
	c.ipMult = 1 + val("VilePoisons", 1, t("VilePoisons")) / 100
	c.dpMult = 1 + val("VilePoisons", 2, t("VilePoisons")) / 100
	c.ssCritMult = 1 + (m.meleeCritMult - 1) * (1 + val("Lethality", 1, t("Lethality")) / 100)
	c.ssCritBonus, c.evisCritBonus, c.shankCritBonus = 0, 0, 0

	-- Attack table, one per hand (target.go). levelDiff is capped at 3.
	local tgt = p.target or {}
	c.targetLevel = tgt.level or 63
	-- Below level 60 a creature of a lower level is easier to hit, one tenth of a percent for each point of its skill
	-- (combatLevelDiff). At level 60 the addon counts every enemy as one of his level at least.
	local levelDiff = level < 60 and min(3, c.targetLevel - level) or clamp(c.targetLevel - level, 0, 3)
	c.mhTable = attackTableHand(levelDiff, p.mh.skill or 0)
	c.ohTable = c.dw and attackTableHand(levelDiff, p.oh.skill or 0) or c.mhTable
	-- Hit and expertise per hand: the sheet can show the off hand apart.
	c.mhTable.hit = (p.hit or 0) / 100
	c.mhTable.expertise = (p.expertise or 0) / 100
	if c.dw then
		c.ohTable.hit = (p.ohHit or p.hit or 0) / 100
		c.ohTable.expertise = (p.ohExpertise or p.expertise or 0) / 100
	end
	c.auraCritSupp = levelDiff >= 3 and m.auraCritSuppression or 0
	-- Crit from Agility is never suppressed; the rest of the sheet's crit counts as aura crit.
	c.sheetCrit = p.crit or 0
	c.agiCrit = p.agiCrit or (p.agility or 0) * D.critPerAgi
	c.critPerAgi = (p.agiCrit and (p.agility or 0) > 0) and p.agiCrit / p.agility or D.critPerAgi
	local hsCrit = val("HackAndSlash", 1, t("HackAndSlash"))
	local function weaponCrit(w)
		if w and (w.type == "Dagger" or w.type == "Fist") then return hsCrit end
		return 0
	end
	c.mhCritBonus = weaponCrit(p.mh)
	c.ohCritBonus = c.dw and weaponCrit(p.oh) or 0
	c.spellMissBase = m.spellMissByLevelDiff[levelDiff] or max(0, 0.04 + 0.01 * levelDiff)
	c.spellHit = (p.spellHit or 0) / 100
	c.spellCrit = (p.spellCrit or 0) / 100

	-- Hack and Slash: maces ignore armor, swords and axes can swing again.
	local hsArmor = val("HackAndSlash", 2, t("HackAndSlash")) / 100
	c.armorIgnore = ((p.mh.type == "Mace") or (c.dw and p.oh.type == "Mace")) and hsArmor or 0
	c.hsExtraChance = val("HackAndSlash", 3, t("HackAndSlash")) / 100
	c.hsICD = (D.ranks.HackAndSlash.icd or 0) / 1000
	c.mhExtraAttacks = (p.mh.type == "Sword" or p.mh.type == "Axe") and c.hsExtraChance > 0
	c.ohExtraAttacks = c.dw and (p.oh.type == "Sword" or p.oh.type == "Axe") and c.hsExtraChance > 0

	-- Target armor after debuffs (spell_resistances.go). Only the strongest debuff of each kind counts:
	-- Sunder Armor or Expose Armor (-2250), Curse of Recklessness or Faerie Fire (-505).
	c.targetArmor = tgt.armor or 3731
	c.armorConstant = 400 + 85 * level -- the level of the attacker
	c.armorReduction = tgt.armorReduction or 0
	c.majorArmor = tgt.exposeArmor and 2250 or 0
	c.minorArmor = (tgt.curseOfRecklessness or tgt.faerieFire) and 505 or 0
	c.armorPen = p.armorPen or 0
	-- The raid's Sunder Armor lands a stack every 1.5 s from the pull, 450 armor each (drivers.go).
	c.sunder = tgt.sunder and not tgt.exposeArmor
	-- Curse of the Elements: magic damage taken, Nature included, +10%.
	c.natureTaken = tgt.curseOfElements and 1.1 or 1
	c.magicTaken = c.natureTaken

	-- Haste that is always there (gear, the Skyborne racial), and the racial cooldowns.
	c.baseHaste = p.hasteMult or 1
	c.race = p.race
	c.bloodFury = p.race == "Orc"
	c.berserking = p.race == "Troll"

	-- Finishers
	c.ruthlessness = val("Ruthlessness", 1, t("Ruthlessness")) / 100
	c.ruthICD = (D.ranks.Ruthlessness.icd or 0) / 1000
	c.relentless = val("RelentlessStrikes", 1, t("RelentlessStrikes")) / 100
	c.sndDurationMult = 1 + val("ImprovedSliceAndDice", 1, t("ImprovedSliceAndDice")) / 100
	c.sndHaste = 1 + (D.ranks.SliceAndDice.e[2][c.sndRank] or 0) / 100
	c.sndBase = (D.ranks.SliceAndDice.dur[c.sndRank] or 0) / 1000
	c.sealFate = val("SealFate", 1, t("SealFate")) / 100

	-- Shank: half the off hand's damage, cannot miss, gives energy.
	c.shankEnergy = c.shankRank > 0 and (D.ranks.Shank.e[2][c.shankRank] + val("FlashOfSteel", 1, t("FlashOfSteel"))) or 0
	c.shankCD = c.shankRank > 0 and (D.ranks.Shank.cd[c.shankRank] + val("FlashOfSteel", 2, t("FlashOfSteel"))) / 1000 or 999
	c.shankWeapon = c.shankRank > 0 and D.ranks.Shank.e[1][c.shankRank] / 100 or 0
	c.shankKnown = c.shankRank > 0
	if not c.dw then c.shankRank = 0 end

	-- Cooldowns
	c.hasBF = t("BladeFlurry") > 0
	c.bfCD = D.ranks.BladeFlurry.cd[1] / 1000
	c.bfDur = D.ranks.BladeFlurry.dur[1] / 1000
	c.bfHaste = 1 + D.ranks.BladeFlurry.e[1][1] / 100
	c.hasAR = t("AdrenalineRush") > 0
	c.arCD = D.ranks.AdrenalineRush.cd[1] / 1000
	c.arDur = D.ranks.AdrenalineRush.dur[1] / 1000
	c.arRegen = D.ranks.AdrenalineRush.e[1][1] / 100
	c.hasCB = t("ColdBlood") > 0
	c.cbCD = D.ranks.ColdBlood.cd[1] / 1000
	c.vanishCD = D.ranks.Vanish.cd[#D.ranks.Vanish.ids] / 1000

	if c.garroteRank > 0 then
		c.garroteTick = D.ranks.Garrote.e[1][c.garroteRank]
		c.garrotePeriod = D.ranks.Garrote.e[1].per / 1000
		c.garroteDur = D.ranks.Garrote.dur[c.garroteRank] / 1000
		c.garroteTickCrit = D.ranks.Garrote.tickCrit
	end

	-- Poisons. The reference gives both hands the highest rank that either carries (poisons.go): a first rank would then
	-- be worth as much as the last one. Here each hand throws its own Instant Poison. Deadly Poison is one debuff for
	-- both hands: two ranks do not stack, and the weaker one changes nothing beside the stronger.
	local ip, dp = 0, 0
	-- The rank on a hand. Below level 60, never one that he could not spread yet: the same sheet is read at several levels.
	local function vial(hand)
		local ps = p.poisons and p.poisons[hand]
		if not ps or hand ~= "mh" and not c.dw then return end
		local ladder = level < 60 and (ps.kind == "IP" and "InstantPoison" or ps.kind == "DP" and "DeadlyPoison")
		local most = ladder and learned(ladder, level) or ps.rank
		if most > 0 then return ps.kind, min(ps.rank, most) end
	end
	for _, hand in ipairs({ "mh", "oh" }) do
		local kind, n = vial(hand)
		if kind == "IP" then ip = max(ip, n) elseif kind == "DP" then dp = max(dp, n) end
	end
	for hand, key in pairs({ mh = "mhPoison", oh = "ohPoison" }) do
		local kind, n = vial(hand)
		if kind and not (kind == "DP" and n < dp) then
			c[key] = kind
			if kind == "IP" then c[key .. "Base"] = D.ranks.InstantPoison.e[1][n] end
		end
	end
	c.ipRank, c.dpRank = ip, dp
	-- Proc chance: (base + flat points) x (1 + percent) (spell_mod.go).
	c.poisonFlat = val("ImprovedPoisons", 1, t("ImprovedPoisons")) / 100
	if ip > 0 then
		-- How far apart two hits of one rank are: the last rank's at level 60, each its own below (RogueRanks.lua).
		c.ipVar = level < 60 and D.ranks.InstantPoison.spread[ip] or D.ranks.InstantPoison.e[1].var
		c.ipChance = D.measured.instantPoisonChance + c.poisonFlat
	end
	if dp > 0 then
		c.dpTick = D.ranks.DeadlyPoison.e[1][dp]
		c.dpPeriod = D.ranks.DeadlyPoison.e[1].per / 1000
		c.dpDur = D.ranks.DeadlyPoison.dur[dp] / 1000
		c.dpMaxStack = D.ranks.DeadlyPoison.stack
		c.dpChance = D.measured.deadlyPoisonChance + c.poisonFlat
		c.dpTickCrit = D.ranks.DeadlyPoison.tickCrit
	end
	c.hasVenom = t("Venom") > 0
	c.venomDur = D.ranks.VenomTriggered.dur[1] / 1000
	c.venomIP = 1 + D.ranks.VenomTriggered.e[1][1] / 100
	c.venomDP = 1 + D.ranks.VenomTriggered.e[2][1] / 100
	c.venomChance = D.ranks.VenomTriggered.e[3][1] / 100

	-- Items, enchants and set bonuses
	resolveItems(p, c)
	listeners(c)
	applyMods(c)

	-- Rotation options
	local o = p.options or {}
	c.useSnD = o.useSnD
	-- The WoWSims UI's default. The first rank (20 % faster, the second at level 42 gives 30 %) is worth less than what its points do
	-- in Eviscerate, even with the talent: 2 to 4 % less damage in 20 s in this engine, over twelve drawn characters a level.
	if c.useSnD == nil then c.useSnD = c.sndRank > 1 and t("ImprovedSliceAndDice") >= 3 end
	c.useVanishGarrote = o.useVanishGarrote ~= false and c.garroteRank > 0
	c.duration = p.duration or 180
	c.durationVariation = p.durationVariation or 0
	E.setupAbilities(c, p, val)
	return c
end

-- Plays one fight with the streams of c.rng and returns its duration. The damage is in c.log.
function E.RunIteration(c)
	local fight = c.fight
	if not fight then
		fight = E.NewFight(c)
		c.fight = fight
	end
	return fight()
end

-------------------------------------------------------------------------------
-- Series of fights
-------------------------------------------------------------------------------
-- One record per technique, kept from one fight of a series to the next. Counts add up over the series, `dmg` is the
-- damage of the running fight and `total` that of the finished ones. `past` holds a series to resume.
local function newLog(c, past)
	local byName, list = {}, {}
	c.log = list
	function c.record(name)
		local r = byName[name]
		if r then return r end
		local old = past and past[name]
		if old then
			r = { name = name, dmg = 0, total = old[1], casts = old[2], hits = old[3], crits = old[4], miss = old[5],
				dodge = old[6], glance = old[7], ticks = old[8], stacks = old[9] }
		else
			r = { name = name, dmg = 0, total = 0, casts = 0, hits = 0, crits = 0, miss = 0, dodge = 0, glance = 0, ticks = 0 }
		end
		byName[name] = r
		-- Always added in the same order: a rounding must not depend on the order of appearance.
		local i = #list
		while i > 0 and list[i].name > name do
			list[i + 1] = list[i]
			i = i - 1
		end
		list[i + 1] = r
		return r
	end
	for name in pairs(past or {}) do c.record(name) end
end

-- What each technique did in a fight on average, made the first time somebody asks for it: most series only rank pieces.
local late = { __index = function(res, key)
	if key ~= "abilities" then return end
	local list, n = {}, res.iterations
	for name, a in pairs(res.sums) do
		list[name] = { dmg = a[1] / n, casts = a[2] / n, hits = a[3] / n, crits = a[4] / n, miss = a[5] / n, dodge = a[6] / n,
			glance = a[7] / n, ticks = a[8] / n, stacks = a[9] and a[9] / n, dps = a[1] / res.time }
	end
	res.abilities = list
	return list
end }

-- Runs `n` iterations. Returns { dps, stdev, abilities = { name = per-fight averages } }.
-- What one fight is worth is its damage per second, and every comparison reads that one number (`samples`). An engine that
-- plays a healer or a tank gives another: c.worth(sum, duration) returns it, sum being what c.log holds. What it wants to show
-- beside it goes in c.beside, a table of numbers written by each fight (threat, damage taken…): `beside` has their averages
-- and, for each fight, the same places as `samples`, so that two series are compared the same way. c.settle(samples, beside, n)
-- writes what no fight can say alone, once they are all played: a division by an average. docs/MOTEUR.md
-- With `onStep`, yields to the caller every `chunk` iterations (in game, to spread work over frames).
-- `accumulator` resumes a partial series: the identical profile and seed. The prepared fight of the last run waits
-- here for it, as long as the accumulator lives, and only once that run was finished.
local prepared = setmetatable({}, { __mode = "k" })
-- A series that reached its end often gets more fights a moment later: the last ones keep their prepared fight, that
-- weighs a tenth of a megabyte.
local KEPT, rested = 3, {}
function E.Forget(accumulator)
	if not prepared[accumulator] then return end
	for j = #rested, 1, -1 do if rested[j] == accumulator then table.remove(rested, j) end end
	table.insert(rested, 1, accumulator)
	local old = table.remove(rested, KEPT + 1)
	if old then prepared[old] = nil end
end
-- A copy of an accumulator goes on in its place.
function E.Follow(accumulator, copy) prepared[copy], prepared[accumulator] = prepared[accumulator], nil end
local function report(acc)
	local n, total = acc.n, acc.total
	local mean = total / n
	local res = setmetatable({ dps = mean, stdev = math.sqrt(max(0, acc.sq / n - mean * mean)), iterations = n, samples = acc.samples,
		duration = acc.duration / n, sums = acc.agg or {}, time = acc.duration }, late)
	for word, kept in pairs(acc.aside) do
		local all = 0
		for i = 1, n do all = all + kept[i] end
		res.beside = res.beside or {}
		res.beside[word] = { mean = all / n, samples = kept }
	end
	-- Said when it happens in most fights, and well before the end: an empty bar as the enemy dies is mana well spent.
	if acc.dried * 2 >= n and acc.dryAt / acc.dried < .85 * acc.duration / n then res.dry = acc.dryAt / acc.dried end
	return res
end
function E.Run(profile, n, seed, onStep, chunk, accumulator)
	local acc=accumulator or {}
	-- Every fight is there already: nothing to prepare.
	if acc.n and acc.n >= n then return report(acc) end
	local c = prepared[acc]
	prepared[acc] = nil
	if not c then
		c = E.Prepare(profile)
		newLog(c, acc.agg)
	end
	c.yieldFrame = profile.yieldFrame
	local log = c.log
	local total, sq, totalDur = acc.total or 0, acc.sq or 0, acc.duration or 0
	local samples = acc.samples or {}
	local baseSeed = seed or 1
	-- hurt: a bonus of the world that multiplies what he deals (Profiles.lua, M.times). A heal is no damage. c.theirs: the names of what a pet or a
	-- demon deals. It has a multiplier of its own, and takes none of those of its master (hunter/pets_test.go).
	-- The hawks of a Hunter take his (hunter/summon_hawk.go): they are not among them.
	local plain, hurt = c.vsMob and 1.05 or 1, not profile.heals and profile.hurt or 1
	local more = plain * hurt
	-- c.dry: when the mana was first nearly gone, for the engines that pay with it.
	local dried, dryAt = acc.dried or 0, acc.dryAt or 0
	local worth, aside = c.worth, acc.aside or {}
	for i = (acc.n or 0)+1, n do
		-- Fight i starts from the same streams in every run with this seed: resumable, independent of the
		-- fights before it, and two profiles compared at one seed share the luck of all they have in common.
		c.rng = E.Streams(baseSeed * 7919 + i, c.rng)
		local d = E.RunIteration(c)
		local sum = 0
		local theirs = hurt ~= 1 and c.theirs or nil
		for j = 1, #log do
			local r = log[j]
			local dmg = r.dmg
			if dmg ~= 0 then
				dmg = dmg * (theirs and theirs[r.name] and plain or more)
				sum = sum + dmg
				r.total = r.total + dmg
				r.dmg = 0
			end
		end
		local dps = worth and worth(sum, d) or sum / d
		if c.beside then
			for word, v in pairs(c.beside) do
				aside[word] = aside[word] or {}
				aside[word][i] = v
			end
		end
		samples[i] = dps
		total = total + dps
		sq = sq + dps * dps
		totalDur = totalDur + d
		if c.dry then dried, dryAt = dried + 1, dryAt + c.dry end
		if onStep and chunk and i % chunk == 0 then onStep(i, n) end
	end
	if c.settle and c.settle(samples, aside, n) then
		total, sq = 0, 0
		for i = 1, n do total, sq = total + samples[i], sq + samples[i] * samples[i] end
	end
	-- Only what happened at least once. An abandoned series never touches the accumulator it resumed.
	local agg = {}
	for _, r in ipairs(log) do
		if r.total ~= 0 or r.casts ~= 0 or r.hits ~= 0 or r.crits ~= 0 or r.miss ~= 0 or r.dodge ~= 0 or r.glance ~= 0 or r.ticks ~= 0 then
			agg[r.name] = { r.total, r.casts, r.hits, r.crits, r.miss, r.dodge, r.glance, r.ticks, r.stacks }
		end
	end
	acc.total,acc.sq,acc.duration,acc.samples,acc.agg,acc.n=total,sq,totalDur,samples,agg,n
	acc.dried,acc.dryAt,acc.aside=dried,dryAt,aside
	if accumulator then prepared[acc] = c end
	return report(acc)
end
