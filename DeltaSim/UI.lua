-- DeltaSim window, slash commands and the runner that spreads the simulation over frames.

local E, C = DeltaSimEngine, DeltaSimCharacter
local RS = DeltaSim or {}
DeltaSim = RS
-- The independent reference harness can also load the original combat module alone.
RS.class=DeltaSimClasses and DeltaSimClasses.active
-- A class with two engines starts with the one of its usual role (Stage.lua).
if DeltaSimStage then DeltaSimStage.play() end
RS.mana=RS.class and RS.class.combat
-- What fights for this character. Nil when nothing does: no series starts, statistics and points answer. A class that
-- has roles sets both again with each reading: its engine may leave some of them out, or wait for level 60 (Roles.lua).
RS.engine=not DeltaSimClasses and "rogue" or RS.class and RS.class.engine or nil
RS.unit="DPS"
-- What the number of a fight counts: damage, unless the role in place measures something else (Roles.lua): RS.measure is its word.
-- How long a tank holds is counted in seconds. They say nothing to who never stands without heals: a gap is a share of the time that he
-- holds with what he wears, in percent (pairedDiff). RS.scale: what a gap is a share of. RS.whose: the unit of the number itself.
-- RS.grain: a percent is worth ten DPS, the fights go on until they tell ten times less apart. Gives back the unit of a gap.
RS.grain=1
function RS.measured(word)
 RS.measure,RS.grain=word,word=="hold" and .1 or 1
 return word and RS.text("unit."..word) or "DPS"
end
function RS.scale(v) return RS.measure=="hold" and 100 or v end
function RS.whose(unit) return RS.measure=="hold" and RS.text("unit.time") or unit or RS.unit end
-- The number of an outfit from the one of another and their gap, then the way back.
function RS.after(base,gap) return RS.measure=="hold" and base*(1+gap/100) or base+gap end
function RS.before(total,gap) return RS.measure=="hold" and total/(1+gap/100) or total-gap end
function RS.supported()
 local _,key=UnitClass("player")
 return RS.class and key==RS.class.key or not DeltaSimClasses and key=="ROGUE"
end

-- Color the displayed change, including preliminary results. Hide signed zero.
function RS.deltaDisplay(value, digits)
 local amount=string.format("%+."..(digits or 1).."f",value)
 if tonumber(amount)==0 then return RS.written(amount:sub(2)),"9cb2ca" end
 return RS.written(amount),value>0 and "00ff00" or "ff3333"
end

-- A gap or its margin, whose digits are chosen: "+4,1", and "+4,1 %" for the time that a tank holds, with its sign everywhere.
function RS.written(text) return RS.measure=="hold" and RS.percent(text) or RS.comma(text) end
-- On a page: whole from ten up, else a tenth. A margin is never written as zero.
function RS.digits(v) return math.abs(v)>=9.95 and 0 or 1 end
function RS.signed(v) return RS.written(string.format("%+."..RS.digits(v).."f",v)) end
function RS.around(v) v=math.max(.1,v);return RS.written(string.format("%."..RS.digits(v).."f",v)) end
-- The number of an outfit. Seconds keep their tenth.
function RS.figure(v,fine)
 if (fine or RS.measure=="hold") and DeltaSimFoe and v>=DeltaSimFoe.SAFE then return ">\194\160"..RS.whole(DeltaSimFoe.SAFE) end -- nothing threatens him (Foe.lua)
 return (fine or RS.measure=="hold") and v<99.95 and RS.comma(string.format("%.1f",v)) or RS.whole(v)
end

local DEFAULTS = {
	duration = 180,
	durationVariation = 5,
	iterations = 200,
	lootAuto = true,
	useVanishGarrote = true,
	-- The WoWSims site's default debuffs for the Rogue, so its numbers can be compared with ours.
	target = { level = 63, armor = 3731, sunder = true, curseOfRecklessness = true, curseOfElements = true, giftOfArthas = true },
}

local function copyDefaults(dst, src)
	for k, v in pairs(src) do
		if type(v) == "table" then
			if type(dst[k]) ~= "table" then dst[k] = {} end
			copyDefaults(dst[k], v)
		elseif dst[k] == nil then
			dst[k] = v
		end
	end
end

local function say(msg)
	print("|cffffd100DeltaSim|r " .. msg)
end

local WEIGHTS = {
	{ label = "Puissance d'attaque", unit = "PA", delta = 100, change = function(v) v.ap = v.ap + 100 end },
	{ label = "Agilité", unit = "Agi", delta = 50, change = function(v)
		local perAgi = (v.agiCrit and v.agility > 0) and v.agiCrit / v.agility or DeltaSimData.critPerAgi
		v.agility = v.agility + 50*v.primaryMult; v.ap = v.ap + 50*v.primaryMult; v.crit = v.crit + 50*v.primaryMult * perAgi
		if v.agiCrit then v.agiCrit = v.agiCrit + 50*v.primaryMult * perAgi end
	end },
	{ label = "Critique", unit = "%", delta = 2, change = function(v) v.crit = v.crit + 2; v.spellCrit = v.spellCrit + 2 end },
	-- Hit rating raises melee and spell hit alike in Forever.
	{ label = "Toucher", unit = "%", delta = 2, change = function(v) v.hit = v.hit + 2; if v.ohHit then v.ohHit=v.ohHit+2 end; v.spellHit = v.spellHit + 2 end },
	{ label = "Expertise", unit = "%", delta = 2, change = function(v) v.expertise = v.expertise + 2 end },
	{ label = "Hâte", unit = "%", delta = 3, change = function(v) v.hasteMult = v.hasteMult * 1.03 end },
}

