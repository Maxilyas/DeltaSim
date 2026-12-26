-- Reads the player's character into a profile for DeltaSimEngine: stats, weapons, poisons, talents.
-- Forever runs the modern (Mainline) API: talents live in C_Traits, tooltips in C_TooltipInfo.
-- Everything is read out of combat, where no value is secret. Each read is guarded, so that an API
-- this client lacks leaves a note in profile.warnings instead of an error. These notes are for whoever reads the
-- profile: no window shows them, the player gets those of Profiles.lua.

DeltaSimCharacter = DeltaSimCharacter or {}
local C = DeltaSimCharacter

local function call(f, ...)
	if type(f) ~= "function" then return nil end
	local ok, a, b, c, d, e, f2, g, h = pcall(f, ...)
	if ok then return a, b, c, d, e, f2, g, h end
	return nil
end

-- A value we may do arithmetic on: a number that is not a secret. A secret is counted, so that the
-- reader can refuse to simulate on stats the client is hiding.
local secretsSeen = 0
local function isSecret(v)
	return type(issecretvalue) == "function" and issecretvalue(v)
end
local function num(v)
	if isSecret(v) then secretsSeen = secretsSeen + 1; return nil end
	if type(v) ~= "number" then return nil end
	return v
end
local function text(v)
	if isSecret(v) then secretsSeen = secretsSeen + 1; return "" end
	return type(v) == "string" and v or ""
end

-- A pattern matching the client's own format string, whatever its language: "%s - %s Damage" -> "^(%d+) %- (%d+) Damage".
local function patternFrom(fmtString, fallback)
	if type(fmtString) ~= "string" or not fmtString:find("%%") then return fallback end
	local s = fmtString:gsub("%%%d*%$?[sd]", "\1") -- "%s", "%d", "%1$s": the numbers
	s = s:gsub("([%(%)%.%+%-%*%?%[%]%^%$%%])", "%%%1")
	s = s:gsub("\1", "(%%d+)")
	return "^" .. s
end

-- Item subclass ids of weapons (Enum.ItemWeaponSubclass), which do not depend on the client's language.
local WEAPON_TYPES = {
	[0] = "Axe", [1] = "Axe", [4] = "Mace", [5] = "Mace", [7] = "Sword", [8] = "Sword",
	[13] = "Fist", [15] = "Dagger",
}
local TWO_HAND = { [1] = true, [5] = true, [8] = true }
-- Skill line of each weapon subclass, as Forever's own character sheet maps them.
local SKILL_LINES = { [0] = 44, [1] = 172, [4] = 54, [5] = 160, [7] = 43, [8] = 55, [13] = 162, [15] = 173 }

-- Temporary buffs that the engine applies itself, by spell id, and what they add to the sheet.
local SELF_BUFFS = {
	{ ids = { 5171, 6774 }, name = "Slice and Dice", haste = 1.3 },
	{ ids = { 13877 }, name = "Blade Flurry", haste = 1.2 },
	{ ids = { 26297, 20554, 26296 }, name = "Berserking", haste = 1.1 },
	{ ids = { 20572 }, name = "Blood Fury", ap = 1.1 },
	{ ids = { 13750 }, name = "Adrenaline Rush" },
	{ ids = { 14177 }, name = "Cold Blood" },
}

local function hasAura(spellID)
	if C_UnitAuras and C_UnitAuras.GetPlayerAuraBySpellID then
		return call(C_UnitAuras.GetPlayerAuraBySpellID, spellID) ~= nil
	end
	return false
end

