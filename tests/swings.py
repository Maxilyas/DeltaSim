"""What starts the swings of a weapon again, in the six engines that strike (docs/evidence/EV-0334 of the reference).

    python tests/swings.py                 everything
    python tests/swings.py rogue cat       only these

Using the Oil of Immolation or the Infernal Lasso, throwing a Magic Candle, a Slam without its talent, Lightning Mastery: the main
hand then waits for a whole swing and the off hand for half of one, from the end of the cast (core/attack.go, restartMeleeSwings).
No other spell that these engines play does it: every spell of the six classes was asked in the reference on 24 December 2026. An explosive
and the crown of Serpentbane leave the swings alone. Several fights are drawn by lot and followed event by event: the weapons are
made for the test, and nothing changes the speed of a swing but Slice and Dice and Flurry, whose share is known."""
import sys
import modules
MAIN,OFF,OIL,LASSO,CROWN=2.6,1.6,8956,219345,274609
SETUP=r"""
local E,M,db=DeltaSimEngine,DeltaSimProfiles,DeltaSimCatalog.items
db[990001]={name="Main",kind=13,hand=2,wt="Axe",speed=2.6,low=50,high=150,stats={},ilvl=60,q=3,phase=1}
db[990002]={name="Off",kind=13,hand=2,wt="Axe",speed=1.6,low=30,high=70,stats={},ilvl=60,q=3,phase=1}
db[990003]={name="Long",kind=13,hand=4,wt="Mace",speed=3.6,low=100,high=200,stats={},ilvl=60,q=3,phase=1}
local extras,streams=E.Extras,E.Streams
local swings={["mh hit"]="main",["Heroic Strike hit"]="main",["oh hit"]="off",["Main Hand"]="main",["Raptor Strike"]="main",["Off Hand"]="off"}
-- One fight, event by event: {time, what, until}. A swing is read where its roll is drawn, before anything that it wakes.
function follow(b,set,seed)
 local log,now,luck={},nil,nil
 local function add(t,what,till) log[#log+1]={t,what,till} end
 E.Extras=function(c,f)
  if not f.restart then return extras(c,f) end
  now=f.now
  local plain=f.restart
  f.restart=function(at) add(now(),"restart",at);plain(at) end
  return extras(c,f)
 end
 E.Streams=function(n)
  luck=streams(n,luck)
  return setmetatable({},{__index=function(_,name) if now and swings[name] then add(now(),swings[name]) end;return luck[name] end,__newindex=function(_,name,v) luck[name]=v end})
 end
 -- The mana engine tells its blows itself. The Lasso lands as it is used, the oil burns for the first time three seconds later.
 local burnt=-9
 E.trace={landed=function(t,name,mode)
   if now then return end
   if name=="Oil of Immolation" then if t-burnt>3+1e-6 then add(t-3,"restart") end;burnt=t
   elseif name=="Infernal Lasso" then if mode=="spell" then add(t,"restart") end
   elseif swings[name] then add(t,swings[name]) end
  end,press=function(t,id,done) if id==11605 and done then add(t,"slam") end end,rage=function() end,tick=function() end,swing=function() end,cast=function() end,mana=function() end}
 local p=M.build(b,set);assert(not p.error,p.error)
 local r=E.Run(p,1,seed)
 E.Extras,E.Streams,E.trace=extras,streams,nil
 table.sort(log,function(x,y) return x[1]<y[1] end)
 return log,p,r
end
"""
VM={}
def load(token):
    if token not in VM:VM[token]=modules.load(token);VM[token].execute(SETUP,name="tests/swings.py")
    return VM[token]
def fights(token,talents=None,options=None,gear=None,consumes=(),weapons=(990001,990002),race="Human",target=None,seconds=90,n=12):
    """n fights: for each one its events, its profile and its result."""
    vm=load(token)
    t=lambda d:vm.table_from({k:t(v) if isinstance(v,dict) else v for k,v in d.items()})
    worn=dict(zip((16,17),weapons));worn.update(gear or {})
    b=dict(gear=worn,ench={},suffix={},talents=talents or {},options=options or {},buffs={},consumes={k:True for k in consumes},stones={},poisons={},race=race,level=60,loose=True)
    for seed in range(1,n+1):
        log,p,r=vm.globals().follow(t(b),t(dict(duration=seconds,durationVariation=0,target=dict(dict(level=63,armor=3731),**(target or {})))),seed)
        yield [(e[1],e[2],e[3]) for e in log.values()],p,r
