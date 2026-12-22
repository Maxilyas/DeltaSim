"""Independent client sessions with different unit classes, no shared Lua globals."""
import ui,json
from pathlib import Path
from lupa.lua51 import LuaRuntime

def load(token):
    vm=LuaRuntime(unpack_returned_tuples=True)
    vm.execute(ui.read('tests/mock.lua'))
    vm.globals().token=token
    vm.execute('function UnitClass()return "Localized",token end')
    for f in ui.read('DeltaSim/DeltaSim.toc').splitlines():
        if f.endswith(".lua"):vm.execute(ui.read("DeltaSim/"+f),name=f)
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
        assert row.phase==i['phase'] and bool(g.DeltaSimSources['items'][k])==bool(i.get('sources'))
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
    vm=load(token)
    g=vm.globals()
    ui.l,ui.g,ui.s=vm,g,g.DeltaSim
    catalogue(g,token)
    vm.execute(ui.read('tests/modules.lua'),name="tests/modules.lua")
    for mode in [1,2,7,8]:
        if mode==7:vm.execute('DeltaSim.loot.open(1);DeltaSim.loot.select(DeltaSim.loot.bags[1]);mockDrain()')
        if mode==8:vm.execute('DeltaSim.planner.open(1);mockDrain(40000);assert(#DeltaSim.planner.rows>0)')
        cmds=ui.layout(mode)
        for cmd in cmds:
            text=(cmd.text or '')+' '+(cmd.tip or '')
            for needle in ['poison','combats','DPS','Voleur','Éviscération','Sinister Strike']:
                assert needle not in text,(token,mode,text)
        if '--render' in ui.sys.argv:ui.draw(mode,token.lower()+str(mode))
    print(token,'gear, profiles, enchanting, loot, sources, tooltip and UI checks OK')

if __name__=="__main__":
    for key in ['HUNTER','PALADIN']:test(key)
    vm=load('MAGE')
    vm.execute("""
    mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
    SlashCmdList.DELTASIM("")
    assert(not DeltaSim.live and not DeltaSim.auto.started and not DeltaSim.class)
    """)
    vm=load("ROGUE")
    vm.execute('assert(DeltaSim.class.key=="ROGUE" and not DeltaSim.ep and not DeltaSimCatalog.items[11726])')
