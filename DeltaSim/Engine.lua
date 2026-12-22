-- DeltaSim engine: an event-driven combat simulation of a dual-wield Rogue against one raid boss.
-- Pure Lua 5.1 with no WoW API calls, so it runs in game and offline (tests/run.lua).
-- Mechanics follow WoWSims Forever (github.com/wowsims/forever, MIT): file references below point into
-- that repository. Spell numbers come from Data.lua, item effects from Items.lua; tools/wowsims writes both.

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
local function roll(R, name)
	local s = R[name] * MUL % MOD
	R[name] = s
	return s / MOD
end
E.roll = roll
E.V={burn=true,src=1}

-------------------------------------------------------------------------------
-- Combat constants
-------------------------------------------------------------------------------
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
	-- Spell (poison) miss by level difference (target.go spellMissChance).
	spellMissByLevelDiff = { [0] = 0.04, [1] = 0.05, [2] = 0.06, [3] = 0.17 },
}

local D -- DeltaSimData, bound in E.Prepare

-- Base points of effect `e` at rank `r` of ladder `name`; 0 when the rank is not taken.
local function val(name, e, r)
	local l = D.ranks[name]
	if not l or not r or r < 1 then return 0 end
	return l.e[e][r] or 0
end

-- The highest rank of a ladder taught at or below `level`.
local function highest(name, level)
	local l = D.ranks[name]
	local best = 0
	for i = 1, #l.ids do
		if (l.lvl[i] or 0) <= level then best = i end
	end
	return best
end

local function clamp(v, lo, hi) return max(lo, min(hi, v)) end

-- Times are snapped to the microsecond, so that two sums landing on the same instant compare equal
-- (WoWSims counts time in whole nanoseconds).
local function snap(x) return floor(x * 1e6 + 0.5) / 1e6 end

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
	local skillLevelDiff = levelDiff - skillBonus / 5
	skillLevelDiff = skillLevelDiff >= 0 and floor(skillLevelDiff) or math.ceil(skillLevelDiff)
	h.spellMiss = E.mech.spellMissByLevelDiff[clamp(skillLevelDiff, 0, 3)]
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
 return max(0,100*attackTableHand((p.target.level or 63)-60,w.skill or 0).miss-(hit or 0))
end

