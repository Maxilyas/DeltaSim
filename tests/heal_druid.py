"""The Druid who heals beside real ones: WoWSims heals nobody with his spells, so the raids of real Druids stand in its place. Each fight read by
tools/heal_raids.py is played again by the engine cast by cast: the same spells, ranks and people at the same instants, on
the sheet that DeltaSim makes of what he wore. What is compared is all that he healed, too much included, each of his spells, and his mana at the end.
What was read of these players stays in .ref/logs, out of the repository: without it, this suite checks what the last comparison said.

    python tests/heal_druid.py              every fight, DELTASIM_N times each (30), --save for tools/proof.py
    python tests/heal_druid.py --detail     fight by fight"""
import collections,json,os,re,statistics as st,sys
from pathlib import Path
import modules
REFS,RESULTS=Path(".ref/logs/heal_druid.json"),Path("tests/heal_druid_results.json")
# Every rank, from the spell rows of the reference: name -> (spell, first heal, more of it at level 60, a tick, price, last level, coefficient of a Healing Touch).
RANKS={"rejuvenation":((774,8,25,9),(1058,12,40,15),(1430,23,75,21),(2090,32,105,27),(2091,42,135,33),(3627,51,160,39),(8910,71,195,45),(9839,94,235,51),(9840,124,280,57),(9841,161,335,63),(25299,194,360,65)),
    "regrowth":((8936,87,9,13,70,17),(8938,164,12.5,22,125,23),(8939,235,15.5,32,170,29),(8940,311,18,42,210,35),(8941,394,20.5,52,250,41),(9750,504,23.5,68,305,47),(9856,645,26.5,88,370,53),(9857,817,30,113,445,59),(9858,1021,0,142,525,65)),
    "touch":((5185,44,3.2,25,5,.429),(5186,100,6.5,55,13,.571),(5187,201,9.5,110,19,.714),(5188,362,13.5,190,25,.857),(5189,546,17.5,280,31,1),(6778,707,20,350,37,1),(8903,898,22.5,425,43,1),(9758,1173,26,520,49,1),(9888,1516,29.5,630,55,1),(9889,1920,26.4,755,61,1),(25297,2332,0,840,65,1))}
FOLLOW=r'''
local C,D,M,E=DeltaSimCasters.class,DeltaSimClasses.active.combat,DeltaSimProfiles,DeltaSimEngine
-- Every rank that somebody can cast, in the same words as the few that the addon chooses from.
function rank(kind,id,base,gain,tick,cost,last,coef)
 local part=math.min(1,math.max(.1,(32+last-60)/20))
 local like=C.heals[kind=="touch" and "healingTouch" or kind]
 local key=kind..id
 C.heals[key]={id=id,name=like.name,school="nature",base=base,gain=gain,spread=base and .11 or nil,coef=like.coef,part=part,dot=like.dot and {tick=tick,coef=like.dot.coef,period=3,count=like.dot.count},cost=cost,cast=like.cast,gcd=1.5,talents=like.talents}
 if kind~="touch" then table.insert(C.ranks[kind],key) else C.heals[key].coef=coef*part;touches=touches or {};touches[#touches+1]=key end
end
for _,list in pairs({"rejuvenation","regrowth"}) do C.ranks[list]={} end
local script,from,seen
local plain=D.fight
D.fight=function(c,f,own,k)
 local by,spell={},k.spell
 k.spell=function(row,how) local one=spell(row,how);if row.id then by[row.id]=one end;return one end
 plain(c,f,own,k)
 for _,key in ipairs(touches) do if not by[C.heals[key].id] then k.spell(C.heals[key],{}) end end
 k.spell=spell
 local free,at,i=false,1,nil
 own.free=function() return free end
 own.begins,own.done=nil,nil
 own.list=function() end
 -- What happens at each instant of the log: a heal, some mana, his Innervate, his Spirit.
 local function go(q)
  local what,n=q[2],q[3]
  if what==0 then if n<0 then k.pay(-n) else k.gain(n) end
  elseif what==1 then k.wear(own.innervate)
  elseif what==2 then k.buff({spirit=100},n)
  elseif what==3 then k.buff({spi=72},n)
  else
   local one=assert(by[what],what)
   one.goal=n
   if q[4]==0 and one.cost>0 then k.pay(one.cost) end
   one.r.casts=one.r.casts+1
   if one.name=="Tranquility" then return end
   if one.act then one.act(0) else k.send(one) end
  end
 end
 i=k.date(function()
  while script[at] and script[at][1]<=k.now()+1e-6 do
   if seen and at==seen.at then k.boost(1);seen.sum,seen.n=seen.sum+k.left(),seen.n+1 end
   go(script[at]);at=at+1
  end
  k.times[i]=script[at] and script[at][1] or math.huge;k.since[i]=k.now()
 end)
 local reset=own.reset
 own.reset=function() reset();at=1;k.times[i]=script[1][1];k.since[i]=0;k.gain(from-k.full()) end
end
local usual;for j,b in ipairs(DeltaSimClasses.active.builds) do if b.role=="restoration" then usual=usual or j end end
function again(casts,talents,sheet,people,seconds,mana,last,n)
 script,from,seen=casts,mana,{at=last,sum=0,n=0}
 local b=M.preset(usual,false,"Human");b.loose=true;b.gear,b.ench,b.suffix,b.buffs,b.consumes={},{},{},{},{}
 b.talents=DeltaSimCharacter.ParseTalentString(talents);b.options.group=people>1 and people or nil
 local p=M.build(b,{duration=seconds,durationVariation=0});assert(not p.error,p.error)
 p.durationVariation=0
 p.sp,p.spirit,p.spellCrit,p.castingRegen,p.mp5,p.mana=sheet[1],sheet[2],sheet[3],sheet[4],sheet[5],sheet[6]
 p.equipment={[18]=sheet[7]}
 local r=E.Run(p,n,5)
 return r,seen.sum/seen.n
end
'''
def session():
    vm=modules.load("DRUID.restoration");vm.execute(FOLLOW,name="tests/heal_druid.py");rank=vm.eval("rank")
    for kind,rows in RANKS.items():
        for q in rows:
            if kind=="regrowth":i,base,gain,tick,cost,last=q
            elif kind=="touch":i,base,gain,cost,last,coef=q;tick=None
            else:i,tick,cost,last=q;base=gain=None
            rank(kind,i,base,gain,tick,cost,last,coef if kind=="touch" else None)
    return vm
