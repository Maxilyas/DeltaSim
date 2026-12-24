"""A Rogue before level 60: the stored fights of WoWSims at levels 1 to 59, level 60 left to the last digit, any character without an error.

    python tests/low_rogue.py                      everything, half a minute
    python tests/low_rogue.py anyone sixty         only these

The fights come from a copy of the reference that accepts another level (tools/below60/reference.py, tests/low_rogue_refs.json). They are
played short here: what is checked is that the gaps are those of chance. That tool plays them as long as WoWSims did."""
import math,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools/below60'))
import reference

VM=[]
def machine():
    if not VM:VM.append(reference.machine());VM[0].execute(LUA,name='tests/low_rogue.py')
    return VM[0]
LUA=r'''
local M,E,D,G,L,C=DeltaSimProfiles,DeltaSimEngine,DeltaSimData,DeltaSimGrowth,lowCases,DeltaSimCharacter
-- What each technique costs in the list, by the name of its record: the energy that a fight has spent.
local PAID={["Sinister Strike"]=11294,["Backstab"]=11281,["Eviscerate"]=11300,["Hemorrhage"]=16511,["Mutilate"]=1241584,["Ghostly Strike"]=14278,["Garrote"]=11290,["Rupture"]=11275,
 ["Ambush"]=11269,["Death Mark"]=1325758,["Slice and Dice"]=6774,["Shank"]=1329549,["Expose Armor"]=11198,["Blade Flurry"]=13877}
function fight(b,d,n,seed)
 local p=M.build(b,d)
 if p.error then error(p.error) end
 return E.Run(p,n,seed),p
end
-- Any character that a level allows, in any fight: his damage and the share of his energy that he has spent.
function anyone(k,level,dressed)
 local seed=k*7919+13
 local function u() seed=seed*16807%2147483647;return seed/2147483647 end
 for _=1,5 do u() end
 local function pick(t) return t[math.floor(u()*#t)+1] end
 local function maybe(x) return u()<x end
 local arms={"Sword","Dagger","Mace","Axe","Fist"}
 local b=L.draw(k,level,{arms=pick(arms),off=maybe(.7) and pick(arms) or false,tree=pick({0,1,2,3}),poisons={mh=pick({"IP","DP"}),oh=pick({"IP","DP"})},effect=maybe(.3)})
 if not dressed then local mh,oh=b.gear[16],b.gear[17];b.gear={[16]=mh,[17]=oh};b.suffix={[16]=b.suffix[16],[17]=b.suffix[17]};b.ench={} end
 -- Early levels find few kinds of weapons: any that this level can hold.
 if not b.gear[16] then return end
 local o=b.options
 if maybe(.3) then o.stealth=true end
 if maybe(.2) then o.useSnD=maybe(.5) end
 if maybe(.2) then o.cooldowns=maybe(.5) end
 if maybe(.1) then o.ruptureMode=pick({1,2}) end
 if maybe(.1) then o.evisCP=pick({3,4,5}) end
 if maybe(.1) then o.expose=true end
 if maybe(.1) then o.prioSlice=true end
 if maybe(.1) then o.useVanishGarrote=false end
 if DeltaSimCatalog.items[b.gear[16]].wt=="Dagger" then
  if maybe(.2) then o.backstab=maybe(.5) end
  if o.stealth and maybe(.5) then o.ambush=true end
  if maybe(.1) then o.ambushVanish=true end
 end
 if maybe(.3) then
  b.unlearned={}
  for _,ladder in pairs(D.ranks) do for _,id in ipairs(ladder.ids) do if maybe(.15) then b.unlearned[id]=true end end end
 end
 if maybe(.2) then b.lack={[16]=pick({0,3,15,60}),[17]=pick({0,8,40})} end
 local enemy=math.max(1,level+pick({-2,0,0,1,2,3,5}))
 local d={duration=60,durationVariation=5,target={level=enemy,armor=G.creature(enemy),front=maybe(.6),count=maybe(.2) and 3 or 1},rates={}}
 local said=string.format("character %d, level %d against %d, %s, %s",k,level,enemy,C.TalentString(b.talents),d.target.front and "front" or "behind")
 local ok,r,p=pcall(fight,b,d,2,k)
 if not ok then error(said..": "..tostring(r),0) end
 assert(r.dps>0 and r.dps<1e5 and p.level==level,said..": "..tostring(r.dps))
 local costs,spent=E.Prepare(p).costs,0
 for name,id in pairs(PAID) do local a=r.abilities[name];if a then spent=spent+a.casts*(costs[id] or 0) end end
 return r.dps,spent/(100+10*r.duration),said
end
'''
def gaps():
    """The gaps are those of chance, for all of them and for each kind; every sheet has the statistics of the reference."""
    rows=reference.load();kinds={}
    for i,gap,chance,wrong,text in reference.compare((rows,.016,False)):
        row=rows[i][1];f=row['fight'];o=row.get('options',{})
        assert not wrong,('not the sheet of the reference',text,wrong)
        assert abs(gap)<1.5+4*chance,('far from the reference',text)
        for kind in ['all','levels %d to %d'%(max(1,row['at']//10*10),row['at']//10*10+9),'front' if f['front'] else 'behind']+['three targets']*(f['count']>1)+['two poisons a level' if row.get('poisons',{}).get('mh',{}).get('kind')=='DP' else 'one poison']*('poisons' in row)+[
                k for k in ('stealth','useSnD','backstab','cooldowns') if o.get(k)]+[k for k in ('lack','unlearned') if k in row]:
            kinds.setdefault(kind,[]).append((gap,chance))
    for kind,v in kinds.items():
        # Each gap counts by its own chance. The sum of their squares says it when some of them are not chance.
        weight=sum(c**-2 for _,c in v);mean=sum(g*c**-2 for g,c in v)/weight;away=mean*weight**.5
        square=sum((g/c)**2 for g,c in v)
        assert abs(mean)<.2 or abs(away)<4,(kind,'%.2f %%, %.1f times its chance'%(mean,away))
        assert square<len(v)+5*(2*len(v))**.5,(kind,'the gaps are wider than chance',square,len(v))
    g=kinds['all']
    print('%d fights of WoWSims at levels 1 to 59: %+.2f %% apart with the sign, each %.2f times its chance on average (0.80 for chance alone), sheets identical OK'%(len(g),sum(x for x,_ in g)/len(g),sum(abs(x)/c for x,c in g)/len(g)))
def sixty():
    """Level 60 with the fields of the others, empty, is the level 60 of always: the same fights to the last digit."""
    done=machine().execute(r'''
local M=DeltaSimProfiles
local n=0
for _,x in ipairs(DeltaSimPresets) do
 local function sheet()
  local b={race="Human",gear=M.copy(x.gear),ench=M.copy(x.ench or {}),suffix=M.copy(x.suffix or {}),talents=DeltaSimCharacter.ParseTalentString(x.code),options={backstab=x.backstab},buffs={},consumes={},stones={},
   poisons={mh={kind="IP",rank=6},oh={kind="DP",rank=4}}}
  return b
 end
 local plain,told=sheet(),sheet()
 told.at,told.lack,told.unlearned=60,{},{}
 local d={duration=90,durationVariation=5,target={level=63,armor=3731}}
 local e=M.copy(d);e.target.front=false
 local a,b=fight(plain,d,40,5),fight(told,e,40,5)
 for i=1,40 do assert(a.samples[i]==b.samples[i],x.name.." fight "..i) end
 n=n+1
end
return n''')
    assert done>=4
    print('Level 60: %d builds, the same fights to the last digit with the new fields at rest OK'%done)
def anyone():
    """Any talents, weapons, habits, missing ranks: no error at any level, and nobody stands still with five points or a full bar."""
    f=machine().globals().anyone;count=0;least=(9,'')
    for level in range(1,60):
        for k in range(12):
            got=f(level*100+k,level,level%4==0 and k<6)
            if got is None:continue
            count+=1;least=min(least,got[1:])
    assert count>600,count
    assert least[0]>.85,least
    print('%d characters at levels 1 to 59, no error; the laziest spends %d %% of his energy OK'%(count,100*least[0]))
def rules():
    """What changes with the level and with the place, one by one."""
    machine().execute(r'''
local M,E,D,G,L=DeltaSimProfiles,DeltaSimEngine,DeltaSimData,DeltaSimGrowth,lowCases
local function near(a,b,what) assert(math.abs(a-b)<1e-9,what..": "..tostring(a).." and not "..tostring(b)) end
local db=DeltaSimCatalog.items
db[990001]={name="Edge",kind=13,hand=2,wt="Sword",speed=2.5,low=50,high=150,stats={},ilvl=60,q=3,phase=1}
db[990003]={name="Knife",kind=13,hand=2,wt="Dagger",speed=1.6,low=30,high=70,stats={},ilvl=60,q=3,phase=1}
local function sheet(level,x)
 x=x or {}
 return {race="Human",at=level,gear={[16]=x.mh or 990001,[17]=x.oh~=false and (x.oh or 990003) or nil},ench={},suffix={},talents=x.talents or {},options=x.options or {},buffs={},consumes={},stones={},poisons=x.poisons or {},
  lack=x.lack,unlearned=x.unlearned,loose=true}
end
local function set(level,front,more) return {duration=20,durationVariation=0,target={level=level+(more or 0),armor=G.creature(level+(more or 0)),front=front},rates={}} end
local function prepared(level,x,front,more) local p=M.build(sheet(level,x),set(level,front,more));assert(not p.error,p.error);return E.Prepare(p),p end
-- The best rank that his level allows, never one of a book, never one that he has not bought.
for level=1,59 do
 local c=prepared(level)
 for name,rank in pairs({SinisterStrike=c.ssRank,Eviscerate=c.evisRank,Backstab=c.bsRank,Rupture=c.rupRank,Garrote=c.garroteRank,Ambush=c.ambushRank,ExposeArmor=c.exposeRank,SliceAndDice=c.sndRank,Shank=c.shankRank}) do
  local best=0
  for i,at in ipairs(D.ranks[name].lvl) do if at<=level and not (i==9) then best=i end end
  assert(rank==best,name.." at level "..level..": rank "..rank.." and not "..best)
 end
 near(c.armorConstant,400+85*level,"armor constant")
 assert(c.poised==(level>=18) and c.useVanishGarrote==(level>=22),"level "..level)
end
local c=prepared(38,{unlearned={[D.ranks.SinisterStrike.ids[7]]=true,[D.ranks.Shank.ids[1]]=true,[2098]=true,[6760]=true,[6761]=true,[6762]=true,[8623]=true}})
assert(c.ssRank==6 and c.shankRank==0 and c.evisRank==1,"what he has not bought")
-- One weapon, no poison before level 20, never a rank that this level cannot spread.
assert(not prepared(6,{oh=false}).dw)
local vials={mh={kind="IP",rank=6},oh={kind="DP",rank=4}}
local a=prepared(19,{poisons=vials});assert(not a.mhPoison and not a.ohPoison)
a=prepared(29,{poisons=vials});assert(a.mhPoison=="IP" and a.ipRank==2 and not a.ohPoison)
a=prepared(46,{poisons=vials});assert(a.ipRank==4 and a.dpRank==3)
-- In front: no Backstab, no Vanish, nothing that comes back in minutes, and a creature that parries.
local talents={BladeFlurry=1,AdrenalineRush=1,ColdBlood=1,PuncturingWounds=3}
local x={mh=990003,talents=talents,options={}}
a=prepared(45,x,true);assert(not a.backstab and not a.useVanishGarrote and not a.hasBF and not a.hasAR and not a.hasCB and a.front)
a=prepared(45,{mh=990003,talents=talents,options={cooldowns=true}},true);assert(a.hasBF and a.hasAR and a.hasCB)
a=prepared(45,x);assert(a.backstab and a.useVanishGarrote and a.hasBF and a.hasAR and a.hasCB)
local back,face=fight(sheet(45,x),set(45),400,3),fight(sheet(45,x),set(45,true),400,3)
assert(back.abilities.Backstab and not face.abilities.Backstab and face.abilities["Sinister Strike"])
local function avoided(r) local h=r.abilities["Main Hand"];return h.dodge/h.casts end
-- Five points in a hundred of parries more, and as many dodges as from behind.
assert(math.abs(avoided(face)-avoided(back)-.05)<.012,avoided(face).." "..avoided(back))
-- A creature that strikes back: he parries five blows in a hundred, one more for each point of Deflection. His next swing comes sooner,
-- the off hand does not wait for it.
local function struck(points,strikes)
 local s=set(45,true);s.target.strikes=strikes;s.duration,s.durationVariation=60,5
 local r,p=fight(sheet(45,{talents={Deflection=points}}),s,300,3)
 return r.abilities["Main Hand"].casts,r.abilities["Off Hand"].casts,E.Prepare(p).parries
end
local calm,left=struck(3,false)
local quick,same,chance=struck(3)
near(chance,.08,"what he parries")
assert(math.abs(quick/calm-1-.5*.08*.24*2.5)<.006 and math.abs(same/left-1)<.002,quick/calm.." "..same/left)
-- What a few weapons do depends on the side (items_weapons.go), four pieces of the Defias Leather do nothing in front (items_sets.go).
for id,x in pairs({[12791]={28,14},[286430]={42,84},[280207]={14,42}}) do
 for k=1,2 do local def=prepared(55,{mh=id,oh=false},k==2).procs[1].def;near(def.dot and def.dot.tick or def.max,x[k],"weapon "..id) end
end
local function leather(front)
 local b,n=sheet(24),4
 for id,i in pairs(db) do if i.set==161 and i.kind~=13 then for _,slot in ipairs(M.slots) do if n>0 and not b.gear[slot] and M.fits(i,slot) then b.gear[slot]=id;n=n-1;break end end end end
 assert(n==0)
 return #E.Prepare(M.build(b,set(24,front))).procs
end
assert(leather()==1 and leather(true)==0)
-- Points of skill that are missing count as those of the target: 0.1 % of misses each (target.go).
local function miss(lack) local _,p=prepared(30,{lack=lack});return E.SpecialMiss(p,"mh") end
near(miss({[16]=8})-miss(nil),.8,"eight points of skill")
-- What he plays: Slice and Dice from its second rank on with its talent, Eviscerate where Rupture would never bleed, one dagger without Mutilate.
local slice={ImprovedSliceAndDice=3}
assert(not prepared(41,{talents=slice}).useSnD and prepared(42,{talents=slice}).useSnD and not prepared(55).useSnD)
assert(prepared(28,{talents={SerratedBlades=3}}).ruptureMode==2 and prepared(28,{talents={SerratedBlades=3,BloodSplatter=2}}).ruptureMode==nil)
a=prepared(44,{mh=990001,oh=990003,talents={Mutilate=1}});assert(not a.known[1241584] and a.known[11294])
assert(prepared(44,{mh=990003,oh=990003,talents={Mutilate=1}}).known[1241584])
''')
    print('Ranks, poisons, the place and the habits, level by level OK')
# Procs a minute that WoWSims counted on characters who were levelling, with their margin (docs/evidence/EV-0022): spell, weapon, low, high.
COUNTED=[(1292573,9478,1.77,2.34),(13532,9639,1.64,2.44),(21919,17705,.74,1.21)]
def measured():
    """What was counted in the game below level 60 and that a fight of a Rogue can do again. No sheet counts a Rogue there."""
    got=machine().execute(r'''
local out={}
for _,id in ipairs({9478,9639,17705}) do
 local i=DeltaSimCatalog.items[id]
 local b={race="Undead",at=47,gear={[16]=id},ench={},suffix={},talents={},options={cooldowns=false},buffs={},consumes={},stones={},poisons={}}
 local r,p=fight(b,{duration=60,durationVariation=0,target={level=47,armor=DeltaSimGrowth.creature(47)},rates={}},400,9)
 local label=DeltaSimEngine.Prepare(p).procs[1].label
 local procs,hits=0,0
 for name,a in pairs(r.abilities) do
  if name==label then procs=procs+a.casts elseif name=="Main Hand" or name=="Sinister Strike" or name=="Eviscerate" or name:find("^Extra Attack") then hits=hits+a.hits+a.crits+a.glance;if name:find(label,1,true) then procs=procs+a.casts end end
 end
 out[#out+1]=60*procs/hits/i.speed
 local grave=r.abilities["Touch of the Grave"].casts
 assert(grave>2 and grave<=60/15,"one Touch of the Grave every 15 s at most: "..grave)
end
return out''')
    for (spell,item,low,high),rate in zip(COUNTED,got.values()):assert low<rate<high,(item,rate,low,high)
    print('Counted while levelling: three weapons at %s a minute, one Touch of the Grave in 15 s OK'%', '.join('%.2f'%x for x in got.values()))
if __name__=='__main__':
    for name in [a for a in sys.argv[1:] if a in globals()] or ['rules','measured','sixty','anyone','gaps']:globals()[name]()
    print('A Rogue at any level OK')