local M,db=DeltaSimProfiles,DeltaSimCatalog
local function weights() return RS.mana and (RS.mana.counts and RS.mana.counts() or RS.mana.weights) or WEIGHTS end
function RS.statistics() return #weights() end
if RS.mana and RS.mana.warrior then
 -- Strength gives him two attack power, Agility only critical strikes.
 WEIGHTS[2]={label="Force",unit="For",delta=50,change=function(p) p.ap=p.ap+100*p.primaryMult end}
elseif RS.mana and not RS.mana.weights then
 local hunt=RS.mana.hunter
 WEIGHTS[1].change=function(p) p.ap=p.ap+100;if hunt then p.rap=p.rap+100 end end
 WEIGHTS[2].change=function(p)
  local d=50*p.primaryMult*(1+.03*(p.talents.lightningReflexes or 0))
  local cr=d*(hunt and .0189 or .0506)
  p.agility=p.agility+d;p.crit=p.crit+cr;p.rangedCrit=p.rangedCrit+cr
  if hunt then p.ap=p.ap+d;p.rap=p.rap+2*d end
 end
 WEIGHTS[3].change=function(p) p.crit=p.crit+2;p.spellCrit=p.spellCrit+2;p.rangedCrit=p.rangedCrit+2 end
 WEIGHTS[4].change=function(p) p.hit=p.hit+2;p.rangedHit=p.rangedHit+2;p.spellHit=p.spellHit+2 end
 WEIGHTS[6].change=function(p) p.hasteMult=p.hasteMult*1.03;p.rangedSpeed=p.rangedSpeed*1.03 end
 if hunt then WEIGHTS[5]={label="PA à distance",unit="PA",delta=100,change=function(p) p.rap=p.rap+100 end}
 else WEIGHTS[5]={label="Puissance des sorts",unit="PS",delta=100,change=function(p) p.sp=p.sp+100 end} end
end
-- The same profile with a little more of one statistic, for each of them (Fight.lua).
function RS.variants(p)
 local list={}
 for j,w in ipairs(weights()) do list[j]=M.copy(p);w.change(list[j]) end
 return list
end
-- What each one brings, from the samples of the profile and of its variants. n fights of each.
function RS.weigh(base,others,n)
 local rows={n=n}
 for j,w in ipairs(weights()) do
  local mean,margin=RS.pairedDiff(base,others[j],n)
  rows[j]={name=w.label,unit=w.unit,by=w.by,value=mean/w.delta,margin=margin/w.delta}
 end
 return rows
end
-- The margin of a comparison: two honest reasons to doubt it (tests/engine.py, docs/MOTEUR.md).
-- 1. It is read again as its fights come in (12, 24, 60, 200, 600, 1 000). Read at 95 % each time, two equal pieces
--    would be told apart one time in five. Each reading is taken at 99 %, Student's law, so that the whole series of
--    readings stays within 5 %. `ways`: the best of two slots is kept, each of them is read at 99.5 %.
-- 2. Paired fights often differ by nearly nothing, then one of them turns out quite differently. A few fights may not
--    have met that one yet: the margin always leaves room for it, one and a half times the spread of a fight. The
--    classes that cast ask for more room (reserve, CasterProfiles.lua).
local normal={2.575829,2.807034}
local function errors(n,ways)
	local z,v=normal[ways or 1],math.max(3,n-1)
	return z+(z^3+z)/(4*v)+(5*z^5+16*z^3+3*z)/(96*v^2)+(3*z^7+19*z^5+17*z^3-15*z)/(384*v^3)
end
-- Mean and margin of the per-fight difference between two runs at the same seed. The only margin of a comparison. word: what these samples
-- count, when it is not what the fight is for (Loot.lua). The time that a tank holds gives a share of the first one, in percent.
local function pairedDiff(a, b, count, ways, word)
	local n, sum, sq, total, square = count or #a, 0, 0, 0, 0
	for i = 1, n do
		local x = a[i]
		local d = b[i] - x
		sum = sum + d
		sq = sq + d * d
		total = total + x
		square = square + x * x
	end
	local mean = sum / n
	-- Every fight the same to the last digit: nothing tells these two profiles apart.
	if sq == 0 then return 0, 0 end
	local error2 = math.max(0, sq / n - mean * mean) / math.max(1, n - 1)
	local spread2 = math.max(0, square / n - (total / n)^2)
	local own = RS.class and RS.class.combat
	local reserve = own and own.reserve or 1.5
	local by = (word or RS.measure) == "hold" and 100 * n / total or 1
	return mean * by, math.sqrt(errors(n, ways)^2 * error2 + reserve * reserve * spread2 / n^2) * by
end


local runner=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function redraw() if RS.Draw then RS.Draw() end end
function RS.stop(message,completed)
 if RS.comparing and RS.comparing.result and not completed then
  local r=RS.comparing.result
  r.interrupted=true
  if not r.n then r.error,r.code=RS.text("reason.stopped"),"stopped" end
 end
 runner:SetScript("OnUpdate",nil)
 -- A total that nobody stopped, cut by another calculation: the page that wanted it asks again (Fight.lua).
 if RS.gentle and not completed and not message then RS.interrupted=true end
 RS.gentle=nil
 if RS.results and RS.results.preview then RS.results=nil end
 RS.busy=nil; RS.paused=nil; RS.progress=nil; RS.message=message;RS.comparing=nil;RS.weighing=nil
