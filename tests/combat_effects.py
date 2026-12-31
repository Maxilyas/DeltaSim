"""Exercise every compatible effect entry and consumable, plus negative and deterministic cases."""
import modules
for token in ("HUNTER","PALADIN"):
    vm=modules.load(token)
    vm.execute("""
local M,I,db,E=DeltaSimProfiles,DeltaSimItems,DeltaSimCatalog,DeltaSimEngine
local hunter=token=="HUNTER"
-- Toofbreaker hits twice as hard a creature that faces him, whatever the class that holds it (items_weapons.go).
if not hunter then
 local function toof(front)
  local p=M.build(M.preset(1,false,"Human"),{duration=20,durationVariation=0});p.target.front=front;p.equipment[16],p.equipment[17]=286430,nil
  for _,q in ipairs(E.Prepare(p).procs) do if q.name=="Toofbreak" then return q.def.min,q.def.max end end
 end
 local a,b=toof();local c,d=toof(true);assert(a==42 and b==42 and c==84 and d==84 and toof()==42,tostring(c))
end
-- Gift of Arthas is a target bonus on direct physical hits. It follows
-- attacker multipliers but still inherits armor and the outcome of the roll.
-- One attack of ManaEngine.lua by itself, on a target whose armor leaves three quarters, with a class multiplier
-- of 1.25 and `flat` damage a hit. extra=200 is a critical strike, -200 never one.
local class=DeltaSimClasses.active.combat
local own_fight=class.fight
local function strike(mode,school,extra,gift,flat,seed)
 local p=M.build(M.preset(1,false,"Human"),{duration=1,durationVariation=0})
 p.target={level=63,armor=5500/3,giftOfArthas=gift}
 p.stats={phys=flat};p.hit,p.rangedHit,p.spellHit,p.expertise=100,100,100,100
 p.crit,p.spellCrit,p.armorPen,p.oh,p.bomb,p.potion=0,0,0,nil,nil,nil
 local log={}
 local c={profile=p,procs={},uses={},effects={},rng=E.Streams(seed or 11),
  record=function(name) local r=log[name] or {name=name,dmg=0,casts=0,hits=0,crits=0,miss=0,dodge=0,glance=0,ticks=0};log[name]=r;return r end}
 local hit
 class.fight=function(_,f,own,k)
  f.petCrit=0;own.scale=function() return 1.25 end
  hit=k.attack("Test",mode,school)
  return function() end
 end
 E.NewFight(c)()
 class.fight=own_fight
 return hit(100,extra),log.Test
end
local function near(a,b) assert(math.abs(a-b)<1e-9,a.." "..b) end
near(strike("special",nil,200,true,4),(104*1.25+8)*2*.75)
near(strike("special","Physical",-200,false,4),104*1.25*.75)
near(strike("petSkill",nil,200,true,4),108*2*.75)
near(strike("petSkill",nil,200,false,4),100*2*.75)
near(strike("tick","Physical",-200,true,4),100*1.25*.75)
near(strike("petSpell","Fire",-200,true,4),100)
local glanced=false
for seed=1,100 do
 local d,r=strike("pet",nil,0,true,4,seed*7919)
 if r.glance==1 then
  local base=strike("pet",nil,0,false,4,seed*7919)
  assert(math.abs(d/base-1.08)<1e-10)
  glanced=true;break
 end
end
assert(glanced)
local example=hunter and 7 or 1
local function run(b,t,n)
 local p=M.build(b,{duration=t or 40,durationVariation=0})
 assert(not p.error,p.error)
 local r=E.Run(p,n or 2,6845)
 assert(r.dps>0 and r.dps<10000)
 return r
end
-- Keep the measured summons explicitly partial even when the user has entered a number.
local function case(id,slot,seconds,rates)
 local b=M.preset(example,true,"Human")
 assert(M.equip(b,slot,id))
 local p=M.build(b,{duration=seconds or 45,durationVariation=0,rates=rates})
 assert(not p.error,p.error)
 return p
end
local function source(p,id)
 return E.Run(p,6,774).abilities[I.items[id].name]
end
local barov=case(14022,13)
assert(barov.partial[13] and not source(barov,14022))
barov=case(14022,13,hunter and 15 or 10,{summon14022=1200})
-- Twenty seconds of damage, cut by the end: the Hunter calls them after five seconds, the Paladin once he has walked there.
local called=source(barov,14022).dmg
assert(barov.partial[13] and (hunter and called==600 or not hunter and called>360 and called<410),called)
local fists=case(10760,10)
assert(not source(fists,10760))
fists.target.family=7
assert(source(fists,10760).dmg>0)
local eye=case(273840,13)
local ordinary=source(eye,273840)
eye.target.family=14
assert(math.abs(source(eye,273840).dmg-4*ordinary.dmg)<1e-8 and ordinary.dmg>0)
assert(source(case(274760,13),274760).dmg>0)
assert(E.Prepare(case(13503,13)).manaPotion==.2)
-- A damage over time that no blow opens lands by itself: it used to count for nothing.
for _,id in ipairs({12621,13361}) do
 if M.fits(db.items[id],16) then
  local log=E.Run(case(id,16,120),20,774).abilities[I.items[id].procs[1].label or I.items[id].name]
  assert(log and log.ticks>0 and log.dmg>0 and log.miss>0,id)
 end
end
-- A slow is on the target. The character keeps his own speed.
for _,e in ipairs(E.Prepare(case(12797,16)).effects) do assert(e~="Chilled") end
-- Jom Gabbar: ten stacks of 65 one after the other, all gone twenty seconds after the first.
do
 local with,without=case(23570,13,hunter and 40 or 30),case(23570,13,hunter and 40 or 30)
 without.equipment[13]=nil
 local a,b=E.Run(with,40,774).dps,E.Run(without,40,774).dps
 assert(a>b*1.03,a.." "..b)
end
if hunter then assert(source(case(2824,18),2824).dmg>0) end
local seen=0
for id,v in pairs(I.items) do
 local i=db.items[id]
 if i then
  local b=M.preset(example,true,"Human")
  for _,s in ipairs(M.slots) do
   if M.fits(i,s) and M.equip(b,s,id) then
    local ok,err=pcall(run,b)
    assert(ok,tostring(id).." "..tostring(err));seen=seen+1
    break
   end
  end
 end
end
local count=0
for id,v in pairs(db.consumes) do
 local b=M.preset(example,true,"Human")
 b.consumes[id]=true
 if v.kind==6 then b.stones[16]=id end
 local ok,err=pcall(run,b,32,1)
 assert(ok,tostring(id).." "..tostring(err));count=count+1
end
local b=M.preset(example,true,"Human")
assert(M.equip(b,13,10455))
local r=run(b,45,10)
assert(r.abilities["Chained Essence of Eranikus"].dps>0)
assert(r.dps==run(b,45,10).dps)
local p=M.build(b,{duration=45,durationVariation=0})
local partial={};E.Run(p,4,6845,nil,nil,partial)
local resumed=E.Run(p,10,6845,nil,nil,partial)
assert(resumed.dps==r.dps)
local y=0
p.yieldFrame=function() y=y+1 end
E.Run(p,1,1);assert(y>0)
local blank=M.preset(1,true,"Human")
blank.gear[hunter and 18 or 16]=nil
assert(M.build(blank).error)
b.talents={};b.options=hunter and {style="mm",pet="PetNone"} or {}
local plain=run(b)
if hunter then assert(not plain.abilities["Pet Attack"] and not plain.abilities["Sniper Shot"])
else assert(not plain.abilities["Seal of Command"] and plain.abilities["Seal of Righteousness"]) end
local c=M.preset(1,true,"Human")
local one=run(c,180,4)
c.consumes[13444]=true
local two=run(c,180,4)
assert(one.dps~=two.dps)
local boosted=M.build(c)
c.buffs.greaterBlessingOfWisdom=true;c.buffs.manaSpringTotem=true
local withMana=M.build(c)
assert(withMana.mp5-boosted.mp5==65)
local many=0
for id,family in pairs(DeltaSimClasses.active.families or {}) do
 local v=M.preset(3,true,"Human")
 v.options.pet=id;v.options.uptime=.5;v.options.cobra=true
 local withPet=run(v,90,3)
 assert(withPet.abilities["Pet Attack"] and withPet.abilities["Pet Attack"].casts>0)
 many=many+1
end
assert(many==(hunter and 19 or 0))
local big=M.preset(example,true,"Human")
for _,id in ipairs({12450,13452,13444,10646,12217,8956}) do big.consumes[id]=true end
big.stones[16]=3824
big.buffs.windfuryTotem=nil;big.buffs.flametongueTotem=true
if hunter then
 big.options.pet="Scorpid"
 big.options.multi=true
else
 assert(M.equip(big,16,17068) and M.equip(big,17,1168))
 big.talents={};big.options.seal="righteous"
end
local high=run(big,1200,1)
-- The oil burns five times in fifteen seconds and goes again at the next look.
local burnt=high.abilities["Oil of Immolation"].ticks
assert(burnt>370 and burnt<400 and high.abilities["Goblin Sapper Charge"].casts>=4)
assert(high.abilities["Flametongue Totem"] and high.abilities["Shadow Oil"])
local poor=M.preset(1,false,"Human")
local rich=M.build(poor)
poor.buffs.greaterBlessingOfKings=true
local withKings=M.build(poor)
assert(withKings.intellect>rich.intellect and withKings.mana>rich.mana)
local d=M.build(poor,{target={level=63,armor=3731,sunder=false},duration=60,durationVariation=0})
local noArmor=E.Run(d,60,101).dps
d.target.exposeArmor=true
assert(E.Run(d,60,101).dps>noArmor)
-- Some players have no weapon in the slot unused by their rotation.
if hunter then
 for i,x in ipairs(DeltaSimClasses.active.builds) do
  local cfg=M.preset(i,true,"Human")
  if x.style=="sv_melee" then
   cfg.gear[18]=nil;cfg.ench[18]=nil
  elseif x.style~="sv_weave" then
   cfg.gear[16]=nil;cfg.gear[17]=nil;cfg.ench[16]=nil;cfg.ench[17]=nil
  end
  for _,toggle in ipairs({true,false}) do
   for _,key in ipairs({"noAimed","noQuiver","noSting","noRapid","noTrap","noArcane","multi","intimidation"}) do cfg.options[key]=toggle end
   local r=run(cfg,600,4)
   if x.style=="sv_melee" then assert(not r.abilities["Auto Shot"]) end
   if toggle then assert(not r.abilities["Aimed Shot"] and not r.abilities["Immolation Trap"] and not r.abilities["Serpent Sting"]) end
  end
 end
else
 for i in ipairs(DeltaSimClasses.active.builds) do
  for _,mob in ipairs({1,2,8,0}) do
   for _,toggle in ipairs({true,false}) do
    for _,seal in ipairs({"righteous","command",false}) do
     local cfg=M.preset(i,true,"Human")
     cfg.options.seal=seal or nil
     for _,key in ipairs({"noHammer","noConsecration","noShock","noCrusader"}) do cfg.options[key]=toggle end
     local p=M.build(cfg,{target={level=63,armor=3731,mob=mob},duration=240,durationVariation=5})
     assert(not p.error,p.error)
     local r=E.Run(p,6,774)
     assert(r.dps>0)
     if toggle then assert(not r.abilities["Hammer of Wrath"] and not r.abilities["Consecration"] and not r.abilities["Holy Shock"]) end
     if seal=="righteous" then assert(not r.abilities["Seal of Command"]) end
     assert((r.abilities["Exorcism"]~=nil)==(mob==2 or mob==8))
    end
   end
  end
 end
end
-- Attack speed that comes or goes stretches what is left of a swing already begun: between two swings of a hand, the haste
-- added up is the speed of its weapon, wherever a trinket starts and stops.
do
 local index;for i,x in ipairs(DeltaSimClasses.active.builds) do if x.style==(hunter and "sv_melee" or "unsealed_wrath") and x.tier=="pre" then index=i end end
 local use=I.items[270226].onUse
 local stats,lasts=use.stats,use.dur
 use.stats,use.dur={speed=25},13.7 -- no other effect lasts as long
 local b=M.preset(index,true,"Human");b.gear[13],b.gear[14]=270226,nil
 b.options.noRapid=true
 local p=M.build(b,{duration=60,durationVariation=0})
 p.talents.deadlyAspects=nil
 local hands={["Main Hand"]={p.mh.speed},["Raptor Strike"]={p.mh.speed},["Off Hand"]={p.oh and p.oh.speed}}
 hands["Raptor Strike"]=hands["Main Hand"]
 local from,till,back
 local checked,crossed=0,0
 E.trace={at=function(t,key,when)
   if math.abs(when-t-13.7)<1e-9 and not from then from,till=t,when end
   if key=="engage" then back[#back+1]=when end -- the melee Hunter walks out for a sting: his swings wait
  end,
  attack=function(t,name) local h=hands[name];if h then h[#h+1]=t end end}
 for seed=1,20 do
  from,back=nil,{}
  for _,h in pairs(hands) do for i=2,#h do h[i]=nil end end
  E.Run(p,1,seed)
  assert(from,"the trinket was not used")
  for name,h in pairs({["Main Hand"]=hands["Main Hand"],["Off Hand"]=hands["Off Hand"]}) do
   for i=3,#h do
    local a,z=h[i-1],h[i]
    local fast=math.max(0,math.min(z,till)-math.max(a,from))
    local turned=(z-a+.25*fast)*p.hasteMult
    local away;for _,when in ipairs(back) do away=away or a<when and when<=z end
    if not away then
     assert(math.abs(turned-h[1])<1e-6,name.." "..turned.." "..h[1]);checked=checked+1
     if fast>0 and fast<z-a then crossed=crossed+1 end
    end
   end
  end
 end
 E.trace=nil;use.stats,use.dur=stats,lasts
 assert(checked>200 and crossed>=20,checked.." "..crossed)
end
print(token,seen,"effect items,",count,"consumables, resource, swing and seed tests passed")
""")
# An enchant against one kind of creature adds to each blow and to each spell, once, and to nothing against the others. The leggings that
# reward somebody who stands still give a caster fifteen more points of spell damage.
for token in ("ROGUE","WARRIOR","HUNTER","PALADIN","MAGE","WARLOCK","SHAMAN","SHAMAN.enhancement","DRUID.cat"):
    vm=modules.load(token)
    vm.execute("""
local M,db=DeltaSimProfiles,DeltaSimCatalog
local class=DeltaSimClasses.active;local builds=class.builds or DeltaSimPresets
local index;for j,x in ipairs(builds) do if not class.engines or class.engines[x.role]==class.engine then index=j break end end
local function stats(mob,ench,legs)
 local b=M.preset(index,false,({DRUID="Tauren",SHAMAN="Orc",HUNTER="Orc",WARLOCK="Orc"})[class.key] or "Human")
 for _,s in ipairs({16,17}) do b.ench[s]=b.gear[s] and ench or nil end
 if legs then b.gear[7],b.ench[7],b.suffix[7]=legs>0 and legs or nil,nil,nil end
 local p=M.build(b,{duration=60,durationVariation=0,rates={},target={level=63,armor=3731,mob=mob}});assert(not p.error,p.error)
 return p.stats.phys or 0,p.stats.sp or 0
end
for id,q in pairs({[249]={1,2},[853]={1,6},[854]={4,6}}) do
 for mob=0,8 do
  local phys,sp=stats(mob,id);local a,b=stats(mob,nil)
  local want=mob==q[1] and q[2] or 0
  assert(phys-a==want and sp-b==want,token.." "..id.." "..mob..": "..(phys-a).." "..(sp-b))
 end
 assert(DeltaSimEffectInfo.enchTips[id],"the enchant "..id.." says nothing")
end
if class.engine=="caster" then
 local _,with=stats(nil,nil,278970);local _,bare=stats(nil,nil,0)
 assert(DeltaSimEffectInfo.tips[278970] and with-bare==2*db.items[278970].stats.sp and with-bare==30,with.." "..bare)
end
""".replace("token",repr(token).replace("'",'"')))
print("Against one kind of creature, and standing still: nine engines OK")
# What is made of a hit on a creature above level 60, a copy, a burn or a bleed, loses the health that its level adds: 4365 of 4763 at level
# 63 (EV-0355). The same fight with and without that rule: nothing else moves.
MADE={"ROGUE":("Blade Flurry",dict(BladeFlurry=1),2),"WARRIOR":("Sweeping Strikes",dict(sweepingStrikes=1),2),"MAGE":("Ignite",dict(ignite=5),1),
 "WARLOCK":("Bane of Havoc",dict(baneOfHavoc=1),2),"HUNTER":("Lacerating Strikes",dict(laceratingStrikes=1),1)}
