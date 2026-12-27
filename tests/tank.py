"""The tanks: what a blow of the boss takes, what each technique threatens, and what the player reads.

    python tests/tank.py                  everything
    python tests/tank.py blows threat     only these

A rule is read on a fight whose luck is fixed, as in tests/warrior.py: the tank wears one weapon and one shield made for the test, without
any other statistic. The place in the reference is beside each rule (revision in DeltaSim/Catalog.lua). How close whole fights are, and
what a piece brings beside what it brings in WoWSims, is measured by tests/tank_check.py."""
import sys
import modules,warrior
from warrior import Fight,near,AP
BLADE,SHIELD=warrior.BLADE,990005
def load():
    if not warrior.VM:
        vm=modules.load("WARRIOR.tank");vm.execute(warrior.SETUP,name="tests/warrior.py");warrior.VM.append(vm)
        vm.execute('DeltaSimCatalog.items[990005]={name="Shield",kind=13,hand=3,wt="Shield",stats={blockv=100,armorValue=3000},ilvl=60,q=3,phase=1}')
    return warrior.VM[0]
def tank(talents=None,shield=True,**more):
    load();options=dict(dict(thunder=False,demo=False,rend=False),**more.pop("options",{}))
    return Fight("tank",talents or {},(BLADE,SHIELD) if shield else (BLADE,),options=options,**more)
def beside(f,word):return f.r.beside[word].mean
# ---- the boss of the reference (encounters/default_ai.go, "Default/Raid Target"): a blow every three seconds
LOW,SPREAD,EVERY,ARMOR=4843*1.05,.116,3,5755
def blow(attack=321.4*1.05,flat=0,armor=0,inspired=0,firm=0,miss=4.4,dodge=3.4,parry=4.4,block=None,crit=5.6,value=0,taken=.9):
    """What it takes from him on average: one roll, whose ways out follow one another (spell_outcome.go)."""
    low=LOW*(1+attack*.00143/1.05)+flat;span=LOW*SPREAD;out=0
    left=100-miss-dodge-parry
    blocked=min(left,block or 0);left-=blocked
    crit=min(left,crit);left-=crit
    crush=min(left,15);left-=crush
    for share,worn in ((1-inspired,armor),(inspired,1.25*armor)):
        let=taken*(1-(worn+firm)/(worn+firm+ARMOR));mean=(low+span/2)*let
        out+=share*(blocked*(mean-value)+(2*crit+1.5*crush+left)*mean)/100
    return out
def takes(f,**table):near(beside(f,"taken"),blow(**table)*round(f.seconds/EVERY)/f.seconds,table)
def blows():
    # Eighty Agility: 4 % of dodge, less the six tenths of three levels, and 160 armor (target.go, newAttackTableHand).
    takes(tank(shield=False),armor=160)
    # Defense: a twenty-fifth of a point each to the miss, the dodge and the parry, and off the critical strikes.
    f=tank(dict(anticipation=5),shield=False);defense=.04*20
    takes(f,armor=160,miss=4.4+defense,dodge=3.4+defense,parry=4.4+defense,crit=5.6-defense)
    takes(tank(dict(deflection=5),shield=False),armor=160,parry=9.4)
    # What the group takes from it: 37 from the blow, 204 attack power, two blows in a hundred, and the armor that a healer quickens.
    takes(tank(shield=False,target=dict(curseOfWeakness=True)),armor=160,flat=-37)
    takes(tank(shield=False,target=dict(vindication=True)),armor=160,attack=321.4*1.05-204)
    takes(tank(shield=False,target=dict(insectSwarm=True)),armor=160,miss=6.4)
    takes(tank(shield=False,target=dict(inspired=.53)),armor=160,inspired=.53)
    # The armor of a drink and that of a buff are not quickened (ArmorNoMods).
    takes(tank(shield=False,target=dict(inspired=1),consumes=(13445,)),armor=160,inspired=1,firm=450)
    # His shield takes its value, and a twentieth of his Strength less one, from the blows that it meets.
    takes(tank(seconds=3),armor=3160,block=4.4+75,value=105)
    # Demoralizing Shout does not add to Vindication: the strongest alone. It lies on the boss from the first second and a half on.
    cried=beside(tank(shield=False,options=dict(demo=True),target=dict(vindication=True)),"taken");near(cried,beside(tank(shield=False,target=dict(vindication=True)),"taken"),"the strongest of two",2e-3)
    # Thunder Clap: a fifth less speed, for as long as he keeps it up.
    slow=tank(shield=False,options=dict(thunder=True),seconds=120);near(beside(slow,"taken")/beside(tank(shield=False,seconds=120),"taken"),1/1.2,"Thunder Clap",.03)
    print("Blows of the boss: the roll, defense, armor, what a group takes from it, the shield, the shout, the clap OK")