def rows():
    """The ranks above are those of the spell rows, when the reference is there."""
    if not Path(".ref/forever/sim/core/spelldata/spells_auto_gen.go").exists():return
    from mage import Rows
    R=Rows();n=0
    for kind,l in RANKS.items():
        for q in l:
            i,last=q[0],q[5] if kind=="regrowth" else q[4] if kind=="touch" else q[3];cost=q[4] if kind=="regrowth" else q[3] if kind=="touch" else q[2];found=[v for e in R.effects(i) for v in (R.base(e),)]
            price=float(re.search(r"Powers: \[\]Power\{\{.*?\bCost: ([\d.]+)",R.rows[i],re.S)[1]);want={"rejuvenation":q[1:2],"touch":q[1:2],"regrowth":(q[1],q[3])}[kind]
            assert all(any(abs(v-w)<.01 for v in found) for w in want) and price==cost and R.of(i,"MaxLevel")==last,(kind,q,found,price,R.of(i,"MaxLevel"));n+=1
            if kind!="rejuvenation":assert abs(R.gain(R.effects(i)[0])-q[2])<.06,(kind,q,R.gain(R.effects(i)[0]))
    print("%d ranks of his heals over time and of Healing Touch as in the spell rows OK"%n)
# A log does not show the elixir that gives 20 mana every five seconds. Of the five Druids who died in one of these fights, and lost all that they
# carried at once, three had it: his mana is counted without it, then with it.
ELIXIR=20
NAME=lambda name:name.split(" (R")[0]
def compare(n,data):
    vm=session();again=vm.eval("again");table=vm.table_from
    for x in data:
        casts=[[q[0]/1000,*q[1:]] for q in x["casts"]]
        last=next(i for i,q in enumerate(x["casts"],1) if q[0]==x["mana"][2] and q[1]>3)
        def played(more,n):return again(table([table(q) for q in casts]),x["talents"],table([v+(more if j==4 else 0) for j,v in enumerate(x["sheet"])]),x["people"],x["seconds"]+.5,x["mana"][1],last,n)
        r,mana=played(0,n);drunk=played(ELIXIR,1)[1]
        mine=collections.defaultdict(float)
        for k,a in r.abilities.items():mine[NAME(k)]+=a.dps*(x["seconds"]+.5)
        # Each Wild Growth reached the people that the log counts, each of ours a whole group.
        reach=[q[2] for q in x["casts"] if q[1] in (408120,1238214,1238215)]
        if reach:mine["Wild Growth"]*=sum(reach)/len(reach)/min(5,x["people"])
        real={k:v for k,v in x["real"].items() if k!="Tranquility"}
        yield x,{k:v for k,v in mine.items() if v},real,mana,drunk