for token,(name,talents,count) in MADE.items():
    vm=modules.load(token)
    ratio,moved,seen=vm.eval("""function(name,count,talents)
 local M,E=DeltaSimProfiles,DeltaSimEngine
 local class=DeltaSimClasses.active;local builds=class.builds or DeltaSimPresets
 assert(E.Made(60)==1 and E.Made(1)==1 and E.Made(61)==4365/4496 and E.Made(62)==4365/4629 and E.Made(63)==4365/4763 and E.Made(70)==E.Made(63) and E.Made()==E.Made(63))
 local rule=E.Made
 local function play(j,free)
  E.Made=free and function() return 1 end or rule
  local b=M.preset(j,true,({WARLOCK="Orc",HUNTER="Orc"})[class.key] or "Human");b.loose=true
  for word,n in pairs(talents) do b.talents[word]=n end
  local target=M.copy(M.target);target.count=count>1 and count or nil
  local p=M.build(b,{duration=120,durationVariation=0,rates={},target=target})
  local r=not p.error and E.Run(p,20,4711);E.Made=rule
  return r
 end
 for j in ipairs(builds) do
  local ok,with=pcall(play,j)
  local a=ok and with and with.abilities[name]
  if a and a.dps>0 then
   local without=play(j,true);local moved=0
   for word,x in pairs(with.abilities) do if word~=name then moved=math.max(moved,math.abs(x.dps-without.abilities[word].dps)) end end
   return a.dps/without.abilities[name].dps,moved,j
  end
 end
end""")(name,count,vm.table_from(talents))
    # Pressing Sweeping Strikes is a blow of its own, that loses nothing.
    share=4365/4763;assert ratio and moved<1e-9 and (share<ratio<.95 if token=="WARRIOR" else abs(ratio-share)<1e-9),(token,name,ratio,moved,seen)
