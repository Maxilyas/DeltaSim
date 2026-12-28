-- The real fights of the player beside the simulation. The meter mock follows Blizzard's DamageMeterDocumentation.lua:
-- session data is secret in combat, and a secret value fails on any use.
local S,M=DeltaSim,DeltaSimProfiles
local R=S.review
local class=DeltaSimClasses.active
local kind=token or "ROGUE"
local worn
if kind=="ROGUE" then worn=M.preset(3,true)
else
 local x=class.builds[1]
 worn={gear=M.copy(x.gear),ench=M.copy(x.ench),suffix={},code=x.code}
 function GetTalentInfo()return nil end
 C_Traits=nil;C_SpecializationInfo=nil
end
function GetInventoryItemID(unit,slot) return worn.gear[slot] end
function GetInventoryItemLink(unit,slot) if worn.gear[slot] then return mockItem(worn.gear[slot],worn.ench[slot]) end end
mockBags={[0]={}}
DeltaSimDB={duration=60,durationVariation=0,iterations=20,lootAuto=false}
if kind~="ROGUE" then DeltaSimDB.characters={["Mock-1"]={talentString=worn.code}} end

local secrets=setmetatable({},{__mode="k"})
local rawtype=type
local misuse=0
local function secret()
 local u=newproxy(true)
 local mt=getmetatable(u)
 local function fail() misuse=misuse+1;error("valeur protégée utilisée",2) end
 for _,k in ipairs({"__index","__newindex","__add","__sub","__mul","__div","__unm","__lt","__le","__concat","__call","__tostring"}) do mt[k]=fail end
 secrets[u]=true
 return u
end
-- A secret number still reports "number"; only issecretvalue tells them apart.
function type(v) if v~=nil and secrets[v] then return "number" end return rawtype(v) end
function issecretvalue(v) return v~=nil and secrets[v]==true end