end
local same
RS.past={}
function RS.changed(message)
 RS.version=(RS.version or 0)+1
 RS.stop(message)
 -- What a tank is judged on follows the fight, as long as he chose nothing (Foe.lua, F.aim).
 if RS.mana and RS.mana.measure then RS.roles.sync() end
 if RS.loot then RS.loot.invalidate() end
 if RS.sheet then
  if RS.snapshot and not RS.undoing and not same(RS.snapshot,RS.sheet) then
   RS.past[#RS.past+1]=RS.snapshot
   if #RS.past>20 then table.remove(RS.past,1) end
  end
  RS.previous=RS.past[#RS.past]
  RS.snapshot=M.copy(RS.sheet)
 end
 RS.results=nil;RS.weights=nil
 if RS.worth then RS.worth.stir() end
end
local function characterSheet(live,state)
 local z=M.copy(live)
 z.warnings=nil;z.pendingLinks=nil;z.name=live.name
 z.unreadable,z.beast,z.bare=nil,nil,nil
 z.engine=RS.roles and RS.roles.now and RS.engine or nil
 if not RS.engine then return z end
 -- Raid preparation is the default of a level-60 sheet only. A leveling sheet keeps what was read.
 if live.level==60 then M.prepareRaid(z,true,state) end
 if live.unreadable or not next(live.talents) and not live.bare then z.needsTalents=true end
 return z
end
local function synchronize(sheet,before,after)
 -- Follow equipment changes until the user edits that slot on the sheet.
 for _,slot in ipairs(M.slots) do
  local untouched=true
  for _,key in ipairs({"gear","ench","suffix"}) do
   if sheet[key][slot]~=before[key][slot] then untouched=false end
  end
  if untouched and (after.gear[slot]~=before.gear[slot] or after.ench[slot]~=before.ench[slot] or after.suffix[slot]~=before.suffix[slot]) then
   if M.equip(sheet,slot,after.gear[slot]) then
    sheet.ench[slot]=after.ench[slot];sheet.suffix[slot]=after.suffix[slot]
   end
  end
 end
 -- The beast at the side of a Hunter, until he chooses another one on the sheet.
 if after.beast and sheet.options and (not before.pet or sheet.options.pet==before.pet) then
  sheet.options.pet,sheet.options.petSpeed=after.beast,after.options.petSpeed
 end
 if not after.unreadable and (after.bare or next(after.talents)) and (sheet.needsTalents or same(before.talents,sheet.talents)) then
  if not after.fallback or sheet.fallback then
   sheet.talents=M.copy(after.talents);sheet.needsTalents=nil;sheet.fallback=after.fallback
   if RS.mana and not same(before.talents,after.talents) then sheet.options=M.copy(after.options) end
  end
 end
end
function RS.characterKey()
 return UnitGUID("player") or (UnitName("player").."-"..GetRealmName())
end
-- What stands in the way of every answer: pieces that the client will not open (Armory.lua), or another class.
function RS.unable()
 if DeltaSimArmory.refused then return RS.text("ui.noData") end
 local names={};for j,key in ipairs(DeltaSimClasses.keys) do names[j]=RS.text("class."..key) end
 return RS.text("ui.noClass",table.concat(names,", "))
end
-- The beast or the demon that fights beside him (ManaProfiles.lua, WarlockCombat.lua). Nothing while it is away: the last one that was
-- seen still counts.
local function company() return RS.mana and RS.mana.beside and RS.mana.beside() or nil end
-- A saved file cut short or edited by hand. Every command reads the character first: with a sheet that cannot be read, not even
-- /dsim reset was left. A sheet without its three tables of pieces is made again from the character, and its other tables come back
-- empty. An outfit that the player kept only needs its pieces: what it does not hold is his own, the talents of the outfit of
-- somebody else first, and an empty table would be a tree without a point (RoomSets.lua, wear).
local function mend(state)
 local function whole(b,kept)
  if type(b)~="table" or type(b.gear)~="table" then return end
  for _,k in ipairs({"ench","suffix"}) do if type(b[k])~="table" then if kept then b[k]={} else return end end end
  for _,k in ipairs({"talents","options","poisons","buffs","consumes","stones"}) do if b[k]~=nil and type(b[k])~="table" then b[k]=nil end end
  for _,k in ipairs(kept and {} or {"talents","poisons","buffs","consumes","stones"}) do b[k]=b[k] or {} end
  return b
 end
 state.sheet,state.imported=whole(state.sheet),whole(state.imported)
 if state.saved~=nil then
  local list={};for _,b in ipairs(type(state.saved)=="table" and state.saved or {}) do list[#list+1]=whole(b,true) end
  state.saved=list
 end
 if type(state.talentString)~="string" then state.talentString=nil end
 for _,k in ipairs({"ideal","wishes","kills","goal","goals","outfits","banked","lootMemo"}) do if type(state[k])~="table" then state[k]=nil end end
 if state.ideal and not (type(state.ideal.gear)=="table" and type(state.ideal.suffix)=="table") then state.ideal=nil end
 if state.goal and type(state.goal.lines)~="table" then state.goal=nil end
 for zone,seen in pairs(state.kills or {}) do
  for name,count in pairs(type(seen)=="table" and seen or {}) do if type(count)~="number" then seen[name]=nil end end
  if type(seen)~="table" then state.kills[zone]=nil end
 end
end
function RS.read(reset)
 if combat() then RS.message=RS.text("ui.readLater");return false end
 if not RS.supported() then say(RS.unable());return false end
 local saved=DeltaSimDB
 local key=RS.characterKey()
 if type(saved.characters)~="table" then saved.characters={} end
 if type(saved.characters[key])~="table" then saved.characters[key]={} end
 local state=saved.characters[key]
 RS.state=state
 mend(state)
 if RS.mana and not (RS.roles and RS.roles.now) then
  RS.ep=state.useEP and RS.class.ep or nil
  RS.unit=RS.ep and "EP" or "DPS"
 end
 -- Migrate the original overrides to this character once: only a Rogue ever wrote them.
 for _,k in ipairs({"talentString","poisonMH","poisonOH"}) do
  if (not RS.class or RS.class.key=="ROGUE") and saved[k] then state[k]=saved[k];saved[k]=nil end
 end
 -- Leveling equipment joins the catalog before the worn links are read.
 if RS.facts then RS.facts.sync(math.max(UnitLevel("player") or 60,RS.knownLevel or 0)) end
 local function look(role)
  local live=M.angler(M.live(state,role),state)
  -- PLAYER_LEVEL_UP can arrive before the unit reports its new level.
  if RS.knownLevel and (live.level or 0)<RS.knownLevel then live.level=RS.knownLevel end
  return live
 end
 local live=look()
 if RS.roles and RS.roles.now then
  RS.live=live
  local engine=RS.class.engine
  RS.roles.sync()
  -- The role was only known now: its pieces of the lower levels are read with the others, and its engine reads the character.
  if RS.facts and RS.facts.sync(math.max(live.level or 60,RS.knownLevel or 0)) or RS.class.engine~=engine then live=look(RS.class.engine~=engine and RS.roles.now.key or nil);RS.live=live end
  -- A sheet made for statistics has nothing to fight with, and the other way round. One from before the roles of the
  -- Paladin does not say which it is (ManaProfiles.lua).
  local sheet,fights=state.sheet,RS.class.combat
  if sheet and sheet.engine==nil and fights and fights.older and fights.older(sheet) then sheet.engine=RS.class.engine end
  -- The sheet of a leveling character goes on at level 60, as for every class: no raid is prepared behind the player.
  if sheet and sheet.engine==nil and RS.engine and (sheet.level or 60)<60 and next(sheet.talents or {}) then sheet.engine=RS.engine end
  if sheet and sheet.engine~=RS.engine then reset=true end
 end
 if RS.mana then
  RS.mana.migrate(state.sheet,live)
  for _,v in ipairs(state.saved or {}) do RS.mana.migrate(v,live) end
 end
 if (not RS.ep or not RS.engine) and reset and state.talentString then
  local detected=M.angler(M.live({}),state)
  if not detected.unreadable and not detected.fallback and next(detected.talents) then
   state.talentString=nil;live=detected
  end
 end
 -- Migrate the last 0.4 edit once, keeping the user's named saves intact.
 if not state.sheet and state.project then
  state.saved=state.saved or {}
  local old=state.project;old.name="0.4  ·  "..(old.name or RS.text("sets.old"))
  table.insert(state.saved,1,old)
  state.project=nil
 end
 -- Until 0.27.0 a Skyborne was kept under the single word of the client, that no engine knows.
 for _,v in ipairs(state.saved or {}) do v.race=M.people(v.race) end
 if state.sheet then state.sheet.race=M.people(state.sheet.race) end
 if reset or not state.sheet then
  state.sheet=characterSheet(live,state)
 elseif state.imported then
  synchronize(state.sheet,state.imported,live)
 end
 -- The talents that the sheet follows. While the trainer has taken them all back, or in a second specialization that is still empty,
 -- nothing is read or a known build stands in: the sheet keeps the last ones, and so does this, or the new ones would look like a
 -- change of the player on his sheet and never reach it.
 local before=not reset and state.imported and state.imported.talents
 local lapse=before and next(before) and not state.sheet.fallback and not state.sheet.needsTalents and not live.bare and (live.unreadable or live.fallback or not next(live.talents))
 state.imported={gear=M.copy(live.gear),ench=M.copy(live.ench),suffix=M.copy(live.suffix),talents=M.copy(lapse and before or live.talents),
  pet=RS.mana and RS.mana.beside and (live.beast or state.imported and state.imported.pet or live.options and live.options.pet) or nil}
 RS.company=company() or RS.company
 RS.live=live; RS.stale=nil; RS.sheet=state.sheet
 -- The single sheet belongs to the character and follows its level.
 state.sheet.level=live.level
 if RS.beta then
  RS.beta.dress(live);RS.beta.dress(state.sheet)
  for _,v in ipairs(state.saved or {}) do RS.beta.dress(v) end
 end
 RS.changed(reset and (RS.text(RS.ep and "ui.wornBack" or (live.level~=60 or not RS.engine) and "level.read" or "ui.readRaid")) or nil)
 if RS.history then RS.history.level() end
 if RS.dock then RS.dock.tag() end
 return true
end
function RS.toggleMode(use)
 if not RS.mana or combat() or not RS.state then return end
 if use and RS.roles and RS.roles.now and not RS.roles.scored() then return end
 if RS.planner then RS.planner.stop() end
 RS.state.useEP=use or nil;RS.ep=use and RS.class.ep or nil
 local unit=RS.measured(not use and RS.mana.measure and RS.mana.measure() or nil)
 RS.unit=use and "EP" or unit
 RS.last=nil;RS.past={}
 RS.changed(RS.text(use and "ui.modeEP" or "ui.modeDPS"))
 if RS.auto then RS.auto.reset() end
 redraw()
end
function RS.replace(b)
 RS.state.sheet=b;RS.sheet=b;RS.changed()
end
function RS.profile()
 local p=M.build(RS.sheet,DeltaSimDB)
 if RS.sheet.needsTalents and not next(RS.sheet.talents) then p.error=RS.text("error.talents") end
 if RS.sheet.level and RS.sheet.level~=60 and not RS.sheet.at then p.error=RS.text("error.level") end
 return p
end
-- Completed fights can be reused after undo or changing tabs.
local cache={}
same=function(a,b)
 if a==b then return true end
 if type(a)~="table" or type(b)~="table" then return false end
 for k,v in pairs(a) do if not same(v,b[k]) then return false end end
 for k in pairs(b) do if a[k]==nil then return false end end
 return true
end
RS.same=same
function RS.undo()
 local back=table.remove(RS.past)
 if back then
  RS.undoing=true;RS.replace(back);RS.undoing=nil
  RS.message=RS.text("ui.undone")
 end
end
function RS.restore()
 if RS.read(true) then RS.last=nil end
end
-- Finished totals: what the window shows and what it is compared to. The searches play hundreds of series, they never
-- push these out.
local totals={}
local function total(p,n)
 for i,entry in ipairs(totals) do
  if entry.n==n and entry.seed==RS.seed and same(p,entry.profile) then
   if i>1 then table.remove(totals,i);table.insert(totals,1,entry) end
   return entry
  end
 end
end
local function series(p,n,fresh)
 local done=not fresh and total(p,n)
 if done then return done end
 for i,entry in ipairs(cache) do
  if entry.n==n and entry.fresh==fresh and same(p,entry.profile) then
   table.remove(cache,i);table.insert(cache,1,entry)
   return entry
  end
 end
 -- The worn equipment has fights already, played before the window opened (Worth.lua).
 local known=not fresh and RS.worth and RS.worth.fights(p,n)
 -- A series marks the profile that it plays: this one is its own, its tables are those of p, that nobody writes once it is built.
 local own={}
 for k,v in pairs(p) do own[k]=v end
 return {profile=own,n=n,acc=known and M.copy(known) or {},fresh=fresh}
end
local function remember(entry,result)
 entry.result=result
 if RS.worth and not entry.fresh then RS.worth.take(entry.profile,result) end
 if entry.n~=24 and entry.n~=60 and entry.n~=200 then entry.acc=nil end
 table.insert(cache,1,entry)
 if #cache>12 then table.remove(cache) end
end
function RS.newSeed()
 cache={};totals={};RS.last=nil
 RS.seed=((RS.seed or time())+7919)%1000000+1
 RS.changed(RS.text("ui.newSeed"))
end
-- What the pieces and the talents on trial bring over what the character really has.
local function gain(r,result,own)
 -- One side can come whole from the cache while the other is still a preview: the shared fights count.
 if own then
  r.gain,r.gainMargin=pairedDiff(own.samples,result.samples,math.min(#own.samples,#result.samples))
  r.causes=RS.loot.causes(own,result)
 end
end
local function publish(result,profile,own)
 local r={dps=result.dps,stdev=result.stdev,iterations=result.iterations,abilities=result.abilities,dry=result.dry,beside=result.beside}
 gain(r,result,own)
 local last=RS.last
 if last and last.result.iterations==result.iterations and not same(last.profile,profile)
   and last.profile.duration==profile.duration and last.profile.durationVariation==profile.durationVariation
   and same(last.profile.target,profile.target) then
  r.delta,r.margin=pairedDiff(last.result.samples,result.samples)
 end
 RS.last={profile=profile,result=result}
 RS.results=r
end
-- One cooperative runner. `fresh`: fights that no other series has seen. The best of many pieces is flattered by the
-- few fights that chose it: its number comes from fresh ones. `kept`: the caller holds the finished fights of each job
-- and asks for more of them (Search.lua), the short memory of this file only serves a job without any. early: the numbers of fights,
-- one or a list, after which preview receives what is known.
local FRESH=2000003 -- beyond every seed the addon draws
RS.fresh=FRESH
RS.pairedDiff=pairedDiff
function RS.makeSeries(jobs,n,early,preview,extend,fresh,kept)
 fresh=fresh and true or nil
 RS.seed=RS.seed or math.floor((time() or 1)%100000)+1
 local seed=RS.seed+(fresh and FRESH or 0)
 local entries,work,total={},{},0
 for j,p in ipairs(jobs) do
  local held=kept and kept[j]
  local entry=held and {profile=p,n=n,acc=held,held=true} or series(p,n,fresh)
  if not held then for _,other in ipairs(work) do if same(other.profile,p) then entry=other;break end end end
  entries[j]=entry
  if not entry.result and not entry.enqueued then
   -- Resume the longest retained prefix for the same profile and seed.
   if extend and early and n>early and not held then
    for _,fast in ipairs(cache) do
     if fast.n<=early and fast.fresh==fresh and fast.acc and fast.n>(entry.acc.n or 0) and same(p,fast.profile) then entry.acc=M.copy(fast.acc);E.Follow(fast.acc,entry.acc) end
    end
   end
   entry.enqueued=true;work[#work+1]=entry;total=total+n-(entry.acc.n or 0)
  end
 end
 local progress,deadline,checks,done,between,asks=0,0,0,0,false,nil
 local function checkpoint()
  -- Some clients only update GetTime between frames.
  checks=checks+1
  if (not debugprofilestop and checks>=64) or clock()>=deadline then coroutine.yield() end
 end
 local co=coroutine.create(function()
  local function step()
   done=done+1;progress=done/total
   -- Between two fights and once there is a number to show, a gentle series lets the others go first.
   -- The sixtieth is not the place to stop: its number has to be told first.
   if asks and done>60*#work and asks() then between=true;coroutine.yield();between=false else checkpoint() end
  end
  local function runTo(count)
   for _,entry in ipairs(work) do
    local p=entry.profile
    -- The engine calls yieldFrame every 16 events: check the deadline every 48.
    local ticks=0
    p.yieldFrame=function()
     ticks=ticks+1;if ticks%3==0 then checkpoint() end
    end
    -- Fights that are there already count: a first number never has fewer of them.
    local result=E.Run(p,math.max(count,entry.acc.n or 0),seed,step,1,entry.acc)
    p.yieldFrame=nil
    if count<n then entry.preview=result
    else E.Forget(entry.acc);if entry.held then entry.result=result else remember(entry,result) end end
   end
   local results={}
   for j,entry in ipairs(entries) do results[j]=entry.result or entry.preview end
   return results
  end
  for _,count in ipairs(preview and total>0 and (type(early)=="table" and early or {early}) or {}) do
   if n>count then preview(runTo(count),count) end
  end
  return runTo(n)
 end)
 -- ask: who else wants the engine. The last value says that the series stands between two fights for them.
 return function(budget,ask)
  asks=ask
  -- Counts the turns at the random stream. A background series that lost its own starts again (Fight.lua).
  RS.turn=(RS.turn or 0)+1
  checks=0;deadline=clock()+budget
  local ok,res=coroutine.resume(co)
  return ok,res,progress,between
 end
end
-- Is the engine taken? A gentle total that lets the others go first does not hold it.
function RS.engaged() return RS.busy and not RS.paused or false end
local function wanted()
 local A,G,B,F=RS.auto,RS.goals,RS.bench,RS.fight
 return A and (A.focused() or not A.idle()) or G and G.awake and not G.later or B and B.awake or F and F.hungry and F.hungry() or false
end
-- gentle: nobody asked for this number with a click. It settles before the lists, two hundred fights take about a second. Only the
-- estimates of the page go between its first number and the last. A slow computer or a longer count leaves the engine after that.
local AHEAD=2500
function RS.runSeries(jobs,n,early,preview,complete,owner,gentle)
 -- Discard the unfinished background iteration before reseeding for a foreground job.
 if RS.planner then RS.planner.stop() end
 if RS.bench then RS.bench.preempt() end
 if RS.auto then RS.auto.preempt() end
 if RS.goals then RS.goals.preempt() end
 if RS.worth then RS.worth.preempt() end
 local advance=RS.makeSeries(jobs,n,early,preview,owner)
 local began=clock()
 local function others()
  if math.abs(clock()-began)>AHEAD then return wanted() end
  return RS.essential.listing() and RS.auto.guessing()
 end
 RS.busy=true;RS.gentle=gentle or nil;RS.comparing=owner;RS.progress=0;RS.message=nil
 redraw()
 runner:SetScript("OnUpdate",function()
  if combat() then RS.stop(RS.text("ui.fighting"));redraw();return end
  if RS.paused then if others() then return end;RS.paused=nil end
  local ok,res,progress,between=advance(DeltaSimDB.budget or 5,gentle and others or nil)
  if between then RS.paused=true end
  if not ok then RS.stop(RS.text("ui.engine"));if owner then owner.result.error,owner.result.code=RS.message,"engine";RS.loot.draw() end;say(res);redraw();return end
  if not res then RS.progress=progress;if RS.updateProgress then RS.updateProgress(progress) end;return end
  RS.stop(nil,true)
  complete(res,n)
  redraw()
 end)
end
function RS.simulate(weights,quiet,automatic)
 if RS.ep or not RS.engine then
  redraw();return
 end
 if RS.busy then RS.stop(RS.text("essential.cancelled"));redraw();return end
 if combat() then say(RS.text("ui.simulateLater"));return end
 if (not RS.live or RS.stale) and not RS.read() then return end
 local b=RS.profile()
 local jobs={b}
 if weights then
  for _,p in ipairs(RS.variants(b)) do jobs[#jobs+1]=p end
 end
 for _,p in ipairs(jobs) do if p.error then RS.message=p.error;say(p.error);redraw();return end end
 local own=not weights and RS.workshop and RS.workshop.own(b)
 if own then jobs[2]=own end
 local n=DeltaSimDB.iterations
 if not weights then RS.results=nil end
 local started=clock()
 local function preview(res)
  if RS.worth then RS.worth.take(b,res[1]) end
  RS.results=res[1];RS.results.preview=true
  gain(RS.results,res[1],own and res[2])
  redraw()
 end
 local function complete(res)
  for j,p in ipairs(weights and {} or jobs) do
   if not total(p,n) then table.insert(totals,1,{profile=M.copy(p),n=n,seed=RS.seed,result=res[j]});totals[9]=nil end
  end
  if weights then
   local samples={}
   for j=2,#res do samples[j-1]=res[j].samples end
   RS.weights=RS.weigh(res[1].samples,samples,n)
   if not RS.results then publish(res[1],b) end
   if not automatic then say(RS.text("ui.weighed",n)) end
  else
   publish(res[1],b,own and res[2])
   if RS.history then RS.history.note() end
   local r=RS.results
   r.elapsed=math.max(0,clock()-started)/1000
   if not automatic then say(RS.text("ui.result",r.dps,1.96*r.stdev/math.sqrt(n),n)) end
  end
 end
 -- The same outfits in the same fight, already played: the number is there at once, without a bar.
 local ready={}
 for j,p in ipairs(weights and {} or jobs) do local known=total(p,n);ready[j]=known and known.result or nil end
 if not weights and ready[1] and (#jobs==1 or ready[2]) then RS.message=nil;complete(ready);redraw();return end
 RS.weighing=weights or nil
 if automatic then RS.interrupted=nil end
 RS.runSeries(jobs,n,not weights and (n>60 and {20,60} or n==60 and 20) or nil,preview,complete,nil,automatic and not weights)
end
-- The worth of the sheet, for whoever opens the window: known already, on its way, or asked now. What
-- the player was just told stays.
function RS.total()
 if not RS.live or RS.results or RS.busy or RS.profile().error then return end
 local said=RS.message
 RS.simulate(false,true,true)
 RS.message=RS.message or said
end
function RS.toggle()
 if RS.frame and RS.frame:IsShown() then RS.frame:Hide();return end
 if (not RS.live or RS.stale) and not RS.read() then return end
 RS.display.opening()
 RS.open()
 if RS.essential.listing() then RS.loot.scanBags();redraw() end
 RS.total()
end
local function init()
 -- A saved file that already holds settings belongs to a player of an earlier version.
 local fresh=type(DeltaSimDB)~="table" or next(DeltaSimDB)==nil
 DeltaSimDB=DeltaSimDB or {}
 copyDefaults(DeltaSimDB,DEFAULTS)
 local d=DeltaSimDB
 if type(d.rates)~="table" then d.rates=nil end
 if type(d.customContext)~="table" or type(d.customContext.target)~="table" then d.customContext=nil end
 RS.language.speak()
 if not fresh then RS.language.renew(d) elseif RS.language.key~="fr" then d.spoken=RS.language.key end
 RS.display.init(d,fresh);RS.display.since(d,fresh)
 d.budget=d.budget==3 and 3 or d.budget==8 and 8 or 5
 d.iterations=math.max(10,math.min(10000,math.floor(tonumber(d.iterations) or 200)))
 d.duration=math.max(10,math.min(1200,tonumber(d.duration) or 180))
 -- Until 0.32 the solo and dungeon fights lasted an exact number of seconds, and a creature met alone showed its back (Insights.lua).
 if not d.lengths then
  if d.durationVariation==0 and (d.duration==15 or d.duration==30 or d.duration==45) then d.durationVariation=5 end
  if d.duration==15 and d.durationVariation==5 and d.target.level==60 and not d.target.boss then d.target.front=true end
 end
 d.lengths=true
 d.durationVariation=math.max(0,math.min(d.duration-1,tonumber(d.durationVariation) or 5))
 if RS.encounter then RS.encounter.normalize(d) end
end
-- The character changed under an open window: its number comes by itself, as it does when the window opens.
local function renew()
 redraw()
 if RS.frame and RS.frame:IsShown() then RS.total() end
end
local events=CreateFrame("Frame")
events:RegisterEvent("ADDON_LOADED")
events:RegisterEvent("PLAYER_EQUIPMENT_CHANGED")
events:RegisterEvent("UNIT_INVENTORY_CHANGED")
events:RegisterEvent("ITEM_DATA_LOAD_RESULT")
events:RegisterEvent("PLAYER_TALENT_UPDATE")
-- A point placed in the trees of this client is confirmed by these two (Blizzard_ClassTalentsFrame.lua).
-- Another specialization: the talent window listens to the first, the character sheet to the second, and either can come after PLAYER_TALENT_UPDATE.
for _,e in ipairs({"TRAIT_CONFIG_UPDATED","TRAIT_CONFIG_LIST_UPDATED","ACTIVE_COMBAT_CONFIG_CHANGED","ACTIVE_TALENT_GROUP_CHANGED"}) do pcall(events.RegisterEvent,events,e) end
events:RegisterEvent("PLAYER_LEVEL_UP")
pcall(events.RegisterEvent,events,"UNIT_PET")
events:RegisterEvent("PLAYER_REGEN_DISABLED")
events:RegisterEvent("PLAYER_REGEN_ENABLED")
events:SetScript("OnEvent",function(self,e,name)
 if e=="ADDON_LOADED" then if name=="DeltaSim" then init();self:UnregisterEvent(e) end;return end
 if e=="UNIT_INVENTORY_CHANGED" or e=="ITEM_DATA_LOAD_RESULT" then
  if not RS.live or combat() or (e=="ITEM_DATA_LOAD_RESULT" and not RS.live.pendingLinks) then return end
  if issecretvalue and issecretvalue(name) then return end
  if e=="UNIT_INVENTORY_CHANGED" and name~="player" then return end
  if e=="ITEM_DATA_LOAD_RESULT" then
   local relevant=false
   for _,id in pairs(RS.live.pendingLinks) do if name==id then relevant=true;break end end
   if not relevant then return end
  end
  if not C.enchantsChanged(RS.live) then return end
  RS.read();renew();return
 end
 -- Another one at his side does not fight the same way. The client knows it a moment after it says so; at the login it comes after him.
 if e=="UNIT_PET" then
  if issecretvalue and issecretvalue(name) or name~="player" then return end
  local function look() if RS.live and not combat() and company() and company()~=RS.company then RS.read();renew() end end
  if C_Timer and C_Timer.After then C_Timer.After(1,look) else look() end
  return
 end
 if e=="TRAIT_CONFIG_UPDATED" or e=="TRAIT_CONFIG_LIST_UPDATED" or e=="ACTIVE_COMBAT_CONFIG_CHANGED" or e=="ACTIVE_TALENT_GROUP_CHANGED" then
  if RS.live and combat() then RS.later=true
  elseif RS.live and not RS.state.talentString and C.talentsChanged(RS.live) then RS.read();renew() end
  if RS.reminders then RS.reminders.update() end
  return
 end
 if e=="PLAYER_REGEN_DISABLED" then
  if RS.busy then RS.stop(RS.text("ui.fighting")) end
  if RS.frame and RS.frame:IsShown() then RS.frame:Hide() end
 elseif (e=="PLAYER_EQUIPMENT_CHANGED" or e=="PLAYER_TALENT_UPDATE") and RS.live then
  RS.stale=true
  -- Out of combat the reading below finds out what changed: an event that changes nothing keeps every answer.
  if combat() then RS.changed(RS.text("ui.stale")) end
 elseif e=="PLAYER_LEVEL_UP" then
  if type(name)=="number" and not (issecretvalue and issecretvalue(name)) then RS.knownLevel=name end
  if RS.live then RS.stale=true;RS.changed(RS.text("level.changed")) end
 elseif e=="PLAYER_REGEN_ENABLED" and RS.live and (RS.stale or RS.later and not RS.state.talentString and C.talentsChanged(RS.live) or C.enchantsChanged(RS.live) or company() and company()~=RS.company) then RS.read();RS.stale=nil end
 if e=="PLAYER_REGEN_ENABLED" then RS.later=nil end
 local read=RS.stale and not combat()
 if read then RS.read();RS.stale=nil end
 -- The card of a level counts the points still to place.
 if e=="PLAYER_TALENT_UPDATE" and RS.reminders then RS.reminders.update() end
 if read then renew() else redraw() end
end)
SLASH_DELTASIM1="/dsim"
SLASH_DELTASIM2="/deltasim"
SlashCmdList.DELTASIM=function(msg)
 if combat() then say(RS.text("ui.later"));return end
 if not DeltaSimDB then init() end
 local cmd,arg=(msg or ""):lower():match("^%s*(%S*)%s*(.-)%s*$")
 cmd=RS.display.words[cmd] or cmd
 if cmd=="" then RS.toggle();return end
 if (not RS.live or RS.stale) and not RS.read() then return end
 RS.display.tell()
 if cmd=="contexte" then RS.context.command(arg);redraw();return end
 if cmd=="oubli" or cmd=="oublis" then RS.reminders.command(arg);return end
 if cmd=="guide" then RS.display.command(arg);return end
 if cmd=="quete" or cmd=="quetes" then RS.quests.command(arg);return end
 if cmd=="perf" then
  -- What the addon costs right now, as the client measures it.
  if UpdateAddOnMemoryUsage then pcall(UpdateAddOnMemoryUsage) end
  local ok,memory=pcall(GetAddOnMemoryUsage or function() end,"DeltaSim")
  local time
  if C_AddOnProfiler and C_AddOnProfiler.GetAddOnMetric and Enum.AddOnProfilerMetric then
   local read,value=pcall(C_AddOnProfiler.GetAddOnMetric,"DeltaSim",Enum.AddOnProfilerMetric.RecentAverageTime)
   time=read and type(value)=="number" and value or nil
  end
  say(RS.text("perf.line",ok and type(memory)=="number" and string.format("%.0f",memory/1024) or "?",time and RS.comma(string.format("%.2f",time)) or "?",RS.auto.total-RS.auto.done))
  -- Each part goes on without the one that failed, and says nothing: its error can be read here, and in the diagnostic (Checkup.lua).
  for _,one in ipairs(RS.checkup.errors()) do say("|cffff948b"..one[1].."|r   "..one[2]:gsub("|","||")) end
  return
 end
 if cmd=="verdict" then RS.verdict.command((msg or ""):match("^%s*%S+%s+(.+)$"));return end
 if RS.mana and (cmd=="dps" or cmd=="ep") then RS.toggleMode(cmd=="ep");RS.open();RS.Draw();return end
 if RS.mana and cmd:find("^poison") then return end
 if RS.roles and RS.roles.now and RS.roles.command(cmd,arg) then return end
 if cmd=="favori" then
  RS.insights.toggle(tonumber(arg) or tonumber(arg:match("item:(%d+)")));return
 end
 if cmd=="auto" then
  if arg~="" and arg~="on" and arg~="off" then say("/dsim auto [on||off]");return end
  RS.auto.set(arg=="on" or (arg=="" and not DeltaSimDB.lootAuto))
  say(RS.text(DeltaSimDB.lootAuto and "ui.autoOn" or "ui.autoOff"))
  return
 end
 if cmd=="banque" then RS.loot.open(3);return end
 if cmd=="sacs" or cmd=="sac" or cmd=="butin" then
  RS.loot.open(cmd=="butin" and 2 or 1,(msg or ""):match("^%s*%S+%s+(.+)$"))
  return
 end
 if (cmd~="talents" or arg=="") and RS.display.route(cmd) then return end
 if RS.ep then
  if cmd=="run" then RS.open();RS.Draw()
  else say(RS.text("ui.helpEP")) end
  return
 end
 if cmd=="fresh" then RS.newSeed();RS.simulate(false);return
 elseif cmd=="run" then RS.simulate(false,true);return
 elseif cmd=="talents" then
  if arg=="auto" then RS.state.talentString=nil
  elseif M.validTalents(C.ParseTalentString(arg)) then RS.state.talentString=arg
  else say(RS.text("ui.talentCode"));return end
  if RS.read() then
   local z=RS.sheet
   z.talents=M.copy(RS.live.talents);z.needsTalents=RS.live.unreadable;z.options=RS.mana and M.copy(RS.live.options) or {};z.fallback=RS.live.fallback
   RS.changed(RS.text("ui.talentsRead"))
  end
  redraw();return
 elseif cmd=="poison" then
  local h,code=arg:match("^(%a+)%s+(%w+)$")
  local k=h=="mh" and "poisonMH" or "poisonOH"
  if h~="mh" and h~="oh" then say("/dsim poison mh||oh ip6||dp4||tx1||auto");return end
  local kind,n=code:match("^(%a+)(%d)$");n=tonumber(n)
  if code=="auto" then RS.state[k]=nil
  elseif n and n>=1 and (kind=="ip" and n<=6 or kind=="dp" and n<=5 or kind=="tx" and n==1) then RS.state[k]={kind=kind:upper(),rank=n}
  else say(RS.text("ui.poisonWrong"));return end
  if RS.read() then
   RS.sheet.poisons[h]=M.copy(RS.state[k] or RS.live.poisons[h])
   if not RS.sheet.poisons[h] and RS.sheet.autoRaid then M.prepareHand(RS.sheet,h=="mh" and 16 or 17) end
   RS.changed(RS.text("ui.poisonRead"))
  end
  redraw();return
 elseif cmd=="debug" then
  local p=RS.profile()
  say(RS.text("ui.debugTalents",C.TalentString(p.talents)))
  say(RS.text("ui.debugSheet",p.ap or p.sp,p.crit or p.spellCrit))
  for _,w in ipairs(p.warnings) do say(w) end
  return
 elseif cmd=="reset" or cmd=="read" then
  RS.restore();redraw();return
 elseif not RS.engine then say(RS.text("role.usage"));return
 else say(RS.text("ui.help"));return end
end
