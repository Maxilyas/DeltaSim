-- The window and its commands, the fight being simulated, and how a difference is measured.
local S,M=DeltaSim,DeltaSimProfiles
local T=S.text
local D={}
S.display=D
local function notice(text) print("|cffffd100DeltaSim|r "..text) end
-- A saved file from before 0.24 can hold the nine tabs as its display, and the answers of their old
-- analysis. They are gone: said once.
function D.init(saved,fresh)
 if saved.window~=24 then
  D.news=not fresh or nil
  -- Five steps on the first opening of a new installation.
  saved.tour=fresh or nil
  saved.window=24
  saved.displayDefault,saved.sanctuary=nil,nil
  for _,state in pairs(saved.characters or {}) do state.display,state.sanctuary,state.plannerMemo=nil,nil,nil end
 end
end
-- Until 0.34 three windows opened by themselves, and the DPS before level 60 had to be asked for. Said once to who knew them.
-- A new player hears once where the answer is, and where the rest is: nothing opens by itself, and nobody guesses a command.
function D.since(saved,fresh)
 if saved.simple then return end
 saved.simple=1
 if fresh and not S.supported() then return end
 local function tell() notice(T(fresh and "display.hello" or "display.simple")) end
 if C_Timer and C_Timer.After then C_Timer.After(6,tell) else tell() end
end
-- "Accompagne-moi": the rewards of a quest, a loot roll and a new level each open their window.
local escorts={"questPopup","lootPopup","reminders"}
function D.guided() for _,k in ipairs(escorts) do if DeltaSimDB[k]~=true then return false end end return true end
function D.guide(on)
 if (DeltaSimDB.lootPopup==true)~=on then S.loot.togglePopup() end
 for _,k in ipairs(escorts) do DeltaSimDB[k]=on end
 S.quests.draw();S.reminders.draw()
end
function D.command(arg)
 if arg=="on" or arg=="off" then D.guide(arg=="on") else D.guide(not D.guided()) end
 notice(T(D.guided() and "guide.on" or "guide.off"))
end
function D.tell() if D.news then D.news=nil;notice(T("display.notice")) end end
function D.opening()
 D.tell();S.tour.opening()
end
-- Slash commands lead to a page, and to a room of the workshop.
local pages={up=2,ameliorations=2,objectifs=2,objectif=2,combat=3,bilan=3,progression=3,reglages=4,["réglages"]=4,diagnostic=4,essentiel=1,personnage=1}
local rooms={atelier="pieces",expert="pieces",pieces="pieces",["pièces"]="pieces",enchants="pieces",favoris="pieces",talents="talents",modeles="talents",profils="talents",
 preparation="prep",["préparation"]="prep",boss="target",tenue="sets",tenues="sets",duos="sets",poids="fight",weights="fight"}
-- The commands are French words. Their English names work in both languages too.
D.words={bag="sacs",bags="sacs",loot="butin",bank="banque",quest="quetes",quests="quetes",forgotten="oublis",reminders="oublis",context="contexte",favorite="favori",favourite="favori",wish="favori",
 gear="essentiel",equipment="essentiel",character="personnage",goal="objectifs",goals="objectifs",upgrades="ameliorations",fight="combat",fights="bilan",review="bilan",log="bilan",progress="progression",history="progression",settings="reglages",options="reglages",
 workshop="atelier",pieces="pieces",items="pieces",enchant="enchants",favorites="favoris",favourites="favoris",wishlist="favoris",models="modeles",builds="modeles",buffs="preparation",prep="preparation",
 diag="diagnostic",checkup="diagnostic",report="diagnostic",bug="diagnostic",souci="diagnostic",
 target="boss",enemy="boss",outfit="tenue",best="tenue",outfits="tenues",sets="tenues",weights="poids",assist="guide",accompagne="guide",accompagnement="guide"}
