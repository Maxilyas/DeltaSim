-- The fight of the workshop: targets, reinforcements and a pause. `token` is set by tests/scenarios.py.
local S,M,E,db=DeltaSim,DeltaSimProfiles,DeltaSimEngine,DeltaSimCatalog
local X=S.encounter
local class=DeltaSimClasses.active
local kind=token or "ROGUE"
local N,seed=60,4242
local function run(i,target,options,duration)
 local b=M.preset(i,true,"Human")
 for k,v in pairs(options or {}) do b.options[k]=v end
 local t=M.copy(M.target)
 for k,v in pairs(target or {}) do t[k]=v end
 local p=M.build(b,{duration=duration or 180,durationVariation=0,target=t})
 assert(not p.error,p.error)
 return E.Run(p,N,seed)
end
local function dps(r,name) return r.abilities[name] and r.abilities[name].dps or 0 end
local function casts(r,name) return r.abilities[name] and r.abilities[name].casts or 0 end
local function same(a,b)
 if a.dps~=b.dps then return false end
 for k,v in pairs(a.abilities) do if not b.abilities[k] or b.abilities[k].dps~=v.dps then return false end end
 for k in pairs(b.abilities) do if not a.abilities[k] then return false end end
 return true
end
local builds=kind=="ROGUE" and {3,1} or kind=="HUNTER" and {1,3,7,9} or kind=="WARRIOR" and {1,3,5} or {1,3}
for _,i in ipairs(builds) do
 local one=run(i)
 -- Single target unchanged: one target, reinforcements that never arrive, an empty pause.
 assert(same(one,run(i,{count=1})))
 assert(same(one,run(i,{count=5,addStart=180})))
 assert(same(one,run(i,{count=5,addStart=40,addEnd=40})))
 assert(same(one,run(i,{pauseAt=60,pauseLen=0})))
 -- A pause removes direct attacks for its length; almost nothing is left when it spans the fight.
 local paused=run(i,{pauseAt=60,pauseLen=60})
 assert(paused.dps<one.dps*.85 and paused.dps>one.dps*.45,paused.dps/one.dps)
 local idle=run(i,{pauseAt=0,pauseLen=179})
 local own=0
 for name,a in pairs(idle.abilities) do
  local pet=class.petSkills and (name=="Pet Attack" or name=="Hawk") 
  if class.petSkills then for _,skill in pairs(class.petSkills) do if skill.name==name then pet=true end end end
  if not pet then own=own+a.dps end
 end
 assert(own<one.dps*.06,own.." / "..one.dps)
 -- More targets never lowers the result, and the count is capped at eight.
 local two,eight=run(i,{count=2}),run(i,{count=8})
 assert(two.dps>=one.dps*.985 and eight.dps>=two.dps*.985)
 assert(same(eight,run(i,{count=20})))
end
assert(E.Targets(nil,0)==1 and E.Targets({count=3},10)==3 and E.Targets({count=3,addStart=20},10)==1)
assert(E.Targets({count=3,addStart=20,addEnd=30},30)==1 and E.Targets({count=12},0)==8)
assert(E.ReturnAt({pauseAt=10,pauseLen=5},12)==15 and not E.ReturnAt({pauseAt=10,pauseLen=5},15) and not E.ReturnAt({},3))