print("What is made of a hit loses the health that the level adds: five engines OK")
# A Judgement lands as a spell of its own, whatever the seal does then: what hears a harmful spell hears it, not the prism (EV-0094).
vm=modules.load("PALADIN")
vm.execute("""
local M,I,E=DeltaSimProfiles,DeltaSimItems,DeltaSimEngine
for id,hears in pairs({[9419]=true,[5028]=true,[278304]=false}) do
 local def=I.items[id].procs[1];local name=def.label or DeltaSimCatalog.items[id].name
 assert((def.judged or false)==hears,name)
 def.ppm,def.chance,def.icd=nil,1,0
 local function play(judged)
  def.judged=judged
  local b=M.preset(1,true,"Human");b.gear[13]=id
  local p=M.build(b,{duration=60,durationVariation=0,rates={}});p.equipment[13]=id
  local r=E.Run(p,5,99);local n,seen=0,0
  for word,a in pairs(r.abilities) do if word:find("^Judgement of") then n=n+a.casts end;if word==name then seen=a.casts end end
  return seen,n
 end
 local with,judged=play(true);local without=play(nil)
 assert(judged>0 and math.abs(with-without-judged)<1e-6,name.." "..with.." "..without.." "..judged)
end
-- What hears both blows and spells reads another mask: a Judgement is neither, and the tablet answers the blows of his weapon alone.
local def=I.items[260205].procs[1];def.ppm,def.chance,def.icd=nil,1,0
local function answers(hears)
 def.hears=hears
 local p=M.build(M.preset(1,true,"Human"),{duration=60,durationVariation=0,rates={}});p.equipment[13]=260205
 return E.Run(p,5,99).abilities[def.label or DeltaSimCatalog.items[260205].name].casts
end
local both,blows=answers("both"),answers({mhWhite=true,mhSpecial=true})
assert(both>0 and both==blows,both.." "..blows)
""")
print("A Judgement wakes what a harmful spell wakes OK")