def techniques():
    """What he strikes with (shield_slam.go, revenge.go, thunder_clap.go), in Defensive Stance: a tenth less."""
    f=tank(dict(shieldSlam=1),options=dict(thunder=True,demo=True,rend=True))
    near(f.hit("Shield Slam"),.9*(640.0285714+29.9428571/2+2*105),"Shield Slam: its own, and twice what the shield takes")
    near(f.hit("Revenge"),.9*(109.0704225+23.8591549/2+.25*AP),"Revenge")
    near(tank(dict(shieldSlam=1,improvedRevenge=2)).hit("Revenge"),1.4*f.hit("Revenge"),"Improved Revenge")
    for id,seconds,cost,what in ((23925,6,20,"Shield Slam"),(11601,5,5,"Revenge"),(2565,5,10,"Shield Block"),(11581,6,20,"Thunder Clap")):
        assert f.gap(id)>=seconds-1e-6 and f.costs(id)=={cost},(what,f.gap(id),f.costs(id))
    # Revenge answers a blow that he avoided or that his shield met, and nothing else.
    hit=tank(dict(shieldSlam=1),rolls={"foe hit":.9999});assert not hit.times(11601),hit.times(11601)
    # Without a shield, neither slam nor block.
    bare=tank(dict(shieldSlam=1),shield=False);assert not bare.times(23925) and not bare.times(2565)
    # Off is off.
    off=tank(options=dict(sunder="none"));assert not any(off.times(i) for i in (11581,11556,11574,11597))
    print("Techniques: damage, cost and cooldown, what opens Revenge, what asks for a shield OK")
def threat():
    """Threat: the damage, what a technique adds when it lands, and five a point of rage that something gives him (spell_data_auto_gen.go)."""
    def given(f,stance):
        """That of his rage: his stance adds to the ticks of Bloodrage alone."""
        return 5*sum(n*(stance if n==1 else 1) for n in (round(n,4) for _,n,rage in f.gains if rage<100) if n in (1,5,10))
    def total(f,stance):
        flat=lambda name,n:n*(lambda a:a.hits+a.crits if a else 0)(f.r.abilities[name])
        revenge=f.r.abilities["Revenge"]
        return stance*(beside(f,"damage")*f.seconds+flat("Shield Slam",254)+flat("Heroic Strike",145)+flat("Demoralizing Shout",47)+(1.25*revenge.dps*f.seconds if revenge else 0))+given(f,stance)
    f=tank(dict(shieldSlam=1),options=dict(demo=True))
    near(beside(f,"threat")*f.seconds,total(f,1.8),"Defensive Stance")
    g=tank(dict(shieldSlam=1,defiance=3),options=dict(demo=True))
    near(beside(g,"threat")*g.seconds,total(g,1.8*1.2),"Defiance")
    # Every blow is blocked: five points of rage each, five of threat for a point, whatever his stance.
    k=tank(dict(shieldSlam=1,shieldSpecialization=5),options=dict(demo=True),rolls={"foe hit":.2},seconds=30)
    assert sum(n==5 for _,n,_ in k.gains)==10,"ten blocks, five points of rage each"
    near(beside(k,"threat")*k.seconds,total(k,1.8),"Shield Specialization")
    # What does not fit in the bar makes none (rage.go, AddRage): his swings all miss and spend nothing, and it is full at times.
    full=tank(dict(shieldSpecialization=5),options=dict(sunder="none"),rolls={"foe hit":.2,"mh hit":.01},seconds=120)
    lost=sum(n for _,n,rage in full.gains if n==5 and rage>=100);made=beside(full,"threat")*full.seconds-total(full,1.8)
    assert lost>=10 and -1<made<5*lost-1,("a full bar",lost,made)
    # A sunder has 206, and a twentieth of his attack power.
    with_,without=tank(dict(shieldSlam=1),options=dict(sunder=None),seconds=20),tank(dict(shieldSlam=1),seconds=20)
    n=with_.r.abilities["Sunder Armor"];near(beside(with_,"threat")*20,total(with_,1.8)+1.8*(n.hits+n.crits)*(206+.05*AP),"Sunder Armor")
    assert without.r.abilities["Sunder Armor"] is None
    print("Threat: the stance, Defiance, five techniques, the rage that he is given, a full bar OK")