local timers={}
C_Timer={After=function(delay,fn) timers[#timers+1]={at=mockTime+delay,fn=fn} end}
local function wait(seconds)
 mockTime=mockTime+seconds
 local due=timers;timers={}
 for _,t in ipairs(due) do if t.at<=mockTime then t.fn() else timers[#timers+1]=t end end
end
local meter={available=true,sessions={},calls=0,inCombat=0}
local function called() meter.calls=meter.calls+1;if mockCombat then meter.inCombat=meter.inCombat+1 end end
Enum.DamageMeterType={DamageDone=0,Dps=1,HealingDone=2,Hps=3,Absorbs=4,Interrupts=5,Dispels=6,DamageTaken=7}
local function find(id)
 for _,s in ipairs(meter.sessions) do if not secrets[s] and not secrets[s.id] and s.id==id then return s end end
 error("session inconnue")
end
C_DamageMeter={
 IsDamageMeterAvailable=function() called();return meter.available,meter.available and "" or "Désactivé" end,
 GetAvailableCombatSessions=function()
  called()
  local out={}
  for _,s in ipairs(meter.sessions) do out[#out+1]=secrets[s] and s or {sessionID=s.id,name=s.name,durationSeconds=s.listed} end
  return out
 end,
 GetCombatSessionFromID=function(id,kind)
  called();assert(kind==0 or kind==2)
  if mockCombat then return secret() end
  local s=find(id)
  return {combatSources=s.sources,maxAmount=0,totalAmount=0,durationSeconds=s.duration}
 end,
 GetCombatSessionSourceFromID=function(id,kind,guid,creature)
  called();assert((kind==0 or kind==2) and guid~=nil)
  if mockCombat then return secret() end
  for _,src in ipairs(find(id).sources) do
   if not secrets[src] and src.guid==guid then return {combatSpells=src.spells,maxAmount=0,totalAmount=src.totalAmount} end
  end
  error("source inconnue")
 end,
}
local function session(id,duration,total,spells,listed)
 local me={guid="Mock-1",sourceGUID="Mock-1",name="Moi",classFilename=kind,totalAmount=total,amountPerSecond=0,isLocalPlayer=true,spells=spells or {}}
 local other={guid="Player-77-0BADF00D",sourceGUID="Player-77-0BADF00D",name="Coéquipière",classFilename="MAGE",totalAmount=987654,amountPerSecond=4321,
  isLocalPlayer=false,spells={{spellID=10181,totalAmount=987654}}}
 local s={id=id,name="Rencontre "..id,duration=duration,listed=listed==nil and duration or listed or nil,sources={other,me}}
 meter.sessions[#meter.sessions+1]=s
 return s,me
end
local function serialize(v,out)
 out=out or {}
 if rawtype(v)=="table" then for k,x in pairs(v) do serialize(k,out);serialize(x,out) end
 else out[#out+1]=tostring(v) end
 return out
end
local T=S.texts
local function draw()
 if S.essential.page~=3 or not S.essential.real then SlashCmdList.DELTASIM("bilan");S.stop() end
 S.Draw();assert(S.essential.page==3 and S.essential.real and not S.lastDrawError,S.lastDrawError)
end
local function texts()
 local t={}
 for _,c in pairs(S.layout()) do if c.text then t[#t+1]=c.text end end
 return table.concat(t,"\n")
end

mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
if kind=="ROGUE" then d.talentString=DeltaSimPresets[3].code end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.DELTASIM("auto off");mockDrain()
SlashCmdList.DELTASIM("");mockFinish()
assert(S.live and not S.ep and S.state and not S.state.reviews)
draw()
assert(texts():find(T["real.title"],1,true) and texts():find(T["real.empty"],1,true) and seen(T["real.how3"]))

-- No meter at all, then a meter the client reports as unavailable: an explicit state, never a zero.
local api=C_DamageMeter
C_DamageMeter=nil
assert(not R.import(true) and R.error=="Compteur Blizzard indisponible.")
C_DamageMeter=api
meter.available=false
assert(not R.import(true) and R.error=="Compteur Blizzard indisponible.")
draw();assert(texts():find("indisponible",1,true))
meter.available=true
assert(not R.import(true) and R.error:find("Rien de toi dans la dernière session",1,true))
assert(#(S.state.reviews or {})==0)

-- A fight. Nothing is read from the meter until combat has ended.
local spells=kind=="ROGUE" and {{spellID=11294,totalAmount=30000},{spellID=6603,totalAmount=20000},{spellID=11294,totalAmount=5000},{spellID=11337,totalAmount=6500}}
 or kind=="HUNTER" and {{spellID=75,totalAmount=30000},{spellID=20904,totalAmount=20000},{spellID=75,totalAmount=5000},{spellID=25295,totalAmount=6500}}
 or kind=="WARRIOR" and {{spellID=21553,totalAmount=30000},{spellID=6603,totalAmount=20000},{spellID=21553,totalAmount=5000},{spellID=11585,totalAmount=6500}}
 or {{spellID=20424,totalAmount=30000},{spellID=6603,totalAmount=20000},{spellID=20424,totalAmount=5000},{spellID=1280349,totalAmount=6500}}
local before=meter.calls
mockCombat=true
mockEvent("PLAYER_REGEN_DISABLED")
mockEvent("ENCOUNTER_START",1084,"Onyxia",9,40)
mockEvent("UNIT_SPELLCAST_SUCCEEDED","player","Cast-1",spells[1].spellID)
mockEvent("UNIT_SPELLCAST_SUCCEEDED","player","Cast-2",spells[1].spellID)
mockEvent("UNIT_SPELLCAST_SUCCEEDED","party1","Cast-3",10181)
session(7,61.5,61500,spells)
assert(not R.import(true) and not R.import(false))
R.compare();assert(not S.busy)
wait(61.5)
assert(meter.calls==before and meter.inCombat==0 and #(S.state.reviews or {})==0)
mockEvent("ENCOUNTER_END",1084,"Onyxia",9,40,1)
mockCombat=false
mockEvent("PLAYER_REGEN_ENABLED")
assert(#(S.state.reviews or {})==0) -- the meter settles first
wait(.7)
local h=S.state.reviews
assert(#h==1 and meter.inCombat==0 and misuse==0)
local row=h[1]
assert(row.label=="Onyxia" and row.duration==61.5 and row.total==61500 and math.abs(row.dps-1000)<1e-9 and row.outcome==1 and not row.manual)
-- White hits have no spell of their own: 0 stands for them on both sides.
local second=spells[2].spellID==6603 and 0 or spells[2].spellID
assert(row.spells[spells[1].spellID]==35000 and row.spells[second]==20000 and not row.spells[6603] and row.spells[spells[4].spellID]==6500)
assert(row.casts[spells[1].spellID]==2 and not row.casts[10181])
assert(S.same(row.snapshot.sheet.gear,S.live.gear) and row.snapshot.target.level==d.target.level)
-- Only the player's own figures are kept: no name, GUID, spell or amount from anyone else.
local flat=table.concat(serialize(DeltaSimDB),"\n")
for _,needle in ipairs({"Coéquipière","Player-77","0BADF00D","987654","4321","10181","MAGE"}) do assert(not flat:find(needle,1,true),needle) end
assert(DeltaSimDB.characters["Mock-1"].reviews==h and not DeltaSimDB.reviews)
draw()
local screen=texts()
assert(screen:find("Onyxia",1,true) and screen:find("1 000",1,true) and screen:find(T["real.you"],1,true) and screen:find(T["real.ask"],1,true))
-- The techniques that were measured, in their order, with a dash where nothing was simulated yet.
assert(screen:find("569",1,true) and screen:find("325",1,true) and screen:find("–",1,true),screen)

-- The same session is never stored twice, by hand or after a second pull without new data.
assert(R.import(true)==row and #h==1)
-- Nor after the client forgets its identifiers (reload, meter reset) while the session is still listed.
mockEvent("DAMAGE_METER_RESET")
assert(R.import(true)==row and #h==1)
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");wait(30);mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");wait(.7);wait(2)
assert(#h==1)

-- Protected amounts after the next fight: the fight is reported as unreadable and the earlier
-- session is neither relabelled nor counted as the new one.
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");wait(40);mockCombat=false
local hidden,me=session(8,40,0)
me.totalAmount=secret();me.amountPerSecond=secret();me.spells={{spellID=secret(),totalAmount=secret()}}
mockEvent("PLAYER_REGEN_ENABLED");wait(.7);wait(2)
assert(#h==1 and h[1]==row and misuse==0)
assert(R.error and R.error:find("illisible",1,true),tostring(R.error))
draw();assert(texts():find("illisible",1,true))
-- By hand the previous readable session is shown, with the reason still on screen.
assert(R.import(true)==row and #h==1 and R.error and R.error:find("illisible",1,true))
-- A source whose GUID is hidden still resolves through UnitGUID.
local _,mine=session(9,50,25000,{{spellID=spells[1].spellID,totalAmount=25000}})
mine.sourceGUID=secret()
local third=R.import(true)
assert(third and #h==2 and h[1]==third and third.duration==50 and third.dps==500 and third.label=="Session Blizzard" and not third.snapshot and not R.error)
assert(third.spells[spells[1].spellID]==25000 and misuse==0)
-- A fully secret reply is refused without touching it.
local keep=C_DamageMeter.GetCombatSessionFromID
session(10,20,1000)
C_DamageMeter.GetCombatSessionFromID=function(id,kind) if id==10 then return secret() end return keep(id,kind) end
assert(R.import(true)==third and #h==2 and misuse==0 and R.error:find("illisible",1,true))
C_DamageMeter.GetCombatSessionFromID=keep
table.remove(meter.sessions);table.remove(meter.sessions,2)

-- An automatic import refuses a session whose length does not match the fight just fought.
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");wait(100);mockCombat=false
session(11,31,31000)
mockEvent("PLAYER_REGEN_ENABLED");wait(.7);wait(2)
assert(#h==2 and R.error:find("durée",1,true))
local byHand=R.import(true)
assert(byHand and #h==3 and byHand.duration==31 and not byHand.snapshot)

-- The option stops automatic reads; the meter reset forgets identifiers.
S.state.noReview=true
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");wait(45);mockCombat=false
session(12,45,90000)
local calls=meter.calls
mockEvent("PLAYER_REGEN_ENABLED");wait(.7);wait(2)
assert(#h==3 and meter.calls==calls)
S.state.noReview=nil
mockEvent("DAMAGE_METER_RESET")
meter.sessions={}
session(1,45,90000)
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");wait(45);mockCombat=false
mockEvent("PLAYER_REGEN_ENABLED");wait(.7)
assert(#h==4 and h[1].dps==2000 and h[1].label=="Session Blizzard" and h[1].snapshot)

-- Manual entry: validation, decimal comma, and only the ten latest rows are kept.
R.dps="abc";R.seconds="60";R.manual()
assert(#h==4 and R.error:find("DPS positif",1,true))
R.dps="500";R.seconds="5";R.manual();assert(#h==4)
R.dps="-3";R.seconds="60";R.manual();assert(#h==4)
R.dps="812,5";R.seconds="90";R.manual()
assert(#h==5 and h[1].manual and h[1].dps==812.5 and h[1].duration==90 and h[1].label=="Saisie manuelle" and not next(h[1].spells))
for j=1,8 do R.dps=tostring(100+j);R.seconds="60";R.manual() end
assert(#S.state.reviews==10 and S.state.reviews[1].dps==108 and S.state.reviews[10]~=row)
draw()

-- Simulate the measured fight: same duration, the gear worn at the pull, per-spell prediction.
h=S.state.reviews
local pick
for j,z in ipairs(h) do if z.snapshot and z.spells and next(z.spells) then pick=j end end
if not pick then
 -- The detailed row scrolled out of the ten kept; read the meter again.
 meter.sessions={};mockEvent("DAMAGE_METER_RESET")
 mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");wait(61.5);mockCombat=false
 session(2,61.5,61500,spells)
 mockEvent("PLAYER_REGEN_ENABLED");wait(.7)
 pick=1
end
R.choose(pick)
local r=h[pick]
assert(r.snapshot and r.duration==61.5)
mockCombat=true;R.compare();assert(not S.busy and not r.model);mockCombat=false
R.compare();assert(S.busy);draw();assert(texts():find(T["action.stop"],1,true));mockDrain(60000)
assert(not S.busy and r.model and r.model>0 and r.n==d.iterations and r.sd>=0 and r.reference=="Équipement au départ")
local matched=0
for id in pairs(r.spells) do if r.predicted[id] and r.predicted[id]>0 then matched=matched+1 end end
assert(matched>=2,matched)
draw()
screen=texts()
local whole=tostring(math.floor(r.model+.5)):reverse():gsub("(%d%d%d)","%1 "):reverse():gsub("^ ","")
assert(screen:find(T["real.model"],1,true) and screen:find(whole,1,true) and screen:find(T["real.again"],1,true))
local ratio=r.dps/r.model
-- Nobody knows what he had on him that day: played with nothing, then with his preparation, and both ends are told.
assert(not r.carried and r.bare and r.bare<r.model and screen:find(string.format(T["real.between"],math.floor(ratio*100+.5),math.floor(r.dps/r.bare*100+.5)),1,true) and screen:find(T["real.blind"]:sub(1,30),1,true),screen)
local bare=r.bare
r.bare=nil;draw();assert(texts():find(string.format(T[ratio>=1.05 and "real.above" or ratio>=.95 and "real.even" or "real.part"],math.floor(ratio*100+.5)),1,true),texts())
r.bare=bare;draw()
-- The duration of the simulation is the measured one, not the sheet's.
assert(d.duration==60)
-- Out-of-range durations are refused rather than clamped silently.
R.dps="300";R.seconds="1200";R.manual();R.compare();mockDrain(60000);assert(S.state.reviews[1].model)
table.insert(S.state.reviews,1,{at=1,dps=10,total=50,duration=5,label="Court",spells={}})
R.choose(1);R.compare()
assert(not S.busy and R.error:find("Durée hors simulation",1,true))

-- A hidden source or spell can coexist with a readable player total.
-- A pet may be listed on its own or already counted by the meter. Never add it twice.
local extras=session(81,50,40000,{{spellID=75,totalAmount=30000},secret(),{spellID=secret(),totalAmount=500}})
table.insert(extras.sources,1,secret())
if kind=="HUNTER" then
 table.insert(extras.sources,1,{isLocalPlayer=false,name="Familier isolé",totalAmount=10000,
  sourceGUID="Pet-111",spells={{spellID=17253,totalAmount=10000}}})
end
local imported=R.import(true)
assert(imported and imported.dps==800 and imported.spells[75]==30000 and not imported.spells[17253])
assert(misuse==0)
draw()
if kind=="HUNTER" then
 assert(texts():find("familier",1,true),texts())
 assert(not table.concat(serialize(DeltaSimDB),"\n"):find("Pet-111",1,true))
end
-- A session with a protected ID cannot safely be sorted against older sessions.
local bad=session(82,50,40000)
bad.id=secret()
local last=h[1]
assert(not R.import(false) and h[1]==last and R.error:find("illisible",1,true))
assert(R.import(true)==last and R.error:find("illisible",1,true))
assert(misuse==0)
table.remove(meter.sessions)
table.insert(meter.sessions,secret())
assert(not R.import(false) and h[1]==last and R.error:find("illisible",1,true))
assert(misuse==0)

-- Erase needs a confirmation and only clears this character's local rows.
draw()
press(T["real.clear"]);assert(R.confirm and #S.state.reviews>0)
press(T["real.sure"]);assert(#S.state.reviews==0 and not R.confirm)
draw();assert(texts():find(T["real.title"],1,true))
-- The same page goes back to the simulation, and the switch stops the reading.
press(T["real.after"]);assert(S.state.noReview);press(T["real.after"]);assert(not S.state.noReview)
press(T["fight.title"]);assert(not S.essential.real and seen(T["fight.from"]))
assert(meter.inCombat==0 and misuse==0)
type=rawtype
echo(kind,"Review: out of combat only, own data only, protected values, duplicates, mismatched length, manual entry, ten rows, simulation and erase OK")
