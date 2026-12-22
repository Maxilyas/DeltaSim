"""Build the small source index used by the in-game planner. Run after generate.py."""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tests"))
from check import runtime
from source_rows import db,where,lua,zones,npcs as names,factions
from eol import write
catalog=runtime().globals().DeltaSimCatalog
items=set(catalog['items'].keys())
out=['-- Source metadata from the WoWSims Forever revision used by Catalog.lua. See tools/sources.py.',
     'DeltaSimSources={zones='+lua({k:z['name'] for k,z in zones.items()})+',','items={']
count=0
for i in db["items"]:
    if i["id"] not in items:continue
    rows=where(i)
    if rows:out.append("["+str(i["id"])+"]="+lua(rows)+",");count+=1
out.append('},')
bosses={}
for enc in db['encounters']:
    if enc['path'].startswith('Default/'):continue
    for target in enc['targets']:
        t=target['target']
        bosses[t['id']]=[t['name'],t['level'],t.get("mobType",0),t['stats'][27]]
out.append('bosses='+lua(bosses)+',')
# The numbers of the creatures and of the factions that a piece comes from: the client gives their names in its
# own language. Two creatures of one name keep the lowest number, the one of the old game.
npcs,reps={},{}
for i in db['items']:
    for s in i.get('sources',[]):
        k,a=next(iter(s.items()))
        name=names.get(a.get('npcId'),{}).get('name')
        if k in ('drop','soldBy') and name:npcs[name]=min(a['npcId'],npcs.get(name,a['npcId']))
        if k=='rep' and a.get('repFactionId') in factions:reps[factions[a['repFactionId']]]=a['repFactionId']
out.append('npcs='+lua(dict(sorted(npcs.items())))+',')
out.append('factions='+lua(dict(sorted(reps.items())))+',')
out.append('kind='+lua({k:z.get("instanceType",0) for k,z in zones.items() if z.get("instanceType") in [1,2]})+',')
out.append('phases='+lua(sorted({i['phase'] for i in db['items'] if i['id'] in items}|{e.phase for e in catalog.enchants.values()}))+',')
from source_rows import recipe_costs
valid={(e.id,e.apply) for e in catalog.enchants.values()}
costs,phases=recipe_costs(valid)
out.extend(['costs='+lua(costs)+',','phase='+lua(phases),'}'])
write('DeltaSim/Sources.lua','\n'.join(out)+'\n')
print(count,'items with sources,',len(costs),'kits and scopes,',len(bosses),'named bosses')