-- Resolves the profile's equipment into c.procs (listeners on landed melee hits), c.onUse (stat cooldowns)
-- and c.mods (rogue spell modifiers of set bonuses). c.effects lists what is simulated, for the window.
local function resolveItems(p, c)
	c.procs, c.onUse, c.mods, c.effects = {}, {}, {}, {}
	local I = DeltaSimItems
	if not I then return end
	local copies = {}

	local function addProc(def, hand, source)
		if def.onlyFamily and (not p.target or def.onlyFamily~=p.target.family) then return end
		if def.harmfulCast or def.hears=="rangedAuto" or def.kind=="mana" then return end
		if def.stats and (def.stats.haste or 0)<0 then return end -- slow on the target
		if def.mob and (not p.target or p.target.mob~=def.mob) then return end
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
			pr.hand = hand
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
		if def.hears=="spell" or def.hears=="both" then
			pr.spellChance=ppm and ppm*1.5/60 or def.chance
			c.spellProcs=c.spellProcs or {}
			c.spellProcs[#c.spellProcs+1]=pr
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

	local counts = p.sets or DeltaSimProfiles.setCounts(p.equipment or {})
	local slots = {}
	for slot in pairs(p.equipment or {}) do slots[#slots + 1] = slot end
	table.sort(slots)
	local usedOnUse = {}
	for _, slot in ipairs(slots) do
		local id = p.equipment[slot]
		local it = I.items[id]
		if it then
			for _, def in ipairs(it.procs or {}) do addProc(def, HAND_OF_SLOT[slot], it.name) end
			if it.onUse and not usedOnUse[id] and (not it.onUse.observed or p.rates and p.rates["summon"..id]) then
				usedOnUse[id] = true
				c.onUse[#c.onUse + 1] = { id = id, def = it.onUse, label = it.name }
				c.effects[#c.effects + 1] = it.name .. ": " .. (it.onUse.label or "") .. " (à activer)"
			end
		end
	end
	if DeltaSimUseOrder then DeltaSimUseOrder.sort(c.onUse) end
	for _, hand in ipairs({ "mh", "oh" }) do
		local eid = p.enchants and p.enchants[hand]
		local e = I.enchants[eid]
		if e and (eid~=912 or (p.target and p.target.mob==2)) then
			for _, def in ipairs(e.procs) do addProc(def, hand, e.name) end
		end
	end
	local worn = {}
	for setID in pairs(counts) do worn[#worn + 1] = setID end
	table.sort(worn)
	for _, setID in ipairs(worn) do
		local s, n = I.sets[setID], counts[setID]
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
--   level, agility, ap, crit (melee crit % as the character sheet shows it), hit (total melee hit %),
--   spellHit, spellCrit, expertise, ohHit, ohExpertise, agiCrit, hasteMult, race,
--   mh = { min, max, speed, type, skill }, oh = { ... }   -- skill: weapon skill above 5 x level
--   talents = { LadderName = rank }, poisons = { mh = { kind = "IP"|"DP", rank }, oh = { ... } },
--   equipment = { [inventory slot] = item id }, enchants = { mh = enchant id, oh = enchant id },
--   target = { level, armor, sunder, curseOfRecklessness, curseOfElements, giftOfArthas },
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

	c.ssRank = highest("SinisterStrike", level)
	c.evisRank = (p.options and p.options.eviscerateRank9) and 9 or min(8, highest("Eviscerate", level))
	c.shankRank = highest("Shank", level)
	c.sndRank = highest("SliceAndDice", level)
	c.garroteRank = highest("Garrote", level)

	-- Energy
	c.maxEnergy = 100 + val("Vigor", 1, t("Vigor"))
	c.poised = level >= 18
	c.poisedReduction = D.measured.poisedReduction - val("Composure", 1, t("Composure")) -- Composure states -5/-10

	-- Costs and refunds
	c.ssCost = D.ranks.SinisterStrike.cost[c.ssRank] + val("EfficientStrikes", 1, t("EfficientStrikes"))
	c.ssRefund = D.ranks.SinisterStrike.refund[c.ssRank] and m.missRefund or 0
	c.evisCost = D.ranks.Eviscerate.cost[c.evisRank] + (t("FlawlessExecution") > 0 and val("FlawlessExecution", 1, 1) or 0)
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
	local levelDiff = clamp(c.targetLevel - level, 0, 3)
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
	c.spellMissBase = c.mhTable.spellMiss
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
	c.armorReduction = tgt.armorReduction or 0
	c.majorArmor = tgt.exposeArmor and 2250 or 0
	c.minorArmor = (tgt.curseOfRecklessness or tgt.faerieFire) and 505 or 0
	c.armorPen = p.armorPen or 0
	-- The raid's Sunder Armor lands a stack every 1.5 s from the pull, 450 armor each (drivers.go).
	c.sunder = tgt.sunder and not tgt.exposeArmor
	-- Gift of Arthas: +8 damage taken by direct physical hits, before armor (spell_result.go).
	c.flatPhysical = (tgt.giftOfArthas and 8 or 0) + (p.flatPhysicalDamage or 0)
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
	c.sndHaste = 1 + D.ranks.SliceAndDice.e[2][c.sndRank] / 100
	c.sndBase = D.ranks.SliceAndDice.dur[c.sndRank] / 1000
	c.sealFate = val("SealFate", 1, t("SealFate")) / 100

	-- Shank: half the off hand's damage, cannot miss, gives energy.
	c.shankEnergy = c.shankRank > 0 and (D.ranks.Shank.e[2][c.shankRank] + val("FlashOfSteel", 1, t("FlashOfSteel"))) or 0
	c.shankCD = c.shankRank > 0 and (D.ranks.Shank.cd[c.shankRank] + val("FlashOfSteel", 2, t("FlashOfSteel"))) / 1000 or 999
	c.shankWeapon = c.shankRank > 0 and D.ranks.Shank.e[1][c.shankRank] / 100 or 0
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

	-- Poisons. Both hands share one poison spell, of the highest rank either carries (poisons.go).
	local ip, dp = 0, 0
	for hand, ps in pairs(p.poisons or {}) do
		if ps and ps.kind == "IP" then ip = max(ip, ps.rank) end
		if ps and ps.kind == "DP" then dp = max(dp, ps.rank) end
		if hand == "mh" then c.mhPoison = ps and ps.kind end
		if hand == "oh" and c.dw then c.ohPoison = ps and ps.kind end
	end
	c.ipRank, c.dpRank = ip, dp
	-- Proc chance: (base + flat points) x (1 + percent) (spell_mod.go).
	c.poisonFlat = val("ImprovedPoisons", 1, t("ImprovedPoisons")) / 100
	if ip > 0 then
		c.ipBase = D.ranks.InstantPoison.e[1][ip]
		c.ipVar = D.ranks.InstantPoison.e[1].var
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
	applyMods(c)

	-- Rotation options
	local o = p.options or {}
	c.useSnD = o.useSnD
	if c.useSnD == nil then c.useSnD = t("ImprovedSliceAndDice") >= 3 end -- the WoWSims UI's default
	c.useVanishGarrote = o.useVanishGarrote ~= false and c.garroteRank > 0
	c.duration = p.duration or 180
	c.durationVariation = p.durationVariation or 0
	E.setupAbilities(c, p, val)
	return c
end

-------------------------------------------------------------------------------
-- One iteration
-------------------------------------------------------------------------------
local Iter = {}
Iter.__index = Iter
E.Iter = Iter -- exposed for tests and traces

local function record(it, name)
	local r = it.m[name]
	if not r then
		r = { dmg = 0, casts = 0, hits = 0, crits = 0, miss = 0, dodge = 0, glance = 0, ticks = 0 }
		it.m[name] = r
	end
	return r
end

-- Timed events of item effects (buff ends, damage over time, ramps): { t, fn } in a short list.
function Iter:schedule(t, fn)
	local ev = { t = snap(t), fn = fn }
	local evs = self.events
	evs[#evs + 1] = ev
	return ev
end

function Iter:nextEvent()
	local best, bestT = nil, huge
	local evs = self.events
	local i = 1
	while i <= #evs do
		local ev = evs[i]
		if ev.t == huge then
			evs[i] = evs[#evs]
			evs[#evs] = nil
		else
			if ev.t < bestT then best, bestT = ev, ev.t end
			i = i + 1
		end
	end
	return best, bestT
end

function Iter:haste()
	local h = self.c.baseHaste * self.buffHaste
	if self.berserkUntil > self.t then h = h * 1.1 end
	if self.sndUntil > self.t then h = h * self.c.sndHaste end
	if self.bfUntil > self.t then h = h * self.c.bfHaste end
	return h
end

-- A haste change scales what is left of each swing by old / new speed (attack.go UpdateSwingTimers).
function Iter:rescaleSwings(oldH, newH)
	if newH == oldH then return end
	local f = oldH / newH
	local t = self.t
	if self.mhNext > t then self.mhNext = snap(t + (self.mhNext - t) * f) end
	if self.c.dw and self.ohNext > t then self.ohNext = snap(t + (self.ohNext - t) * f) end
end

function Iter:addEnergy(n)
	self.energy = min(self.c.maxEnergy, self.energy + n)
end

-- A regen change grants the part of the tick elapsed so far and restarts the 100 ms grid (energy.go).
function Iter:regenChanged()
	local tick = E.mech.energyTick
	local elapsed = tick - (self.tickNext - self.t)
	if elapsed > 1e-9 and elapsed < tick then
		self:addEnergy(E.mech.energyPerTick * self.regen * elapsed / tick)
	end
	self.tickNext = snap(self.t + tick)
end

-- Crit chance against the boss of a melee hit with `bonus` extra crit points, on the hand's table (spell_result.go).
-- Crit from Agility is never suppressed; all other crit counts as aura crit, suppressed up to 1.8 points.
function Iter:meleeCrit(tbl, bonus)
	local c = self.c
	local pct = c.sheetCrit + self.buffCrit + bonus
	local aura = clamp((pct - c.agiCrit - self.buffAgiCrit) / 100, 0, c.auraCritSupp)
	return pct / 100 - (tbl.critSupp + aura)
end

function Iter:spellCrit()
	return self.c.spellCrit + self.buffSpellCrit / 100
end

function Iter:spellMiss()
	return max(0, self.c.spellMissBase - self.c.spellHit - (self.buffHit+(self.spellHitBuff or 0)) / 100)
end

-- White swing: one roll, miss > dodge > glance > crit > hit (from behind: no parry, no block).
function Iter:rollWhite(tbl, critBonus, src)
	local c = self.c
	local u = roll(self.rng, src .. " hit")
	local chance = max(0, tbl.miss + E.mech.dualWieldMissPenalty * (c.dw and 1 or 0) - tbl.hit - self.buffHit / 100)
	if u < chance then return "miss" end
	chance = chance + max(0, tbl.dodge - tbl.expertise - self.buffExpertise / 100)
	if u < chance then return "dodge" end
	chance = chance + tbl.glance
	if u < chance then return "glance" end
	-- Crits take the top of the roll: a change of hit chance never turns one into another outcome.
	if u >= 1 - self:meleeCrit(tbl, critBonus) then return "crits" end
	return "hits"
end

-- Yellow special: miss > dodge, then a separate crit chance of what lands (spell_outcome.go). One draw serves
-- both: once landed, it is uniform above the misses and dodges, and its top share is the crit chance.
-- Spells the game files flag "no active defense" cannot be dodged.
function Iter:rollSpecial(tbl, critBonus, canCrit, noDefense, src)
	local u = roll(self.rng, src .. " hit")
	local chance = max(0, tbl.miss - tbl.hit - self.buffHit / 100)
	if u < chance then return "miss" end
	if not noDefense then
		chance = chance + max(0, tbl.dodge - tbl.expertise - self.buffExpertise / 100)
		if u < chance then return "dodge" end
	end
	if canCrit ~= false and u >= 1 - (1 - chance) * self:meleeCrit(tbl, critBonus) then return "crits" end
	return "hits"
end

-- A harmful spell: a miss chance, then a separate crit chance of what lands. One draw, as above.
function Iter:rollSpell(src, always, canCrit)
	local u, miss = roll(self.rng, src .. " hit"), always and 0 or self:spellMiss()
	if u < miss then return "miss" end
	if canCrit and u >= 1 - (1 - miss) * self:spellCrit() then return "crits" end
	return "hits"
end

-- Damage multiplier of the target's armor right now (spell_resistances.go).
function Iter:armor()
	local c = self.c
	-- In each category only the strongest debuff counts (debuffs_auto_gen.go); item debuffs of no category add.
	local major = self.exposeUntil > self.t and max(2250,c.majorArmor) or c.majorArmor
	if c.sunder then major = max(major, 450 * (self.t < 6 and min(5, floor(self.t / 1.5) + 1) or 5)) end
	local reduction = c.armorReduction + max(c.minorArmor, self.minorArmorDebuff) + max(major, self.majorArmorDebuff) + self.armorDebuff
	if reduction ~= self.armorCacheKey then
		local armor = max(0, c.targetArmor - reduction)
		armor = armor * (1 - c.armorIgnore)
		armor = max(0, armor - c.armorPen - self.buffArmorPen)
		self.armorCacheKey = reduction
		self.armorCache = max(E.mech.minArmorMult, 1 - armor / (armor + E.mech.armorConstant))
	end
	return self.armorCache
end

function Iter:ap()
	local ap = self.c.ap + self.buffAP
	if self.bloodFuryUntil > self.t then return ap * 1.1 end
	return ap
end

function Iter:weaponDamage(w, speed, src)
	local damage=w.min + roll(self.rng, src .. " damage") * (w.max - w.min) + self:ap() / 14 * (speed or w.speed)
	if self.jujuUntil and self.jujuUntil > self.t then return damage/1.03 end
	return damage
end

-------------------------------------------------------------------------------
-- Stat buffs of item effects
-------------------------------------------------------------------------------
-- Adds (k = 1) or removes (k = -1) a buff's stats. Strength and Agility each give one attack power;
-- Agility gives crit too, which the boss never suppresses.
function Iter:applyStats(st, k)
	local c = self.c
	local oldH = self:haste()
	if st.sp then self.bonusSP=(self.bonusSP or 0)+k*st.sp end
	if st.oilPower then self.bonusSP=(self.bonusSP or 0)+k*st.oilPower end
	if st.spellHit then self.spellHitBuff=(self.spellHitBuff or 0)+k*st.spellHit end
	if st.phys then self.flatPhysical=self.flatPhysical+st.phys*k end
	self.buffAP = self.buffAP + k * ((st.ap or 0) + ((st.str or 0) + (st.agi or 0)) * c.primaryMult)
	local agiCrit = (st.agi or 0) * c.primaryMult * c.critPerAgi
	self.buffCrit = self.buffCrit + k * ((st.crit or 0) + agiCrit)
	self.buffAgiCrit = self.buffAgiCrit + k * agiCrit
	self.buffSpellCrit = self.buffSpellCrit + k * (st.crit or 0)
	self.buffHit = self.buffHit + k * (st.hit or 0)
	self.buffExpertise = self.buffExpertise + k * (st.expertise or 0)
	self.buffArmorPen = self.buffArmorPen + k * (st.armorPen or 0)
	if self.armorCacheKey then self.armorCacheKey = nil end
	if st.haste then
		local f = 1 + st.haste / 100
		self.buffHaste = self.buffHaste * f ^ k
		self:rescaleSwings(oldH, self:haste())
	end
end

-- Puts up (or refreshes) a timed stat buff; stacking buffs add a stack up to their maximum.
function Iter:buff(key, st, dur, maxStacks, label)
	local b = self.buffs[key]
	if not b then
		b = { stacks = 0 }
		self.buffs[key] = b
	end
	local addStack = b.stacks == 0 or (maxStacks and maxStacks > 1 and b.stacks < maxStacks)
	if addStack then
		self:applyStats(st, 1)
		b.stacks = b.stacks + 1
	end
	local untilT = snap(self.t + dur)
	if b.ev then
		b.ev.t = untilT
	else
		b.ev = self:schedule(untilT, function(it, ev)
			it:applyStats(st, -b.stacks)
			b.stacks = 0
			b.ev = nil
			ev.t = huge
		end)
	end
	if label then
		local r = record(self, label)
		r.casts = r.casts + 1
	end
end

-------------------------------------------------------------------------------
-- Procs
-------------------------------------------------------------------------------
-- Item damage over time rolls a crit on every tick: the spell data flags these effects Periodic Can Crit,
-- all but the three listed here (16413 Fireball, 1306816 and 1309967 Rock to the Face).
E.noTickCrit = { [16413] = true, [1306816] = true, [1309967] = true }

-- Item damage: a magic spell rolls spell hit and spell crit, a physical one the melee table and armor.
function Iter:procDamage(pr)
	local c, def = self.c, pr.def
	local r = record(self, pr.label)
	if def.min and def.max and (def.max > 0) then
		local dmg = def.min + roll(self.rng, pr.id .. " damage") * (def.max - def.min)
		if def.family and def.family==c.family then dmg=dmg*def.multiplier end
		if def.torture then dmg=dmg+((self.tortureEnd or 0)>self.t and self.tortureStacks or 0) end
		local outcome = "hits"
		if def.magic then
			outcome = self:rollSpell(pr.id, def.alwaysHits, def.canCrit)
			if outcome == "crits" then dmg = dmg * E.mech.magicCritMult end
			dmg = dmg * c.magicTaken
		else
			outcome = self:rollSpecial(c.mhTable, 0, def.canCrit, nil, pr.id)
			if outcome == "crits" then dmg = dmg * E.mech.meleeCritMult end
			if def.school == "Physical" then dmg = (dmg + self.flatPhysical) * self:armor() end
		end
		r[outcome] = r[outcome] + 1
		if def.torture and outcome=="hits" then
			self.tortureStacks=min(def.stacks,1+((self.tortureEnd or 0)>self.t and self.tortureStacks or 0))
			self.tortureEnd=self.t+def.dur
		end
		if outcome ~= "miss" and outcome ~= "dodge" then r.dmg = r.dmg + dmg; if def.school=="Physical" then self:storeMark(dmg,false,true) end end
	end
	-- Damage over time: reapplying refreshes the duration and keeps the tick grid.
	local dot = def.dot
	if dot then
		local d = self.dots[pr.key]
		local untilT = snap(self.t + dot.dur)
		if d and d.ev.t ~= huge then
			d.untilT = untilT
		else
			d = { untilT = untilT }
			self.dots[pr.key] = d
			d.ev = self:schedule(self.t + dot.period, function(it, ev)
				local tick = dot.tick * (def.magic and c.magicTaken or 1)
				local rr = record(it, pr.label)
				if not E.noTickCrit[def.spell] then
					if def.magic then
						if roll(it.rng, pr.id .. " tick") < it:spellCrit() then tick = tick * E.mech.magicCritMult end
					elseif roll(it.rng, pr.id .. " tick") < it:meleeCrit(c.mhTable, 0) then tick = tick * E.mech.meleeCritMult end
				end
				rr.ticks = rr.ticks + 1
				rr.dmg = rr.dmg + tick -- bleeds ignore armor
				if def.school=="Physical" then it:storeMark(tick,false,true) end
				ev.t = snap(it.t + dot.period)
				if ev.t > d.untilT + 1e-9 then ev.t = huge end
			end)
		end
	end
end

-- Rumination: the strike with the hand's weapon, on the special table (items_weapons.go).
function Iter:procStrike(pr, hand)
	local c = self.c
	local w = hand == "mh" and c.mh or c.oh
	local tbl = hand == "mh" and c.mhTable or c.ohTable
	local r = record(self, pr.label)
	r.casts = r.casts + 1
	local outcome = self:rollSpecial(tbl, hand == "mh" and c.mhCritBonus or c.ohCritBonus, nil, nil, pr.id)
	r[outcome] = r[outcome] + 1
	if outcome == "miss" or outcome == "dodge" then self:skip(pr.id, hand, "extra");return end
	local dmg = self:weaponDamage(w, nil, pr.id)
	if hand == "oh" then dmg = dmg * 0.5 * c.ohMult end
	dmg = (dmg + self.flatPhysical) * self:armor()
	if outcome == "crits" then dmg = dmg * E.mech.meleeCritMult end
	self:storeMark(dmg, false)
	r.dmg = r.dmg + dmg
	self:afterMeleeLanded(hand, true, pr.index, nil, nil, "extra")
end

function Iter:fireProc(pr, hand)
	local def = self.c.procs[pr.index].def
	local kind = def.kind
	if def.enemyChance and roll(self.rng,pr.id.." enemy")>=def.enemyChance then return end
	if kind=="whelp" then
		local r=record(self,pr.label);r.casts=r.casts+1
		self:summon(13049,15,r)
	elseif kind == "extra" then
		for _ = 1, def.count or 1 do self:swing("mh", pr.label, pr.index, pr.id) end
	elseif kind == "damage" then
		self:procDamage(pr)
	elseif kind == "buff" then
		self:buff(pr.key, def.versusDemon and self.c.mob==2 and {ap=120} or def.stats, def.dur, def.stacks, pr.label)
	elseif kind == "energy" then
		self:addEnergy(def.amount)
		local r = record(self, pr.label)
		r.casts = r.casts + 1
	elseif kind == "armor" then
		local d = self.debuffs[pr.key]
		if not d then
			d = { stacks = 0 }
			self.debuffs[pr.key] = d
		end
		d.stacks = min(def.stacks or 1, d.stacks + 1)
		d.untilT = snap(self.t + def.dur)
		self:recountArmorDebuffs()
		if not d.ev or d.ev.t == huge then
			d.ev = self:schedule(d.untilT, function(it, ev)
				if it.t + 1e-9 < d.untilT then ev.t = d.untilT; return end
				d.stacks = 0
				it:recountArmorDebuffs()
				ev.t = huge
			end)
		else
			d.ev.t = d.untilT
		end
		local r = record(self, pr.label)
		r.casts = r.casts + 1
	elseif kind == "strike" then
		self:procStrike(pr, hand)
	end
end

function Iter:recountArmorDebuffs()
	local total, minor, major = 0, 0, 0
	for key, d in pairs(self.debuffs) do
		local def
		for _, pr in ipairs(self.c.procs) do if pr.key == key then def = pr.def end end
		if def and d.stacks > 0 then
			local amount = def.amount * d.stacks
			if def.category == "minor" then minor = max(minor, amount)
			elseif def.category == "major" then major = max(major, amount)
			else total = total + amount end
		end
	end
	self.armorDebuff, self.minorArmorDebuff, self.majorArmorDebuff = total, minor, major
	self.armorCacheKey = nil
end

-- Rolls every item proc listening to this hit. `fromProc` is the proc whose swing this is, which never
-- hears its own swing (ExtraAttackProc).
function Iter:rollProcs(hand, special, fromProc, whiteMiss, countedSwing, weaponOnly, src)
	local procs = self.c.procs
	local t = self.t
	for i = 1, #procs do
		local pr = procs[i]
		-- pr.hand marks a weapon's own "Chance on hit" effect or enchant.
		if i ~= fromProc and pr.whiteMiss == (whiteMiss or false) and (pr.hand or not weaponOnly) then
			local hears
			-- Windfury rolls once, including for listeners restricted to white hits.
			if hand == "mh" then hears = special and pr.mhSpecial or ((not special or countedSwing) and pr.mhWhite)
			else hears = special and pr.ohSpecial or (not special and pr.ohWhite) end
			if pr.def.torture and self.shankHit then hears=pr.hand=="mh" end
			if hears then
				local chance = hand == "mh" and pr.mhChance or pr.ohChance
				-- Read the roll before the internal cooldown: hit k has the same luck in both profiles.
				if roll(self.rng, pr.id .. " " .. src) < chance and t >= (self.procReady[i] or 0) then
					if pr.icd > 0 then self.procReady[i] = snap(t + pr.icd) end
					self:fireProc(pr, hand)
				end
			end
		end
	end
end

-- Poisons proc off landed melee hits of the hand carrying them (poisons.go, procs.go).
function Iter:poisonProc(hand, src)
	local c = self.c
	local kind = c.ohPoison
	if hand=="mh" then kind=c.mhPoison end
	if not kind then return end
	local venom = self.venomUntil > self.t and c.venomChance or 0
	if self.totemUntil and self.totemUntil>self.t then venom=venom+.30 end
	local u = roll(self.rng, "poison " .. src)
	if kind == "IP" then
		if u < c.ipChance + venom then self:instantPoison("poison " .. hand) end
	elseif kind == "TX" then
		if u<.10 then self:extraSpell("Instant Toxin",19+12*roll(self.rng,"poison "..hand.." damage"),"poison "..hand) end
	elseif kind == "DP" then
		if u < c.dpChance + venom then self:deadlyPoison("poison " .. hand) end
	end
end

function Iter:instantPoison(src)
	local c = self.c
	local r = record(self, "Instant Poison")
	r.casts=r.casts+1
	local outcome = self:rollSpell(src, false, true)
	local u = roll(self.rng, src .. " damage")
	if outcome == "miss" then r.miss = r.miss + 1; return end
	local base = (c.ipBase + D.measured.instantPoisonAp * self:ap()) * (1 + c.ipVar * (u - 0.5))
	local dmg = base * c.ipMult * c.natureTaken * (self.venomUntil > self.t and c.venomIP or 1)
	if outcome == "crits" then
		dmg = dmg * E.mech.magicCritMult
		r.crits = r.crits + 1
	else
		r.hits = r.hits + 1
	end
	r.dmg = r.dmg + dmg
	if c.poisonEvents then self:poisonHit() end
end

-- Each landed application refreshes the duration and adds a stack; the 3 s tick grid stays (poisons.go).
function Iter:deadlyPoison(src)
	local c = self.c
	local r = record(self, "Deadly Poison")
	r.casts=r.casts+1
	if self:rollSpell(src, false, false) == "miss" then r.miss = r.miss + 1; return end
	r.hits = r.hits + 1
	if self.dpUntil > self.t then
		self.dpStacks = min(c.dpMaxStack, self.dpStacks + 1)
	else
		self.dpStacks = 1
		self.dpNext = snap(self.t + c.dpPeriod)
	end
	self.dpUntil = snap(self.t + c.dpDur)
	if c.poisonEvents then self:poisonHit() end
end

function Iter:dpTick()
	local c = self.c
	local venom = self.venomUntil > self.t
	local dmg = self.dpStacks * (c.dpTick + D.measured.deadlyPoisonApPerTickStack * self:ap()) * c.dpMult * c.natureTaken * (venom and c.venomDP or 1)
	if c.dpTickCrit and roll(self.rng, "deadly tick") < self:spellCrit() then dmg = dmg * E.mech.magicCritMult end
	local r = record(self, "Deadly Poison")
	r.ticks = r.ticks + 1
	r.dmg = r.dmg + dmg
end

function Iter:garroteTick()
	local c = self.c
	local dmg = (c.garroteTick + D.measured.garroteApPerTick * self:ap()) * c.opportunity * self:bleedBonus() -- bleeds ignore armor
	if c.garroteTickCrit and roll(self.rng, "garrote tick") < self:meleeCrit(c.mhTable, 0) then dmg = dmg * E.mech.meleeCritMult end
	local r = record(self, "Garrote")
	r.ticks = r.ticks + 1
	self:storeMark(dmg, true)
	r.dmg = r.dmg + dmg
end

-- One auto attack. Off-hand damage is halved, then Dual Wield Specialization applies (attack.go).
-- `label` names an extra attack, and `fromProc` the item proc that granted it.
function Iter:swing(hand, label, fromProc, extra)
	local c = self.c
	local src = extra or hand
	local w = hand == "mh" and c.mh or c.oh
	local tbl = hand == "mh" and c.mhTable or c.ohTable
	local r = record(self, label and ("Extra Attack: " .. label) or (hand == "mh" and "Main Hand" or "Off Hand"))
	r.casts = r.casts + 1
	local outcome = self:rollWhite(tbl, hand == "mh" and c.mhCritBonus or c.ohCritBonus, src)
	r[outcome] = r[outcome] + 1
	if outcome == "miss" or outcome == "dodge" then
		self:skip(src, hand, extra and "extra" or hand)
		if outcome == "miss" and self.c.hasWhiteMissProcs then self:rollProcs(hand, false, fromProc, true, nil, nil, extra and "extra" or hand) end
		return
	end
	local dmg = self:weaponDamage(w, nil, src)
	if hand == "oh" then dmg = dmg * 0.5 * c.ohMult end
	-- A flat damage-taken bonus (Gift of Arthas) lands after the attacker's modifiers, before armor.
	dmg = (dmg + self.flatPhysical) * self:armor()
	if outcome == "glance" then
		dmg = dmg * (tbl.glanceMin + roll(self.rng, src .. " glance") * (tbl.glanceMax - tbl.glanceMin))
	elseif outcome == "crits" then
		dmg = dmg * E.mech.meleeCritMult
	end
	self:storeMark(dmg, false)
	r.dmg = r.dmg + dmg
	self:afterMeleeLanded(hand, false, fromProc, nil, nil, extra and "extra" or hand)
end
-- A swing that does not land passes the rolls it would have used: swing k keeps the same luck
-- in both profiles whatever happened to the swings before it.
function Iter:skip(src, hand, group)
	local v = E.V.burn
	if not v then return end
	roll(self.rng, src .. " damage")
	if v == 1 then return end
	if (hand == "mh" and self.c.mhPoison) or (hand == "oh" and self.c.ohPoison) then roll(self.rng, "poison " .. group) end
	if v == 2 then return end
	if (hand == "mh" and self.c.mhExtraAttacks) or (hand == "oh" and self.c.ohExtraAttacks) then roll(self.rng, "hack " .. group) end
end

-- Procs of a landed melee hit: the poison on that hand, Hack and Slash's extra swing, then the items.
-- quiet, for a hit that deals no damage of its own, counted over twelve reference fights:
--   "weapon"  Garrote, Rupture and Expose Armor as they are applied: the poison and the weapon's own
--             chance-on-hit effects and enchant roll, the other items do not (Flame Lash 0 in 133).
--   "mark"    Death Mark, which carries Suppress Weapon Procs: nothing rolls but Windfury Totem (0 in 151).
function Iter:afterMeleeLanded(hand, special, fromProc, noWind, quiet, src)
	if E.V.src==0 then src=hand elseif E.V.src==1 then src=(src=="mh" or src=="oh" or src=="extra") and src or hand.."S" end
	local c = self.c
	if self.delivery and not quiet then self:deliveryHit() end
	if self.ascend and special and not quiet then self:spellStacks("ascend",1) end
	if quiet == "mark" then self:raidProcs(hand, special, noWind, true, src) return end
	self:poisonProc(hand, src)
	if (hand == "mh" and c.mhExtraAttacks) or (hand == "oh" and c.ohExtraAttacks) then
		if roll(self.rng, "hack " .. src) < c.hsExtraChance and self.t >= self.hsReady then
			self.hsReady = snap(self.t + c.hsICD)
			self:swing("mh", "Hack and Slash", nil, "hack")
		end
	end
	if #c.procs > 0 then self:rollProcs(hand, special, fromProc, false, noWind=="windfury", quiet=="weapon", src) end
	if c.holyGloves and not quiet then self:holyGloves() end
	self:raidProcs(hand,special,noWind,nil,src)
end

-------------------------------------------------------------------------------
-- Abilities
-------------------------------------------------------------------------------
function Iter:cost(base)
	if self.poisedUp then return max(0, base - self.c.poisedReduction) end
	return base
end

-- Pays a cost, using Poised if it is up, and returns what was paid.
function Iter:spend(base)
	local paid = self:cost(base)
	self.poisedUp = false
	self.energy = self.energy - paid
	return paid
end

function Iter:addCP(n)
	self.cp = min(5, self.cp + n)
end

function Iter:castSS()
	local c = self.c
	local paid = self:pay(11294)
	self.gcdUntil = snap(self.t + E.mech.gcd)
	local r = record(self, "Sinister Strike")
	r.casts = r.casts + 1
	local outcome = self:rollSpecial(c.mhTable, c.mhCritBonus + c.ssCritBonus + (self.coldBlood and 100 or 0), nil, nil, "sinister")
	r[outcome] = r[outcome] + 1
	if outcome == "miss" or outcome == "dodge" then
		self:skip("sinister", "mh", "mhS")
		self:addEnergy(paid * c.ssRefund)
		return
	end
	self.coldBlood = false
	local base = D.ranks.SinisterStrike.e[1][c.ssRank] + self:weaponDamage(c.mh, c.mhNorm, "sinister")
	local dmg = (base * c.ssMult * self:eureka() + self.flatPhysical) * self:armor()
	if outcome == "crits" then
		dmg = dmg * c.ssCritMult
		self:seal()
	end
	self:storeMark(dmg, false)
	r.dmg = r.dmg + dmg
	self:addCP(1)
	self:afterMeleeLanded("mh", true, nil, nil, nil, "sinister")
end

function Iter:castShank()
	local c = self.c
	self:spend(c.shankCost)
	self.gcdUntil = snap(self.t + E.mech.gcd)
	self.shankReady = snap(self.t + c.shankCD)
	if c.hasVenom then self.venomUntil = snap(self.t + c.venomDur) end
	local r = record(self, "Shank")
	r.casts = r.casts + 1
	-- Crit roll only: Shank cannot miss or be dodged (OutcomeMeleeSpecialCritOnly).
	local crit = roll(self.rng, "shank hit") < self:meleeCrit(c.ohTable, c.ohCritBonus + c.shankCritBonus)
	local dmg = (0.5 * c.shankWeapon * c.ohMult * c.shankMult * self:weaponDamage(c.oh, nil, "shank") + self.flatPhysical) * self:armor()
	if crit then dmg = dmg * E.mech.meleeCritMult; r.crits = r.crits + 1 else r.hits = r.hits + 1 end
	self:storeMark(dmg, false)
	r.dmg = r.dmg + dmg
	self:addEnergy(c.shankEnergy)
	if c.boot > 0 and roll(self.rng, "boot knife") < c.boot then self:addCP(2);self.bootUntil=self.t+10 end
	self.shankHit=true
	self:afterMeleeLanded("oh", true, nil, nil, nil, "shank")
	self.shankHit=nil
end

-- Relentless Strikes and Ruthlessness, after a finisher lands (rogue.go ApplyFinisher).
function Iter:applyFinisher(cp)
	local c = self.c
	self.cp = 0
	if c.relentless > 0 and roll(self.rng, "relentless") < c.relentless * cp then self:addEnergy(D.measured.relentlessStrikesEnergy) end
	if c.ruthlessness > 0 and roll(self.rng, "ruthlessness") < c.ruthlessness and self.t >= self.ruthReady then
		self.ruthReady = snap(self.t + c.ruthICD)
		self:addCP(1)
	end
end

function Iter:castEviscerate()
	local c = self.c
	local cp = self.cp
	local paid = self:pay(11300)
	self.gcdUntil = snap(self.t + E.mech.gcd)
	local r = record(self, "Eviscerate")
	r.casts = r.casts + 1
	local outcome = self:rollSpecial(c.mhTable, c.mhCritBonus + c.evisCritBonus + (self.coldBlood and 100 or 0), nil, nil, "eviscerate")
	r[outcome] = r[outcome] + 1
	if outcome == "miss" or outcome == "dodge" then
		self:skip("eviscerate", "mh", "mhS")
		self:addEnergy(paid * c.evisRefund)
		return
	end
	self.coldBlood = false
	local e = D.ranks.Eviscerate.e[1]
	local b = e[c.evisRank]
	-- The roll spreads the base points alone; per-point damage and attack power add on top (eviscerate.go).
	local base = b + b * e.var * (roll(self.rng, "eviscerate damage") - 0.5) + e.ppr[c.evisRank] * cp + D.measured.eviscerateApPerCP * cp * self:ap()
	local dmg = (base * c.evisMult * self:eureka() + self.flatPhysical) * self:armor()
	if outcome == "crits" then dmg = dmg * E.mech.meleeCritMult end
	self:storeMark(dmg, false)
	r.dmg = r.dmg + dmg
	self:applyFinisher(cp)
	self:afterMeleeLanded("mh", true, nil, nil, nil, "eviscerate")
end

function Iter:castSnD()
	local c = self.c
	local cp = self.cp
	self:pay(6774)
	self.gcdUntil = snap(self.t + E.mech.gcd)
	local r = record(self, "Slice and Dice")
	r.casts = r.casts + 1
	local oldH = self:haste()
	self.sndUntil = snap(self.t + (c.sndBase + 3 * cp) * c.sndDurationMult)
	self:applyFinisher(cp)
	self:rescaleSwings(oldH, self:haste())
end

function Iter:castBF()
	local c = self.c
	self:spend(c.bfCost)
	self.gcdUntil = snap(self.t + E.mech.gcd)
	self.bfReady = snap(self.t + c.bfCD)
	local oldH = self:haste()
	self.bfUntil = snap(self.t + c.bfDur)
	self:rescaleSwings(oldH, self:haste())
	record(self, "Blade Flurry").casts = record(self, "Blade Flurry").casts + 1
end

function Iter:castAR()
	local c = self.c
	self.gcdUntil = snap(self.t + E.mech.gcd)
	self.arReady = snap(self.t + c.arCD)
	self:regenChanged()
	self.regen = self.regen + c.arRegen
	self.arUntil = snap(self.t + c.arDur)
	record(self, "Adrenaline Rush").casts = record(self, "Adrenaline Rush").casts + 1
end

-- Orc: +10% attack power for 15 s every 2 minutes, off the GCD (racials.go).
function Iter:castBloodFury()
	self.bloodFuryReady = snap(self.t + 120)
	self.bloodFuryUntil = snap(self.t + 15)
	record(self, "Blood Fury").casts = record(self, "Blood Fury").casts + 1
end

-- Troll: +10% attack speed for 15 s every 3 minutes, off the GCD.
function Iter:castBerserking()
	local oldH = self:haste()
	self.berserkReady = snap(self.t + 180)
	self.berserkUntil = snap(self.t + 15)
	self:rescaleSwings(oldH, self:haste())
	record(self, "Berserking").casts = record(self, "Berserking").casts + 1
end

function Iter:castColdBlood()
	self.cbReady = snap(self.t + self.c.cbCD)
	self.coldBlood = true
	record(self, "Cold Blood").casts = record(self, "Cold Blood").casts + 1
end

-- An on-use item: its buff, its own cooldown and the cooldown its category shares (shared_utils.go OnUseCast).
function Iter:useItem(i)
	local u = self.c.onUse[i]
	local def = u.def
	self.onUseReady[i] = snap(self.t + def.cd)
	if def.category and def.category ~= 0 then
		self.categoryReady[def.category] = snap(self.t + (def.categoryCd or 0))
	end
	local r = record(self, u.label)
	r.casts = r.casts + 1
	if def.custom then self:useRelic(def,r,"use" .. u.id);return end
	local key = "use" .. i
	if def.every then
		-- Jom Gabbar: a stack now, then one more every `every` seconds up to its maximum, for its duration.
		self:buff(key, def.stats, def.dur, def.maxStacks)
		local stacked = 1
		local ramp
		ramp = self:schedule(self.t + def.every, function(it, ev)
			stacked = stacked + 1
			if stacked <= def.maxStacks and it.buffs[key] and it.buffs[key].stacks > 0 then
				local b = it.buffs[key]
				it:applyStats(def.stats, 1)
				b.stacks = b.stacks + 1
				ev.t = snap(it.t + def.every)
				if ev.t > b.ev.t then ev.t = huge end
			else
				ev.t = huge
			end
		end)
	else
		self:buff(key, def.elemental and self.c.mob==4 and {agi=66} or def.stats, def.dur, 1)
	end
end

function Iter:onUseReadyAt(i)
	local def = self.c.onUse[i].def
	if def.energy and self.c.maxEnergy-self.energy<def.energy then return huge end
	local ready = self.onUseReady[i] or 0
	if def.category and def.category ~= 0 then ready = max(ready, self.categoryReady[def.category] or 0) end
	return ready
end

E.record = record
E.snap = snap

-- The earliest cooldown still to come back that the rotation could use.
function Iter:nextCooldown()
	local c, t = self.c, self.t
	local w = huge
	if c.shankRank > 0 and self.shankReady > t then w = self.shankReady end
	if c.hasBF and self.bfReady > t and self.bfReady < w then w = self.bfReady end
	if c.hasAR and self.arReady > t and self.arReady < w then w = self.arReady end
	if c.hasCB and self.cbReady > t and self.cbReady < w then w = self.cbReady end
	if c.useVanishGarrote and self.vanishReady > t and self.vanishReady < w then w = self.vanishReady end
	if c.bloodFury and self.bloodFuryReady > t and self.bloodFuryReady < w then w = self.bloodFuryReady end
	if c.berserking and self.berserkReady > t and self.berserkReady < w then w = self.berserkReady end
	for i = 1, #c.onUse do
		local r = self:onUseReadyAt(i)
		if r > t and r < w then w = r end
	end
	if c.ghost and self.ghostReady > t then w=min(w,self.ghostReady) end
	if c.mark and self.markReady > t then w=min(w,self.markReady) end
	if c.premed and self.premedReady > t then w=min(w,self.premedReady) end
	if c.potion and self.potReady > t then w=min(w,self.potReady) end
	return w
end

function E.RunIteration(c)
	local it = setmetatable({}, Iter)
	it.c = c
	it.flatPhysical=c.flatPhysical
	it.m = {}
	it.t = 0
	it.rng = c.rng
	it.duration = c.duration + (c.durationVariation > 0 and (roll(it.rng, "duration") * 2 - 1) * c.durationVariation or 0)
	it.energy = c.maxEnergy
	it.regen = 1
	it.cp = 0
	it.poisedUp = c.poised
	it.gcdUntil = 0
	it.sndUntil, it.bfUntil, it.arUntil, it.venomUntil = -1, -1, -1, -1
	it.shankReady, it.bfReady, it.arReady, it.cbReady, it.vanishReady = 0, 0, 0, 0, 0
	it.ruthReady = 0
	it.bloodFuryReady, it.bloodFuryUntil, it.berserkReady, it.berserkUntil = 0, -1, 0, -1
	it.coldBlood = false
	it.hsReady = 0
	it.dpUntil, it.dpStacks, it.dpNext = -1, 0, huge
	it.garroteUntil, it.garroteNext = -1, huge
	-- Item effects
	it.events, it.buffs, it.dots, it.debuffs = {}, {}, {}, {}
	it.procReady, it.onUseReady, it.categoryReady = {}, {}, {}
	it.buffAP, it.buffCrit, it.buffAgiCrit, it.buffSpellCrit, it.buffHit, it.buffExpertise, it.buffArmorPen = 0, 0, 0, 0, 0, 0, 0
	it.buffHaste = 1
	it.armorDebuff, it.minorArmorDebuff, it.majorArmorDebuff = 0, 0, 0

	-- Prepull: Blade Flurry three seconds before the pull, the energy refilled and Poised back up by then.
	if c.hasBF then
		it.bfUntil = c.bfDur - 3
		it.bfReady = c.bfCD - 3
	end

	local dur = it.duration
	it.mhNext = 0
	it.ohNext = c.dw and c.oh.speed / 2 or huge -- attack.go: the off hand starts half a base swing late
	local tick = E.mech.energyTick
	it.tickNext = snap(roll(it.rng, "first energy") * tick)
	it:startAbilities()
	if c.blackthorne then it:schedule(it.duration*.75,function(actor) actor:applyStats({crit=6},1) end) end

	if not E.ReturnAt(c.encounter,0) then it:act() else it.recheck=0;it.cooldownAt=0;it.needEnergy=0 end
	while true do
		-- The next event is the earliest of these timers.
		local t, kind = it.mhNext, 1
		if it.ohNext < t then t, kind = it.ohNext, 2 end
		
		if it.dpNext < t then t, kind = it.dpNext, 4 end
		if it.garroteNext <= t then t, kind = it.garroteNext, 5 end
		if it.gcdUntil > it.t and it.gcdUntil < t then t, kind = it.gcdUntil, 6 end
		if it.sndUntil > it.t and it.sndUntil <= t then t, kind = it.sndUntil, 7 end
		if it.bfUntil > it.t and it.bfUntil <= t then t, kind = it.bfUntil, 8 end
		
		if it.berserkUntil > it.t and it.berserkUntil <= t then t, kind = it.berserkUntil, 8 end
		-- A cooldown coming back wakes the rotation, as WoWSims' APL does within its 10 ms reaction time.
		if it.arUntil > it.t and it.arUntil <= t then t, kind = it.arUntil, 9 end
		local wake = it.cooldownAt
		if wake > it.t and wake < t then t, kind = wake, 10 end
		local ev, evT = nil, huge
		if #it.events > 0 then ev, evT = it:nextEvent() end
		if evT < t or (evT == t and kind ~= 9 and kind ~= 7 and kind ~= 8) then t, kind = evT, 11 end
		-- Merge idle 100 ms ticks, without crossing a swing, a cost threshold or an
		-- aura boundary. A tick tied with an event keeps its original priority.
		local first=it.tickNext
		if first < t then
			local limit=t
			if it.recheck<limit then limit=it.recheck end
			if first<limit and it.energy+it.regen<it.needEnergy then
				local skip=ceil((limit-first)*10-1e-7)
				if it.needEnergy<huge then skip=min(skip,ceil((it.needEnergy-it.energy)/it.regen)-1) end
				it.energy=min(c.maxEnergy,it.energy+skip*it.regen)
				first=snap(first+skip*tick)
				it.tickNext=first
			end
		end
		if first<t or first==t and (kind==4 or kind==6 or kind==10) then t,kind=first,3 end
		-- Count passive pulses up to this boundary without waking the APL before a tied swing.
		if it.cloud and it.cloud.at<=t then it:pulseCloud(min(t,dur)) end
		if t > dur then break end
		if c.yieldFrame then c.yieldFrame(it) end

		if kind == 7 or kind == 8 then
			-- A haste aura ends: rescale the swings with it still counted.
			local oldH = it:haste()
			it.t = t
			it:rescaleSwings(oldH, it:haste())
		else
			it.t = t
		end

		local back=c.encounter.pauseAt and E.ReturnAt(c.encounter,t)
		if back and kind==1 then it.mhNext=back
		elseif back and kind==2 then it.ohNext=back
		elseif kind == 1 then
			it:swing("mh")
			it.mhNext = snap(t + c.mh.speed / it:haste())
		elseif kind == 2 then
			it:swing("oh")
			it.ohNext = snap(t + c.oh.speed / it:haste())
		elseif kind == 3 then
			it:addEnergy(E.mech.energyPerTick * it.regen)
			it.tickNext = snap(t + tick)
		elseif kind == 4 then
			-- A tick past the end of the poison never comes.
			if it.dpUntil >= t - 1e-9 then
				it:dpTick()
				it.dpNext = snap(t + c.dpPeriod)
			else
				it.dpNext = huge
			end
		elseif kind == 5 then
			it:garroteTick()
			it.garroteNext = snap(t + c.garrotePeriod)
			if it.garroteNext > it.garroteUntil + 1e-9 then it.garroteNext = huge end
		elseif kind == 9 then
			if it.tickNext == t then it:addEnergy(it.regen) end
			it:regenChanged()
			it.regen = it.regen - c.arRegen
		elseif kind == 11 then
			ev.fn(it, ev)
			if ev.t == evT then ev.t = huge end -- a handler that did not move its event is done with it
		end
		if not back and (t>=it.recheck or t>=it.cooldownAt or it.energy>=it.needEnergy) and it.garroteNext>t and (not ev or ev.t>t) then it:act() end
	end
	it.m.duration = it.duration
	return it.m
end

-- Runs `n` iterations. Returns { dps, stdev, abilities = { name = per-fight averages } }.
-- With `onStep`, yields to the caller every `chunk` iterations (in game, to spread work over frames).
function E.Run(profile, n, seed, onStep, chunk, accumulator)
	local c = E.Prepare(profile)
	c.yieldFrame = profile.yieldFrame
	c.hasWhiteMissProcs = false
	for _, pr in ipairs(c.procs) do if pr.whiteMiss then c.hasWhiteMissProcs = true end end
	-- A caller can resume a partial series with the identical profile and seed.
	local acc=accumulator or {}
	local total, sq, totalDur = acc.total or 0, acc.sq or 0, acc.duration or 0
	local samples = acc.samples or {}
	local agg = acc.agg or {}
	local baseSeed = seed or 1
	for i = (acc.n or 0)+1, n do
		-- Iteration i starts from the same random stream in every run with this seed, so that two
		-- profiles compared at one seed differ by their stats more than by luck.
		c.rng = E.Streams(baseSeed * 7919 + i, c.rng)
		local m = E.RunIteration(c)
		local d = m.duration
		m.duration = nil
		local sum = 0
		for name, r in pairs(m) do
			if c.vsMob then r.dmg=r.dmg*1.05 end
			sum = sum + r.dmg
			local a = agg[name]
			if not a then
				a = { dmg = 0, casts = 0, hits = 0, crits = 0, miss = 0, dodge = 0, glance = 0, ticks = 0 }
				agg[name] = a
			end
			for k, v in pairs(r) do a[k] = a[k] + v end
		end
		local dps = sum / d
		samples[i] = dps
		total = total + dps
		sq = sq + dps * dps
		totalDur = totalDur + d
		if onStep and chunk and i % chunk == 0 then onStep(i, n) end
	end
	acc.total,acc.sq,acc.duration,acc.samples,acc.agg,acc.n=total,sq,totalDur,samples,agg,n
	local mean = total / n
	local res = { dps = mean, stdev = math.sqrt(max(0, sq / n - mean * mean)), iterations = n, samples = samples,
		abilities = {}, effects = c.effects }
	for name, a in pairs(agg) do
		local r = {}
		for k, v in pairs(a) do r[k] = v / n end
		r.dps = a.dmg / totalDur
		res.abilities[name] = r
	end
	return res
end
