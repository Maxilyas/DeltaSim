-- DeltaSim window, slash commands and the runner that spreads the simulation over frames.

local E, C = DeltaSimEngine, DeltaSimCharacter
local RS = { tab=1, slot=16, mode=1, page=1, query="", listPage=1, chart=1 }
DeltaSim = RS
-- The independent reference harness can also load the original combat module alone.
RS.class=DeltaSimClasses and DeltaSimClasses.active
RS.mana=RS.class and RS.class.combat
RS.unit="DPS"
function RS.supported()
 local _,key=UnitClass("player")
 return RS.class and key==RS.class.key or not DeltaSimClasses and key=="ROGUE"
end

-- Color the displayed change, including preliminary results. Hide signed zero.
function RS.deltaDisplay(value, digits)
 local amount=string.format("%+."..(digits or 1).."f",value)
 if tonumber(amount)==0 then return amount:sub(2),"9cb2ca" end
 return amount,value>0 and "00ff00" or "ff3333"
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

if RS.mana then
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
-- Mean and 95% margin of the per-fight difference between two runs at the same seed.
local function pairedDiff(a, b, count)
	local n, sum, sq = count or #a, 0, 0
	for i = 1, n do
		local d = b[i] - a[i]
		sum = sum + d
		sq = sq + d * d
	end
	local mean = sum / n
	return mean, 1.96 * math.sqrt(math.max(0, sq / n - mean * mean) / math.max(1,n-1))
end


local M,db=DeltaSimProfiles,DeltaSimCatalog
local runner=CreateFrame("Frame")
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local function clock() return debugprofilestop and debugprofilestop() or GetTime()*1000 end
local function redraw() if RS.Draw then RS.Draw() end end
function RS.stop(message,completed)
 if RS.comparing and RS.comparing.result and not completed then
  local r=RS.comparing.result
  r.interrupted=true
  if not r.n then r.error,r.code="Comparaison interrompue.","stopped" end
 end
 runner:SetScript("OnUpdate",nil)
 if RS.results and RS.results.preview then RS.results=nil end
 RS.busy=nil; RS.progress=nil; RS.message=message;RS.comparing=nil;RS.weighing=nil