def answer():
    """One fight, three measures: whatever he asks, the two others are the same numbers beside it."""
    vm=load();g=vm.globals();E,M=g.DeltaSimEngine,g.DeltaSimProfiles
    index,race=home(g)
    def preset():
        # The wall of a Paladin is as thick as his health: with it, a tenth more health is more than a tenth more time.
        b=M.preset(index,True,race);b.talents.templarsBulwark=None;return b
    def runs(aim):
        b=preset();b.options.aim=aim
        return E.Run(M.build(b,vm.table_from(dict(duration=60,durationVariation=5))),40,3)
    def read(r,aim):return {**{w:r.beside[w].mean for w in ("hold","threat","damage","taken") if r.beside[w]},aim:r.dps}
    a,b,c=(read(runs(aim),aim) for aim in ("hold","threat","damage"))
    assert a.keys()==b.keys()==c.keys() and all(abs(a[k]-b[k])<1e-9*a[k] and abs(a[k]-c[k])<1e-9*a[k] for k in a),(a,b,c)
    sheet=M.build(preset(),vm.table_from(dict(duration=60)))
    near(a["hold"],sheet.maxHealth/(a["taken"]-(sheet.stats.hp5 or 0)/5),"his health over what he takes a second, less what his pieces give back",1e-9)
    # Stamina alone: he takes the same and holds longer, by as much as his health grew.
    plain=runs("hold")
    vm.execute("function more(p) p.maxHealth=p.maxHealth*1.1 end")
    p=M.build(preset(),vm.table_from(dict(duration=60,durationVariation=5)));p.maxHealth*=1.1
    near(E.Run(p,40,3).dps,1.1*plain.dps,"a tenth more health",1e-9)
    delta,margin=g.DeltaSim.pairedDiff(plain.samples,E.Run(p,40,3).samples,40)
    near(delta,.1*plain.dps,"the difference, fight by fight",1e-9);assert 0<margin<.05*delta,margin
    # What he reads: a share of the time he holds, in percent. The other measures keep their unit, beside it.
    vm.execute('DeltaSim.measured("hold")')
    share,around=g.DeltaSim.pairedDiff(plain.samples,E.Run(p,40,3).samples,40)
    near(share,10,"a tenth more health in percent",1e-9);near(around/share,margin/delta,"its margin",1e-9)
    near(g.DeltaSim.pairedDiff(plain.samples,E.Run(p,40,3).samples,40,1,"threat")[0],delta,"another measure",1e-9)
    vm.execute('DeltaSim.measured()')
    print("One fight, three measures: the same whatever is asked, his health over what he takes OK")
def home(g):
    """The first build of the role in place, which holds, and a people of his class."""
    key=g.DeltaSim.roles.now.key;assert g.DeltaSim.roles.now.side=="hold",key
    return next(i for i,b in g.DeltaSimClasses.active.builds.items() if b.role==key),"Tauren" if g.DeltaSimClasses.active.key=="DRUID" else "Human"
def outfit(vm,pieces,**target):
    """The sheet of the first build in the raid, with a few pieces by slot, and what is said of it."""
    g=vm.globals();M=g.DeltaSimProfiles;index,race=home(g)
    b=M.preset(index,False,race);b.options.aim=target.pop("aim","hold")
    for slot,id in pieces.items():
        if slot<0:b.ench[-slot]=id or None
        else:b.gear[slot]=id
    p=M.build(b,vm.table_from(dict(duration=60,durationVariation=0,target=vm.table_from(dict(dict(level=63,armor=3731),**target)))))
    return p," / ".join(p.warnings.values())
