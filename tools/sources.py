"""Build the small source index used by the in-game planner. Run after generate.py."""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tests"))
from check import runtime
from source_rows import db,src,lua,zones
catalog=runtime().globals().DeltaSimCatalog
items=set(catalog['items'].keys())
out=['-- Source metadata from the WoWSims Forever revision used by Catalog.lua. See tools/sources.py.',
     'DeltaSimSources={zones='+lua({k:z['name'] for k,z in zones.items()})+',','items={']
count=0
for i in db["items"]:
    if i["id"] not in items:continue
    where=list(dict.fromkeys(src(s) for s in i.get("sources",[])))
    if where:out.append("["+str(i["id"])+"]="+lua(where)+",");count+=1
out.append('},')
bosses={}
for enc in db['encounters']:
    if enc['path'].startswith('Default/'):continue
    for target in enc['targets']:
        t=target['target']
        bosses[t['id']]=[t['name'],t['level'],t.get("mobType",0),t['stats'][27]]
out.append('bosses='+lua(bosses)+',')
out.append('kind='+lua({k:z.get("instanceType",0) for k,z in zones.items() if z.get("instanceType") in [1,2]})+',')
out.append('phases='+lua(sorted({i['phase'] for i in db['items'] if i['id'] in items}|{e.phase for e in catalog.enchants.values()}))+',')
# Only numeric reagent quantities for applicable spell IDs. A formula is never a finished enchantment.
from source_rows import recipe_costs
valid={(e.id,e.apply) for e in catalog.enchants.values()}
costs,phases=recipe_costs(valid,Path(sys.argv[1]) if len(sys.argv)>1 else None)
out.extend(['costs='+lua(costs)+',','phase='+lua(phases),'}'])
Path('DeltaSim/Sources.lua').write_text('\n'.join(out)+'\n',encoding='utf8')
print(count,'items with sources,',len(costs),'enchant price recipes,',len(bosses),'named bosses')