end
local same
RS.past={}
function RS.changed(message)
 RS.version=(RS.version or 0)+1
 RS.buildRows=nil;RS.buildView=nil
 RS.stop(message)
 if RS.loot then RS.loot.invalidate() end
 if RS.sheet then
  if RS.snapshot and not RS.undoing and not same(RS.snapshot,RS.sheet) then
   RS.past[#RS.past+1]=RS.snapshot
   if #RS.past>20 then table.remove(RS.past,1) end
  end
  RS.previous=RS.past[#RS.past]
  RS.snapshot=M.copy(RS.sheet)
 end
 RS.results=nil;RS.weights=nil;RS.listPage=1;RS.chart=1
end
function RS.resetList()
 RS.query="";RS.page=1;RS.filter=nil
end
local function characterSheet(live,state)
 local z=M.copy(live)
 z.warnings=nil;z.pendingLinks=nil;z.name=live.name
 z.unreadable=nil
 if RS.ep and not RS.mana then return z end
 -- Raid preparation is the default of a level-60 sheet only. A leveling sheet keeps what was read.
 if live.level==60 then M.prepareRaid(z,true,state) end
 if live.unreadable or not next(live.talents) then z.needsTalents=true end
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
 if not after.unreadable and next(after.talents) and (sheet.needsTalents or same(before.talents,sheet.talents)) then
  if not after.fallback or sheet.fallback then
   sheet.talents=M.copy(after.talents);sheet.needsTalents=nil;sheet.fallback=after.fallback
   if RS.mana and not same(before.talents,after.talents) then sheet.options=M.copy(after.options) end
  end
 end
end
function RS.characterKey()
 return UnitGUID("player") or (UnitName("player").."-"..GetRealmName())
end
function RS.read(reset)
 if combat() then RS.message="Lecture disponible hors combat.";return false end
 if not RS.supported() then say("Classe non prise en charge. Modules disponibles   ·   "..table.concat(DeltaSimClasses.names,", "));return false end
 local saved=DeltaSimDB
 local key=RS.characterKey()
 saved.characters=saved.characters or {}
 saved.characters[key]=saved.characters[key] or {}
 local state=saved.characters[key]
 RS.state=state
 if RS.mana then
  RS.ep=state.useEP and RS.class.ep or nil
  RS.unit=RS.ep and "EP" or "DPS"
 end
 -- Migrate the original overrides to this character once.
 for _,k in ipairs({"talentString","poisonMH","poisonOH"}) do
  if not RS.mana and saved[k] then state[k]=saved[k];saved[k]=nil end
 end
 -- Leveling equipment joins the catalog before the worn links are read.
 if RS.facts then RS.facts.sync(math.max(UnitLevel("player") or 60,RS.knownLevel or 0)) end
 local live=M.live(state)
 -- PLAYER_LEVEL_UP can arrive before the unit reports its new level.
 if RS.knownLevel and (live.level or 0)<RS.knownLevel then live.level=RS.knownLevel end
 if RS.mana then
  RS.mana.migrate(state.sheet,live)
  for _,v in ipairs(state.saved or {}) do RS.mana.migrate(v,live) end
 end
 if not RS.ep and reset and state.talentString then
  local detected=M.live({})
  if not detected.unreadable and not detected.fallback and next(detected.talents) then
   state.talentString=nil;live=detected
  end
 end
 -- Migrate the last 0.4 edit once, keeping the user's named saves intact.
 if not state.sheet and state.project then
  state.saved=state.saved or {}
  local old=state.project;old.name="0.4  ·  "..(old.name or "Sauvegarde")
  table.insert(state.saved,1,old)
  state.project=nil
 end
 if reset or not state.sheet then
  state.sheet=characterSheet(live,state)
 elseif state.imported then
  synchronize(state.sheet,state.imported,live)
 end
 state.imported={gear=M.copy(live.gear),ench=M.copy(live.ench),suffix=M.copy(live.suffix),talents=M.copy(live.talents)}
 RS.live=live; RS.stale=nil; RS.sheet=state.sheet
 -- The single sheet belongs to the character and follows its level.
 state.sheet.level=live.level
 RS.changed(reset and (RS.ep and "Équipement porté rétabli." or live.level~=60 and RS.text("level.read") or "Personnage relu et préparation de raid rétablie.") or nil)
 return true
end
function RS.toggleMode(use)
 if not RS.mana or combat() or not RS.state then return end
 if RS.planner then RS.planner.stop() end
 RS.state.useEP=use or nil;RS.ep=use and RS.class.ep or nil;RS.unit=use and "EP" or "DPS"
 RS.editSlot=nil;RS.last=nil;RS.previous=nil;RS.tab=1;RS.resetList()
 RS.changed(use and "Mode équipement · EP" or "Simulation de combat · DPS")
 if RS.auto then RS.auto.reset() end
 redraw()
end
function RS.replace(b)
 RS.state.sheet=b;RS.sheet=b;RS.resetList();RS.changed()
end
function RS.profile()
 local p=M.build(RS.sheet,DeltaSimDB)
 if RS.sheet.needsTalents and not next(RS.sheet.talents) then p.error="Choisis tes talents ou charge un modèle." end
 if RS.sheet.level and RS.sheet.level~=60 then p.error="Niveau 60 requis." end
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
  RS.message="Dernière modification annulée."
 end
end
function RS.restore()
 if RS.read(true) then
  RS.resetList();RS.tab=1;RS.editSlot=nil;RS.mode=1;RS.last=nil
 end
end
local function series(p,n)
 for i,entry in ipairs(cache) do
  if entry.n==n and same(p,entry.profile) then
   table.remove(cache,i);table.insert(cache,1,entry)
   return entry
  end
 end
 return {profile=M.copy(p),n=n,acc={}}
end
local function remember(entry,result)
 entry.result=result
 if entry.n~=24 and entry.n~=60 and entry.n~=200 then entry.acc=nil end
 table.insert(cache,1,entry)
 if #cache>12 then table.remove(cache) end
end
function RS.newSeed()
 cache={};RS.last=nil
 RS.seed=((RS.seed or time())+7919)%1000000+1
 RS.changed("Nouvelle série de combats prête.")
end
-- What the pieces and the talents on trial bring over what the character really has.
local function gain(r,result,own)
 -- One side can come whole from the cache while the other is still a preview: the shared fights count.
 if own then r.gain,r.gainMargin=pairedDiff(own.samples,result.samples,math.min(#own.samples,#result.samples)) end
end
local function publish(result,profile,own)
 local r={dps=result.dps,stdev=result.stdev,iterations=result.iterations,abilities=result.abilities}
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
-- One cooperative runner. The engine's random stream must never be interleaved.
RS.pairedDiff=pairedDiff
function RS.makeSeries(jobs,n,early,preview,extend)
 RS.seed=RS.seed or math.floor((time() or 1)%100000)+1
 local seed=RS.seed
 local entries,work,total={},{},0
 for j,p in ipairs(jobs) do
  local entry=series(p,n)
  for _,other in ipairs(work) do if same(other.profile,p) then entry=other;break end end
  entries[j]=entry
  if not entry.result and not entry.enqueued then
   -- Resume the longest retained prefix for the same profile and seed.
   if extend and early and n>early then
    for _,fast in ipairs(cache) do
     if fast.n<=early and fast.acc and fast.n>(entry.acc.n or 0) and same(p,fast.profile) then entry.acc=M.copy(fast.acc) end
    end
   end
   entry.enqueued=true;work[#work+1]=entry;total=total+n-(entry.acc.n or 0)
  end
 end
 local progress,deadline,checks=0,0,0
 local function checkpoint()
  -- Some clients only update GetTime between frames.
  checks=checks+1
  if (not debugprofilestop and checks>=64) or clock()>=deadline then coroutine.yield() end
 end
 local co=coroutine.create(function()
  local done=0
  local function step() done=done+1;progress=done/total;checkpoint() end
  local function runTo(count)
   for _,entry in ipairs(work) do
    local p=entry.profile
    -- ManaEngine calls yieldFrame every 16 events, the Rogue engine on each step.
    -- Check the deadline roughly every 48 events on all three classes.
    local interval=RS.mana and 3 or 48
    local ticks=0
    p.yieldFrame=function()
     ticks=ticks+1;if ticks%interval==0 then checkpoint() end
    end
    local result=E.Run(p,count,seed,step,1,entry.acc)
    p.yieldFrame=nil
    if count==n then remember(entry,result) else entry.preview=result end
   end
   local results={}
   for j,entry in ipairs(entries) do results[j]=entry.result or entry.preview end
   return results
  end
  if early and preview and n>early and total>0 then preview(runTo(early),early) end
  return runTo(n)
 end)
 return function(budget)
  -- Counts the turns at the random stream. A background series that lost its own starts again (Fight.lua).
  RS.turn=(RS.turn or 0)+1
  checks=0;deadline=clock()+budget
  local ok,res=coroutine.resume(co)
  return ok,res,progress
 end
end
function RS.runSeries(jobs,n,early,preview,complete,owner)
 -- Discard the unfinished background iteration before reseeding for a foreground job.
 if RS.planner then RS.planner.stop() end
 if RS.bench then RS.bench.preempt() end
 if RS.auto then RS.auto.preempt() end
 if RS.goals then RS.goals.preempt() end
 local advance=RS.makeSeries(jobs,n,early,preview,owner)
 RS.busy=true;RS.comparing=owner;RS.progress=0;RS.message=nil
 redraw()
 runner:SetScript("OnUpdate",function()
  if combat() then RS.stop("Calcul interrompu en combat.");redraw();return end
  local ok,res,progress=advance(DeltaSimDB.budget or 5)
  if not ok then RS.stop("Erreur du moteur.");if owner then owner.result.error,owner.result.code=RS.message,"engine";RS.loot.draw() end;say(res);redraw();return end
  if not res then RS.progress=progress;if RS.updateProgress then RS.updateProgress(progress) end;return end
  RS.stop(nil,true)
  complete(res,n)
  redraw()
 end)
end
function RS.simulate(weights,quiet,automatic)
 if RS.ep then
  if not automatic then RS.editSlot=nil;RS.tab=weights and 2 or 1 end
  redraw();return
 end
 if RS.busy then RS.stop("Calcul annulé.");redraw();return end
 if combat() then say("Lance la simulation hors combat.");return end
 if (not RS.live or RS.stale) and not RS.read() then return end
 local b=RS.profile()
 local jobs={b}
 if weights then
  for _,w in ipairs(WEIGHTS) do local p=M.copy(b);w.change(p);jobs[#jobs+1]=p end
 end
 for _,p in ipairs(jobs) do if p.error then RS.message=p.error;say(p.error);redraw();return end end
 local own=not weights and RS.workshop and RS.workshop.own(b)
 if own then jobs[2]=own end
 local n=DeltaSimDB.iterations
 if not weights then RS.results=nil end
 if not quiet then RS.tab=2;RS.listPage=1 end
 local started=clock()
 local function preview(res)
  RS.results=res[1];RS.results.preview=true
  gain(RS.results,res[1],own and res[2])
  RS.chart=1;redraw()
 end
 local function complete(res)
  if weights then
   RS.weights={n=n}
   for i,w in ipairs(WEIGHTS) do
    local mean,margin=pairedDiff(res[1].samples,res[i+1].samples)
    RS.weights[i]={name=w.label,unit=w.unit,value=mean/w.delta,margin=margin/w.delta}
   end
   if not quiet then RS.chart=2 end
   if not RS.results then publish(res[1],b) end
   if not automatic then say(string.format("Poids calculés sur %d combats par variante.",n)) end
  else
   publish(res[1],b,own and res[2]);RS.chart=1
   local r=RS.results
   r.elapsed=math.max(0,clock()-started)/1000
   if not automatic then say(string.format("%.1f DPS   ± %.1f à 95 %%   ·   %d combats",r.dps,1.96*r.stdev/math.sqrt(n),n)) end
  end
 end
 RS.weighing=weights or nil
 RS.runSeries(jobs,n,not weights and n>=60 and 20 or nil,preview,complete)
end
function RS.toggle()
 if RS.frame and RS.frame:IsShown() then RS.frame:Hide();return end
 if (not RS.live or RS.stale) and not RS.read() then return end
 RS.display.opening()
 RS.open()
 if RS.tab==7 or RS.essential.listing() then RS.loot.scanBags();redraw() end
 if (RS.display.shown()=="essential" or RS.tab~=7) and RS.tab~=8 and RS.tab~=9 and not RS.results and not RS.busy and not RS.profile().error then
  RS.simulate(false,true,true)
 end
end
local function init()
 -- A saved file that already holds settings belongs to a player of an earlier version.
 local fresh=type(DeltaSimDB)~="table" or next(DeltaSimDB)==nil
 DeltaSimDB=DeltaSimDB or {}
 copyDefaults(DeltaSimDB,DEFAULTS)
 local d=DeltaSimDB
 RS.display.init(d,fresh)
 d.budget=d.budget==3 and 3 or d.budget==8 and 8 or 5
 d.iterations=math.max(10,math.min(10000,math.floor(tonumber(d.iterations) or 200)))
 d.duration=math.max(10,math.min(1200,tonumber(d.duration) or 180))
 d.durationVariation=math.max(0,math.min(d.duration-1,tonumber(d.durationVariation) or 5))
 if RS.encounter then RS.encounter.normalize(d) end
end
local events=CreateFrame("Frame")
events:RegisterEvent("ADDON_LOADED")
events:RegisterEvent("PLAYER_EQUIPMENT_CHANGED")
events:RegisterEvent("UNIT_INVENTORY_CHANGED")
events:RegisterEvent("ITEM_DATA_LOAD_RESULT")
events:RegisterEvent("PLAYER_TALENT_UPDATE")
events:RegisterEvent("PLAYER_LEVEL_UP")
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
  RS.read();redraw();return
 end
 if e=="PLAYER_REGEN_DISABLED" then
  if RS.busy then RS.stop("Calcul interrompu en combat.") end
  if RS.frame and RS.frame:IsShown() then RS.frame:Hide() end
 elseif (e=="PLAYER_EQUIPMENT_CHANGED" or e=="PLAYER_TALENT_UPDATE") and RS.live then
  RS.stale=true;RS.changed("Équipement modifié. Relis le personnage avant de simuler.")
 elseif e=="PLAYER_LEVEL_UP" then
  if type(name)=="number" and not (issecretvalue and issecretvalue(name)) then RS.knownLevel=name end
  if RS.live then RS.stale=true;RS.changed(RS.text("level.changed")) end
 elseif e=="PLAYER_REGEN_ENABLED" and RS.live and (RS.stale or C.enchantsChanged(RS.live)) then RS.read();RS.stale=nil end
 if RS.stale and not combat() then RS.read();RS.stale=nil end
 redraw()
end)
SLASH_DELTASIM1="/dsim"
SLASH_DELTASIM2="/deltasim"
SlashCmdList.DELTASIM=function(msg)
 if combat() then say("DeltaSim est disponible hors combat.");return end
 if not DeltaSimDB then init() end
 local cmd,arg=(msg or ""):lower():match("^%s*(%S*)%s*(.-)%s*$")
 if cmd=="" then RS.toggle();return end
 if (not RS.live or RS.stale) and not RS.read() then return end
 if cmd=="essentiel" or cmd=="expert" or cmd=="affichage" then RS.display.command(cmd,arg);return end
 if cmd=="contexte" then RS.context.command(arg);redraw();return end
 if cmd=="oubli" or cmd=="oublis" then RS.reminders.command(arg);return end
 if cmd=="quete" or cmd=="quetes" then RS.quests.command(arg);return end
 if cmd=="verdict" then RS.verdict.command((msg or ""):match("^%s*%S+%s+(.+)$"));return end
 RS.display.route(cmd)
 if RS.mana and (cmd=="dps" or cmd=="ep") then RS.toggleMode(cmd=="ep");RS.open();RS.Draw();return end
 if RS.mana and cmd:find("^poison") then return end
 if RS.ep and (cmd=="modeles" or cmd=="profils" or cmd=="poids" or cmd=="weights") then RS.tab=2;RS.open();RS.Draw();return end
 if cmd=="bilan" and not RS.ep then RS.planner.stop();RS.tab=9;RS.open();return end
 if cmd=="boss" and not RS.ep then RS.tab=5;RS.arena=true;RS.open();return end
 if cmd=="tenue" and not RS.ep then RS.planner.open(6);return end
 if cmd=="modeles" then RS.tab=6;RS.open();RS.builds.compare();RS.Draw();return end
 if cmd=="favori" then
  RS.insights.toggle(tonumber(arg) or tonumber(arg:match("item:(%d+)")));return
 end
 if RS.display.essential() and (cmd=="up" or cmd=="ameliorations" or cmd:find("^objectif") or cmd=="combat" or cmd=="reglages" or cmd=="réglages") then RS.open();RS.Draw();return end
 if cmd=="up" or cmd=="ameliorations" or cmd=="favoris" or cmd=="duos" or cmd=="enchants" then
  RS.planner.open(({favoris=4,duos=2,enchants=3})[cmd] or 1);return
 end
 if cmd=="auto" then
  if arg~="" and arg~="on" and arg~="off" then say("/dsim auto [on|off]");return end
  RS.auto.set(arg=="on" or (arg=="" and not DeltaSimDB.lootAuto))
  say(DeltaSimDB.lootAuto and "Comparaison automatique activée." or "Comparaison automatique désactivée.")
  return
 end
 if cmd=="banque" then RS.loot.open(3);return end
 if cmd=="sacs" or cmd=="sac" or cmd=="butin" then
  RS.loot.open(cmd=="butin" and 2 or 1,(msg or ""):match("^%s*%S+%s+(.+)$"))
  return
 end
 if RS.ep then
  if cmd=="run" then RS.tab=1;RS.editSlot=nil;RS.open();RS.Draw()
  else say("Mode équipement en EP. /dsim profils, /dsim sacs, /dsim up, /dsim enchants, /dsim favoris.") end
  return
 end
 if cmd=="fresh" then RS.newSeed();RS.simulate(false);return
 elseif cmd=="run" then RS.simulate(false,true);return
 elseif cmd=="poids" or cmd=="weights" then RS.open();RS.simulate(true);return
 elseif cmd=="talents" then
  if arg=="" then say(C.TalentString(RS.live.talents));return end
  if arg=="auto" then RS.state.talentString=nil
  elseif M.validTalents(C.ParseTalentString(arg)) then RS.state.talentString=arg
  else say("Code de talents invalide.");return end
  if RS.read() then
   local z=RS.sheet
   z.talents=M.copy(RS.live.talents);z.needsTalents=RS.live.unreadable;z.options=RS.mana and M.copy(RS.live.options) or {};z.fallback=RS.live.fallback
   RS.changed("Talents actualisés.")
  end
  redraw();return
 elseif cmd=="poison" then
  local h,code=arg:match("^(%a+)%s+(%w+)$")
  local k=h=="mh" and "poisonMH" or "poisonOH"
  if h~="mh" and h~="oh" then say("/dsim poison mh|oh ip6|dp4|tx1|auto");return end
  local kind,n=code:match("^(%a+)(%d)$");n=tonumber(n)
  if code=="auto" then RS.state[k]=nil
  elseif n and n>=1 and (kind=="ip" and n<=6 or kind=="dp" and n<=5 or kind=="tx" and n==1) then RS.state[k]={kind=kind:upper(),rank=n}
  else say("Poison invalide.");return end
  if RS.read() then
   RS.sheet.poisons[h]=M.copy(RS.state[k] or RS.live.poisons[h])
   if not RS.sheet.poisons[h] and RS.sheet.autoRaid then M.prepareHand(RS.sheet,h=="mh" and 16 or 17) end
   RS.changed("Poison actualisé.")
  end
  redraw();return
 elseif cmd=="debug" then
  local p=RS.profile()
  say("Talents "..C.TalentString(p.talents))
  say(string.format("Fiche de raid %.0f PA, %.2f %% crit.",p.ap,p.crit))
  for _,w in ipairs(p.warnings) do say(w) end
  return
 elseif cmd=="reset" or cmd=="read" then
  RS.restore();redraw();return
 else say("/dsim, essentiel, expert, contexte [solo|donjon|raid|perso], verdict <lien>, quetes [on|off], oublis [on|off|tout], run, fresh, sacs, banque, butin [lien], auto [on|off], poids, talents <code>|auto, poison mh|oh ip6|dp4|tx1|auto, reset, debug");return end
end
