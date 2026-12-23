"""Every piece with an effect that a cat can wear, one at a time in the reference: tests/cat_wear_refs.json.

The Cat of its page wears each one on the usual raid fight of three minutes: trinkets, rings, armor, weapons and idols, then
the enchants, the oils and the stones of his weapon, the sets at the number of pieces that changes something, potions and bombs. One line a
piece: the DPS, and Own, what its effects deal by themselves, the sources that the outfit does not have. tests/cat_check.py
wear plays the same.

    python tools/cat_wear.py            what is missing, then the file. RS_TRIALS says how many fights (4000)
    python tools/cat_wear.py --list     only the list

Needs the bench of tools/setup_reference.sh (CAT_BENCH names another). The fights stay in .ref/cat: only the missing ones are
played again."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'));os.chdir(ROOT)
FIGHTS=int(os.getenv('RS_TRIALS') or 4000)
# The places of the game, as the reference numbers them (ItemSlot).
PLACE={1:0,2:1,3:2,15:3,5:4,9:5,10:6,6:7,7:8,8:9,11:10,13:12,16:14,17:15,18:16}
# Below this level the reference leaves most effects of weapons asleep: without an effect there, the piece is left out.
LOW=40
ASK='''(function()
local db,M,I,D=DeltaSimCatalog,DeltaSimProfiles,DeltaSimItems,DeltaSimClasses.active.combat;local t={}
local slots={16,17,18,1,2,3,15,5,9,10,6,7,8,11,13}
local function add(...) t[#t+1]=string.format('{"line":"%s","label":"%s","level":%d}',...) end
local PLACE={[1]=0,[2]=1,[3]=2,[15]=3,[5]=4,[9]=5,[10]=6,[6]=7,[7]=8,[8]=9,[11]=10,[13]=12,[16]=14,[17]=15,[18]=16}
-- The enchant of the page only goes on a weapon for two hands.
local function held(i,s) return s==16 and i.hand~=4 and ",-14:1897" or s==17 and ",14:21407,-14:1897" or "" end
for id,i in pairs(db.items) do
 local e=I.items[id];local plays=(e and ((e.procs and #e.procs>0) or e.onUse) or D.read[id] or D.low[id]) and true or false
 if plays and not i.leveling and not M.partialItem(id) then for _,s in ipairs(slots) do if M.fits(i,s) then add(PLACE[s]..":"..id..held(i,s),i.name:gsub('"',''),DeltaSimLevels[id] or 60);break end end end
end
local weapon=db.items[19323]
for _,e in ipairs(db.enchants) do if M.enchantFits(e,weapon) and I.enchants[e.id] and not M.partialEnchant(e) then add("-14:"..e.id,e.name,60) end end
for id,x in pairs(db.consumes) do if x.kind==6 and M.stoneFits(weapon,x) then add("mh:"..id,x.name,60) end end
-- The sets that change a fight, with the smallest pieces of each place.
for set,steps in pairs(D.setTexts) do
 local by={}
 for id,i in pairs(db.items) do if i.set==set and not i.leveling then for _,s in ipairs(slots) do if M.fits(i,s) then by[s]=math.min(by[s] or 1e9,id);break end end end end
 local list={};for s in pairs(by) do list[#list+1]=s end;table.sort(list)
 for n in pairs(steps) do if #list>=n then
  local line={};for j=1,n do local i=db.items[by[list[j]]];line[j]=PLACE[list[j]]..":"..by[list[j]]..held(i,list[j]) end
  local more=set==161 and n==3 and ",mob:7" or set==2115 and n==4 and ",mob:2" or set==479 and ",as:openArmor" or ""
  add(table.concat(line,",")..more,(db.setNames[set] or "?").." ("..n..")",60)
 end end
end
add("buff:flametongue","Flametongue Totem",60)
-- What he drinks and throws with an effect of its own. A dynamite waits until he is out of his form.
for _,line in ipairs({"pot:13442","pot:250943","pot:250951","pot:250953","bomb:10646","bomb:18641","bomb:5013","bomb:13180,mob:8","extra:8956","extra:12217","extra:12450"}) do
 add(line,db.consumes[tonumber(line:match("%d+"))].name,60)
end
return "["..table.concat(t,",").."]" end)()'''
def lines():
    import modules
    return sorted(json.loads(modules.load('DRUID.cat').eval(ASK)),key=lambda x:(x['line'].split(':')[0].rjust(5),x['line']))
def main():
    todo=lines()
    if '--list' in sys.argv:
        for x in todo:print(x['line'],x['label'],x['level'])
        print(len(todo),'lines');return
    keep=ROOT/'.ref/cat';keep.mkdir(parents=True,exist_ok=True)
    name=lambda x:keep/(x['line'].replace(':','_').replace(',','+')+'.json')
    bench=os.getenv('CAT_BENCH') or str(ROOT/'.ref/bin/cat_bench')
    missing=[x for x in todo if not name(x).exists()]
    for x in missing:
        wear=keep/'line.txt';wear.write_text('cat '+x['line']+'\n')
        env=dict(os.environ,RS_TRIALS=str(FIGHTS),RS_WEAR=str(wear),RS_OUT=str(name(x))+'.new')
        for k in ('RS_TARGETS','RS_VARIATION','RS_HABITS','RS_TALENTS','RS_SETS','RS_SHEETS','RS_ONLY','RS_CASE','RS_TRACE'):env.pop(k,None)
        subprocess.run([bench],cwd=ROOT/'.ref/forever',env=env,check=True,capture_output=True)
        os.replace(str(name(x))+'.new',name(x))
    usual=next(x for x in json.loads((ROOT/'tests/cat_refs.json').read_text(encoding='utf-8')) if (x['Name'],x['GearName'],x['State'],x['Duration'])==('cat','page','raid',180))
    rows=[]
    for x in todo:
        s=json.loads(name(x).read_text(encoding='utf-8'))[0]
        assert s['Revision']==usual['Revision'] and s['N']>=2000,x
        own=sum(a[1] for k,a in s['Actions'].items() if k not in usual['Actions'])
        if x['level']<LOW and own<.05:continue
        rows.append(dict(Name='cat',Line=x['line'],Label=x['label'],DPS=round(s['DPS'],3),Own=round(own,3),N=s['N'],Revision=s['Revision']))
    (ROOT/'tests/cat_wear_refs.json').write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf-8',newline='\n')
    print(len(rows),'lines of',len(todo))
if __name__=='__main__':main()