function D.route(cmd)
 local page,room=pages[cmd],rooms[cmd]
 if not page and not room then return false end
 local E=S.essential
 if room=="fight" then E.navigate(3)
 elseif room then
  E.lab(room)
  local pieces=S.workshop.rooms.pieces
  if cmd=="enchants" then pieces.pick(pieces.slot,"enchant");pieces.query=""
  elseif cmd=="favoris" then pieces.pick(pieces.slot,"item");pieces.filter,pieces.query="wish",""
  elseif cmd=="modeles" or cmd=="profils" then S.workshop.rooms.talents.models=true
  elseif (cmd=="tenue" or cmd=="duos") and not S.ep then S.workshop.rooms.sets.view="best" end
 else
  E.navigate(page);E.enter(page)
  if cmd=="diagnostic" then E.settings=5 end
  if cmd=="progression" and S.history.kind() then E.face("past") else E.real=cmd=="bilan" or nil end
 end
 S.open();S.total()
 return true
end

-- Named fights reuse the scenario presets of the Combat tab, so both stay in step.
-- Applying one changes the encounter only: length, target level and the armor of a
-- creature of that level (DeltaSimCreatures). Preparation is never touched here.
local X={list={{key="solo",preset=3},{key="dungeon",preset=2},{key="raid",preset=1},{key="custom"}}}
S.context=X
local aliases={solo="solo",donjon="dungeon",dungeon="dungeon",raid="raid"}
local debuffs={"sunder","exposeArmor","curseOfRecklessness","faerieFire","curseOfElements","giftOfArthas"}
local function preset(def) return def.preset and S.insights.presets[def.preset] end
-- Whoever strikes from up close meets what the creature does in front of him. The pet of a Hunter keeps it busy.
function X.strikes()
 local own=S.mana or S.class and S.class.combat
 return not (own and (own.caster or own.hunter))
end
-- By how many seconds a fight of these settings can be longer or shorter. A healer has his own answer (Healers.lua).
function X.around(saved)
 local own=S.mana and S.mana.around
 return own and own(saved.duration,saved.durationVariation) or saved.durationVariation
