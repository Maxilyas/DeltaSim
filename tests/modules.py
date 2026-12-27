"""Independent client sessions with different unit classes, no shared Lua globals."""
import ui,json,re
from pathlib import Path
from lupa.lua51 import LuaRuntime

# A class can have two engines (DeltaSim/Stage.lua): "SHAMAN" is the one that casts, "SHAMAN.enhancement" the one of this role. When the one
# that casts only heals, "PALADIN" is that of his first role and "PALADIN.holy" the healer.
# One engine can play two sides: "WARRIOR.tank" puts the tank in place, "PRIEST.disc" the healer, as their talents do in game (DeltaSim/Roles.lua).
# "DRUID.tank" is his bear: the word stands for whoever holds.
PLACE='''local class,way=DeltaSimClasses.active,"%s"
if way=="tank" and not DeltaSim.roles.find(way) then for _,role in ipairs(DeltaSim.roles.list) do if role.side=="hold" then way=role.key end end end
local heals=true
for _,role in ipairs(class and class.engines and class.roles or {}) do if class.engines[role.key]=="caster" and role.side~="heal" then heals=false end end
for role,name in pairs(class and class.engines or {}) do
 if role==way or way=="" and (heals and role==class.first or not heals and name=="caster") then DeltaSimStage.play(role) end
end
if class and way~="" then DeltaSim.roles.now=assert(DeltaSim.roles.find(way)) end
if class and class.combat and class.combat.turn and (class.combat.healer or class.engines and not heals) then class.combat.turn(DeltaSim.roles.now~=nil and DeltaSim.roles.now.side=="heal") end'''
def load(token,after=None):
    """after: more code for a file, {"Paladin.lua": "..."}, run as soon as this file is loaded."""
    token,_,way=token.partition('.')
    vm=LuaRuntime(unpack_returned_tuples=True)
    vm.execute(ui.read('tests/mock.lua'))
    vm.globals().token=token
    vm.execute('function UnitClass()return "Localized",token end')
    for f in ui.read('DeltaSim/DeltaSim.toc').splitlines():
        if f.endswith(".lua"):vm.execute(ui.read("DeltaSim/"+f),name=f)
        if after and f in after:vm.execute(after[f],name="after "+f)
    vm.execute(PLACE%way)
    for f in ["tests/loot_mock.lua","tests/auto_mock.lua"]:
        vm.execute(ui.read(f),name=f)
    return vm

def catalogue(g,token):
    raw=json.loads(Path(".ref/forever/assets/database/db.json").read_text(encoding="utf-8"))
    hunter=token=="HUNTER"
    def fits(i):
        if i.get("reqLvl",0)>60 or i.get("armorType",0)>(3 if hunter else 4):return False
        if i.get("classAllowlist") and (3 if hunter else 2) not in i["classAllowlist"]:return False
        kind=i.get("type",0)
        if kind==14:return i.get("rangedWeaponType") in ((1,2,3) if hunter else (7,))
        if kind==13:
            if hunter:return i.get("weaponType") in (1,2,3,6,8,9)
            if i.get('handType')==3:return i.get("weaponType") in (5,7)
            return i.get("weaponType") in (1,4,6,9)
        return 1<=kind<13
    items=g.DeltaSimCatalog['items']
    expected={i["id"]:i for i in raw['items'] if fits(i)}
    assert set(items.keys())==set(expected),set(items.keys())^set(expected)
    for k,i in expected.items():
        row=items[k]
        known=[s for s in i.get('sources',[]) if s!={'drop':{'otherName':'World Drop'}}] # no place: the auction house has it
        assert row.phase==i['phase'] and bool(g.DeltaSimSources['items'][k])==bool(known)
        stats=i['scalingOptions']['0'].get('stats',{})
        for pos,stat in [(0,'str'),(1,'agi'),(3,'int'),(5,'sp'),(9,'holy'),(14,'ap'),(15,'rap'),(17,'hr'),(18,'cr'),(19,'haste')]:
            assert (row.stats[stat] or 0)==stats.get(str(pos),0),(k,stat)
        # Area bonuses, by position in the database: attack, spell and critical ones.
        bonus={}
        for e in i['scalingOptions']['0'].get('areaStats',[]):
            for field,names in [('stats',{0:'str',5:'sp',14:'ap',15:'rap',18:'cr',31:'mp5'}),('pseudoStats',{14:'crit',15:'sc',25:'rcrit'})]:
                for pos,v in enumerate(e['unitStats'].get(field,[])):
                    if v and pos in names:bonus[e['areaType'],names[pos]]=v
        assert {(a,n):v for a,st in (row.areas.items() if row.areas else []) for n,v in st.items() if n not in ('pierce','block','res')}==bonus,(k,bonus)
        assert bool(row.areas)==bool(i['scalingOptions']['0'].get('areaStats')),k
    spells={e['applySpellIds'][0]:e for e in raw['enchants']}
    for e in g.DeltaSimCatalog.enchants.values():
        data=spells[e.apply]
        assert data['effectId']==e.id and data['phase']==e.phase
    print(token,'verified',len(expected),'items and',len(g.DeltaSimCatalog.enchants),'enchantments')

