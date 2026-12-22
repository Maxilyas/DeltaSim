"""Area bonuses ("biomes"): statistics and fights against WoWSims, effects, texts, contexts and saved settings.

The references come from tools/area_bench.go (tests/area_refs.json). Without an argument the statistics and
the interface functions are checked. `python tests/biomes.py 1000` also compares the damage of the fights
with and without their biome; --save keeps the measures in tests/area_results.json and --only 0-9 plays a
part of them. --zip <archive> tests the packaged files."""
import json,math,sys
from pathlib import Path
import modules,ui

refs=json.loads(Path('tests/area_refs.json').read_text(encoding='utf-8'))
SLOTS=[1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18]
CLASSES=('ROGUE','HUNTER','PALADIN')
vms={}
def client(token):
    if token not in vms:
        vms[token]=modules.load(token)
        vms[token].globals().mockSavedAsIs=False
    return vms[token]
def sheet(token,name):
    """The buffed pre-raid preparation of tools/area_bench.go."""
    g=client(token).globals();M=g.DeltaSimProfiles
    if token=='ROGUE':return M.preset(3,True)
    return M.preset(next(i for i,b in g.DeltaSimClasses.active.builds.items() if b.style==name and b.tier=='pre'),True,'Human')
def profile(ref):
    vm=client(ref['Class']);g=vm.globals();M=g.DeltaSimProfiles;db=g.DeltaSimCatalog
    b=sheet(ref['Class'],ref['Name'])
    for position,item in (ref['Gear'] or {}).items():
        slot=SLOTS[int(position)]
        i=db['items'][item]
        # A row of another class: WoWSims wears anything, DeltaSim only what the class lists.
        if not i or not M.fits(i,slot):return None
        b.gear[slot]=item
        if 11<=slot<=14:b.ench[slot]=None
    if ref['Flask']:
        for id in list(b.consumes.keys()):
            if db.consumes[id].kind==db.consumes[ref['Flask']].kind:b.consumes[id]=None
        b.consumes[ref['Flask']]=True
    target=M.copy(M.target)
    if ref['Areas']:target.biomes=vm.table_from({a:True for a in ref['Areas']})
    if ref['Zone']:target.zone=ref['Zone']
    p=M.build(b,vm.table_from(dict(duration=180,durationVariation=0,target=target)))
    assert not p.error,p.error
    return p

def sheets():
    """Every item with area stats, outside and inside its areas, mixed areas, a set by night and the flasks."""
    assert refs['Revision']==ui.read('DeltaSim/Areas.lua').split()[4]
    fields={'ROGUE':('Stats',dict(strength=0,agility=1,ap=14,armorPen=20)),
            'HUNTER':('Stats',dict(strength=0,agility=1,intellect=3,spirit=13,ap=14,rap=15,sp=5,mp5=31))}
    fields['PALADIN']=fields['HUNTER']
    percents=dict(hit=12,spellHit=13,crit=14,spellCrit=15,expertise=27)
    compared={};changed={}
    for x in refs['Stats']:
        p=profile(x)
        if p is None:continue
        token=x['Class']
        for source,keys in (fields[token],('Pseudo',percents|({} if token=='ROGUE' else dict(rangedCrit=25)))):
            for k,at in keys.items():
                # check.py: Hack and Slash gives its critical chance to the hand that holds a dagger or a fist weapon.
                extra=(p.talents.HackAndSlash or 0) if token=='ROGUE' and k=='crit' and p.mh.type in ('Dagger','Fist') else 0
                assert abs(p[k]+extra-x[source][at])<1e-3,(token,x['Gear'],x['Areas'],x['Zone'],x['Flask'],k,p[k],x[source][at])
        compared[token]=compared.get(token,0)+1
        if x['Areas'] and len(x['Gear'])==1:changed.setdefault(token,set()).update(x['Gear'].values())
    assert compared=={'ROGUE':71,'HUNTER':77,'PALADIN':85},compared
    assert {k:len(v) for k,v in changed.items()}=={'ROGUE':23,'HUNTER':26,'PALADIN':31},changed
    print('Statistics equal to WoWSims on',sum(compared.values()),'sheets:',', '.join(f'{k} {v}' for k,v in compared.items()))

