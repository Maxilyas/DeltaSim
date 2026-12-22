-- Only the player's completed damage session is read. No CLEU, group history or network calls.
local S,M=DeltaSim,DeltaSimProfiles
local R={page=1}
S.review=R
local min,max,fmt=math.min,math.max,string.format
local function safe(v)
 if issecretvalue and issecretvalue(v) then return nil end
 return v
end
local function number(v)
 v=safe(v)
 if type(v)=="number" and v>=0 and v<math.huge then return v end
end
local function query(fn,...)
 if type(fn)~="function" then return end
 local ok,v=pcall(fn,...)
 if ok then return safe(v) end
end
local function blocked()return InCombatLockdown() or UnitAffectingCombat("player") end
local function history()
 S.state.reviews=S.state.reviews or {}
 return S.state.reviews
end
local function store(row)
 local h=history()
 table.insert(h,1,row)
 while #h>10 do h[#h]=nil end
 R.page=1;R.row=row;R.error=nil;R.confirm=nil
end
local function current()
 return R.row or history()[1]
end
function R.choose(index)
 R.row=history()[index];R.error=nil;R.page=1;R.confirm=nil
end
local function copyBase()
 if not S.live or not S.state or not S.sheet or S.stale then return end
 local b=S.loot.baseline()
 if not S.live.fallback and next(S.live.talents or {}) and not S.same(S.live.talents,b.talents) then
  b.talents=M.copy(S.live.talents);b.options=M.copy(S.live.options or {});b.needsTalents=nil
 end
 b.name=nil;b.warnings=nil
 return {sheet=b,target=M.copy(DeltaSimDB.target)}
end
local pending,serial,prior,latest=nil,0,{},nil
local unreadable="Dernier combat illisible : données protégées ou absentes. Tu peux saisir ton DPS."
local function makeRow(total,duration,label,manual)
 if not total or not duration or duration<1 or duration>86400 or total<=0 then return end
 return {at=time(),dps=total/duration,total=total,duration=duration,label=label or "Combat",manual=manual,spells={}}
end
local function collect(source,details,seconds)
 if not source or not safe(source.isLocalPlayer) then return end
 local row=makeRow(number(source.totalAmount),seconds)
 if not row then return end
 for _,s in ipairs(safe(details and details.combatSpells) or {}) do
  if safe(s) then
   local id,total=number(s.spellID),number(s.totalAmount)
   if id==6603 then id=0 end
   if id and total and total>0 then row.spells[id]=(row.spells[id] or 0)+total end
  end
 end
 return row
end
local function fetch(id,seconds)
 local api=C_DamageMeter
 local kind=Enum and Enum.DamageMeterType and Enum.DamageMeterType.DamageDone or 0
 local session=query(api.GetCombatSessionFromID,id,kind)
 if not session then return end
 for _,src in ipairs(safe(session.combatSources) or {}) do
  if safe(src) and safe(src.isLocalPlayer) then
   local guid=safe(src.sourceGUID) or query(UnitGUID,"player")
   local details=guid and query(api.GetCombatSessionSourceFromID,id,kind,guid,number(src.sourceCreatureID))
   return collect(src,details,number(session.durationSeconds) or seconds)
  end
 end