if kind=="ROGUE" then
 local one,two,eight=run(3),run(3,{count=2}),run(3,{count=8})
 -- Blade Flurry copies melee hits onto exactly one more target.
 assert(dps(one,"Blade Flurry")==0 and dps(two,"Blade Flurry")>100)
 -- The other targets have rolls of their own: nothing changes for the main one, to the last digit.
 local function same(a,b) return a>0 and math.abs(a-b)<1e-9*a end
 assert(same(dps(two,"Blade Flurry"),dps(eight,"Blade Flurry")))
 assert(same(dps(two,"Sinister Strike"),dps(one,"Sinister Strike")) and same(dps(two,"Main Hand"),dps(one,"Main Hand")))
 -- Windfury strikes are copied; Death Mark's store still ignores them (single target is unchanged above).
 local plain=M.preset(3,true,"Human");plain.buffs.windfuryTotem=nil
 local t=M.copy(M.target);t.count=2
 local without=E.Run(M.build(plain,{duration=180,durationVariation=0,target=t}),N,seed)
 local melee=0
 for _,name in ipairs({"Main Hand","Off Hand","Sinister Strike","Eviscerate","Shank","Windfury Totem"}) do melee=melee+dps(two,name) end
 assert(dps(two,"Blade Flurry")/melee>.14 and dps(two,"Blade Flurry")/melee<.22)
 assert(dps(two,"Blade Flurry")>dps(without,"Blade Flurry")*1.05)
 -- The breath of Dragonbreath Chili reaches every target, a poison only the main one.
 assert(dps(eight,"Dragonbreath Chili")>dps(one,"Dragonbreath Chili")*5)
 assert(same(dps(eight,"Instant Poison"),dps(two,"Instant Poison")) and same(dps(eight,"Deadly Poison"),dps(two,"Deadly Poison")))
 -- A build without the talent gains nothing from a second target beyond area consumables.
 local muti,both=run(1),run(1,{count=2})
 -- What the breath does to the second target is the whole difference.
 assert(not both.abilities["Blade Flurry"] and math.abs(both.dps-muti.dps-(dps(both,"Dragonbreath Chili")-dps(muti,"Dragonbreath Chili")))<1e-6)
 -- Reinforcements present during the opening window only: part of the full-time gain.
 local early=run(3,{count=2,addStart=0,addEnd=20})
 assert(dps(early,"Blade Flurry")>0 and dps(early,"Blade Flurry")<dps(two,"Blade Flurry")*.75)
 assert(dps(run(3,{count=2,addStart=30,addEnd=100}),"Blade Flurry")==0)
elseif kind=="HUNTER" then
 local one,two,three,four,eight=run(1),run(1,{count=2}),run(1,{count=3}),run(1,{count=4}),run(1,{count=8})
 -- Multi-Shot from two targets, three at most per cast.
 assert(casts(one,"Multi-Shot")==0 and casts(two,"Multi-Shot")>3)
 local m=eight.abilities["Multi-Shot"]
 local shots=(m.hits+m.crits+m.miss)/m.casts
 assert(shots>2.9 and shots<=3.0001,shots)
 local m2=two.abilities["Multi-Shot"]
 assert(math.abs((m2.hits+m2.crits+m2.miss)/m2.casts-2)<1e-9)
 -- Serpent Sting on up to three targets, Volley from four at range.
 local sting=function(r) return casts(r,"Serpent Sting")+casts(r,"Serpent Sting (R4)") end
 -- At low mana the extra stings are the first to go, so only the direction and the cap are checked.
 assert(sting(three)>sting(one)*1.1 and sting(eight)<=sting(three)*1.25,sting(one).." "..sting(three).." "..sting(eight))
 assert(casts(three,"Volley")==0 and casts(four,"Volley")>0)
 assert(dps(eight,"Volley")>dps(four,"Volley")*1.8)
 -- Options switch both off.
 local off=run(1,{count=8},{noMulti=true,noVolley=true})
 assert(casts(off,"Multi-Shot")==0 and casts(off,"Volley")==0)
 -- Reinforcements for thirty seconds: a few Multi-Shots, no more.
 local wave=run(1,{count=3,addStart=60,addEnd=90})
 assert(casts(wave,"Multi-Shot")>0 and casts(wave,"Multi-Shot")<=7 and wave.dps<three.dps)
 -- In melee: Explosive Trap replaces Immolation Trap from two targets, Volley only from five.
 local melee,pair,five=run(7),run(7,{count=2}),run(7,{count=5})
 assert(casts(melee,"Explosive Trap")==0 and casts(melee,"Immolation Trap")>0)
 assert(dps(pair,"Explosive Trap")>15 and casts(pair,"Immolation Trap")<casts(melee,"Immolation Trap"))
 assert(casts(run(7,{count=4}),"Volley")==0 and casts(five,"Volley")>0)
 assert(dps(five,"Explosive Trap")>dps(pair,"Explosive Trap")*2.2)
 assert(casts(run(7,{count=5},{noTrap=true,noVolley=true}),"Explosive Trap")==0)
 -- The totem's strike is a special attack: it cannot glance.
 local wf=melee.abilities["Windfury"]
 assert(wf and wf.glance==0 and wf.crits>0)
 -- The pet and periodic damage continue through a pause.
 local idle=run(3,{pauseAt=0,pauseLen=179})
 assert(dps(idle,"Pet Attack")>dps(run(3),"Pet Attack")*.9 and casts(idle,"Auto Shot")<=2)