def effects():
    """The rows of Items.lua as each biome makes them. The shared tables never change."""
    for token in CLASSES:
        vm=client(token)
        vm.execute('''
local M,I=DeltaSimProfiles,DeltaSimItems
local function here(...) local t={biomes={}};for _,a in ipairs({...}) do t.biomes[a]=true end;return t end
local before=M.copy(I.items[249470])
local out=M.itemEffect(249470,here(1,2,3))
assert(out==I.items[249470] and out.onUse.stats.ap==55 and out==M.itemEffect(249470,nil))
local volcano=M.itemEffect(249470,here(9))
assert(volcano.onUse.stats.ap==110 and volcano.onUse.dur==15 and volcano.onUse.cd==300 and volcano.onUse.category==1141)
assert(M.itemEffect(249470,here(8,9)).onUse.stats.ap==110 and I.items[249470].onUse.stats.ap==before.onUse.stats.ap)
local banana=M.itemEffect(270226,here(1)).onUse
assert(banana.stats.agi==32 and banana.stats.str==32 and banana.dur==30 and I.items[270226].onUse.dur==15)
assert(M.itemEffect(249469,here(3)).onUse.stats.oilPower==58 and M.itemEffect(249469,{snowy=true}).onUse.stats.oilPower==58)
local sword=M.itemEffect(278224,here(3)).procs
assert(#sword==2 and #I.items[278224].procs==1 and sword[2].school=="Fire" and sword[2].ppm==sword[1].ppm and sword[1].school=="Frost")
assert((sword[2].min+sword[2].max)/2==84)
local set=M.setEffect(2136,here(5)).bonuses[5].procs[1]
assert(set.stats.crit==4 and set.ppm==1 and set.icd==10 and set.dur==20 and I.sets[2136].bonuses[5].procs[1].stats.crit==2)
assert(M.setEffect(2136,here(6))==nil or M.setEffect(2136,here(6)).bonuses[5].procs[1].stats.crit==2)
-- Both engines read them: the set, the trinket and the second proc reach the prepared fight.
local b=M.preset(DeltaSim.mana and 1 or 3,false)
b.gear[13]=249470;b.ench[13]=nil
for _,case in ipairs({{here(),55},{here(9),110},{{biomes={[4]=true}},55}}) do
 local t=M.copy(M.target);t.biomes=case[1].biomes
 local c=DeltaSimEngine.Prepare(M.build(b,{target=t}))
 local found
 for _,use in ipairs(c.onUse or c.uses) do if use.id==249470 then found=use.def.stats.ap end end
 assert(found==case[2],tostring(found))
end
-- An older file knows the snow alone. It halves the delivery exactly like the biome.
for _,t in ipairs({{snowy=true},{biomes={[3]=true}},{snowy=true,biomes={[3]=true}}}) do
 local p=M.build(b,{target=t});assert(p.target.snowy and p.target.biomes[3])
end
local p=M.build(b,{target={snowy=false}});assert(not p.target.snowy and p.target.biomes==nil)
''',name='effects')
        if token!='ROGUE':vm.execute('assert(DeltaSimItems.sets[2136].shared)')
    print('Effects: use, duration, second proc, set and delivery follow the biome in both engines, shared rows untouched OK')