end
local function readMeter(manual)
 local api=C_DamageMeter
 if not api or query(api.IsDamageMeterAvailable)==false then return nil,"Compteur Blizzard indisponible." end
 local sessions=query(api.GetAvailableCombatSessions)
 if not sessions then return nil,"Aucune session accessible hors combat." end
 local candidates,hidden={}
 for _,s in ipairs(sessions) do
  local id=safe(s) and number(s.sessionID)
  if id then
   candidates[#candidates+1]={id=id,seconds=number(s.durationSeconds)}
  else
   -- Unknown ordering. Never pair an older session with the latest pull automatically.
   if not manual then return nil,unreadable end
   hidden=unreadable
  end
 end
 table.sort(candidates,function(a,b)return a.id>b.id end)
 -- Saved rows keep their session signature, so a reload cannot store one twice.
 prior={}
 for _,old in ipairs(history()) do if old.source then prior[old.source]=old end end
 for _,entry in ipairs(candidates) do
  local id=entry.id
  local r=fetch(id,entry.seconds)
  if not r then
   -- An older session never stands in for a fight whose figures are protected or missing.
   if not manual then return nil,unreadable end
   hidden=unreadable
  else
   local signature=id.."/"..r.duration.."/"..r.total
   local known=prior[signature]
   if known then
    if manual then R.row=known;R.page=1;R.error=nil end
    return known,hidden
   end
   if not manual and latest and id<=latest then return nil,"Aucune nouvelle session terminée." end
   if not manual and pending and math.abs(pending.elapsed-r.duration)>max(6,r.duration*.2) then
    return nil,"La durée du compteur diffère du combat. Importe-le manuellement."
   end
   local ctx=not manual and pending
   r.label=ctx and ctx.boss or "Session Blizzard"
   r.snapshot=ctx and ctx.snapshot or nil
   r.casts=ctx and ctx.casts or nil
   r.outcome=ctx and ctx.outcome or nil
   r.boss=ctx and ctx.boss and true or nil
   r.source=signature
   latest=max(latest or 0,id)
   store(r)
   return r,hidden
  end
 end
 return nil,hidden or "Aucun dégât personnel lisible. Tu peux saisir ton DPS."
end
function R.import(manual)
 if not S.state or S.ep then return end
 if blocked() then R.error="Le compteur se lit hors combat uniquement.";return end
 local ok,r,msg=pcall(readMeter,manual)
 if not ok then R.error="Données protégées ou compteur incompatible.";return end
 if msg then R.error=msg end
 return r
end
function R.manual()
 local dps=tonumber((R.dps or ""):gsub(",","."):match("^[%d%.]+$") or "")
 local seconds=tonumber(R.seconds)
 if not dps or not seconds or dps<=0 or dps>1000000 or seconds<10 or seconds>1200 then
  R.error="Saisis un DPS positif et une durée de 10 à 1 200 s.";return
 end
 store(makeRow(dps*seconds,seconds,"Saisie manuelle",true))
 R.form=nil
end
-- White hits have no spell of their own: 0 stands for them on both sides.
local aliases={["Main Hand"]=0,["Off Hand"]=0,["Seal of Command"]=20424,["Seal of Righteousness"]=25713,["Judgement of Righteousness"]=20286,
 ["Holy Shock"]=25902,["Consecration"]=1280349,["Windfury"]=10610,["Blade Flurry"]=22482,["Volley"]=1279715}
local cooldowns={ROGUE={{13750,"Poussée d’adrénaline","AdrenalineRush"},{13877,"Déluge de lames","BladeFlurry"}},
 HUNTER={{3045,"Tir rapide"},{19574,"Courroux bestial","bestialWrath"}},PALADIN={{20216,"Faveur divine","divineFavor"}}}
local function advice(r,p)
 if not r.casts or not next(r.casts) then return end
 for _,v in ipairs(cooldowns[S.class.key] or {}) do
  if not r.casts[v[1]] and (not v[3] or p.talents[v[3]]) and r.duration>=30 then
   return "Aucune utilisation observée · "..v[2]..". Vérifie sa disponibilité."
  end
 end
end
function R.compare()
 if S.busy or blocked() then return end
 local r=current()
 if not r then R.error="Importe un combat ou saisis un DPS.";return end
 if r.duration<10 or r.duration>1200 then R.error="Durée hors simulation (10 à 1 200 s).";return end
 local snap=r.snapshot or copyBase()
 if not snap then R.error="Relis ton équipement.";return end
 local d={duration=r.duration,durationVariation=0,target=M.copy(snap.target),rates=M.copy(DeltaSimDB.rates)}
 S.encounter.normalize(d)
 local p=M.build(snap.sheet,d)
 if p.error or S.live.level~=60 or snap.sheet.needsTalents then R.error=p.error or "Vérifie le niveau et les talents.";return end
 R.error=nil
 local n=DeltaSimDB.iterations
 local icons=S.damageIcons(snap.sheet)
 S.runSeries({p},n,nil,nil,function(results)
  local z=results[1]
  r.model=z.dps;r.sd=z.stdev;r.n=n;r.predicted={}
  r.reference=r.snapshot and "Équipement au départ" or "Équipement actuel"
  r.scenario=S.encounter.label(p.target)
  r.warn=p.warnings[1] or snap.sheet.fallback and "Talents de secours" or nil
  for name,v in pairs(z.abilities) do
   local icon=icons(name)
   local id=aliases[name] or icon.spell
   if id and v.dps>0 then r.predicted[id]=(r.predicted[id] or 0)+v.dps end
  end
  r.advice=advice(r,p)
 end)
end
local frame=CreateFrame("Frame")
for _,e in ipairs({"PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED","ENCOUNTER_START","ENCOUNTER_END","UNIT_SPELLCAST_SUCCEEDED","DAMAGE_METER_RESET"}) do pcall(frame.RegisterEvent,frame,e) end
local boss
frame:SetScript("OnEvent",function(_,event,a,b,c,d,e)
 if event=="DAMAGE_METER_RESET" then latest=nil;return end
 if not S.state or S.state.noReview or S.ep then return end
 if event=="PLAYER_REGEN_DISABLED" then
  serial=serial+1
  pending={started=GetTime(),casts={},snapshot=copyBase(),boss=boss}
 elseif event=="ENCOUNTER_START" then
  boss=safe(b)
  if pending then pending.boss=boss end
 elseif event=="ENCOUNTER_END" then
  if pending then pending.outcome=number(e) end
  boss=nil
 elseif event=="UNIT_SPELLCAST_SUCCEEDED" then
  if pending and not pending.elapsed and safe(a)=="player" then
   local spell=number(c)
   if spell then pending.casts[spell]=(pending.casts[spell] or 0)+1 end
  end
 elseif event=="PLAYER_REGEN_ENABLED" and pending then
  pending.elapsed=GetTime()-pending.started
  local id=serial
  local function finish(retry)
   if serial~=id or not pending or blocked() or S.state.noReview then return end
   local r=R.import(false)
   if not r and retry and C_Timer and C_Timer.After then C_Timer.After(1.5,function()finish(false)end);return end
   pending=nil
   if S.frame and S.frame:IsShown() then S.Draw() end
  end
  if C_Timer and C_Timer.After then C_Timer.After(.6,function()finish(true)end) else finish(false) end
 end
end)
local function spellName(id)
 local name=C_Spell and query(C_Spell.GetSpellName,id)
 return name or query(GetSpellInfo,id) or (id==0 and "Attaques" or "Sort #"..id)
end
-- ---- the real fights, beside the simulated ones. Drawn on the combat page.
local LEFT=236
local function whole(v) return (tostring(math.floor(v+.5)):reverse():gsub("(%d%d%d)","%1 "):reverse():gsub("^ ","")) end
local function length(v) local s=math.floor(v+.5);return s<120 and s.." s" or math.floor(s/60).." min"..(s%60>0 and " "..s%60 or "") end
-- One line per technique of either side: what was measured, what the simulation expects.
local function techniques(r)
 local by,rows={},{}
 for id,total in pairs(r.spells or {}) do by[id]={id=id,real=total/r.duration} end
 for id,dps in pairs(r.predicted or {}) do by[id]=by[id] or {id=id};by[id].model=dps end
 for _,row in pairs(by) do row.top=max(row.real or 0,row.model or 0);rows[#rows+1]=row end
 table.sort(rows,function(a,b) if a.top~=b.top then return a.top>b.top end return a.id<b.id end)
 return rows
end
R.techniques=techniques
local function recent(ui,F,T,X,Y,h)
 F.well(ui,X,Y,LEFT,h)
 local function flip() S.state.noReview=not S.state.noReview or nil;serial=serial+1;pending=nil end
 F.text(ui,X+14,Y+8,LEFT-88,34,T("real.after"),F.ink,13,nil,2)
 F.switch(ui,X+LEFT-72,Y+6,not S.state.noReview,flip,T("real.afterTip"))
 ui.hit(X+8,Y+6,LEFT-84,38,flip,T("real.afterTip"))
 local list=history()
 local chosen=current()
 if #list==0 then F.text(ui,X+18,Y+60,LEFT-36,80,T("real.empty"),F.dim,13,"CENTER",4) end
 local room=math.floor((h-168)/34)
 for j=1,min(#list,room) do
  local z=list[j]
  local y=Y+48+(j-1)*34
  local on=z==chosen and not R.form
  if on then F.well(ui,X+8,y,LEFT-16,31,true) end
  F.text(ui,X+18,y,LEFT-100,31,F.fit(z.label or "",13,LEFT-102),on and F.gold or F.ink,13)
  F.text(ui,X+LEFT-84,y,66,31,whole(z.dps),F.ink,14,"RIGHT")
  ui.hit(X+8,y,LEFT-16,31,function() R.choose(j);R.form=nil end,(z.label or "").."\n"..T("real.line",whole(z.dps),length(z.duration)))
 end
 local y=Y+h-110
 F.button(ui,X+10,y,LEFT-20,32,T("real.read"),function() R.form=nil;R.import(true) end,"red",T("real.readTip"),14)
 F.button(ui,X+10,y+38,LEFT-20,28,T("real.type"),function() R.form=not R.form or nil;R.error=nil;R.seconds=tostring(DeltaSimDB.duration) end,"dark",T("real.typeTip"),13)
 F.button(ui,X+10,y+72,LEFT-20,28,T(R.confirm and "real.sure" or "real.clear"),function()
  if not R.confirm then R.confirm=true;return end
  S.state.reviews={};R.row=nil;R.confirm=nil;R.error=nil;R.form=nil;prior={};pending=nil;serial=serial+1
 end,"dark",T("real.clearTip"),13)
end
local function form(ui,F,T,X,Y,w,h)
 F.well(ui,X,Y,w,h)
 F.text(ui,X+20,Y+14,w-40,28,T("real.title"),F.gold,18)
 for j=1,3 do F.text(ui,X+20,Y+50+(j-1)*26,w-40,24,T("real.how"..j),F.dim,13) end
 F.text(ui,X+20,Y+150,200,22,T("real.dps"),F.ink,14)
 F.input(ui,X+20,Y+176,200,32,"realDps",R.dps or "",function(text) R.dps=text end,function(text) R.dps=text end)
 F.text(ui,X+236,Y+150,200,22,T("real.seconds"),F.ink,14)
 F.input(ui,X+236,Y+176,120,32,"realTime",R.seconds or tostring(DeltaSimDB.duration),function(text) R.seconds=text end,function(text) R.seconds=text end)
 F.button(ui,X+372,Y+176,140,32,T("real.save"),function() R.seconds=R.seconds or tostring(DeltaSimDB.duration);R.manual() end,"red",nil,14)
end
local function report(ui,F,T,r,X,Y,w,h)
 F.well(ui,X,Y,w,h)
 local ratio=r.model and r.model>0 and r.dps/r.model
 -- The sentence first, then the two numbers behind it.
 local text=ratio and T(ratio>=1.05 and "real.above" or ratio>=.95 and "real.even" or "real.part",math.floor(ratio*100+.5)) or T("real.ask")
 F.text(ui,X+20,Y+10,w-40,28,text,ratio and F.gold or F.ink,16)
 F.text(ui,X+20,Y+38,w-126,20,F.fit(T("real.where",r.label or "",length(r.duration),r.scenario or T("real.sheet")),12,w-126),F.dim,12)
 S.share.button(ui,X+w-94,Y+37,function() return S.share.fight(r) end)
 local top=max(r.dps,r.model or 0,1)
 local wide=w-250
 for j,v in ipairs({{T("real.you"),r.dps,"FFD94F"},{T("real.model"),r.model,"8FC7FF"}}) do
  local y=Y+66+(j-1)*26
  F.text(ui,X+20,y,120,22,v[1],F.ink,13)
  F.nine(ui,"skin4","bar",X+140,y+4,wide,14,{4,4},1)
  if v[2] then F.fill(ui,X+141,y+5,(wide-2)*v[2]/top,12,v[3]) end
  F.text(ui,X+w-100,y,80,22,v[2] and whole(v[2]) or "?",F.ink,15,"RIGHT")
 end
 local rows=techniques(r)
 local y=Y+130
 F.text(ui,X+20,y,w-220,20,T("real.by"),F.gold,14)
 F.text(ui,X+w-190,y,80,20,T("real.you"),F.dim,12,"RIGHT");F.text(ui,X+w-100,y,80,20,T("real.model"),F.dim,12,"RIGHT")
 y=y+24
 local shown=math.floor((h-240)/30)
 R.page=max(1,min(R.page or 1,max(1,#rows-shown+1)))
 for j=0,shown-1 do
  local v=rows[R.page+j]
  if not v then break end
  local at=y+j*30
  local limit=rows[1].top
  ui.icon(X+20,at+2,24,nil,v.id)
  F.text(ui,X+52,at,160,27,F.fit(spellName(v.id),13,158),F.ink,13)
  if v.real then F.fill(ui,X+216,at+5,max(1,(w-420)*v.real/limit),8,"FFD94F") end
  if v.model then F.fill(ui,X+216,at+15,max(1,(w-420)*v.model/limit),8,"8FC7FF",.8) end
  F.text(ui,X+w-190,at,80,27,v.real and whole(v.real) or "–",F.ink,14,"RIGHT")
  F.text(ui,X+w-100,at,80,27,v.model and whole(v.model) or "–",F.dim,14,"RIGHT")
  ui.hit(X+16,at,w-36,28,nil,T("real.match"),nil,nil,v.id)
 end
 if #rows==0 then F.text(ui,X+20,y+10,w-40,40,T("real.noDetail"),F.dim,13,nil,2) end
 F.scroll(ui,X+w-9,y,shown*30-4,R.page,shown,#rows,function(step) R.page=(R.page or 1)+step end)
 F.text(ui,X+20,Y+h-78,w-240,40,F.lay(r.warn or r.advice or T(S.class.key=="HUNTER" and r.source and "real.pet" or "real.check"),12,w-244,2),F.dim,12,nil,2)
 F.button(ui,X+w-206,Y+h-50,190,38,T(S.busy and "action.stop" or r.model and "real.again" or "real.compare"),function() if S.busy then S.stop() else R.compare() end end,S.busy and "dark" or "red",T("real.compareTip"),14)
end
function R.draw(ui,X,Y,w,h)
 local F,T=S.native,S.text
 local r=current()
 recent(ui,F,T,X,Y,h)
 local x,wide=X+LEFT+8,w-LEFT-8
 if R.form or not r then form(ui,F,T,x,Y,wide,h) else report(ui,F,T,r,x,Y,wide,h) end
 if R.error then F.text(ui,x+20,Y+h-34,wide-240,24,F.fit(R.error,12,wide-244),F.tone.down,12);ui.hit(x+20,Y+h-34,wide-240,24,nil,R.error) end
end