def sets():
    """What a set gives to whoever is struck: counted in his fights alone, or said (every step that he can reach: tests/data_check.py)."""
    vm=load();g=vm.globals();E,db=g.DeltaSimEngine,g.DeltaSimCatalog
    bare=outfit(vm,{3:19695,5:19693})[0];whole=outfit(vm,{3:19695,5:19693,7:19694})[0];legs=db["items"][19694].stats
    near((whole.stats["def"] or 0)-(outfit(vm,{7:19694})[0].stats["def"] or 0),(bare.stats["def"] or 0)-(outfit(vm,{})[0].stats["def"] or 0)+20,"The Darksoul: twenty points of defense")
    # Those who strike do not read it: their numbers stay.
    now=g.DeltaSim.roles.now;g.DeltaSim.roles.now=g.DeltaSim.roles.find("fury")
    struck=outfit(vm,{3:19695,5:19693,7:19694})[0];g.DeltaSim.roles.now=now
    near(whole.stats["def"]-struck.stats["def"],20,"and nothing for a Fury Warrior")
    # Twice the same word is counted once: what the table of the fights already held.
    for id,steps in db.setGives.items():
        for n,stats in steps.items():
            for word,v in stats.items():
                held=g.DeltaSimClasses.active.combat.outfits()[id];held=held and held[n] and held[n][word]
                assert held is None or held==v,(id,n,word,held,v)
    # Thunder Clap of the Conqueror: half more damage, half more slow. Revenge of the Dreadnaught: 75 before its multipliers.
    vm.execute("""function worn(id,n) local p=DeltaSimFoe;return p.set({sets={[id]=n}},"clap"),p.set({sets={[id]=n}},"revenge") end""")
    assert list(g.worn(496,5))==[50,0] and list(g.worn(496,4))==[0,0] and list(g.worn(523,2))==[0,75]
    for pieces,words in (({1:22418,3:22419,5:22416,10:22421,7:22417,8:22420},""),({1:275006,5:275005,10:287012},""),({3:273950,10:273949,7:273948,8:273951,5:280908},"Dernier rempart")):
        told=outfit(vm,pieces)[1];assert (words in told if words else not told),(pieces,told)
    # Gloves and a cloak that change his threat.
    def threat(ench):r=E.Run(outfit(vm,ench)[0],40,3);return r.beside.threat.mean
    plain=threat({-10:0,-15:0});near(threat({-10:2613,-15:0})/plain,1.02,"Threat on his gloves",2e-3);near(threat({-10:0,-15:2621})/plain,.98,"Subtlety on his cloak",2e-3)
    print("Sets and enchants of a tank: defense, two techniques, threat, and what is not counted is said OK")
def safe():
    """A creature that does not wear him out: ten minutes, never a huge percentage. What a creature of his own changes is said, not judged."""
    vm=load();g=vm.globals();E=g.DeltaSimEngine;SAFE=g.DeltaSimFoe.SAFE
    vm.execute('DeltaSim.measured("hold")')
    alone=dict(front=True,level=60)
    a,b=(E.Run(outfit(vm,x,**alone)[0],40,3) for x in ({},{13:19024}))
    assert a.dps==SAFE==b.dps and min(a.samples.values())==SAFE,(a.dps,b.dps)
    assert list(g.DeltaSim.pairedDiff(a.samples,b.samples,40))==[0,0]
    # Front of a boss nothing is cut, and what his pieces give back is taken off what he takes.
    raid,given=(E.Run(outfit(vm,x)[0],40,3) for x in ({12:12544},{12:1447}))
    assert raid.dps<60 and given.dps<60
    life=outfit(vm,{12:1447})[0];near(given.dps,life.maxHealth/(given.beside.taken.mean-life.stats.hp5/5),"health every five seconds",1e-9);assert life.stats.hp5>=12
    vm.execute('DeltaSim.measured()')
    for id in (10725,13353,16022):
        assert "parer" in outfit(vm,{13:id})[1] and "parer" not in outfit(vm,{13:id},aim="threat")[1],id
    print("Nothing at risk: ten minutes and no gap; health given back; a creature beside him is said OK")
def coverage():
    """Every piece, enchant and drink that he can wear: it is played, or the player reads that it is not."""
    vm=load()
    vm.globals().INDEX,vm.globals().RACE=home(vm.globals())
    n,open_,bad=vm.eval('''(function()
 local db,M,I,info,F,D,E=DeltaSimCatalog,DeltaSimProfiles,DeltaSimItems,DeltaSimEffectInfo,DeltaSimFoe,DeltaSimClasses.active.combat,DeltaSimEngine
 local tank,race=INDEX,RACE
 local n,open,bad=0,0,{}
 local set={duration=20,durationVariation=0}
 local function try(what,change)
  local b=M.preset(tank,true,race);change(b)
  local ok,why=pcall(function()
   local p=M.build(b,set);assert(not p.error,p.error)
   local r=E.Run(p,2,5)
   for _,w in ipairs({"taken","threat","damage"}) do local v=r.beside[w].mean;assert(v==v and v>0 and v<1e6,w) end
   assert(r.dps==r.dps and r.dps>0)
  end)
  n=n+1;if not ok then bad[#bad+1]=what.." "..tostring(why) end
 end
 for id,i in pairs(db.items) do
  if not i.leveling and id<990000 and not i.suffix then
   for _,s in ipairs({17,16,18,1,2,3,15,5,9,10,6,7,8,11,13}) do if M.fits(i,s) then
    if M.partialItem(id) then open=open+1 end
    if F.pieces[id] and not F.tell(id):find("%w") then bad[#bad+1]=id.." says nothing" end
    if (I.items[id] or F.pieces[id] or i.special) and M.canEquip(M.preset(tank,true,race).gear,s,id) then try("piece "..id,function(b) M.equip(b,s,id) end) end
    break
   end end
  end
 end
 for id in pairs(F.enchants) do assert(F.tell(id,true):find("%w"));for _,e in ipairs(db.enchants) do if e.id==id then for _,s in ipairs({5,16,17}) do
  local b=M.preset(tank,true,race);if M.enchantFits(e,db.items[b.gear[s]]) then try("enchant "..id,function(z) z.ench[s]=id end);break end end end end end
 for id in pairs(db.consumes) do try("drink "..id,function(b) b.consumes[id]=true end) end
 return n,open,table.concat(bad,"\\n")
end)()''')
    assert not bad,bad
    assert n>400 and open_<80,(n,open_)
    print("%d pieces, enchants and drinks played by a tank, %d pieces named as not counted OK"%(n,open_))
