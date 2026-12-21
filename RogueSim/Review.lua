-- Only the player's completed damage session is read. No CLEU, group history or network calls.
local S,M=RogueSim,RogueSimProfiles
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
 return {sheet=b,target=M.copy(RogueSimDB.target)}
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
local aliases={["Seal of Command"]=20424,["Seal of Righteousness"]=25713,["Judgement of Righteousness"]=20286,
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
 local d={duration=r.duration,durationVariation=0,target=M.copy(snap.target),rates=M.copy(RogueSimDB.rates)}
 S.encounter.normalize(d)
 local p=M.build(snap.sheet,d)
 if p.error or S.live.level~=60 or snap.sheet.needsTalents then R.error=p.error or "Vérifie le niveau et les talents.";return end
 R.error=nil
 local n=RogueSimDB.iterations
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
   if S.tab==9 and S.frame and S.frame:IsShown() then S.Draw() end
  end
  if C_Timer and C_Timer.After then C_Timer.After(.6,function()finish(true)end) else finish(false) end
 end
end)
local function spellName(id)
 local name=C_Spell and query(C_Spell.GetSpellName,id)
 return name or query(GetSpellInfo,id) or (id==0 and "Attaques" or "Sort #"..id)
end
function R.view(u)
 local txt,box,btn,art=u.txt,u.box,u.btn,u.art
 local teal,ink,muted,gold="54F2DC","F0F7FF","9CB2CA","B3A3FF"
 local h=history();local r=current()
 box(22,114,264,506,"0F1B2D");art("strip",22,114,264,43)
 u.title(37,124,224,"COMBATS RÉCENTS")
 u.check(33,166,242,"Après chaque combat",not S.state.noReview,function()
  S.state.noReview=not S.state.noReview;serial=serial+1;pending=nil
 end,"Stockage local des dix derniers bilans de ce personnage. Lecture du compteur uniquement hors combat.")
 for j,z in ipairs(h) do
  local y=201+(j-1)*32
  box(33,y,242,30,z==r and "103847" or "182941")
  txt(40,y,140,30,z.label,z==r and teal or ink,12)
  txt(183,y,83,30,fmt("%.0f DPS",z.dps),muted,12,"RIGHT")
  u.hit(33,y,242,30,function() R.choose(j);R.form=nil end,fmt("%.1f s   ·   %.0f dégâts",z.duration,z.total))
 end
 btn(33,529,242,33,"Lire le compteur Blizzard",function() R.form=nil;R.import(true) end,true,"Dernière session avec des dégâts du personnage.")
 btn(33,571,115,32,"Saisir",function() R.form=not R.form;R.error=nil;R.seconds=tostring(RogueSimDB.duration) end)
 btn(153,571,122,32,R.confirm and "Confirmer" or "Effacer",function()
  if not R.confirm then R.confirm=true;return end
  S.state.reviews={};R.row=nil;R.confirm=nil;R.error=nil;R.form=nil;prior={};pending=nil;serial=serial+1
 end,"Effacer les bilans locaux du personnage, sans toucher au compteur Blizzard.")
 box(298,114,712,506,"0F1B2D");art("meter",298,114,712,93)
 if R.form or not r then
  txt(321,131,655,34,"Ton combat et sa simulation",ink,22)
  txt(321,168,655,26,"Mesure personnelle   /   même durée   /   aucun envoi",teal,14)
  txt(321,228,650,27,"Importe ta dernière session ou saisis les résultats de ton compteur.",ink,15)
  txt(321,259,643,26,"La simulation reprend la préparation et la cible configurées dans DeltaSim.",muted,13)
  u.title(321,311,215,"DPS MESURÉ");u.title(557,311,211,"DURÉE EN SECONDES")
  u.input(321,343,210,"realDps",R.dps or "",function(t)R.dps=t end)
  u.input(557,343,201,"realTime",R.seconds or tostring(RogueSimDB.duration),function(t) R.seconds=t end)
  btn(781,342,205,33,"Enregistrer",function() R.seconds=R.seconds or tostring(RogueSimDB.duration);R.manual() end,"main")
  txt(321,406,655,26,"Les données protégées ne sont jamais interprétées comme zéro.",gold,13)
  txt(321,434,655,26,"La saisie manuelle compare uniquement le DPS global.",muted,13)
 else
  local ratio=r.model and r.model>0 and r.dps/r.model*100
  for j,v in ipairs({{"MESURÉ",fmt("%.1f",r.dps)},{"SIMULÉ",r.model and fmt("%.1f",r.model) or "—"},{"RAPPORT",ratio and fmt("%.1f %%",ratio) or "—"}}) do
   local x=320+(j-1)*227
   u.title(x,125,198,v[1]);txt(x,147,206,51,v[2],j==1 and teal or ink,26)
  end
  txt(320,218,662,28,fmt("%s   ·   %.1f s   ·   %s",r.label,r.duration,r.reference or (r.snapshot and "Équipement au départ" or "Équipement actuel")),ink,15)
  txt(320,248,666,25,r.scenario or "Préparation et cible de la fiche. À comparer à conditions similaires.",muted,13)
  local rows={}
  for id,total in pairs(r.spells) do rows[#rows+1]={id=id,dps=total/r.duration} end
  table.sort(rows,function(a,b)return a.dps>b.dps end)
  if #rows>0 then
   u.title(320,277,339,"TECHNIQUE");u.title(748,277,111,"MESURÉ");u.title(884,277,110,"SIMULÉ")
   for j=1,5 do
    local v=rows[(R.page-1)*5+j]
    if v then
     local y=305+34*(j-1)
     local ref=r.predicted and r.predicted[v.id]
     box(318,y,671,31,"182941");u.icon(321,y+2,27,nil,v.id)
     box(354,y+28,max(1,370*v.dps/rows[1].dps),2,teal)
     txt(357,y,368,27,spellName(v.id),ink,13)
     txt(731,y,89,29,fmt("%.1f",v.dps),teal,14,"RIGHT")
     txt(865,y,90,29,ref and fmt("%.1f",ref) or "—",ink,14,"RIGHT")
     u.hit(318,y,671,31,nil,"Les sources sont associées par identifiant de sort. Un tiret indique une source sans correspondance.",nil,nil,v.id)
    end
   end
   if #rows>5 then btn(320,480,38,25,"<",function() R.page=max(1,R.page-1) end);btn(363,480,38,25,">",function() R.page=min(math.ceil(#rows/5),R.page+1) end) end
  else
   txt(321,320,648,27,"Le détail par sort est indisponible pour ce combat.",muted,14)
  end
  if r.model then
   txt(420,479,563,27,fmt("%+.1f DPS   ·   %d simulations   ·   dispersion %.1f",r.dps-r.model,r.n,r.sd),muted,13,"RIGHT")
  end
  txt(320,514,664,26,r.warn or r.advice or "Vérifie les buffs, le temps de contact et les cibles avant de comparer.",gold,13)
  if S.class.key=="HUNTER" and r.source then
   txt(320,537,664,21,"Familier · le total du joueur est repris tel quel, sans ajouter les dégâts listés à part.",muted,12)
  end
  btn(759,558,228,40,S.busy and "Arrêter" or "Simuler ce combat",function() if S.busy then S.stop() else R.compare() end end,"main")
 end
 if R.error then txt(320,566,426,27,R.error,"FF948B",12);u.hit(320,566,426,27,nil,R.error) end
end