elseif kind=="WARRIOR" then
 local one,two,four,five,eight=run(3),run(3,{count=2}),run(3,{count=4}),run(3,{count=5}),run(3,{count=8})
 local function hits(r,name) local a=r.abilities[name];return (a.hits+a.crits+a.miss+a.dodge)/a.casts end
 -- Whirlwind strikes four targets at most with each hand.
 assert(math.abs(hits(one,"Whirlwind")-2)<1e-9 and math.abs(hits(two,"Whirlwind")-4)<1e-9 and math.abs(hits(four,"Whirlwind")-8)<1e-9 and math.abs(hits(eight,"Whirlwind")-8)<1e-9)
 -- Cleave takes the place of Heroic Strike from two targets, and hits two.
 assert(casts(one,"Cleave")==0 and casts(one,"Heroic Strike")>10 and casts(two,"Heroic Strike")==0 and math.abs(hits(eight,"Cleave")-2)<1e-9)
 -- Nothing he has reaches a fifth target but the breath of the Chili, which he has not drunk here.
 assert(casts(five,"Dragonbreath Chili")==0 and same(five,eight))
 -- Arms: Sweeping Strikes needs a second target, and hits it alone.
 local arms,pair,crowd=run(1),run(1,{count=2}),run(1,{count=8})
 assert(casts(arms,"Sweeping Strikes")==0 and dps(pair,"Sweeping Strikes")>50 and dps(crowd,"Sweeping Strikes")<dps(pair,"Sweeping Strikes")*1.2)
 -- Reinforcements for thirty seconds: part of the gain.
 local wave=run(3,{count=4,addStart=60,addEnd=90})
 assert(wave.dps>one.dps*1.01 and wave.dps-one.dps<(four.dps-one.dps)*.4)
 -- Bleeding goes on through a pause.
 local still=run(1,{pauseAt=60,pauseLen=60})
 assert(still.abilities["Deep Wounds"].ticks>0 and casts(still,"Main Hand")<casts(arms,"Main Hand")*.75)
else
 local one,two,four,five,eight=run(3),run(3,{count=2}),run(3,{count=4}),run(3,{count=5}),run(3,{count=8})
 -- Consecration: full pulses on four targets, a small one beyond.
 local c=function(r) return dps(r,"Consecration") end
 assert(c(two)>c(one)*1.7 and c(four)>c(one)*3.3)
 assert(c(five)-c(four)<(c(four)-c(one))/3*.5 and c(eight)>c(five))
 assert(dps(eight,"Holy Shock")<dps(one,"Holy Shock")*1.1 and dps(eight,"Main Hand")<dps(one,"Main Hand")*1.1)
 -- The rotation of Vindicte does not change with the number of targets.
 local plain,many=run(1),run(1,{count=4})
 assert(math.abs(casts(many,"Consecration")-casts(plain,"Consecration"))<1.5)
 assert(casts(run(1,{count=4},{noConsecration=true}),"Consecration")==0)
 local wave=run(3,{count=4,addStart=60,addEnd=90})
 assert(c(wave)>c(one) and c(wave)<c(four)*.6)
end