def test(token):
    import display,workshop
    vm=load(token)
    vm.execute(ui.read('tests/display.lua'),name="tests/display.lua")
    ui.bind(vm)
    catalogue(ui.g,token)
    vm.execute(ui.read('tests/modules.lua'),name="tests/modules.lua")
    # The pages of this method, with every text in its box.
    for word in ("sacs","combat","atelier","tenues","reglages"):
        vm.execute('SlashCmdList.DELTASIM("%s");DeltaSim.Draw();mockDrain(60000)'%word)
        if ui.FONTS:workshop.picture(vm,"points-%s-%s"%(token.lower(),word))
        else:display.checked_layout(vm,word)
    print(token,'gear, profiles, enchanting, loot, sources, tooltip and UI checks OK')

# The classes that have roles: number, heaviest armor, weapons (True: with two hands too), ranged slot, two weapons.
PLAIN={'WARRIOR':(1,4,{1:True,2:False,3:False,4:True,5:False,6:True,7:False,8:True,9:True},{1,2,3,4},True),'PALADIN':(2,4,{1:True,4:True,5:False,6:True,7:False,9:True},{7},False),
 'MAGE':(8,1,{2:False,5:False,8:True,9:False},{5},False),'WARLOCK':(9,1,{2:False,5:False,8:True,9:False},{5},False),'PRIEST':(5,1,{2:False,4:False,5:False,8:True},{5},False),
 'SHAMAN':(7,3,{1:True,2:False,3:False,4:True,5:False,7:False,8:True},{8},False),'DRUID':(11,2,{2:False,3:False,4:True,5:False,6:True,8:True},{6},False)}
STATS={0:'str',1:'agi',2:'sta',3:'int',4:'heal',5:'sp',6:'arcane',7:'fire',8:'frost',9:'holy',10:'nature',11:'shadow',12:'pierce',13:'spi',14:'ap',15:'rap',16:'feral',17:'hr',18:'cr',19:'haste',20:'arp',
 21:'er',22:'def',23:'block',24:'blockv',25:'dodge',26:'parry',29:'hp',30:'mana',31:'mp5',32:'resArcane',33:'resFire',34:'resFrost',35:'resNature',36:'resShadow',37:'phys',39:'hp5'}
# Where the reference publishes the weights of a role, and what they are called there.
WEIGHTS={'WARRIOR':{'arms':('warrior/dps/presets.ts','PreBiSArmsEpWeights'),'fury':('warrior/dps/presets.ts','PreBiSFuryEpWeights'),'fury2h':('warrior/dps/presets.ts','PreBiSFury2HEpWeights'),
  'balanced':('warrior/protection/presets.ts','PreBiSBalancedEpWeights'),'threat':('warrior/protection/presets.ts','PreBiSOffensiveEpWeights')},
 'PALADIN':{'UnsealedWrath':('paladin/retribution/presets.ts','UnsealedWrathEpWeights'),'HolyShock':('paladin/retribution/presets.ts','HolyShockEpWeights')},
 'PRIEST':{'shadow':('priest/dps/presets.ts','ShadowEpWeights'),'smite':('priest/dps/presets.ts','SmiteEpWeights'),'discOne':('priest/healer/presets.ts','DiscSingleTargetEpWeights'),
  'discRaid':('priest/healer/presets.ts','DiscRaidHealingEpWeights'),'holyOne':('priest/healer/presets.ts','HolySingleTargetEpWeights'),'holyRaid':('priest/healer/presets.ts','HolyRaidHealingEpWeights')},
 'SHAMAN':{'elemental':('shaman/elemental/presets.ts','DefaultEpWeights'),'enhancement':('shaman/enhancement/presets.ts','PreRaidEpWeights')},
 'DRUID':{'balance':('druid/balance/presets.ts','DefaultEpWeights'),'cat':('druid/feral_ep.ts','CatEp'),'bear':('druid/feralbear/ep.ts','BearEp')},'MAGE':{},'WARLOCK':{}}