LOGIN='''
mockBags[0]={mockItem(17068),mockItem(8250)}
mockEvent("ADDON_LOADED","DeltaSim")
DeltaSimDB.talentString=DeltaSimPresets[3] and DeltaSimPresets[3].code;DeltaSimDB.duration=45;DeltaSimDB.durationVariation=0
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
'''
def interface():
    vm=modules.load('ROGUE')
    vm.execute(LOGIN)
    vm.execute('''
local S,M,B=DeltaSim,DeltaSimProfiles,DeltaSim.biomes
local db,D=DeltaSimCatalog,DeltaSimAreas
assert(#B.list==17)
for id,e in ipairs(B.list) do assert(e.id==id and B.keys[e.key]==id and e.name~="biome."..e.key and S.texts["biome.in."..e.key]) end
assert(B.list[1].name=="Forêt et prairie" and B.list[9].kind=="terrain" and B.list[12].kind=="time" and B.list[13].kind=="water" and B.list[17].kind=="season")
-- Zones: the database's list, a copy each time, nil when unknown.
local hyjal=B.of(16597);assert(#hyjal==2 and hyjal[1]==1 and hyjal[2]==2);hyjal[1]=9;assert(B.of(16597)[1]==1)
assert(#B.of(17185)==4 and B.of(206)==nil and B.of(nil)==nil and B.of(123456)==nil)
-- Choices on a target.
local t={}
assert(not B.has(t,"forest") and #B.active(t)==0 and B.label(t)==nil)
assert(B.set(t,"forest",true) and B.set(t,2,true) and B.has(t,1) and B.has(t,"mountain") and B.label(t)=="Forêt et prairie, Montagne")
B.set(t,"day",true);B.set(t,"night",true);assert(not B.has(t,"day") and B.has(t,"night"))
B.set(t,"spring",true);B.set(t,"winter",true);assert(not B.has(t,"spring") and B.has(t,"winter") and B.has(t,"night"))
B.set(t,"snow",true);assert(t.snowy and not t.biomes[3] and B.has(t,"snow"))
-- A zone replaces the terrain alone. A flask zone is kept, any other place is not one.
assert(#B.place(t,16871)==2 and t.zone==16871 and not t.snowy and not B.has(t,1) and B.has(t,"haunted") and B.has(t,"cavern") and B.has(t,"night"))
assert(B.label(t):find("flacons de Hyjal",1,true))
B.place(t,2159);assert(t.zone==nil and B.has(t,"volcanic") and not B.has(t,"haunted"))
B.place(t,nil);assert(#B.active(t)==2 and t.zone==nil)
for _,k in ipairs({"night","winter"}) do B.set(t,k,false) end
assert(t.biomes==nil and next(t)==nil)
assert(not B.set(t,"nowhere",true) and not B.set(t,42,true) and not B.set(nil,1,true) and next(t)==nil)
-- Saved files: the two older fields, a damaged table.
local old={snowy=true,zone=616};B.normalize(old);assert(old.snowy and old.zone==616 and old.biomes==nil and #B.active(old)==1)
local odd={biomes={[1]=true,[3]=true,[99]=true,forest=true,[4]="x"}};B.normalize(odd);assert(odd.snowy and odd.biomes[1] and not odd.biomes[3] and not odd.biomes[99] and not odd.biomes.forest and not odd.biomes[4])
odd={biomes="x"};B.normalize(odd);assert(odd.biomes==nil)
-- Notes: one line, never a sheet.
local notes={
 [19120]="42 PA en forêt et en prairie, 14 ailleurs",
 [278433]="50 PA en zone hantée, 38 ailleurs",
 [278930]="28 en score de critique dans l’eau, 14 ailleurs",
 [12930]="30 dégâts des sorts dans les marais, 15 ailleurs",
 [278203]="14 dégâts des sorts de nuit, 7 sinon",
 [271903]="+10 mana / 5 s en forêt et en prairie",
 [21567]="+7 à toutes les résistances en forêt et en prairie",
 [249470]="À l’utilisation : 110 PA en zone volcanique, 55 ailleurs",
 [249469]="À l’utilisation : effet doublé dans la neige",
 [270226]="À l’utilisation : effet et durée doublés en forêt et en prairie",
 [11302]="Déclenchement deux fois plus fréquent en terres désolées ou en zone hantée",
 [274760]="Livraison après deux fois moins de coups dans la neige",
 [278224]="84 dégâts de Feu en plus par déclenchement dans la neige",
 [278211]="Effet actif seulement en forêt et en prairie",
 [277844]="Effet non simulé, renforcé dans le désert"}
for id,text in pairs(notes) do
 assert(B.note(id)==text,tostring(B.note(id)))
 assert(B.note({id=id,info=db.items[id]})==text)
 if db.items[id] and db.items[id].areas then assert(B.note(db.items[id])==text) end
end
assert(B.note(17068)==nil and B.note(nil)==nil and B.note(1)==nil and B.note(db.items[17068])==nil)
assert(B.note(19120,{biomes={[1]=true}}):find("(actif)",1,true) and B.note(19120,{}):find("(inactif)",1,true))
assert(B.setNote(2136,5)=="5 pièces : 4 % de critique dans les marais, 2 % ailleurs" and B.setNote(261,3)=="3 pièces : 2 % de critique de nuit, 1 % sinon")
assert(B.setNote(2136,4)==nil and B.setNote(143,2)==nil and B.setNote(2134,4)=="4 pièces : effet doublé dans les bastions et les cités")
local shown=0
for id,i in pairs(db.items) do
 local text=B.note(id)
 assert((text~=nil)==(i.areas~=nil or D.items[id]~=nil),id)
 if text then shown=shown+1;assert(not text:find("biome",1,true) and not text:find("\\n",1,true) and #text<120,text) end
end
assert(shown==43,shown)
-- The place where the player stands, by name, in the client's language, without guessing.
assert(B.here()==nil)
local real,sub,name,kind="","","","none"
local french={[16597]="Sommet d’Hyjal",[33]="Vallée de Strangleronce",[19]="Zul’Gurub",[1977]="Zul’Gurub",[35]="Baie-du-Butin"}
function GetRealZoneText()return real end
function GetSubZoneText()return sub end
function GetInstanceInfo()return name,kind end
C_Map={GetAreaInfo=function(id)return french[id] end}
local zones=S.insights.zone
S.insights.zone=function(id)return french[id] or DeltaSimSources.zones[id] end
local function at(a,b,c,d) real,sub,name,kind=a or "",b or "",c or "",d or "none";return B.here() end
local list,id,text=at("Vallée de Strangleronce");assert(id==33 and #list==2 and text=="Vallée de Strangleronce")
list,id=at("Vallée de Strangleronce","Baie-du-Butin");assert(id==35 and #list==3)
list,id=at("Vallée de Strangleronce","Zul’Gurub");assert(id==19)
list,id=at("Zul’Gurub","Autel inconnu","Zul’Gurub","raid");assert(id==1977 and #list==3)
list,id=at("","","Sommet d’Hyjal","raid");assert(id==16597)
list,id=at("The Barrow Deeps","Fungi Forest","The Barrow Deeps","raid");assert(id==17185 and #list==4)
assert(at("Lieu inconnu")==nil and at("Zul’Gurub","","Zul’Gurub","scenario")==nil and at("Uldaman","","","party")~=nil)
local hidden={};function issecretvalue(v)return v==hidden end
assert(at(hidden,hidden)==nil and at("Zul’Gurub","","Zul’Gurub",hidden)==nil)
function GetInstanceInfo()error("protected")end;assert(at("Vallée de Strangleronce")==nil)
issecretvalue=nil;GetRealZoneText,GetSubZoneText,GetInstanceInfo,C_Map=nil,nil,nil,nil;S.insights.zone=zones
-- The same name twice among zones of one kind would make the reading a guess.
local seen={}
for zone in pairs(D.zones) do
 local key=(D.kind[zone] or 0)..DeltaSimSources.zones[zone]
 assert(not seen[key],key);seen[key]=true
end
''',name='interface')
    print('Interface: list, zones, choices, notes and place of the player OK')

