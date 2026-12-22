-- Three independent choices. The display is presentation only, the context is the
-- fight being simulated and the method is how a difference is measured.
-- Changing the display never touches the sheet, a cache or a running series.
local S,M=DeltaSim,DeltaSimProfiles
local T=S.text
local D={home={[1]=true,[7]=true}}
S.display=D
local home=D.home
local function notice(text) print("|cffffd100DeltaSim|r "..text) end
local function character(create)
 if S.state then return S.state end
 local saved=DeltaSimDB
 if not saved then return end
 local key=S.characterKey()
 if create then
  saved.characters=saved.characters or {}
  saved.characters[key]=saved.characters[key] or {}
 end
 return saved.characters and saved.characters[key]
end
-- Everyone starts with the Sanctuary. A saved file from before 0.23 kept the nine tabs by
-- default: it moves once, and says so. A display chosen since then is kept.
function D.init(saved,fresh)
 if saved.displayDefault~="essential" and saved.displayDefault~="expert" then
  saved.displayDefault="essential"
  saved.sanctuary=saved.sanctuary or not fresh and "tell" or "told"
 end
 if not saved.sanctuary then
  saved.sanctuary=saved.displayDefault=="expert" and "tell" or "told"
  saved.displayDefault="essential"
 end
end
function D.current()
 local state=character()
 local mode=state and state.display
 if mode~="essential" and mode~="expert" then mode=DeltaSimDB and DeltaSimDB.displayDefault end
 return mode=="essential" and "essential" or "expert"
end
function D.essential() return D.current()=="essential" end
-- False until this character picks a display, so a first screen can offer the choice.
function D.chosen()
 local state=character()
 return state and (state.display=="essential" or state.display=="expert") or false
end
-- An advanced tab opened from the short display. The preference stays as it is.
function D.visiting()
 return D.essential() and (D.visit or not home[S.tab]) or false
end
function D.shown()
 return D.essential() and not D.visiting() and "essential" or "expert"
end
-- The expert tab left behind comes back on return unless the player moved on.
function D.set(mode)
 if mode~="essential" and mode~="expert" then return false end
 local state=character(true)
 if not state then return false end
 local before=D.current()
 state.display=mode;state.sanctuary=true
 if mode=="essential" then
  if before~=mode then D.expertTab=S.tab end
  if not home[S.tab] then S.tab=1 end
 elseif before~=mode then
  local tab=D.expertTab
  if tab and S.tab==1 and not home[tab] then S.tab=tab end
  D.expertTab=nil
 end
 D.visit=nil
 if S.auto then S.auto.refresh() end
 if S.Draw then S.Draw() end
 return true
end
function D.toggle() return D.set(D.essential() and "expert" or "essential") end
function D.advanced(tab)
 if not D.essential() then return end
 D.visit=true;D.expertTab=nil
 if tab then S.tab=tab end
end
-- The button of the expert window: end a visit, or choose the short display again.
function D.back()
 if D.essential() then D.leave() else D.set("essential") end
end
-- End of a visit. Same effects as its first tab.
function D.leave()
 D.visit=nil
 if S.planner then S.planner.stop() end
 S.editSlot=nil;S.tab=1;S.resetList();S.listPage=1;S.message=nil
end
function D.opening()
 D.visit=nil
 -- Nobody chose the nine tabs over a window that did not exist yet. Each character sees it once.
 local state,moved=character(),false
 if state and not state.sanctuary then
  moved=state.display=="expert"
  state.sanctuary=true;state.display=nil
 end
 if D.essential() and not home[S.tab] then S.tab=1 end
 local saved=DeltaSimDB
 if saved and (saved.sanctuary=="tell" or moved) then
  saved.sanctuary="told"
  notice(T("display.notice"))
 end
end
-- Slash commands that lead to a short view end a visit. Those that open an expert
-- tab start one. A command that does not navigate leaves the screen as it is.
local short={sacs=1,sac=1,butin=1,banque=1,up=2,ameliorations=2,objectifs=2,objectif=2,combat=3,reglages=4,["réglages"]=4}
local expert={boss=true,bilan=true,tenue=true,modeles=true,profils=true,poids=true,weights=true,
 favoris=true,duos=true,enchants=true,fresh=true}
function D.route(cmd)
 if not D.essential() then return end
 if short[cmd] then
  D.visit=nil
  if not home[S.tab] then S.tab=1 end
  S.essential.navigate(short[cmd])
 elseif expert[cmd] then D.advanced() end