-- The room: known fights, dials, thresholds and the /dsim boss shortcut.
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
DeltaSimDB={duration=180,durationVariation=5,iterations=20,lootAuto=false}
if kind~="ROGUE" then DeltaSimDB.characters={["Mock-1"]={talentString=worn.code}} end
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
if kind=="ROGUE" then d.talentString=DeltaSimPresets[3].code end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.DELTASIM("auto off");mockDrain()
SlashCmdList.DELTASIM("boss");mockFinish()
local W,T=S.workshop,S.texts
assert(W.open() and W.room=="target" and S.frame:IsShown() and not S.lastDrawError,S.lastDrawError)
assert(seen(T["target.fight"]) and seen(T["target.play"]) and seen(T["target.caps"]) and not seen(T["target.alone"]))
-- The rare settings wait behind one button, which tells them when they are used.
press(T["target.more"]);assert(seen(T["target.alone"]) and seen(T["target.less"]))
press(T["target.less"]);assert(not seen(T["target.alone"]) and seen(T["target.more"]))
local t=d.target
-- Clamps: one to eight targets, windows inside the fight, pause shorter than the fight.
t.count=12;t.addStart=500;t.addEnd=2;t.pauseLen=999;t.pauseAt=999
X.normalize(d)
assert(t.count==8 and t.addStart==d.duration-1 and t.addEnd==d.duration and t.pauseLen==d.duration-1 and t.pauseAt==1)
t.count=1;t.pauseLen=0;X.normalize(d)
assert(not t.count and not t.addStart and not t.addEnd and not t.pauseAt and not t.pauseLen)
t.count=2.7;t.addStart=-4;X.normalize(d)
assert(t.count==2 and t.addStart==0 and not t.addEnd)
S.changed();S.Draw()
-- A known fight sets level, armor, duration and target count from the catalog rows.
press(X.presets[2][2]);S.stop()
local boss=DeltaSimSources.bosses[10184]
assert(t.boss==10184 and t.level==boss[2] and t.armor==boss[4] and d.duration==180 and d.durationVariation==0 and not t.count and not d.followTarget)
assert(X.label(t):find(boss[1],1,true) and X.label(t):find("1 cible",1,true))
press(X.presets[4][2]);S.stop()
assert(t.count==3 and d.duration==30 and seen(string.format(T["context.targets"],3)) and X.label(t):find("3 cibles",1,true) and not S.lastDrawError)
press(string.format(T["context.targets"],3));assert(seen(string.format(T["target.window"],0,30)));press(T["target.less"])
press(X.presets[1][2]);S.stop()
assert(not t.boss and t.level==63 and t.armor==3731 and not t.count)
-- A dial moves by one step, stops at its ends and never leaves the values of the engine.
local function dial(label,way)
 local at;for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn and c.tip==T["target."..label] and (not at or (way>0)==(c.x>at.x)) then at=c end end
 clickAt(at.x+5,at.y+5);S.stop();assert(not S.lastDrawError,S.lastDrawError)
end
press(T["target.more"])
for i=1,9 do dial("count",1) end;assert(t.count==8)
dial("adds",1);assert(t.addStart==5);dial("adds",-1);dial("adds",-1);assert(t.addStart==0)
dial("pause",1);assert(t.pauseLen==5 and t.pauseAt==87);dial("pause",-1);assert(not t.pauseLen)
for i=1,9 do dial("count",-1) end;assert(not t.count and not t.addStart)
press(T["target.less"])
for i=1,5 do dial("level",-1) end;assert(t.level==60);for i=1,5 do dial("level",1) end;assert(t.level==63)
for i=1,20 do dial("length",-1) end;assert(d.duration==10);for i=1,20 do dial("length",1) end;assert(d.duration==1200)
for i=1,20 do dial("armor",-1) end;assert(t.armor==0 and d.manualArmor==0)
press(X.presets[1][2]);S.stop();assert(d.duration==180 and t.armor==3731)
-- Thresholds follow the white table of the built profile.
local p=M.build(S.sheet,d)
local caps=X.caps(p)
assert(#caps==4)
for _,row in ipairs(caps) do assert(type(row[1])=="string" and row[2]>=0 and row[2]<=100) end
if kind=="ROGUE" then assert(math.abs(caps[1][2]-E.SpecialMiss(p,"mh"))<1e-9) end
local level=t.level
t.level=60;S.changed()
local easy=X.caps(M.build(S.sheet,d))
assert(easy[1][2]<=caps[1][2] and easy[4][2]<=caps[4][2])
t.level=level
-- The target count is part of every cached comparison.
t.count=4;t.addStart=20;t.addEnd=90;t.pauseAt=100;t.pauseLen=15;X.normalize(d);S.changed();S.Draw()
assert(not S.lastDrawError,S.lastDrawError)
local inputs=S.auto.inputs()
assert(inputs.target.count==4 and inputs.target.addEnd==90 and inputs.target.pauseLen==15)
S.stop();S.simulate(false,true);mockFinish()
local many=S.results.dps
t.count=nil;t.pauseLen=nil;X.normalize(d);S.changed()
assert(not S.same(inputs,S.auto.inputs()))
S.simulate(false,true);mockFinish()
assert(S.results.dps~=many and not S.lastDrawError)
echo(kind,"Encounter: single target unchanged, per-spell target limits, reinforcement windows, pause, clamps, scenarios and thresholds OK")