PUBLISHED={'Strength':'str','Agility':'agi','Stamina':'sta','Intellect':'int','Spirit':'spi','HealingPower':'heal','SpellDamage':'sp','ShadowDamage':'shadow','HolyDamage':'holy','ArcaneDamage':'arcane',
 'NatureDamage':'nature','FireDamage':'fire','SpellPiercing':'pierce','AttackPower':'ap','HitRating':'hr','CritRating':'cr','HasteRating':'haste','ExpertiseRating':'er','ArmorPenetration':'arp','DefenseRating':'def',
 'BlockValue':'blockv','DodgeRating':'dodge','ParryRating':'parry','Armor':'armorValue','MP5':'mp5','HP5':'hp5','MainHandDps':'mh','OffHandDps':'oh','PhysicalDamage':'phys','Health':'hp'}
def plain(token):
    """What a class of Gear.lua loads, with or without an engine, against the reference: pieces, numbers, weights, talents."""
    number,armor,weapons,ranged,dual=PLAIN[token]
    vm=load(token);g=vm.globals()
    raw=json.loads(Path(".ref/forever/assets/database/db.json").read_text(encoding="utf-8"))
    left=json.loads(Path(".ref/forever/assets/database/leftover_db.json").read_text(encoding="utf-8"))
    def fits(i):
        kind=i.get('type',0)
        # A ring that the first three classes never had, and a knife that only Rogues receive (tools/gear.py, FORGOTTEN).
        if token=='PALADIN' and i['id']==12947 or token!='ROGUE' and i['id']==20086:return False
        if i.get('reqLvl',0)>60 or i.get('armorType',0)>armor or i.get('classAllowlist') and number not in i['classAllowlist']:return False
        if kind==14:return i.get('rangedWeaponType') in ranged
        if kind==13:
            w,hand=i.get('weaponType'),i.get('handType')
            return w in weapons and hand in (1,2,3,4) and (hand!=4 or weapons[w]) and (hand!=3 or dual or w in (5,7))
        return 1<=kind<13
    def compare(rows,early):
        items=g.DeltaSimCatalog['items']
        for i in rows:
            row,k=items[i['id']],i['id']
            stats=i['scalingOptions']['0'].get('stats',{})
            wrong={n:(row.stats[n],stats.get(str(p),0)) for p,n in STATS.items() if (row.stats[n] or 0)!=stats.get(str(p),0)}
            assert not wrong,(k,wrong)
            assert row.name==i['name'] and row.ilvl==i['scalingOptions']['0'].get('ilvl') and bool(row.leveling)==early,k
            assert (g.DeltaSimLevels[k] or 0)==i.get('reqLvl',0) and (g.DeltaSimArmor[k] or 0)==round(stats.get('27',0)),k
            assert (g.DeltaSimHeavyArmor[k] or 0)==(i.get('armorType',0) if i.get('armorType',0)>2 else 0),k
            if not early:assert bool(row.effects)==bool(i.get('itemEffects') or any(i['scalingOptions']['0'].get(n) for n in ('weaponSkills','mobTypeStats','areaStats'))),k
    first=[i for i in raw['items'] if fits(i)]
    assert set(g.DeltaSimCatalog['items'].keys())=={i['id'] for i in first}
    compare(first,False)
    # A piece counts toward its set for a class that can wear it alone (sim/core/item_sets.go, getSetBonuses).
    def helmet(own):return next(i for i in raw['items'] if i.get('type')==1 and i.get('setId') and i.get('classAllowlist') and (number in i['classAllowlist'])==own)
    assert [list(g.DeltaSimProfiles.setCounts(vm.table_from({1:helmet(own)['id']})).keys()) for own in (True,False)]==[[helmet(True)['setId']],[]],token
    # Statistics can read white pieces and random greens at any level, 60 included when nothing fights for the class.
    vm.execute('if DeltaSimClasses.active.engine then function UnitLevel() return 45 end end function GetInventoryItemID() end function GetInventoryItemLink() end mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()')
    # A class with fights plays the effects of its pieces at the rate of the database. The Paladin's are older: they share
    # the table that was written for the Rogue, and their numbers are held still (tests/engine.py).
    rates=0
    for i in first if g.DeltaSimClasses.active.engine and token!='PALADIN' else ():
        known=g.DeltaSimItems['items'][i['id']]
        for e in i.get('itemEffects') or ():
            ppm=e.get('proc',{}).get('ppm')
            for r in known.procs.values() if ppm and known and known.procs else ():
                if r.spell==e['buffId'] and r.ppm:assert r.ppm==ppm,(token,i['id'],i['name'],r.ppm,ppm);rates+=1
    # A class that fights at level 60 leaves them aside until it needs them.
    if g.DeltaSimClasses.active.engine:g.DeltaSimArmory.extend()
    more=[i for i in left['items'] if fits(i)]
    assert set(g.DeltaSimCatalog['items'].keys())=={i['id'] for i in first+more} and g.DeltaSimGear is None
    # Their texts stay for a class with a role that nothing fights for: it still reads them at level 60.
    assert (g.DeltaSimLeveling is None)==(not g.DeltaSimClasses.active.fights),token
    compare(more,True)
    module=g.DeltaSimClasses.active
    seen={p.key:p for p in module.profiles.values()}
    assert set(seen)==set(WEIGHTS[token])
    for name,(path,marker) in WEIGHTS[token].items():
        text=(Path('.ref/forever/ui/specs')/path).read_text(encoding='utf8').split('export const '+marker+' =')[1].split('\n);')[0]
        rows=dict(re.findall(r'\[(?:Pseudo)?Stat\.(?:Pseudo)?Stat(\w+)\]:\s*(-?[\d.]+),',text))
        counts=set(next(r for r in module.roles.values() if r.key==seen[name].role).counts.values())|{'mh','oh','hp'}
        for stat,value in rows.items():
            k=PUBLISHED.get(stat)
            if k:assert abs((seen[name].weights[k] or 0)-(max(0,round(float(value),4)) if k in counts else 0))<1e-6,(token,name,stat,value,seen[name].weights[k])
    # tools/kept holds what the reference had and gave up (tools/gear_modules.py).
    files=' '.join(p.read_text(encoding='utf8') for p in (*(Path('.ref/forever/ui/specs')/token.lower()).rglob('*'),*Path('tools/kept').glob('*')) if p.suffix in ('.ts','.siml','.json'))
    for b in module.builds.values():
        assert '"%s"'%b.code in files or "'%s'"%b.code in files,(token,b.name,b.code)
        for ids in (b.gear or {}).values() if b.gear else ():assert ids in {i['id'] for i in first},(b.name,ids)
    print(token,'verified',len(first),'+',len(more),'items,',len(seen),'sets of weights,',len(module.builds),'builds,',*(['%d rates of effects,'%rates] if rates else []),'against the reference')

