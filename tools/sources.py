"""Zones, creatures, factions and bosses, for the pages that name a place. Run after generate.py. The sources of each piece
are in Gear.lua (tools/gear.py)."""
import json
from pathlib import Path
from source_rows import db,lua,zones,npcs as names,factions
leftover=json.loads(Path('.ref/forever/assets/database/leftover_db.json').read_text(encoding='utf8'))
from eol import write
out=['-- Source metadata from the WoWSims Forever revision used by Catalog.lua. See tools/sources.py.',
     'DeltaSimSources={zones='+lua({k:z['name'] for k,z in zones.items()})+',']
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
# Pieces that can change hands: the auction house (Insights.lua). Most of those without a source are among them.
known={}
for i in leftover['items']+db['items']:known[i['id']]=i
out.append('traded='+lua(' '.join(str(n) for n,i in sorted(known.items()) if i.get('bindType')==2))+',')
out.extend(['phases='+lua(sorted({i['phase'] for i in db['items']+db['enchants']}))+',','}'])
write('DeltaSim/Sources.lua','\n'.join(out)+'\n')
print(len(zones),'zones,',len(npcs),'creatures,',len(bosses),'named bosses')