def after(events,t,hand):return next((x-t for x,what,_ in events if what==hand and x>t+1e-9),None)
def check(what,runs,speeds,hastes=(1,),cast=0,least=6):
    """After each use both hands wait for what is left of `speeds` (main, off), under one of these hastes. A change of speed on the way
    is the only way out: never sooner than the fastest, and nine uses in ten to the thousandth of a second."""
    seen=right=0
    for events,p,_ in runs:
        end=p.duration;h0=p.hasteMult or 1
        for t,name,till in events:
            if name!="restart" or till is None and cast:continue
            t=till or t
            if t+speeds[0]>end:continue
            for hand,whole in zip(("main","off"),speeds):
                if not whole:continue
                wait=after(events,t,hand);wanted=[whole/h/h0 for h in hastes]
                assert wait is not None and wait>min(wanted)-2e-3,(what,hand,"at",t,"waits",wait,"wanted",wanted)
                seen+=1;right+=any(abs(wait-w)<2e-3 for w in wanted)
                if cast:assert not [x for x,n,_ in events if n==hand and t-cast+1e-6<x<t-1e-6],(what,hand,"strikes during the cast that ends at",t)
    assert seen>=least and right>=.9*seen,(what,right,"of",seen)
    return seen
def rogue():
    snd=dict(options=dict(useSnD=True));hastes=(1,1.3)
    n=check("the oil of a Rogue",fights("ROGUE",consumes=(OIL,),**snd),(MAIN,OFF/2),hastes)
    n+=check("the Lasso of a Rogue",fights("ROGUE",gear={13:LASSO},**snd),(MAIN,OFF/2),hastes)
    n+=check("a Magic Candle",fights("ROGUE",consumes=(1399,),**snd),(MAIN,OFF/2),hastes,cast=1.5)
    # An explosive does not state the flag, stunning or not: no swing starts again.
    for bomb in (18641,10646):
        for events,_,r in fights("ROGUE",consumes=(bomb,),n=2,**snd):
            assert not [e for e in events if e[1]=="restart"] and any("Dynamite" in k or "Sapper" in k for k in r.abilities),bomb
    print("Rogue: %d waits after the oil, the Lasso and the candle, none after an explosive OK"%n)
def warrior():
    quiet=dict(sunder="none",overpower=False,rend=False)
    n=check("the oil of a Warrior",fights("WARRIOR",dict(bloodthirst=1),dict(style="fury",**quiet),consumes=(OIL,)),(MAIN,OFF/2))
    n+=check("the Lasso of a Warrior",fights("WARRIOR",dict(bloodthirst=1),dict(style="fury",**quiet),gear={13:LASSO}),(MAIN,OFF/2))
    # Slam without its talent: a second and a half without a swing, then a whole one on the right and half of one on the left.
    seen=0
    for events,p,_ in fights("WARRIOR",{},dict(style="arms",**quiet)):
        for t in [e[0]+1.5 for e in events if e[1]=="slam" and e[0]+1.5+MAIN<p.duration]:
            for hand,whole in (("main",MAIN),("off",OFF/2)):
                wait=after(events,t,hand);assert abs(wait-whole)<2e-3,("Slam",hand,"at",t,"waits",wait);seen+=1
    assert seen>40,seen
    # The rotation looks just before a swing leaves: one that the oil starts again there does not leave (core/attack.go, swing).
    for events,_,_ in fights("WARRIOR",dict(bloodthirst=1),dict(style="fury",**quiet),consumes=(OIL,),n=30):
        for t in [e[0] for e in events if e[1]=="restart"]:
            assert not [e for e in events if e[1]=="main" and abs(e[0]-t)<1e-9 and events.index(e)>events.index((t,"restart",None))],("a swing at the instant of the oil",t)
    print("Warrior: %d waits after the oil and the Lasso, %d after a Slam of two weapons OK"%(n,seen))