end
function D.command(cmd,arg)
 local mode=cmd=="essentiel" and "essential" or cmd=="expert" and "expert" or
  (arg=="essentiel" and "essential" or arg=="expert" and "expert" or nil)
 if cmd=="affichage" and arg~="" and not mode then notice(T("display.usage"));return end
 if mode then D.set(mode) end
 notice(T("display.now",T("display."..D.current())))
 if mode and not (S.frame and S.frame:IsShown()) then S.toggle() end
end

-- Named fights reuse the scenario presets of the Combat tab, so both stay in step.
-- Applying one changes the encounter only: length, target level and the armor of a
-- creature of that level (DeltaSimCreatures). Preparation is never touched here.
local X={list={{key="solo",preset=3},{key="dungeon",preset=2},{key="raid",preset=1},{key="custom"}}}
S.context=X
local aliases={solo="solo",donjon="dungeon",dungeon="dungeon",raid="raid"}
local debuffs={"sunder","exposeArmor","curseOfRecklessness","faerieFire","curseOfElements","giftOfArthas"}
local function preset(def) return def.preset and S.insights.presets[def.preset] end
-- Pure reading of the settings. Target levels are offsets from the player's level.
function X.describe(saved,sheet,level)
 local t=saved.target
 local follow=saved.followTarget
 local c={key="custom",duration=saved.duration,variation=saved.durationVariation,level=t.level,armor=t.armor,
  targets=t.count or 1,boss=t.boss,mob=t.mob,pause=t.pauseLen,follow=follow or nil,warnings={}}
 if not follow and not t.boss and not t.mob and not t.family and not t.count and not t.pauseLen then
  for _,def in ipairs(X.list) do
   local p=preset(def)
   if p and saved.duration==p[2] and saved.durationVariation==p[4] and t.level==(level or 60)+p[3]-60 then c.key=def.key end
  end
 end
 c.raidBuffs=sheet and sheet.buffs and next(sheet.buffs)~=nil or false
 c.raidDebuffs=false
 for _,k in ipairs(debuffs) do if t[k] then c.raidDebuffs=true end end
 -- A solo fight with raid support is still the player's choice. Say so.
 if c.key=="solo" then
  if c.raidBuffs then c.warnings[#c.warnings+1]=T("context.raidBuffs") end
  if c.raidDebuffs then c.warnings[#c.warnings+1]=T("context.raidDebuffs") end
 end
 return c
end
function X.current()
 if S.ep or not DeltaSimDB or not DeltaSimDB.target then return nil end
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
  if c.targets>1 then text=text.."   ·   "..T("context.targets",c.targets) end
  if c.follow then text=text.."   ·   "..T("context.follow") end
 end
 return text
end
function X.tip(c)
 local lines={T("context."..c.key),T("context.target",c.level,c.armor),length(c)}
 if c.targets>1 then lines[#lines+1]=T("context.targets",c.targets) end
 if c.pause then lines[#lines+1]=T("context.pause",c.pause) end
 if c.follow then lines[#lines+1]=T("context.follow") end
 lines[#lines+1]=T(c.raidBuffs and "context.withBuffs" or "context.noBuffs")
 lines[#lines+1]=T(c.raidDebuffs and "context.withDebuffs" or "context.noDebuffs")
 for _,text in ipairs(c.warnings) do lines[#lines+1]=text end
 lines[#lines+1]=T("context.cycle")
 return table.concat(lines,"\n")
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
 return refusal and T("context.blockedTip")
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
 local level=X.write(DeltaSimDB,key)
 S.changed(T("context.applied",T("context."..key),level))
 return true,S.message
end
-- The same three fights for a comparison, without touching the settings.
function X.fight(name,fight)
 for _,def in ipairs(X.list) do
  local p=def.key==name and preset(def)
  if p then
   local t=fight.target
   local creature=DeltaSimCreatures and DeltaSimCreatures[p[3]]
   fight.duration,fight.durationVariation,t.level=p[2],p[4],p[3]
   if creature then t.armor=creature.armor end
   t.mob,t.family,t.boss,t.count,t.pauseLen,t.pauseAt,t.addStart,t.addEnd=nil,nil,nil,nil,nil,nil,nil,nil
  end
 end
end
function X.restore()
 if blocked() or not DeltaSimDB.customContext then return false end
 X.write(DeltaSimDB,"custom")
 S.changed(T("context.restored"))
 return true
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
 if arg=="perso" or arg=="personnalise" or arg=="personnalisé" then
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

-- How a difference is measured for this character right now. The third value is
-- set when the method cannot answer yet, with the reason to show.
function S.method()
 local level=S.live and S.live.level
 local method=S.ep and "score" or "simulation"
 local unit=S.ep and "EP" or "DPS"
 if level and level~=60 then return method,unit,{code="level",text=T("reason.level")} end
 return method,unit
end