def fights_and_saves():
    vm=modules.load('ROGUE')
    vm.execute(LOGIN)
    vm.execute('''
local S,M,B=DeltaSim,DeltaSimProfiles,DeltaSim.biomes
local X,E,I,d=S.context,S.encounter,S.insights,DeltaSimDB
local function none(why) assert(d.target.biomes==nil and not d.target.snowy and d.target.zone==nil and B.label(d.target)==nil,why) end
none("a first install has no biome")
-- Named fights have none, and say so. A named boss has those of its zone.
for _,name in ipairs({"solo","donjon","raid"}) do
 assert(X.apply(name));none(name)
 assert(not X.label(X.current(),true):find("Biomes",1,true) and X.tip(X.current()):find("Aucun biome",1,true) and not S.message:find("retirés",1,true))
end
E.select(2);assert(d.target.boss==10184 and #B.active(d.target)==2 and B.has(d.target,"cavern") and B.has(d.target,"volcanic") and d.target.zone==nil)
assert(S.message:find("Cavernes et souterrains, Zone volcanique",1,true),S.message)
E.select(3);assert(d.target.boss==259913 and B.has(d.target,"haunted") and not B.has(d.target,"volcanic") and d.target.zone==16871)
for index=4,6 do E.select(index);assert(d.target.zone==16871 and #B.active(d.target)==2) end
E.select(1);none("no boss, no biome")
-- A scenario or a named fight after a boss leaves nothing behind.
E.select(2);I.preset(1);none("scenario");assert(S.message:find("Biomes retirés",1,true))
B.set(d.target,"forest",true);S.changed()
-- The fight with a biome is the player's own, and says which: a turn of the contexts brings it back.
local c=X.current();assert(c.key=="custom" and c.biomes=="Forêt et prairie" and X.label(c,true):find("Biomes   ·   Forêt et prairie",1,true) and X.tip(c):find("Forêt et prairie",1,true))
local own=M.copy(d.target)
d.customContext=nil
assert(X.cycle() and X.current().key=="solo");none("solo");assert(S.message:find("retirés",1,true))
assert(X.cycle() and X.cycle() and X.current().key=="raid");none("raid")
assert(X.cycle() and S.same(d.target,own) and X.current().biomes)
X.apply("raid");none("raid again");assert(X.restore() and B.has(d.target,"forest"))
-- The same fight for a comparison, on a copy: no place either.
local copy={duration=1,target=M.copy(d.target)};X.fight("raid",copy);assert(copy.target.biomes==nil and copy.duration==180 and B.has(d.target,"forest"))
for _,name in ipairs({"raid","custom"}) do
 local saved={duration=1,target=M.copy(d.target),customContext=d.customContext}
 X.write(saved,name);assert(B.has(saved.target,"forest")==(name=="custom"))
end
-- The number moves with the biome and comes back without it. The comparisons in memory follow.
local sheet=S.sheet
assert(M.equip(sheet,13,19120))
local function ap() return M.build(sheet,d).ap end
local with=ap();local key=S.auto.inputs();B.set(d.target,"forest",false);assert(with-ap()==28 and not S.same(key,S.auto.inputs()))
B.set(d.target,"mountain",true);assert(with-ap()==28);B.set(d.target,"mountain",false);assert(d.target.biomes==nil)
-- The comparison explains both sides.
local L=S.loot
local item=L.parse(mockItem(19120))
d.target.biomes={[1]=true};S.restore();S.changed()
local r=L.plan(item)
local lines={}
for _,row in ipairs(r.rows) do for _,line in ipairs(row.mobNotes or {}) do lines[#lines+1]=line end end
assert(#lines==2 and lines[1]=="Objet testé   ·   42 PA en forêt et en prairie, 14 ailleurs (actif)",lines[1])
d.target.biomes=nil;S.changed()
r=L.plan(item);assert(r.rows[1].mobNotes[1]:find("(inactif)",1,true))
-- A set bonus is told when the change gains or loses it.
local out=B.compare({},nil,nil,d.target,{[2136]=4},{[2136]=5})
assert(#out==1 and out[1]=="Defias Enforcer's Garb   ·   5 pièces : 4 % de critique dans les marais, 2 % ailleurs (inactif)",out[1])
assert(#B.compare({},nil,nil,d.target,{[2136]=3},{[2136]=4})==0 and #B.compare({},17068,17068,d.target)==0)
-- Following the target: the boss brings its zone and takes it back, a plain creature touches nothing.
local guid;local real=UnitGUID
function UnitGUID(unit) if unit=="target" then return guid end return real(unit) end
function UnitCreatureType()return "Humanoïde" end
local level=UnitLevel;function UnitLevel(unit) return unit=="target" and 62 or level(unit) end
X.apply("raid");d.followTarget=true;B.set(d.target,"forest",true)
guid="Creature-0-1-2-3-500-0";I.target();assert(d.target.level==62 and B.has(d.target,"forest"))
guid="Creature-0-1-2-3-10184-0";I.target();assert(d.target.boss==10184 and B.has(d.target,"volcanic") and not B.has(d.target,"forest"))
guid="Creature-0-1-2-3-501-0";I.target();none("the boss is gone")
UnitGUID,UnitLevel=real,level
''',name='fights')
    # Settings saved before the biomes: nothing moves, and the older fields keep their numbers.
    for token in CLASSES:
        for saved,extra,count in (('{target={level=63,armor=3731,sunder=true}}',{},0),
                ('{target={level=63,armor=3731,snowy=true,zone=616}}',{'snowy':True,'zone':616},1),
                ('{target={level=63,armor=3731,snowy=false,boss=10184}}',{'snowy':False,'boss':10184},0),
                ('{target={level=63,armor=3731,biomes={[1]=true,[3]=true,[77]=true}}}',{'snowy':True},2)):
            vm=modules.load(token)
            vm.globals().DeltaSimDB=vm.execute('return '+saved)
            vm.execute(LOGIN)
            g=vm.globals();t=g.DeltaSimDB.target
            for k,v in extra.items():assert t[k]==v,(token,saved,k,t[k])
            assert len(list(g.DeltaSim.biomes.active(t).values()))==count and not g.DeltaSim.lastDrawError
            assert (t.biomes is None) or list(t.biomes.keys())==[1]
    print('Fights: contexts, bosses, scenarios, followed target, comparisons and settings of earlier versions OK')