def real(n=30,detail=False,save=False):
    if not REFS.exists():
        # The engine prints of DRUID.restoration say whether his fights moved since (tests/engine.py).
        assert not save,"python tools/heal_raids.py read 60, then save"
        r=json.loads(RESULTS.read_text(encoding="utf-8"));assert r["druids"]>=50 and r["fights"]>=150 and abs(r["middle"])<2 and abs(r["whole"])<3 and r["low"]>-6 and r["high"]<6 and r["near"]>=85,r
        print("The raids of real Druids are not here (.ref/logs). Last played on %d fights of %d Druids: %+.1f %% in the middle, half of them %+.1f to %+.1f %%, %d in a hundred within a tenth"%tuple(r[k] for k in ("fights","druids","middle","low","high","near")));return
    data=[json.loads(l.rstrip(",")) for l in REFS.read_text(encoding="utf-8").splitlines()[1:-1]]
    ratio,total,left,spells=[],[0,0],[],collections.defaultdict(lambda:[0,0])
    for x,mine,theirs,mana,drunk in compare(n,data):
        a,b=sum(mine.values()),sum(theirs.values());ratio.append(a/b);total[0]+=a;total[1]+=b
        for k in {*mine,*theirs}:spells[k][0]+=mine.get(k,0);spells[k][1]+=theirs.get(k,0)
        left.append([(v-x["mana"][3])/x["mana"][4] for v in (mana,drunk)])
        if detail:print("Druid %-3d %5.0f s, %2d people: %7.0f here, %7.0f there, %.3f; mana %5.0f here, %5.0f there"%(x["who"],x["seconds"],x["people"],a,b,a/b,mana,x["mana"][3]))
    druids=len({x["who"] for x in data});low,middle,high=st.quantiles(ratio,n=4);near=lambda d:100*sum(abs(r-1)<=d for r in ratio)/len(ratio)
    print("%d fights of %d Druids, %.0f minutes: the one in the middle heals %.1f %% of the real one, half of them %.1f to %.1f %%, %.0f in a hundred within a tenth; all together %.1f %%"%(len(data),druids,sum(x["seconds"] for x in data)/60,100*middle,100*low,100*high,near(.1),100*total[0]/total[1]))
    share={k:100*b/total[1] for k,(a,b) in spells.items()}
    print("   "+", ".join("%s %.1f %% (%.0f %% of his healing)"%(k,100*a/b,share[k]) for k,(a,b) in sorted(spells.items(),key=lambda q:-q[1][1]) if b))
    sober,full=(st.quantiles([q[j] for q in left],n=4) for j in (0,1))
    print("   his mana at the last heal, in the middle: %+.1f %% of the bar without the elixir that a log hides, %+.1f %% with it; half of them %+.1f to %+.1f %%, or %+.1f to %+.1f %%"%tuple(100*v for v in (sober[1],full[1],*sober[::2],*full[::2])))
    gap=[abs(x["sheet"][0]/x["power"]-1) for x in data];print("   his healing power, beside what his ticks say: %.2f %% away in the middle, %.0f in a hundred within 2 %%"%(100*st.median(gap),100*sum(g<.02 for g in gap)/len(gap)))
    assert druids>=50 and abs(middle-1)<.02 and abs(total[0]/total[1]-1)<.03 and low>.94 and high<1.06 and near(.1)>=85,"the whole"
    assert all(abs(a/b-1)<.06 for k,(a,b) in spells.items() if share.get(k,0)>4),{k:round(a/b,3) for k,(a,b) in spells.items() if b}
    assert -.1<sober[1]<0<full[1]<.1,(sober,full)
    if save:RESULTS.write_text(json.dumps(dict(token="DRUID.heal",druids=druids,fights=len(data),middle=round(100*(middle-1),1),low=round(100*(low-1),1),high=round(100*(high-1),1),whole=round(100*(total[0]/total[1]-1),1),near=round(near(.1))))+"\n",encoding="utf-8",newline="\n")
if __name__=="__main__":
    rows();real(int(os.environ.get("DELTASIM_N",30)),"--detail" in sys.argv,"--save" in sys.argv);print("The Druid who heals beside real raids OK")