end
-- Pure reading of the settings. Target levels are offsets from the player's level.
function X.describe(saved,sheet,level)
 local t=saved.target
 local follow=saved.followTarget
 local c={key="custom",duration=saved.duration,variation=X.around(saved),level=t.level,armor=t.armor,
  targets=t.count or 1,boss=t.boss,mob=t.mob,pause=t.pauseLen,front=t.front or nil,follow=follow or nil,warnings={},
  biomes=S.biomes.label(t)}
 -- Solo, dungeon and raid are no place in particular. A fight with a biome is the player's own, and says it.
 if not follow and not t.boss and not t.mob and not t.family and not t.count and not t.pauseLen and not c.biomes then
  for _,def in ipairs(X.list) do
   local p=preset(def)
   if p and saved.duration==p[2] and saved.durationVariation==p[4] and t.level==(level or 60)+p[3]-60 and (t.front or nil)==p[5] then c.key=def.key end
  end
 end
 -- What the character casts on itself is no help from a group.
 local own=S.mana and S.mana.own or {}
 c.raidBuffs=false
 for k in pairs(sheet and sheet.buffs or {}) do if not own[k] then c.raidBuffs=true end end
 c.raidDebuffs=false
 for _,k in ipairs(debuffs) do if t[k] then c.raidDebuffs=true end end
 -- A solo fight with raid support is still the player's choice. Say so.
 if c.key=="solo" then
  if c.raidBuffs then c.warnings[#c.warnings+1]=T("context.raidBuffs") end
  if c.raidDebuffs and S.measure~="heal" then c.warnings[#c.warnings+1]=T("context.raidDebuffs") end
 end
 return c
end
function X.current()
 if S.ep or not DeltaSimDB or not DeltaSimDB.target then return nil end
 if S.beta.on() then return S.beta.context() end
 return X.describe(DeltaSimDB,S.sheet,S.live and S.live.level)
end
local function length(c)
 return c.variation and c.variation>0 and T("context.durationRange",c.duration,c.variation) or T("context.duration",c.duration)
end
-- The short label fits one line of the Essentiel sheet. The full one adds the rest.
function X.label(c,full)
 if not c then return T("context.score") end
 local text=T("context.line",T("context."..c.key),c.level,length(c))
 if full then
  if c.biomes then text=text.."   ·   "..T("biome.context",c.biomes) end
  if c.targets>1 then text=text.."   ·   "..T("context.targets",c.targets) end
  if c.front and c.key=="custom" and X.strikes() then text=text.."   ·   "..T("context.front") end
  if c.follow then text=text.."   ·   "..T("context.follow") end
 end
 return text
end
function X.tip(c)
 local heals=S.measure=="heal" -- nobody to strike
 local lines={T("context."..c.key),not heals and T("context.target",c.level,c.armor) or nil}
 lines[#lines+1]=length(c)
 if c.targets>1 then lines[#lines+1]=T("context.targets",c.targets) end
 if c.pause then lines[#lines+1]=T("context.pause",c.pause) end
 if c.front and X.strikes() then lines[#lines+1]=T("context.frontTip") end
 if c.follow then lines[#lines+1]=T("context.follow") end
 lines[#lines+1]=c.biomes and T("biome.context",c.biomes) or T("biome.none")
 lines[#lines+1]=T(c.raidBuffs and "context.withBuffs" or "context.noBuffs")
 if not heals then lines[#lines+1]=T(c.raidDebuffs and "context.withDebuffs" or "context.noDebuffs") end
 for _,text in ipairs(c.warnings) do lines[#lines+1]=text end
 lines[#lines+1]=T("context.cycle")
 return table.concat(lines,"\n")
end
-- What the group and the bags bring to the simulated fight: two counts, and the words for both.
function X.helped()
 local buffs,drinks=0,0
 local own=S.mana and S.mana.own or {}
 for k,on in pairs(S.sheet and S.sheet.buffs or {}) do if on and not own[k] then buffs=buffs+1 end end
 for _,on in pairs(S.sheet and S.sheet.consumes or {}) do if on then drinks=drinks+1 end end
 local T=S.text
 return buffs,drinks,T(buffs>1 and "count.buffs" or buffs==1 and "count.buff" or "count.noBuff",buffs),T(drinks>1 and "count.drinks" or drinks==1 and "count.drink" or "count.noDrink",drinks)
end
-- Leveling fights are solo by default. At level 60 the player's own settings stand.
function X.recommended(level)
 if (level or 60)<60 then return "solo" end
 local c=X.current()
 return c and c.key or "raid"
end
local function blocked()
 if S.ep then return T("context.score") end
 local _,_,refusal=S.method()
 return (refusal or S.beta.on()) and T("context.blockedTip")
end
-- The player's own encounter is kept aside before a named fight replaces it.
local function keep(saved)
 local c=X.current()
 if c and c.key=="custom" then
  saved.customContext={duration=saved.duration,durationVariation=saved.durationVariation,followTarget=saved.followTarget,
   manualArmor=saved.manualArmor,target=M.copy(saved.target)}
 end
end
-- What a named fight or the player's own one changes in a table of settings. X.apply and X.restore
-- write it for good, Fight.lua on a copy: both simulate the same fight.
function X.write(saved,key)
 local own=saved.customContext
 for _,def in ipairs(X.list) do
  local p=def.key==key and preset(def)
  if p then
   local creature=DeltaSimCreatures and DeltaSimCreatures[p[3]]
   if creature then saved.target.armor=creature.armor end
   S.insights.scenario(saved,def.preset)
   return p[3]
  end
 end
 if key~="custom" or not own then return end
 saved.duration,saved.durationVariation,saved.followTarget,saved.manualArmor=own.duration,own.durationVariation,own.followTarget,own.manualArmor
 saved.target=M.copy(own.target)
 S.encounter.normalize(saved)
end
function X.apply(name)
 local key=aliases[name]
 local refusal=blocked()
 if refusal then return false,refusal end
 if not key then return false,T("context.unknown") end
 keep(DeltaSimDB)
 local placed=S.biomes.label(DeltaSimDB.target)
 local level=X.write(DeltaSimDB,key)
 S.changed(T("context.applied",T("context."..key),level)..(placed and " "..T("biome.removed") or ""))
 return true,S.message
end
-- The same three fights for a comparison, without touching the settings.
function X.fight(name,fight)
 for _,def in ipairs(X.list) do
  local p=def.key==name and preset(def)
  if p then
   local t=fight.target
   local creature=DeltaSimCreatures and DeltaSimCreatures[p[3]]
   fight.duration,fight.durationVariation,t.level,t.front=p[2],p[4],p[3],p[5]
   if creature then t.armor=creature.armor end
   t.mob,t.family,t.boss,t.count,t.pauseLen,t.pauseAt,t.addStart,t.addEnd=nil,nil,nil,nil,nil,nil,nil,nil
   S.biomes.clear(t)
  end
 end
end
function X.restore()
 if blocked() or not DeltaSimDB.customContext then return false end
 X.write(DeltaSimDB,"custom")
 S.changed(T("context.restored"))
 return true
end
-- The settings with another fight written on a copy, then how that fight reads: a button says what it leads to.
function X.settings(key,current)
 local d=DeltaSimDB
 local z={duration=d.duration,durationVariation=d.durationVariation,followTarget=d.followTarget,target=M.copy(d.target),rates=d.rates,customContext=d.customContext}
 if key~=current then X.write(z,key) end
 return z
end
function X.other(key,current)
 if key==current.key then return current end
 local c=X.describe(X.settings(key,current.key),S.sheet,S.live and S.live.level)
 c.key=key
 return c
end
-- Solo, dungeon, raid, then back to the player's own encounter when there is one.
function X.cycle()
 local c=X.current()
 if blocked() or not c then return false end
 local order={"solo","dungeon","raid"}
 local index=0
 for j,key in ipairs(order) do if key==c.key then index=j end end
 if c.key=="custom" then keep(DeltaSimDB) end
 if index==#order and DeltaSimDB.customContext then return X.restore() end
 return (X.apply(order[index%#order+1]))
end
function X.command(arg)
 if arg=="perso" or arg=="personnalise" or arg=="personnalisé" or arg=="custom" or arg=="mine" then
  if not X.restore() then notice(blocked() or T("context.noCustom")) end
 elseif arg~="" then
  local ok,message=X.apply(arg)
  if not ok then
   notice(message)
   if not blocked() then notice(T("context.usage")) end
   return
  end
 end
 local c=X.current()
 notice(X.label(c,true))
 for _,text in ipairs(c and c.warnings or {}) do notice(text) end
end

-- The entry of the client's addon menu, beside the minimap, and the key of its bindings page
-- (Blizzard_Minimap/Mainline/AddonCompartment.lua, Bindings.xml). Both open and close the window.
function DeltaSim_OnAddonMenu(_,button)
 if not S.supported() then notice(S.unable());return end
 if InCombatLockdown() or UnitAffectingCombat("player") then notice(T("menu.combat"));return end
 if button~="RightButton" then S.toggle();return end
 if not (S.frame and S.frame:IsShown()) then S.toggle() end
 S.essential.navigate(4);S.essential.enter(4);S.Draw()
end
function DeltaSim_OnAddonMenuEnter(_,owner)
 if type(owner)~="table" or not GameTooltip then return end
 GameTooltip:SetOwner(owner,"ANCHOR_LEFT")
 GameTooltip:AddLine("DeltaSim")
 for _,line in ipairs({T("menu.left"),T("menu.right")}) do GameTooltip:AddLine(line,1,1,1) end
 GameTooltip:Show()
end
function DeltaSim_OnAddonMenuLeave() if GameTooltip then GameTooltip:Hide() end end
S.language.follow(function() BINDING_NAME_DELTASIM_TOGGLE=T("menu.key") end)

-- How a difference is measured for this character right now. The third value is
-- set when the method cannot answer yet, with the reason to show.
function S.method()
 local level=S.live and S.live.level
 -- No fight for this class: points at level 60 when its role has some, else the statistics.
 if not S.engine then return S.ep and "score" or "statistics",S.unit,not S.ep and {code="level",text=T("reason.level")} or nil end
 local method=S.ep and "score" or "simulation"
 local unit=S.unit
 if level and level~=60 and not S.beta.on() then return method,unit,{code="level",text=T("reason.level")} end
 return method,unit
end