def leveling():
    vm=modules.load('ROGUE')
    vm.globals().mockLevel=45
    vm.execute('function UnitLevel()return mockLevel end mockBags[0]={mockItem(279863)}')
    vm.execute(LOGIN.replace('mockBags[0]={mockItem(17068),mockItem(8250)}\n',''))
    vm.execute('''
local S=DeltaSim
local item=S.loot.parse(mockItem(279863))
local v=S.verdict.current(item)
assert(v.method=="facts")
local text=table.concat(S.verdict.lines(item,v,true),"\\n")
assert(text:find("8 dégâts des sorts dans les bastions et les cités, 4 ailleurs",1,true) and not text:find("(actif)",1,true),text)
assert(not table.concat(S.verdict.lines(item,v),"\\n"):find("bastions",1,true))
''',name='leveling')
    print('Leveling: the biome is told with the details, and never counted OK')

def fights(n,only=None):
    """The same fight outside and inside its biome, in both simulators."""
    rows=[]
    pairs=list(zip(refs['Fights'][::2],refs['Fights'][1::2]))
    for j,(out,here) in enumerate(pairs):
        if only and j not in only:continue
        assert not out['Areas'] and here['Areas'] and out['Gear']==here['Gear']
        run=client(out['Class']).globals().DeltaSimEngine.Run
        p,q=profile(out),profile(here)
        assert p and q,(j,out['Class'],out['Gear'])
        a,b=run(p,n,12345),run(q,n,12345)
        row=dict(case=j,name=out['Class']+' '+out['Name'],gear=list(out['Gear'].values()),areas=here['Areas'],n=n,wowN=out['N'],
                 lua=[a.dps,b.dps],wow=[out['DPS'],here['DPS']],
                 delta=b.dps-a.dps,wowDelta=here['DPS']-out['DPS'],
                 margin=1.96*math.sqrt((a.stdev**2+b.stdev**2)/n+(out['SD']**2+here['SD']**2)/out['N']))
        error=[100*(x/y-1) for x,y in zip(row['lua'],row['wow'])]
        print(f"{j:2d} {row['name']:24s} {str(row['gear']):42s} {row['delta']:+6.2f} vs {row['wowDelta']:+6.2f} (±{row['margin']:.1f})   {error[0]:+.2f}% {error[1]:+.2f}%",flush=True)
        # The biome itself: the two differences agree within the noise of four series.
        # Golden Banana also gives Intellect and Spirit, which the engine of the mana classes leaves out of a
        # temporary effect: the marksman, short of mana, misses them with or without the forest.
        assert max(map(abs,error))<(3.2 if (row['name'],row['gear'])==('HUNTER mm',[270226]) else 2.5) and abs(row['delta']-row['wowDelta'])<1.5*row['margin'],row
        if out['Gear'].get('14')==278224:
            fire=here['Actions']['1306934'][1];frost=here['Actions']['1306933'][1]
            both=b.abilities["Yjn'raathma, Sword of the Still Wind"].dps
            assert abs(both/(fire+frost)-1)<.06,(both,fire,frost)
        rows.append(row)
        if '--save' in sys.argv:
            # Parts played one after the other fill the same file.
            assert n>=1000
            file=Path('tests/area_results.json')
            kept={r['case']:r for r in (json.loads(file.read_text(encoding='utf-8')) if file.exists() else [])}|{j:row}
            file.write_text('[\n'+',\n'.join(json.dumps(kept[k]) for k in sorted(kept))+'\n]\n',encoding='utf-8',newline='\n')
    print(len(rows),'fights compared inside and outside their biome, mean difference between the two gains',
          round(sum(abs(r['delta']-r['wowDelta']) for r in rows)/len(rows),2),'DPS')

if __name__=='__main__':
    count=next((int(a) for a in sys.argv[1:] if a.isdigit()),0)
    only=None
    if '--only' in sys.argv:
        first,last=map(int,sys.argv[sys.argv.index('--only')+1].split('-'));only=set(range(first,last+1))
    if not only:
        for test in (sheets,effects,interface,fights_and_saves,leveling):test()
    if count:fights(count,only)