-- Tooltip lines of an equipped item, as plain left/right text pairs.
local scanTip
local function tooltipLines(slot)
	local lines = {}
	if C_TooltipInfo and C_TooltipInfo.GetInventoryItem then
		local data = call(C_TooltipInfo.GetInventoryItem, "player", slot)
		if data and data.lines then
			for _, l in ipairs(data.lines) do
				lines[#lines + 1] = { text(l.leftText), text(l.rightText) }
			end
			return lines
		end
	end
	-- Older clients: scan a hidden GameTooltip.
	if not scanTip and CreateFrame then
		scanTip = CreateFrame("GameTooltip", "DeltaSimScanTooltip", nil, "GameTooltipTemplate")
	end
	if scanTip then
		scanTip:SetOwner(UIParent, "ANCHOR_NONE")
		scanTip:ClearLines()
		scanTip:SetInventoryItem("player", slot)
		for i = 1, scanTip:NumLines() do
			local l = _G["DeltaSimScanTooltipTextLeft" .. i]
			local r = _G["DeltaSimScanTooltipTextRight" .. i]
			lines[#lines + 1] = { text(l and l:GetText()), text(r and r:GetText()) }
		end
		scanTip:Hide()
	end
	return lines
end

-- Weapon skill above the level's maximum (5 x level), which the attack table counts (target.go).
local function weaponSkill(subclassID, level)
	local line = SKILL_LINES[subclassID]
	if not (line and C_SkillInfo and C_SkillInfo.GetSkillLineInfoByID) then return 0 end
	local info = call(C_SkillInfo.GetSkillLineInfoByID, line)
	local rank = info and num(info.rank)
	if not rank then return 0 end
	return rank + (num(info.modifier) or 0) - 5 * level
end

-- The weapon's own damage range and speed, read off its tooltip ("89 - 167 Damage", "Speed 2.80"),
-- with the client's own strings so that any language works.
local DAMAGE_PATTERN = patternFrom(DAMAGE_TEMPLATE, "^(%d+)%s*%-%s*(%d+)%s+Damage")
local SPEED_WORD = type(SPEED) == "string" and SPEED or "Speed"
local SPEED_PATTERN = SPEED_WORD:gsub("([%(%)%.%+%-%*%?%[%]%^%$])", "%%%1") .. "%s*:?%s+(%d+[%.,]%d+)"

local function readWeapon(slot, warnings, level)
	local link = text(call(GetInventoryItemLink,"player",slot))
	if link=='' then return nil end
	local getInstant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
	local itemID, _, _, _, _, classID, subclassID = call(getInstant, link)
	if classID ~= 2 then return nil end -- not a weapon
	local w = { link = link, itemID = itemID, type = WEAPON_TYPES[subclassID] or "Other", twoHand = TWO_HAND[subclassID],
		skill = weaponSkill(subclassID, level) }
	for _, l in ipairs(tooltipLines(slot)) do
		local lo, hi = l[1]:match(DAMAGE_PATTERN)
		if lo and not w.min then w.min, w.max = tonumber(lo), tonumber(hi) end
		local sp = l[2]:match(SPEED_PATTERN) or l[1]:match(SPEED_PATTERN)
		if sp and not w.speed then w.speed = tonumber((sp:gsub(",", "."))) end
		-- A poison's name in the tooltip, should the enchant id be one we do not know.
		local poison, roman = l[1]:match("^(%a+) Poison%s*([IVX]*)")
		if poison and (poison == "Instant" or poison == "Deadly") then
			w.poisonName = { kind = poison == "Instant" and "IP" or "DP", roman = roman }
		end
	end
	if not (w.min and w.speed) then
		warnings[#warnings + 1] = "No damage or speed in the tooltip of the weapon in slot " .. slot .. "."
	end
	return w
end

local ROMAN = { [""] = 1, I = 1, II = 2, III = 3, IV = 4, V = 5, VI = 6 }

local function readPoisons(mh, oh, warnings)
	local D = DeltaSimData
	local poisons = {}
	local mhID, ohID = C.TemporaryEnchants()
	local function resolve(id, w)
		if id==42 then return {kind="TX",rank=1} end
		if id and D.poisonEnchants[id] then return D.poisonEnchants[id] end
		if w and w.poisonName then
			return { kind = w.poisonName.kind, rank = ROMAN[w.poisonName.roman] or 1 }
		end
		return nil
	end
	poisons.mh = resolve(mhID, mh)
	poisons.oh = resolve(ohID, oh)
	return poisons
end

-- The temporary enchant id on each weapon. GetWeaponEnchantInfo is deprecated on this client and only
-- kept as a fallback.
function C.TemporaryEnchants()
	if C_PaperDollInfo and C_PaperDollInfo.GetTemporaryEnchantmentInfo then
		local mh = call(C_PaperDollInfo.GetTemporaryEnchantmentInfo, INVSLOT_MAINHAND or 16)
		local oh = call(C_PaperDollInfo.GetTemporaryEnchantmentInfo, INVSLOT_OFFHAND or 17)
		if mh ~= nil or oh ~= nil then
			return mh and num(mh.enchantID), oh and num(oh.enchantID)
		end
	end
	local _, _, _, mhID, _, _, _, ohID = call(GetWeaponEnchantInfo)
	return num(mhID), num(ohID)
end

-- Talents through the trait system: every purchased node, matched to the tree by definition or spell id.
local function readTalentsTraits()
	if not (C_Traits and C_Traits.GetConfigInfo and C_Traits.GetTreeNodes and C_Traits.GetNodeInfo) then return nil end
	local byDef, bySpell = {}, {}
	for _, tree in ipairs(DeltaSimData.talentTrees) do
		for _, t in ipairs(tree.talents) do
			byDef[t.def] = t
			bySpell[t.spell] = t
		end
	end
	local seen = {}
	local function read(configID)
		if not configID or seen[configID] then return nil end
		seen[configID] = true
		local info = call(C_Traits.GetConfigInfo, configID)
		local found, bought = {}, 0
		for _, treeID in ipairs(info and info.treeIDs or {}) do
			for _, nodeID in ipairs(call(C_Traits.GetTreeNodes, treeID) or {}) do
				local node = call(C_Traits.GetNodeInfo, configID, nodeID)
				local rank = node and (num(node.activeRank) or num(node.ranksPurchased)) or 0
				local entryID = node and node.activeEntry and node.activeEntry.entryID
				if rank > 0 and entryID then
					local entry = call(C_Traits.GetEntryInfo, configID, entryID)
					local def = entry and entry.definitionID and call(C_Traits.GetDefinitionInfo, entry.definitionID)
					local t = (entry and byDef[entry.definitionID]) or (def and bySpell[def.spellID])
					if t then
						found[t.key] = math.min(rank, t.max)
						bought = bought + math.min(num(node.ranksPurchased) or rank, t.max)
					end
				end
			end
		end
		-- What he paid for, and what he has: a rank given for free would count above the points of his level. The client is right about its
		-- own talents, even when it gives more than the fifty-one that everybody expects at level 60.
		if next(found) then
			C.bought = bought
			DeltaSimProfiles.most = math.max(51, DeltaSimProfiles.points(found))
			return found, "C_Traits"
		end
	end
	-- The set of talents he plays, as the talent window and the character sheet of the client ask for it: the active one, else the
	-- one of his active specialization. Two specializations are never mixed.
	local found = read(call(C_ClassTalents and C_ClassTalents.GetActiveConfigID))
	if found then return found, "C_Traits" end
	local special = C_SpecializationInfo
	local group = call(special and special.GetActiveSpecGroup)
	found = group and read(call(special.GetCombatConfigIDForSpecGroup, group))
	if found then return found, "C_Traits" end
	-- A client that answers neither: whatever sets of nodes it knows, together. On this one, 1187 to 1189 are the trees of the
	-- account (LegacyConstantsDocumentation.lua) and hold no talent.
	if next(seen) then return nil end
	local all = {}
	local function join(configID) for key, v in pairs(read(configID) or {}) do all[key] = all[key] or v end end
	for treeID = 1187, C_Traits.GetConfigIDByTreeID and 1189 or 0 do join(call(C_Traits.GetConfigIDByTreeID, treeID)) end
	for systemID = 1, C_Traits.GetConfigIDBySystemID and not next(seen) and 64 or 0 do join(call(C_Traits.GetConfigIDBySystemID, systemID)) end
	if next(all) then return all, "C_Traits" end
	return nil
end
-- Points left to place. The client gives two numbers, for the class and for the specialization: this game has one kind of
-- point, so the larger one is the count (ClassTalentsDocumentation.lua). Nil when it does not say.
function C.unspent()
	local any, first, second = call(C_ClassTalents and C_ClassTalents.HasUnspentTalentPoints)
	if isSecret(any) or isSecret(first) or isSecret(second) then return nil end
	if any == false then return 0 end
	if any ~= true then return nil end
	local n = math.max(type(first) == "number" and first or 0, type(second) == "number" and second or 0)
	return n > 0 and n or nil
end
-- No talent was read: is it that none is placed? Only the points still free tell an empty tree from an unreadable one.
function C.untouched(level)
	if (level or 60) < 10 then return true end
	local free = C.unspent()
	return free and free > 0 and free >= (level or 60) - 9 or false
end
-- Trees of professions and loadouts send the same event: only another set of talents is worth a new reading.
function C.talentsChanged(live)
	local now = readTalentsTraits() or {}
	-- Talents that nobody could read, and that turn out to be a tree without a point. At level 60 a known build stands in for both.
	if (live.fallback or live.unreadable) and not next(now) then return (live.level or 60) < 60 and C.untouched(live.level) end
	for key, rank in pairs(now) do if live.talents[key] ~= rank then return true end end
	for key in pairs(live.talents) do if not now[key] then return true end end
	return false
end

-- Some Forever builds expose the legacy trees through SpecializationInfo.
local function legacyTalents()
	local out={}
	for j,tree in ipairs(DeltaSimData.talentTrees) do
		for i=1,#tree.talents do
			local data=call(C_SpecializationInfo and C_SpecializationInfo.GetTalentInfo,
				{specializationIndex=j,talentIndex=i,isInspect=false,isPet=false})
			local tier,col,rank
			if data then tier,col,rank=num(data.tier),num(data.column),num(data.rank)
			else
				local _,_,r,c,n=call(GetTalentInfo,j,i)
				tier,col,rank=num(r),num(c),num(n)
			end
			if rank and rank>0 then
				for _,t in ipairs(tree.talents) do
					if tier==t.row+1 and col==t.col+1 then out[t.key]=math.min(rank,t.max) end
				end
			end
		end
	end
	if next(out) then return out,"SpecializationInfo" end
end

-- A WoWSims talent string, "00530320241001-320013220201232115": one digit per talent, tree by tree.
function C.ParseTalentString(str)
	local talents, trees = {}, DeltaSimData.talentTrees
	local parts = {}
	for part in (str .. "-"):gmatch("([^-]*)-") do parts[#parts + 1] = part end
	if #parts == 0 or #parts > 3 then return nil end
	for i, part in ipairs(parts) do
		if part:find("[^%d]") then return nil end
		local tree = trees[i]
		for j = 1, #part do
			local t = tree.talents[j]
			if not t then return nil end
			local r = tonumber(part:sub(j, j))
			if r > 0 then if r > t.max then return nil end; talents[t.key] = r end
		end
	end
	return talents
end

function C.TalentString(talents)
	local parts = {}
	for i, tree in ipairs(DeltaSimData.talentTrees) do
		local s = ""
		for _, t in ipairs(tree.talents) do s = s .. tostring(talents[t.key] or 0) end
		parts[i] = s:gsub("0+$", "")
	end
	while #parts > 0 and parts[#parts] == "" do parts[#parts] = nil end
	return table.concat(parts, "-")
end

local function countPoints(talents)
	local n = 0
	for _, r in pairs(talents or {}) do n = n + r end
	return n
end

-- The talents alone, for a class that no engine reads: the code typed by the player, else the trees of the client.
-- Nil when neither says anything, which is also what a character without a point looks like.
function C.Talents(settings)
	local typed = settings and settings.talentString
	return typed and typed ~= "" and C.ParseTalentString(typed) or readTalentsTraits() or (legacyTalents()) or nil
end

-- Equipped items by inventory slot, and the permanent enchant on each weapon (the link's second field).
local GEAR_SLOTS = { 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 }

-- Forever encodes random properties as bonus IDs. Parse only the counted block
-- (fields 14..13+n), never gem IDs, the unique ID, modifiers or the enchant.
local function randomProperty(link,item,title)
 local raw=link:match("item:([%d:%-]+)")
 local candidate
 local function accept(id)
  if not id or not DeltaSimCatalog.suffixes[id] then return true end
  for _,allowed in ipairs(item.suffix) do
   if allowed==id then
    if candidate and candidate~=id then return false end
    candidate=id
    break
   end
  end
  return true
 end
 local field,last=0,13
 for value in (raw..":"):gmatch("([^:]*):") do
  field=field+1
  if field==7 then accept(math.abs(tonumber(value) or 0)) -- legacy links
  elseif field==13 then last=13+math.max(0,tonumber(value) or 0)
  elseif field>13 and not accept(tonumber(value)) then return nil end
  if field>=last then break end
 end
 if candidate and (last==13 or field>=last) then return candidate end
 -- A shortened link can still carry the complete English item name. Do not
 -- guess from the base item, stats, or an enchant shared with a suffix.
 local name=link:match("|h%[(.-)%]|h") or text(title)
 if name=="" and C_Item then name=text(call(C_Item.GetItemNameByID,link)) end
 for _,id in ipairs(item.suffix) do
  local suffix=DeltaSimCatalog.suffixes[id]
  if suffix and name==item.name.." "..suffix.name then return id end
 end
end

function C.LinkParts(link,title)
 link=text(link)
 local id=tonumber(link:match("item:(%d+)"))
 local enchant=tonumber(link:match("item:%d+:(%d*)"))
 local item=DeltaSimCatalog.items[id]
 local suffix
 if item and item.suffix then suffix=randomProperty(link,item,title) end
 return id,enchant and enchant>0 and enchant or nil,suffix
end

local function readEquipment(p)
	p.equipment, p.allEnchants, p.suffix = {}, {}, {}
	for _,slot in ipairs(GEAR_SLOTS) do
		local id = num(call(GetInventoryItemID, "player", slot))
		local link = text(call(GetInventoryItemLink, "player", slot))
		if id then
			p.equipment[slot] = id
			local linked,enchant,suffix = C.LinkParts(link)
			if linked==id then
				p.allEnchants[slot], p.suffix[slot] = enchant, suffix
			end
			local item=DeltaSimCatalog.items[id]
			if linked~=id or (item and item.suffix and not suffix) then
				p.pendingLinks=p.pendingLinks or {}
				p.pendingLinks[slot]=id
			end
		end
	end
	p.enchants = { mh=p.allEnchants[16], oh=p.allEnchants[17] }
end

-- Re-enchanting an item need not change its ID or equipment slot.
function C.enchantsChanged(live)
	for _,slot in ipairs(GEAR_SLOTS) do
		local id,enchant,suffix=C.LinkParts(call(GetInventoryItemLink,"player",slot))
		if id and id==live.gear[slot] then
			if enchant~=live.ench[slot] or suffix~=live.suffix[slot] then return true end
			local item=DeltaSimCatalog.items[id]
			if live.pendingLinks and live.pendingLinks[slot] and not (item and item.suffix) then return true end
		end
	end
	return false
end

-- What the equipment does that the engine simulates, and what it does not.
local function itemEffects(p)
	local I = DeltaSimItems
	p.unsupported = {}
	p.itemBuffs = {} -- spell id -> stats, of the item buffs the engine puts up itself
	if not I then return end
	local function noteBuff(def)
		if def and def.spell and def.stats then p.itemBuffs[def.spell] = def end
	end
	for slot, id in pairs(p.equipment) do
		local it = I.items[id]
		if it then
			for _, def in ipairs(it.procs or {}) do if def.kind == "buff" then noteBuff(def) end end
			noteBuff(it.onUse)
		elseif I.unsupportedItems[id] then
			local link = text(call(GetInventoryItemLink,"player",slot))
			p.unsupported[#p.unsupported + 1] = (link and link:match("%[(.-)%]")) or ("item " .. id)
		end
	end
	for hand, eid in pairs(p.enchants) do
		local e = I.enchants[eid]
		if e then
			for _, def in ipairs(e.procs or {}) do if def.kind == "buff" then noteBuff(def) end end
		elseif I.unsupportedEnchants[eid] then
			p.unsupported[#p.unsupported + 1] = "enchant " .. eid .. " (" .. hand .. ")"
		end
	end
end

-- What a Hunter shoots with beside his bow: the ammunition of slot 0, and whether one of his bags is a quiver or an
-- ammunition pouch, told as the bag bar of the client tells it, by the class of its item (MainMenuBarBagButtons.lua).
-- A field is nil when the client does not say: no quiver is only told once every bag has answered. bag is the quiver itself.
local QUIVER = 11 -- Enum.ItemClass.Quiver
function C.Shots()
	local out = { ammo = num(call(GetInventoryItemID, "player", 0)) }
	local api = C_Container or {}
	for bag = 1, NUM_TOTAL_EQUIPPED_BAG_SLOTS or NUM_BAG_SLOTS or 4 do
		local slot = num(call(api.ContainerIDToInventoryID, bag))
		if not slot then return out end
		local id = num(call(GetInventoryItemID, "player", slot))
		if id then
			local _, _, _, _, _, class = call((C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant, id)
			if not num(class) then return out end
			if class == QUIVER then out.quiver, out.bag = true, id; return out end
		-- Room for objects, and no name for the bag that holds them: it has not answered.
		elseif (num(call(api.GetContainerNumSlots, bag)) or 0) > 0 then return out end
	end
	out.quiver = false
	return out
end

-- Reads everything. `settings` is the saved configuration (target, overrides).
function C.Read(settings)
	settings = settings or {}
	secretsSeen = 0
	local p = { warnings = {}, sources = {} }
	local warn = p.warnings

	p.level = num(UnitLevel("player")) or 60
	local _, race = UnitRace("player")
	p.race = race -- "Orc", "Troll", "Human", ...
	local _, class = UnitClass("player")
	if class ~= "ROGUE" then warn[#warn + 1] = "Not a Rogue." end

	-- Primary stats and the character sheet
	-- The same formulas as Forever's character sheet (PaperDollFrameStats.lua).
	p.agility = num(select(2, call(UnitStat,"player", 2))) or 0
	local base, pos, neg = call(UnitAttackPower,"player")
	p.ap = (num(base) or 0) + (num(pos) or 0) + (num(neg) or 0)
	p.crit = num(call(GetCritChance)) or 0
	-- Crit from Agility, which the boss never suppresses; the game says how much, else WoWSims' rate.
	local agiCrit = LE_UNIT_STAT_AGILITY and num(call(GetCritChanceFromStat, LE_UNIT_STAT_AGILITY, p.agility))
	p.agiCrit = agiCrit and agiCrit * 100 or nil
	local hitRating = num(call(GetCombatRatingBonus, CR_HIT_MELEE or 6)) or 0
	p.hit = (num(call(GetHitModifier)) or 0) + hitRating
	p.ohHit = num(call(GetOffhandHitModifier)) and (num(call(GetOffhandHitModifier)) + hitRating) or p.hit
	local spellRating = num(call(GetCombatRatingBonus, CR_HIT_SPELL or 8)) or 0
	p.spellHit = (num(call(GetSpellHitModifier)) or 0) + spellRating
	p.spellCrit = num(call(GetSpellCritChance, 4)) or 0 -- 4: Nature, the poisons' school
	local exp, ohExp = call(GetExpertise)
	p.expertise = num(exp) or 0
	p.ohExpertise = num(ohExp) or p.expertise
	-- Shown, not used: whether it is a percent or flat armor, and whether it holds Hack and Slash's mace
	-- armor ignore, is still to be checked in game.
	p.armorPenSheet = num(call(GetArmorPenetration))

	-- Weapons
	p.mh = readWeapon(16, warn, p.level)
	p.oh = readWeapon(17, warn, p.level)
	if not p.mh then warn[#warn + 1] = "No main hand weapon." end
	if p.oh and p.oh.twoHand then p.oh = nil end

	-- Haste always present (gear, Skyborne racial): the weapon's own speed against its current swing time,
	-- which is what the swings really do; GetMeleeHaste only when that cannot be read.
	local speedMH = num(call(UnitAttackSpeed, "player"))
	local haste = num(call(GetMeleeHaste))
	if speedMH and speedMH > 0 and p.mh and p.mh.speed then
		p.hasteMult = p.mh.speed / speedMH
		if haste and math.abs(p.hasteMult - (1 + haste / 100)) > 0.01 then
			p.hasteNote = string.format("sheet haste x%.3f, swing haste x%.3f", 1 + haste / 100, p.hasteMult)
		end
	elseif haste then
		p.hasteMult = 1 + haste / 100
	else
		p.hasteMult = 1
	end

	readEquipment(p)
	itemEffects(p)

	-- Temporary self-buffs the engine applies on its own: take them back out of the sheet.
	p.activeBuffs = {}
	for spell, def in pairs(p.itemBuffs) do
		if hasAura(spell) then
			local st = def.stats
			p.activeBuffs[#p.activeBuffs + 1] = def.label or tostring(spell)
			p.ap = p.ap - (st.ap or 0) - (st.str or 0) - (st.agi or 0)
			local agiCrit = (st.agi or 0) * ((p.agiCrit and p.agility > 0) and p.agiCrit / p.agility or DeltaSimData.critPerAgi)
			p.crit = p.crit - (st.crit or 0) - agiCrit
			p.spellCrit = p.spellCrit - (st.crit or 0)
			p.agility = p.agility - (st.agi or 0)
			if p.agiCrit then p.agiCrit = p.agiCrit - agiCrit end
			p.hit = p.hit - (st.hit or 0)
			p.expertise = p.expertise - (st.expertise or 0)
			if st.haste then p.hasteMult = p.hasteMult / (1 + st.haste / 100) end
		end
	end
	for _, b in ipairs(SELF_BUFFS) do
		for _, id in ipairs(b.ids) do
			if hasAura(id) then
				p.activeBuffs[#p.activeBuffs + 1] = b.name
				if b.haste then p.hasteMult = p.hasteMult / b.haste end
				if b.ap then p.ap = p.ap / b.ap end
				break
			end
		end
	end
	if #p.activeBuffs > 0 then
		warn[#warn + 1] = "Temporary effects taken out: " .. table.concat(p.activeBuffs, ", ") .. "."
	end

	-- Poisons
	p.poisons = readPoisons(p.mh, p.oh, warn)
	if settings.poisonMH then p.poisons.mh = settings.poisonMH.kind and settings.poisonMH or nil end
	if settings.poisonOH then p.poisons.oh = settings.poisonOH.kind and settings.poisonOH or nil end
	if not p.poisons.mh and not p.poisons.oh then
		warn[#warn + 1] = "No poison on the weapons."
	end

	-- Talents: the manual string wins, then the trait system.
	if settings.talentString and settings.talentString ~= "" then
		p.talents = C.ParseTalentString(settings.talentString)
		p.sources.talents = "typed string"
	end
	if not p.talents then
		local t, source = readTalentsTraits()
		if not t then t,source=legacyTalents() end
		if t then p.talents, p.sources.talents = t, source end
	end
	if not p.talents then
		p.talents = {}
		warn[#warn + 1] = "Unreadable talents."
	end
	p.talentPoints = countPoints(p.talents)
	-- Target and fight
	p.target = {}
	for k, v in pairs(settings.target or {}) do p.target[k] = v end
	p.duration = settings.duration or 180
	p.durationVariation = settings.durationVariation or 5
	p.options = { useVanishGarrote = settings.useVanishGarrote ~= false }

	if #p.unsupported > 0 then
		warn[#warn + 1] = "Not simulated: " .. table.concat(p.unsupported, ", ") .. "."
	end

	p.secrets = secretsSeen
	if secretsSeen > 0 then
		warn[#warn + 1] = "Values hidden by the client: " .. secretsSeen .. "."
	end
	if p.ohHit and math.abs(p.ohHit - p.hit) > 0.05 or math.abs(p.ohExpertise - p.expertise) > 0.05 then
		warn[#warn + 1] = string.format("Off hand: hit %.1f %%, expertise %.1f %%, counted apart.", p.ohHit, p.ohExpertise)
	end
	return p
end