# What the tooltip of a bonus says for each statistic that is read from its spell.
SAID={'ap':'attack power','int':'intellect','str':'strength','agi':'agility','sta':'stamina','spi':'spirit','sp':'damage','heal':'healing','hit':'hit','sh':'hit','crit':'critical strike','sc':'critical strike',
 'mp5':'mana','hp5':'health','def':'defense','armorValue':'armor','speed':'attack speed','cast':'casting speed','exp':'dodged','blockp':'block','fire':'fire','frost':'frost','shadow':'shadow','holy':'holy',
 'nature':'nature','arcane':'arcane','rap':'ranged attack power'}
def bonuses():
    """The statistics of the set bonuses come from the spells of the reference; its tooltips, written apart, say the same."""
    texts=json.loads(Path(".ref/forever/assets/database/tooltips.json").read_text(encoding="utf-8"))
    def words(d):
        return d if isinstance(d,str) else ''.join(map(words,d)) if isinstance(d,list) else ' '
    seen,counted,effects=set(),0,0
    for token in ('ROGUE','HUNTER',*PLAIN):
        db=load(token).globals().DeltaSimCatalog
        kept=token in ('ROGUE','HUNTER')
        for number,name in db.setNames.items():
            set_=texts['sets'][str(number)]
            assert set_['n']==name and sorted({n for n,_ in set_['b']})==list(db.setSteps[number].values()),name
            for n in {n for n,_ in set_['b']}:
                said=' / '.join(words(texts['spells'].get(str(spell),{}).get('d','')) for m,spell in set_['b'] if m==n).lower()
                given=dict((db.setGives[number][n] or {}).items()) if db.setGives[number][n] else {}
                numbers={float(v) for v in re.findall(r'\d+(?:\.\d+)?',said)}
                for word,v in given.items():assert SAID[word] in said and v in numbers,(name,n,word,v,said)
                # Nothing given and nothing left open: a resistance alone, or a number that this engine does not read.
                if not given and not db.setOpen[number][n]:assert kept or 'resistance' in said,(name,n,said)
                if (number,n) not in seen and not kept:seen.add((number,n));counted+=bool(given);effects+=bool(db.setOpen[number][n])
    assert counted>90 and effects>90,(counted,effects)
    print('Set bonuses: %d give statistics, as their tooltips say, %d have an effect that stays open OK'%(counted,effects))

if __name__=="__main__":
    for key in ['HUNTER','PALADIN']:test(key)
    for key in PLAIN:plain(key)
    bonuses()
    # A class that the game does not have yet is told so, without an error.
    vm=load('MONK')
    vm.execute("""
    mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
    SlashCmdList.DELTASIM("")
    assert(not DeltaSim.live and not DeltaSim.auto.started and not DeltaSim.class)
    """)
    vm=load("ROGUE")
    vm.execute('assert(DeltaSim.class.key=="ROGUE" and not DeltaSim.ep and not DeltaSimCatalog.items[11726])')