def paladin():
    long=dict(weapons=(990003,),options=dict(style="unsealed_wrath"))
    n=check("the oil of a Paladin",fights("PALADIN",consumes=(OIL,),**long),(3.6,0),least=40)
    n+=check("the Lasso of a Paladin",fights("PALADIN",gear={13:LASSO},**long),(3.6,0))
    # He burns nobody before his first look at the target, and the first oil goes with it.
    for events,_,_ in fights("PALADIN",consumes=(OIL,),n=4,**long):assert 2<min(e[0] for e in events if e[1]=="restart")<4.5
    print("Paladin: %d waits after the oil and the Lasso OK"%n)
def hunter():
    melee=dict(options=dict(style="sv_melee",pet="PetNone",noRapid=True),race="Orc")
    n=check("the oil of a melee Hunter",fights("HUNTER",consumes=(OIL,),**melee),(MAIN,OFF/2),least=40)
    n+=check("the Lasso of a melee Hunter",fights("HUNTER",gear={13:LASSO},**melee),(MAIN,OFF/2))
    # Its fire reaches five yards: who shoots never uses it, here or in the reference.
    for style in ("mm","sv_weave"):
        for _,_,r in fights("HUNTER",consumes=(OIL,),gear={18:18713},options=dict(style=style,pet="PetNone"),race="Orc",n=1):assert not r.abilities["Oil of Immolation"],style
    # The room of the preparation offers it to who strikes, and keeps every other drink for who shoots.
    M=modules.load("HUNTER").globals();S,db=M.DeltaSim,M.DeltaSimCatalog
    shown={style:{i for i,row in db.consumes.items() if (setattr(S,"sheet",M.DeltaSimProfiles.preset(style,True,"Orc")) or True) and S.mana.drink(i,row)} for style in (1,7)}
    assert shown[7]-shown[1]=={OIL} and not shown[1]-shown[7] and {13444,12662,10646,12217}-shown[1]<={12662},shown[7]^shown[1]
    print("Hunter: %d waits after the oil and the Lasso, nothing from afar OK"%n)
def shaman():
    long=dict(weapons=(990003,),race="Orc",options=dict(imbue="none",air="none",noRage=True))
    n=check("the oil of a Shaman",fights("SHAMAN.enhancement",consumes=(OIL,),**long),(3.6,0),least=40)
    n+=check("the Lasso of a Shaman",fights("SHAMAN.enhancement",gear={13:LASSO},**long),(3.6,0))
    # Lightning Mastery restarts it too, though nothing is thrown (its row, 16166): pressed at the pull, it costs the first swing.
    for talents,first in (({},lambda t:t<=.1),(dict(lightningMastery=1),lambda t:abs(t-3.6)<2e-3)):
        for events,_,r in fights("SHAMAN.enhancement",talents,seconds=30,n=4,**long):
            assert first(next(e[0] for e in events if e[1]=="main")) and (not talents or r.abilities["Lightning Mastery"].casts==1),events[:3]
    # The crown is a cast of a second and a half that states no flag: the swings go on at their pace.
    for events,_,r in fights("SHAMAN.enhancement",gear={1:CROWN},seconds=30,n=4,**long):
        times=[e[0] for e in events if e[1]=="main"]
        assert r.abilities["Serpentbane Crown"].casts==1 and all(abs(b-a-3.6)<2e-3 for a,b in zip(times,times[1:])),times
    print("Shaman: %d waits after the oil and the Lasso, Lightning Mastery, none after the crown OK"%n)
def cat():
    paw=dict(weapons=(990003,),race="Tauren")
    n=check("the oil of a cat",fights("DRUID.cat",consumes=(OIL,),**paw),(1,0),least=40)
    n+=check("the Lasso of a cat",fights("DRUID.cat",gear={13:LASSO},**paw),(1,0))
    print("Cat: %d waits after the oil and the Lasso OK"%n)
if __name__=="__main__":
    every=("rogue","warrior","paladin","hunter","shaman","cat")
    for name in [a for a in sys.argv[1:] if a in every] or every:globals()[name]()
    print("Swings OK")