# What a class says otherwise: its engine, the role that holds and the one that strikes, its habits, its page on the site, a piece that
# answers a blow, one that brings nothing else, a set that gives defense, the word of a step of a set that only a tank reads, and the pictures
# of some of its techniques.
PLATE='ROLE,PIECE,GUARD,SETTLED,DEFENSE,GIVEN="tank",1168,13243,19024,19695,"+20 score de défense";'
WARRIOR=PLATE+r"""ENGINE,STRIKES,PAGE,OTHER="rage","fury","protectionWarrior","dpsWarrior";GROUP={"curseOfWeakness","vindication","insectSwarm"}
HABITS="rend thunder demo sunder shoutRank7 heroicRank9";STEPS={{275006,"non compté"},{21331,"Coup de tonnerre"}}
ICONS={["Shield Slam"]=23925,Revenge=11601,["Thunder Clap"]=11581,["Demoralizing Shout"]=11556,Retaliation=20230}
"""
PALADIN=PLATE+r"""ENGINE,STRIKES,PAGE,OTHER="mana","retribution","protectionPaladin","retributionPaladin";GROUP={"demoralizingShout","sunderArmor","insectSwarm"}
HABITS="seal noCrusader noConsecration";STEPS={{10328,"non comptés",6},{14622,"70 dégâts des sorts"}}
ICONS={["Holy Shield"]=1239570,["Seal of Fury"]=20423,["Judgement of Fury"]=20414,Shieldsworn=1328544,["Templar's Bulwark"]=1311015,["Retribution Aura"]=10301}
"""
DRUID=r"""ROLE,PIECE,GUARD,SETTLED,DEFENSE,GIVEN="bear",3475,11669,19024,21353,"+15 score de défense"
ENGINE,STRIKES,PAGE,OTHER="mana","cat","feralBearDruid","feralCatDruid";GROUP={"sunderArmor","vindication"}
HABITS="noLacerate noEnrage bleeding bloodless";STEPS={{273898,"non comptée"},{226801,"points de rage"}}
ICONS={Paw=9634,Maul=9881,["Primal Bite"]=1238070,Lacerate=414647,["Demoralizing Roar"]=9898,Thorns=9910}
"""
def screens(token="WARRIOR"):
    """Everything a level 60 tank opens: his answers in percent, the two other measures, his aim, and no DPS where nothing is damage."""
    import classes
    words=dict(WARRIOR=WARRIOR,PALADIN=PALADIN,DRUID=DRUID)[token]
    def session(*more):vm=classes.session(token,60,*more);vm.execute(words,name="words");return vm
    vm=session();vm.execute(SCREENS,name="screens")
    session().execute(MEASURES,name="measures")
    again=session(vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine==ENGINE and S.roles.now.key==ROLE and S.measure=="threat" and S.unit==S.text("unit.threat"),tostring(S.measure))')
    session('{language="en"}').execute(ENGLISH,name="english")
    print("Pages of a level 60 tank: survival, threat, damage, solo, the settings, five pages, five rooms, both languages, no number kept under another unit OK")
