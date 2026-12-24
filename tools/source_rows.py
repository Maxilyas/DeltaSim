"""Shared database and the source encoding used by the in-game journal."""
import json,re
from pathlib import Path
db=json.loads(Path(".ref/forever/assets/database/db.json").read_text(encoding="utf-8"))
zones={z['id']:z for z in db['zones']}
npcs={n['id']:n for n in db['npcs']}
factions={f['id']:f['name'] for f in db['factions']}
prof={1:"Alchimie",2:"Forge",3:"Enchantement",4:"Ingénierie",8:"Travail du cuir",11:"Couture"}
def src(s):
    k,a=next(iter(s.items()))
    npc=npcs.get(a.get("npcId"),{})
    zone=a.get('zoneId') or npc.get('zoneId') or 0
    code={"drop":1,"crafted":4,"quest":5,"soldBy":6,"pvp":7,"rep":8}[k]
    if k=='drop':
        code={1:1,2:2}.get(zones.get(zone,{}).get("instanceType"),3)
        label=a.get("otherName") or npc.get('name') or ("PNJ "+str(a['npcId']) if 'npcId' in a else "Butin")
    elif k=='crafted':label=prof.get(a.get('profession'),"Artisanat")
    elif k=='quest':label=a.get('name') or "Quête"
    elif k=='soldBy':label=a.get('npcName') or npc.get('name') or "Marchand"
    elif k=='pvp':label="JcJ"
    else:label=factions.get(a.get('repFactionId'),'Réputation')
    return (code,zone,label,a.get('faction') or a.get('factionId') or 0)
def where(item):
    """The places of an item, without repeats. A quest row ends with its number, or the list of
    those that share its name. A craft row ends with true when the piece cannot change hands.
    "World Drop" is no place: what drops anywhere is sold at the auction house, which the addon says by itself (traded)."""
    rows={}
    for s in item.get('sources',[]):
        if s.get('drop')=={'otherName':'World Drop'}:continue
        ids=rows.setdefault(src(s),[]);q=s.get('quest',{}).get('id')
        if q and q not in ids:ids.append(q)
    return [r+((ids[0] if len(ids)==1 else tuple(ids)),) if ids else r+(True,) if r[0]==4 and item.get('bindType')==1 else r for r,ids in rows.items()]
def restarts(head):
    """Does a cast of this spell start the swings of its caster again? Its row states the interrupt flag 0x8, and nothing that holds it
    back (sim/core/spelldata/attributes.go, KeepsCombatTimers and InstantResetsCombatTimers; docs/evidence/EV-0334). head: the first
    line of the row."""
    def number(key):
        m=re.search(r'\b'+key+r': (\d+)',head);return int(m[1]) if m else 0
    words=dict((int(k),int(v,16)) for k,v in re.findall(r'(\d+): (0x[0-9a-fA-F]+)',(re.search(r'\bAttr: \[17\]uint32\{(.*?)\}',head) or [0,''])[1]))
    if not number('InterruptFlags')&0x8 or words.get(2,0)&0x20000 or words.get(1,0)&0x44:return False
    return number('CastTimeMs')>0 or not words.get(6,0)&0x2000000
def lua(a):
    if isinstance(a,(list,tuple)):return "{"+",".join(lua(v) for v in a)+"}"
    if isinstance(a,dict):return "{"+",".join("["+lua(k)+"]="+lua(v) for k,v in a.items())+"}"
    return json.dumps(a,ensure_ascii=False)

def recipe_costs(valid):
    """What a kit or a scope costs: itself. The reagents of an enchant are read from the client in game."""
    costs,phases={},{}
    for e in db['enchants']:
        if (e['effectId'],e['applySpellIds'][0]) not in valid:continue
        spell=e['applySpellIds'][0]
        phases[spell]=e.get('phase',1)
        if e.get("itemId") and ("Armor Kit" in e["name"] or "Scope" in e["name"]):costs[spell]=[e["itemId"],1]
    return costs,phases
