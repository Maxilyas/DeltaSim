"""What a buff, an elixir, a meal or a stone leaves on a player: DeltaSim/Auras.lua, for the button « Comme en ce moment » of the
workshop (Present.lua).

The reference names one spell a buff (tools/database/buffmanifest). The other ranks and the spell of the whole group are found by
their names in its spell store, and a rank that gives less is written apart. A meal leaves one aura for several dishes: the amount
tells them apart. What a lower rank gives comes from its effects. The bonuses of the world (WORLD) have a text alone in the reference:
their numbers are written here, and each of them has to be in the text of each of their spells.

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
# What each rank gives, in the words of the catalogue. firm: an armor that nothing multiplies. gust, flame, back, skin: what a totem gives a blow,
# what comes back to who strikes, what a blow loses.
STATS={'A_MOD_ATTACK_POWER':'ap','A_MOD_RANGED_ATTACK_POWER':'rap','A_DAMAGE_SHIELD':'back','A_MOD_ARMOR_NO_MODS':'firm','A_MOD_DAMAGE_TAKEN':'skin'}
FIVE=('str','agi','sta','int','spi')
# The bonuses that a player goes and gets in the world: their spells, what they add, what they multiply, in hundredths. all: the five attributes.
# quick: the blows, the shots and the spells; swift: the blows alone. hurt: his damage. A spell with other numbers has a line of its own.
CRY={'ap':140,'rap':140}
HOUR={'hp':300,'mp5':10}
WORLD=[('rallyingCry',(22888,1304452),dict(CRY,crit=10,sc=10,sp=80,heal=80),{}),('rallyingCry',(355363,),dict(CRY,crit=5,sc=10),{}),
 ('mightOfStormwind',(460939,1304678),HOUR,{'quick':15}),('mightOfStormwind',(460940,),HOUR,{'swift':15}),
 ('warchiefsBlessing',(16609,),HOUR,{'quick':15}),('warchiefsBlessing',(355366,1304594),HOUR,{'swift':15}),
 ('songflower',(15366,1304690,473399,1218071),dict({w:15 for w in FIVE},crit=5,sc=5),{}),('spiritOfZandalar',(24425,355365),{},{'all':15}),
 ('fengus',(22817,1304759),{'ap':200,'rap':200,'sp':115,'heal':115},{}),('moldar',(22818,1304753),{},{'sta':15}),('slipkik',(22820,1304751),{'crit':3,'sc':3},{}),
 ('sayge',(23768,1304769),{},{'hurt':10}),('sayge',(23735,1304782),{},{'str':10}),('sayge',(23736,1304780),{},{'agi':10}),('sayge',(23737,1304778),{},{'sta':10}),
 ('sayge',(23738,1304775),{},{'spi':10}),('sayge',(23766,1304772),{},{'int':10}),('sayge',(23767,1304771),{},{'armor':10}),('silithyst',(29534,1216566),{},{'hurt':5})]
# What each word has to read in the text of the spell.
SAYS={'ap':'attack power','rap':'attack power','crit':'critical','sc':'critical','sp':'spell damage and healing','heal':'spell damage and healing','hp':'hitpoints','mp5':'mana regen',
 'quick':'haste','swift':'melee haste|haste to melee attacks','hurt':'damage','str':'strength','agi':'agility','sta':'stamina','int':'intelligence','spi':'spirit','armor':'armor','all':'all stats'}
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
def grown():
    """What a level more gives to a rank, by its effect: points a level, from which level, up to which one."""
    text=(REF/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8');out={}
    for id,line in re.findall(r'\{ID: \d+, SpellID: (\d+),([^\n]*)',text):
        each=re.search(r'PPL: ([\d.]+)',line);low=re.search(r'BaseLevel: (\d+)',line);high=re.search(r'MaxLevel: (\d+)',line)
        if each and low and high:out.setdefault(int(id),(round(float(each[1]),4),int(low[1]),int(high[1])))
    return out
def given(id,rows):
    """What a spell gives, in the words of the catalogue."""
    out={}
    for _,aura,points,misc,trigger in rows[id][1]:
        if aura=='A_MOD_STAT':out.update({w:points for j,w in enumerate(FIVE) if misc in(-1,j)})
        elif aura in STATS and points:out[STATS[aura]]=abs(points)
        elif aura=='A_PERIODIC_ENERGIZE':out['mp5']=points*(5/2 if rows[id][0]=='Mana Spring' else 1) # the totem every two seconds, a blessing every five
        elif aura=='A_DUMMY' and rows[id][0]=='Windfury Totem' and points:out['gust']=points
        elif aura=='A_PROC_TRIGGER_SPELL' and rows[id][0]=='Flametongue Totem':out['flame']=max(e[2] for e in rows[trigger or points][1])/100
    return out
def world():
    """The bonuses of the world, each number found again in the text of each of their spells."""
    texts={}
    for part in ('tooltips','tooltips_extra'):
        for id,row in json.loads((REF/('assets/database/%s.json'%part)).read_text(encoding='utf8'))['spells'].items():texts.setdefault(int(id),row)
    names,ranks,times,outside={},{},{},{}
    for key,ids,adds,more in WORLD:
        for id in ids:
            if any('No effect while in a raid instance' in x for x in texts[id]['a'] if isinstance(x,str)):outside[id]=True
            said=' '.join(x for x in texts[id]['a'] if isinstance(x,str)).lower();left=re.sub(r'(for|lasts) \d+ (hours?|hrs?)|every \d+ sec|movement speed by \d+%','',said)
            for word,n in [*adds.items(),*more.items()]:
                ok=re.search(SAYS[word],said) or word in FIVE and 'all attributes' in said
                assert ok and re.search(r'\b%d\b'%n,left),(id,word,n,said)
            numbers={int(x) for x in re.findall(r'\d+',left)}
            assert numbers=={*adds.values(),*more.values()},('A number of the text is missing here',id,numbers)
            names[id]=key
            if adds:ranks[id]=adds
            if more:times[id]=more
    return names,ranks,times,outside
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
    each=grown();names,ranks,times,outside=world();ripe={}
    for id in weaker:
        ranks[id]=given(id,rows)
        if id in each and ranks[id]:ripe[id]=each[id]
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
    pairs=lambda v:'{'+','.join('%s=%g'%q for q in v.items())+'}'
    out=['-- Generated by tools/auras.py from WoWSims Forever. The auras that a player carries, by the number of their spell: Present.lua reads them.',
     '-- buffs: what each one is in the preparation; weaker: a rank below that of level 60; drinks: the item that gave it; meals: the',
     '-- amount of the aura and the dish, for each dish that leaves it; stones: the temporary enchant of a weapon; uses: what is drunk or thrown.',
     '-- ranks: what a lower rank gives, and grown what each level adds, from which one, up to which one; world: the bonuses that a player gets in',
     '-- the world, in ranks what they add, in times what they multiply, in hundredths (Profiles.lua, M.gives and M.times); outside: those that',
     '-- do nothing in a raid instance, as their own text says.',
     'DeltaSimAuras={buffs=%s,'%table(buffs,word),' weaker=%s,'%table(weaker,word),' drinks=%s,'%table(drinks,str),
     ' meals=%s,'%table({k:sorted(set(v)) for k,v in meals.items()},lambda v:'{'+','.join('{%d,%d}'%q for q in v)+'}'),' stones=%s,'%table(temp,str),' uses=%s,'%table(uses,str),
     ' ranks=%s,'%table({k:v for k,v in ranks.items() if v},pairs),' grown=%s,'%table(ripe,lambda v:'{%g,%d,%d}'%v),' world=%s,'%table(names,word),' times=%s,'%table(times,pairs),' outside=%s}'%table(outside,lambda v:'true')]
    return '\n'.join(out)+'\n','%d buffs, %d weaker, %d drinks, %d meals, %d stones, %d uses, %d ranks, %d of the world'%tuple(map(len,(buffs,weaker,drinks,meals,temp,uses,ranks,names)))
def main():
    file,said=text();eol.write('DeltaSim/Auras.lua',file);print(said)
if __name__=='__main__':main()