START=r'''
start();R,E,H=S.roles,S.essential,S.companion
DeltaSimDB.duration,DeltaSimDB.durationVariation,DeltaSimDB.iterations=45,0,60
local b;for _,x in ipairs(S.class.builds) do if x.role==ROLE then b=b or x end end
worn={};for k,v in pairs(b.gear) do worn[k]=v end
S.state.talentString=b.code;reread()
assert(R.now.key==ROLE and R.why=="talents" and S.engine==ENGINE and S.measure=="hold" and S.unit==S.text("unit.hold") and S.sheet and not S.ep)
-- Words: every text on the screen, and what the mouse says over it.
local function words()
 S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 local out={}
 for _,c in ipairs(S.layout()) do for _,w in ipairs({c.text or "",c.tip or "",c.nativeTip or ""}) do if w~="" then out[#out+1]=w end end end
 return out
end
-- DPS is his damage, whatever he asks for: written after a number, or in the sentence of a page that says that it is damage.
local function sound(where)
 for _,w in ipairs(words()) do
  local text=w:gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r",""):gsub("\194\160"," ")
  for from in S.measure and text:gmatch("()DPS") or function() end do
   local before=text:sub(math.max(1,from-14),from-1)
   local fine=before:find("[%d=] $") or text=="DPS"
   for _,key in ipairs({"real.view.low","real.view.real","real.title","real.start","real.none","aim.damage.tip"}) do local t=S.texts[key];if t and text:find(t,1,true) then fine=true end end
   assert(fine,where..": "..text)
  end
 end
end
'''
SCREENS=START+r'''
-- A piece against his: the answer in percent, then his threat and his damage on one line, for who asks.
local item=S.loot.parse(mockItem(PIECE));S.loot.calculate(item,60);mockDrain(200000)
local v=S.verdict.current(item);local row=v.rows[1]
assert(row.unit=="survie" and not row.percent and row.beside and #row.beside==2 and row.beside[1].word=="threat" and row.beside[2].word=="damage" and not row.causes,serialize(row))
row.beside={{word="threat",delta=-11,margin=2,share=-1},{word="damage",delta=.4,margin=.5,share=.1}}
assert(S.verdict.measures(row)=="-11 TPS",S.verdict.measures(row))
row.beside[2]={word="damage",delta=-5.3,margin=.5,share=-2}
local aside=S.verdict.measures(row);assert(aside=="-11 TPS   ·   -5,3 DPS",aside)
local function lines(short) return table.concat(S.verdict.lines(item,v,not short),"\n") end
local t=lines(true);assert(t:find("%d %% survie|r") and not t:find("TPS",1,true) and not t:find("Mais",1,true),t)
t=lines(false);assert(mockTold(t,"-11 TPS") and mockTold(t,"-5,3 DPS") and t:find("%d %% survie|r") and t:find("± %d,%d %%|r") and not t:find("de tes dégâts",1,true),t)
-- The short answer only speaks of the rest when it is worth a second thought: a better piece that costs a twentieth of a measure, the worst.
local kept=row.delta;row.delta,row.direction,row.partial,row.status=math.abs(kept),"gain",false,"gain"
assert(not S.verdict.price(row));row.beside[1].share,row.beside[2].share=-3.2,-12.4;assert(S.verdict.price(row)=="Mais -12 % de dégâts",S.verdict.price(row))
row.beside[1].share,row.beside[2].margin=-5.2,6;assert(S.verdict.price(row)=="Mais -5 % de menace" and mockTold(lines(true),"Mais -5 % de menace"),lines(true))
row.delta,row.direction=-math.abs(kept),"loss";assert(not S.verdict.price(row))
-- The unit of his role speaks for it under a piece of the bags. Not when his talents say another one, nor in DPS.
DeltaSimDB.tips,DeltaSimDB.hinted=nil,99
local function under()
 GameTooltip:hover(mockItem(PIECE));mockDrain(200000);local t=GameTooltip:body();GameTooltip:Hide();assert(mockTold(t,S.unit),t)
 return mockTold(t,S.text("tip.role",R.now.name)),t
end
S.loot.scanBags();S.state.told=nil;local named,t=under();assert(not named,t)
-- What it does is said for a tank.
assert(S.mana.guards(PIECE):find("coup reçu",1,true) and S.mana.guards(GUARD))
for page=1,5 do E.navigate(page);open();mockDrain(200000);sound("page "..page) end
for _,room in ipairs({"talents","prep","target","sets","bench"}) do if S.workshop.rooms[room] then E.lab(room);mockDrain(200000);sound("room "..room) end end
-- The page of the fight: seconds in front of a boss, his damage alone in front of a creature.
E.navigate(3);S.simulate(false,true,true);mockDrain(200000)
local m=S.essentialModel().fight
-- A total, that its tooltip explains.
for _,t in ipairs(m.contexts) do assert(t.value and t.unit==(t.key=="solo" and "DPS" or "s"),t.key) end
assert(#m.weights.rows>0 and m.weights.rows[1].text:find(",",1,true))
local top=0;for _,x in ipairs(m.bars) do top=top+x.value end
assert(math.abs(top/S.results.beside.damage.mean-1)<.02,top) -- the bars add up to his damage, not to his seconds
S.context.apply("solo");mockDrain(200000);assert(S.unit=="DPS" and not S.measure)
S.context.apply("raid");mockDrain(200000);assert(S.unit=="survie" and S.measure=="hold")
-- His aim, and what it changes: the unit, the order of the measures, the saved choice.
E.settings=2;E.navigate(4)
local rows=S.essentialModel().settings.rows
local aims;for _,q in ipairs(rows) do if q.key=="aim" then aims=q end end
assert(aims and #aims.options==3 and aims.options[1].on);sound("settings")
aims.options[3].run();mockDrain(200000);assert(S.unit=="DPS" and not S.measure and S.profile().options.aim=="damage")
named,t=under();assert(named,t)
S.loot.calculate(item,60);mockDrain(200000);row=S.verdict.current(item).rows[1];assert(row.unit=="DPS" and row.beside[1].word=="hold" and row.beside[2].word=="threat")
R.aim("threat");mockDrain(200000);assert(S.unit=="TPS" and S.measure=="threat" and not under())
-- His habits: no switch of a Warrior who strikes.
local seen={};for _,x in ipairs(S.workshop.rooms.target.switches()) do seen[#seen+1]=x.key end
assert(table.concat(seen," ")==HABITS,table.concat(seen," "))
for page=1,5 do E.navigate(page);mockDrain(200000);sound("threat "..page) end
-- What he drinks is told by its armor, and the fight that he copies opens the page of a tank, held by a healer.
S.workshop.rooms.prep.part="drink";E.lab("prep");words()
local armor;for _,x in ipairs(S.workshop.rooms.prep.rows) do if x.id==13445 then armor=x.text end end
assert(armor=="+450 armure",tostring(armor))
local copied=S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB))
assert(copied.player[PAGE] and copied.player.inFrontOfTarget and copied.tanks[1].type=="Player" and copied.player.healingModel.inspirationUptime==.53)
for _,word in ipairs(GROUP) do assert(copied.debuffs[word],word) end
-- Another role, and back.
R.choose(STRIKES);mockDrain(200000);copied=S.exchange.decode(S.exchange.fight(S.sheet,DeltaSimDB));assert(copied.player[OTHER] and not copied.tanks and not copied.player.healingModel.hps)
assert(S.unit=="DPS" and not S.measure and S.sheet and S.profile().options.aim==nil)
R.choose(ROLE);mockDrain(200000);assert(S.unit=="TPS")
-- Alone, nothing wears him out: the same answer for every piece, why it is so, and never a share of thousands of seconds.
R.aim("hold");S.context.apply("solo");mockDrain(200000);assert(S.unit=="survie")
item=S.loot.parse(mockItem(SETTLED));S.loot.calculate(item,60);mockDrain(200000);v=S.verdict.current(item);row=v.rows[1]
assert(row.delta==0 and row.margin==0 and row.direction=="equal" and row.base==DeltaSimFoe.SAFE,serialize(row))
assert(mockTold(lines(true),S.text("safe.hold")) and S.figure(row.base)==">\194\160600",lines(true))
-- What a set gives to whoever is struck, and what it does not count. Another role does not read it.
local function reads(id) local sid=DeltaSimCatalog.items[id].set;return S.describe.sets({[sid]=3},id) end
assert(reads(DEFENSE):find(GIVEN,1,true),reads(DEFENSE))
for _,x in ipairs(STEPS) do assert(reads(x[1]):find(x[2],1,true),reads(x[1])) end
R.choose(STRIKES);mockDrain(200000);assert(not reads(DEFENSE):find("score de défense",1,true) and not reads(STEPS[2][1]):find(STEPS[2][2],1,true),reads(DEFENSE));R.choose(ROLE);mockDrain(200000)
-- A creature called beside the boss: he may parry it, so its answer is to be checked.
S.context.apply("raid");mockDrain(200000)
item=S.loot.parse(mockItem(10725));S.loot.calculate(item,60);mockDrain(200000);v=S.verdict.current(item)
assert(v.rows[1].status=="partial" and S.verdict.beside(v.rows[1])==S.text("tip.creature"),serialize(v.rows[1]))
-- What he asks for is no longer how long he holds: the price of the piece says that this is to be checked.
R.aim("threat");mockDrain(200000);S.loot.calculate(item,60);mockDrain(200000);v=S.verdict.current(item)
assert(v.rows[1].status~="partial" and v.rows[1].called,serialize(v.rows[1]))
-- A better piece says its price in threat, even when it loses more damage; in damage when its threat is not dear.
local function price(called,hold,threat,damage)
 return S.verdict.price({delta=10,margin=1,base=100,value=110,direction="gain",status="gain",settled=true,called=called,reasons={},warnings={},
  beside={{word="hold",delta=hold,share=hold,margin=.1},{word="threat",delta=threat*10,share=threat,margin=.1},{word="damage",delta=damage*3,share=damage,margin=.1}}})
end
assert(price(nil,1,-8,-20)==S.text("price.threat",S.percent("-8")) and price(nil,1,-3,-20)==S.text("price.damage",S.percent("-20")),price(nil,1,-8,-20))
assert(price(nil,-9,-6,-8)==S.text("price.hold",S.percent("-9")) and price(true,-9,2,2)==S.text("price.called",S.percent("-9")) and not price(true,1,-2,-3))
'''
# A number only lives under the unit that measured it: another aim starts again, the one before is found again at once.
MEASURES=START+r'''
SlashCmdList.DELTASIM("");mockDrain(200000)
local W,B=S.workshop,S.bench
local function read() mockDrain(400000);S.Draw();assert(not S.lastDrawError and not B.error,S.lastDrawError or B.error) end
E.lab("pieces");W.rooms.pieces.slot=11;S.Draw();read()
local before,asked,known=B.memory,S.auto.inputs(),0
local held={};for _,row in ipairs(B.rows) do if row.value and row.value.n~=0 and not row.value.same then held[row.key]=row.value.delta;known=known+1 end end
assert(known>3,known)
R.aim("threat");S.Draw()
assert(B.memory~=before and not S.same(asked,S.auto.inputs()))
for _,row in ipairs(B.rows) do local g=row.value or row.guess;assert(not g or not g.old and g.delta~=held[row.key],row.key) end
read();local other=0;for _,row in ipairs(B.rows) do if row.value and held[row.key] and row.value.delta~=held[row.key] then other=other+1 end end;assert(other>3,other)
R.aim("hold");S.Draw();assert(B.memory==before);read()
for _,row in ipairs(B.rows) do if held[row.key] then assert(row.value.delta==held[row.key],row.key) end end
-- An outfit in the three named fights: one aim for the three, the one that the unit says, whatever he would ask for in each of them.
S.state.aim=nil;R.sync();E.lab("sets");W.rooms.sets.models=true;S.Draw();read()
local places=0
for _,where in ipairs({"raid","solo"}) do
 S.context.apply(where);read();E.lab("sets");S.Draw()
 for _,row in ipairs(W.rooms.sets.rows) do for _,q in ipairs(row.places or {}) do
  local b,fight=M.copy(S.sheet),M.copy(DeltaSimDB);q.base(b,fight);assert(b.options.aim==S.mana.aim(),where);q.apply(b);assert(b.options.aim==S.mana.aim());places=places+1
 end end
end
assert(places>5,places);S.context.apply("raid");read()
-- The first page, the pictures of his techniques, and what the chat says of a series.
local one=S.worth.record();DeltaSimDB.goalsAuto=nil;assert(one and S.tips.next(one))
local x;for _,q in ipairs(one.jobs) do if q.slot then x=q;break end end
for _,q in ipairs(one.jobs) do if q.slot==x.slot then one.tips[q.key]={n=24,delta=.1,margin=.1,base=80,dps=80.1} end end
one.tips[x.key]={n=400,delta=2,margin=.1,base=80,dps=82,causes={}}
local function bare() for _,r in ipairs(S.tips.rows()) do if r.key=="tip/bare" then return r end end end
local e=bare();assert(e and e.focus and e.focus.unit==S.unit and e.trial,"no advice")
-- The search turned off after these fights: the pieces are named, without a number.
DeltaSimDB.goalsAuto=false;e=bare();assert(e and not e.focus and not e.trial)
local ask=S.damageIcons(S.sheet);for name,id in pairs(ICONS) do assert(ask(name).spell==id,name.." "..tostring(ask(name).spell)) end
for _,key in ipairs({"history.since","page.slotAside","trade.fightTip","ui.modeDPS","ui.result","enchant.idle"}) do
 for _,aim in ipairs({"hold","threat"}) do R.aim(aim);assert(not S.text(key):find("DPS",1,true) and not S.text(key):find("dégâts",1,true),key.." "..aim) end
 R.aim("damage");assert(S.text(key)==S.texts[key],key)
end
'''
ENGLISH=START+r'''
for _,aim in ipairs(S.mana.aims) do R.aim(aim);mockDrain(200000);for page=1,5 do E.navigate(page);mockDrain(200000);sound(aim.." "..page) end end
R.aim("threat");assert(S.unit=="TPS")
R.aim("hold");assert(S.unit=="survival" and S.signed(4.1).." "..S.unit=="+4.1% survival" and S.text("tip.within",S.around(.02),S.unit)=="within 0.1%")
'''
RULES=("blows","techniques","threat","answer","sets","safe","coverage")
def rules(*names):
    for name in names or RULES:globals()[name]()
if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    if names and all(n in RULES for n in names):rules(*names)
    else:
        parallel.run("tank",[j for j in (("rules",()),("screens",())) if not names or j[0] in names])
        print("Tank OK")
