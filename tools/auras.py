"""What a buff, an elixir, a meal or a stone leaves on a player: DeltaSim/Auras.lua, for the button « Comme en ce moment » of the
workshop (Present.lua).

The reference names one spell a buff (tools/database/buffmanifest). The other ranks and the spell of the whole group are found by
their names in its spell store, and a rank that gives less is written apart. A meal leaves one aura for several dishes: the amount
tells them apart.

    python tools/auras.py"""
import json,os,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT);sys.path.insert(0,str(ROOT/'tools'))
import eol
REF=ROOT/'.ref/forever'
# The spell of a whole group beside the one for a single player.
GROUP={'Mark of the Wild':'Gift of the Wild','Power Word: Fortitude':'Prayer of Fortitude','Arcane Intellect':'Arcane Brilliance','Prayer of Spirit':'Divine Spirit','Shadow Protection':'Prayer of Shadow Protection',
 'Greater Blessing of Kings':'Blessing of Kings','Greater Blessing of Might':'Blessing of Might','Greater Blessing of Wisdom':'Blessing of Wisdom'}
# Cast during the fight, a number beside another buff, or a blessing without a spell in the manifest, which gives nothing to a fight.
CAST={'innervates','power_infusions','mana_tide_totems','retribution_aura_spell_power','thorns_spell_power','greater_blessing_of_salvation','greater_blessing_of_light'}
def camel(word):
    a,*b=word.split('_');return a+''.join(x.capitalize() for x in b)
def spells():
    """Every spell of the reference: its name and its effects, each as (type, aura, points, misc, trigger)."""
    text=(REF/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
    rows={}
    for m in re.finditer(r'\n\t\{ID: (\d+), Name: "([^"]*)"(.*?)(?=\n\t\{ID: |\n\}\n)',text,re.S):
        found=[]
        for line in m[3].split('\n'):
            kind=re.search(r'Type: dbcenums\.(\w+)',line)
            if not kind:continue
            def number(word):
                q=re.search(r'\b%s: (-?\d+)'%word,line);return int(q[1]) if q else 0
            aura=re.search(r'Aura: dbcenums\.(\w+)',line)
            found.append((kind[1],aura[1] if aura else '',number('BasePoints'),number('Misc'),number('TriggerID')))
        rows[int(m[1])]=(m[2],found)
    return rows
def amount(row):return max([abs(e[2]) for e in row[1] if e[1]] or [0])
def carried(row):
    """An aura that does something by itself: a talent of the same name often only waits for a spell (Dark Inspiration)."""
    return any(e[1] not in ('','A_DUMMY') and 'APPLY' in e[0] for e in row[1])
def text():
    """The file, and how many of each it holds."""
    rows=spells();by={}
    for id,(name,_) in rows.items():by.setdefault(name,[]).append(id)
    manifest=(REF/'tools/database/buffmanifest/buffs.go').read_text(encoding='utf8')
    parts=re.split(r'\nvar (\w+) = \[\]BuffSpec\{',manifest)
    buffs,weaker={},{}
    known=set(re.findall(r'(\w+)=\{',re.search(r'\nbuffs ?= ?\{(.*)',eol.read('DeltaSim/Catalog.lua'))[1]))
    for part,body in zip(parts[1::2],parts[2::2]):
        if part=='Debuffs':continue
        for m in re.finditer(r'\n\t\{\n(.*?)\n\t\},',body,re.S):
            field=re.search(r'Field:\s+"(\w+)"',m[1])[1]
            if field in CAST:continue
            key=camel(field)
            assert key in known,('A buff that Catalog.lua does not name',key)
            ranks=[int(x) for x in re.findall(r'\{SpellID: (\d+), CastID',m[1])]
            head=re.search(r'\n?\t\tSpellID:\s*(\d+)',m[1])
            assert head,('A buff without a spell',field)
            first=int(head[1])
            # Atiesh gives four buffs of one name, a camp shares words with its neighbours, and a potion protects from fire as a totem
            # does: those by their number.
            alone=key.startswith(('atiesh','camp','darkspear')) or 'esistance' in key or key=='shadowProtection'
            name=rows[first][0]
            family=[first] if alone else [i for word in (name,GROUP.get(name)) if word for i in by.get(word,[])]
            top=amount(rows[first]);best=[amount(rows[r]) for r in ranks[1:]]
            for id in family:
                if id!=first and not carried(rows[id]):continue
                n=amount(rows[id])
                if id==first or n>=top:
                    second=key+'2'
                    buffs[id]=second if second in known and n>top and (not best or n>=best[0]) else key
                else:weaker[id]=key
    db=json.loads((REF/'assets/database/db.json').read_text(encoding='utf8'))
    drinks,meals,temp,uses={},{},{},{}
    for x in db['consumables']:
        stone=(x.get('temporaryEnchant') or {}).get('effectId')
        if stone:temp[stone]=x['id']
        # Drunk or thrown during a fight: no aura says it, the use of the item does.
        if x.get('type') in (1,5,12):
            for e in x.get('itemEffects',[]):
                if e.get('buffId'):uses.setdefault(e['buffId'],x['id'])
        if x.get('type') in (1,5,6,12,13):continue
        for e in x.get('itemEffects',[]):
            row=rows.get(e.get('buffId'))
            if not row:continue
            for kind,aura,points,_,trigger in row[1]:
                if aura in ('A_PERIODIC_TRIGGER_SPELL_WITH_VALUE','A_PERIODIC_TRIGGER_SPELL') and x.get('type')==3 and trigger in rows:
                    meals.setdefault(trigger,[]).append((points if aura.endswith('VALUE') else amount(rows[trigger]),x['id']))
            if carried(row) and not (x.get('type')==3 and any('PERIODIC_TRIGGER' in q[1] for q in row[1])):drinks.setdefault(e['buffId'],x['id'])
    def table(d,text):return '{'+','.join('[%d]=%s'%(k,text(d[k])) for k in sorted(d))+'}'
    word=lambda v:'"%s"'%v
    out=['-- Generated by tools/auras.py from WoWSims Forever. The auras that a player carries, by the number of their spell: Present.lua reads them.',
     '-- buffs: what each one is in the preparation; weaker: a rank below that of level 60; drinks: the item that gave it; meals: the',
     '-- amount of the aura and the dish, for each dish that leaves it; stones: the temporary enchant of a weapon; uses: what is drunk or thrown.',
     'DeltaSimAuras={buffs=%s,'%table(buffs,word),' weaker=%s,'%table(weaker,word),' drinks=%s,'%table(drinks,str),
     ' meals=%s,'%table({k:sorted(set(v)) for k,v in meals.items()},lambda v:'{'+','.join('{%d,%d}'%q for q in v)+'}'),' stones=%s,'%table(temp,str),' uses=%s}'%table(uses,str)]
    return '\n'.join(out)+'\n','%d buffs, %d weaker, %d drinks, %d meals, %d stones, %d uses'%tuple(map(len,(buffs,weaker,drinks,meals,temp,uses)))
def main():
    file,said=text();eol.write('DeltaSim/Auras.lua',file);print(said)
if __name__=='__main__':main()
